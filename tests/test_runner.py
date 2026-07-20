from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from patent_agent.adapters.cnipa import FixtureCnipaAdapter, SearchResult
from patent_agent.adapters.fake import FakeModelAdapter, _fake_disclosure
from patent_agent.config import load_config
from patent_agent.exporter import _normalize_inline_math_delimiters, _quote_mermaid_node_labels
from patent_agent.errors import (
    DisclosureSemanticContractError,
    ExportError,
    InputChangedError,
    ParseError,
    SearchError,
    WAITING_FOR_INPUT,
)
from patent_agent.quality import check_quantitative_facts, sanitize_unsupported_quantitative_facts
from patent_agent.runner import (
    PatentRunner,
    RunStore,
    aggregate_search_status,
    derive_broader_cnipa_query,
    ground_patent_points,
    normalize_disclosure_markdown,
    normalize_patent_points,
    status_payload,
    status_summary_payload,
)
from patent_agent.utils import read_json


ROOT = Path(__file__).resolve().parents[1]


class RecordingModel:
    def __init__(self, *, fail_once_at: str | None = None):
        self.delegate = FakeModelAdapter()
        self.fail_once_at = fail_once_at
        self.markers: list[str] = []
        self.user_prompts: list[str] = []

    def complete_json(self, *, system_prompt: str, user_prompt: str, temperature=None, max_tokens=None):
        marker = next((line.strip() for line in user_prompt.splitlines() if line.startswith("TASK:")), "")
        self.markers.append(marker)
        self.user_prompts.append(user_prompt)
        if self.fail_once_at == marker:
            self.fail_once_at = None
            raise RuntimeError(f"scripted failure at {marker}")
        return self.delegate.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )


class AlwaysFailModel:
    def complete_json(self, **_kwargs):
        raise RuntimeError("scripted model outage")


class InvalidClaimsModel:
    def __init__(self):
        self.delegate = FakeModelAdapter()

    def complete_json(self, *, system_prompt: str, user_prompt: str, temperature=None, max_tokens=None):
        result = self.delegate.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if "TASK:CLAIM_DRAFTING" in user_prompt:
            result.data["claims"][0]["depends_on"] = [2]
        return result


class RunnerTests(unittest.TestCase):
    def test_run_store_rejects_paths_outside_runs_directory(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            runs_dir = root / "runs"
            runs_dir.mkdir()
            config = replace(
                load_config(fake_mode=True, require_model=False),
                runs_dir=runs_dir,
            )
            for run_id in ("../outside", "/tmp/outside", r"..\outside", ".", ".."):
                with self.subTest(run_id=run_id), self.assertRaises(ParseError):
                    RunStore(config, run_id)

            outside = root / "outside"
            outside.mkdir()
            try:
                (runs_dir / "linked-run").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                if getattr(exc, "winerror", None) != 1314:
                    raise
                # 普通 Windows 用户默认没有创建符号链接权限；其它路径边界断言仍执行。
            else:
                with self.assertRaises(ParseError):
                    RunStore(config, "linked-run")

            self.assertEqual(RunStore(config, "safe-run").path.parent, runs_dir.resolve())

    def test_search_aggregate_statuses_cover_complete_partial_and_failed(self):
        record = {"publication_number": "CN123456789A", "title": "脱敏记录"}

        def row(status: str, records: list[dict] | None = None) -> dict:
            records = list(records or [])
            return {
                "status": status,
                "result_count": len(records),
                "records": records,
            }

        cases = (
            ("complete_with_records", [row("success", [record]), row("success", [record])]),
            ("complete_zero_results", [row("zero_results"), row("zero_results")]),
            ("partial_with_records", [row("success", [record]), row("timeout")]),
            ("partial_no_records", [row("zero_results"), row("timeout")]),
            ("failed", [row("timeout"), row("tool_error")]),
        )
        for expected, rows in cases:
            with self.subTest(expected=expected):
                self.assertEqual(aggregate_search_status(rows), expected)

    def test_fake_disclosure_contains_no_control_characters(self):
        text = _fake_disclosure()
        unexpected = [char for char in text if ord(char) < 32 and char not in "\n\r\t"]
        self.assertEqual(unexpected, [])

    def test_inline_math_normalization_handles_parentheses_in_formula(self):
        text = r"| \(h_i^{(s)}\) | object \(i\) |"
        self.assertEqual(_normalize_inline_math_delimiters(text), "| $h_i^{(s)}$ | object $i$ |")

    def test_mermaid_labels_with_formulas_are_quoted(self):
        text = """```mermaid
flowchart TD
  A["开始"] --> B[计算 r_i = (short - long) / (long + ε)]
  B --> C{M_i ≥ θ ?}
```"""
        normalized = _quote_mermaid_node_labels(text)
        self.assertIn('A["开始"]', normalized)
        self.assertNotIn("'开始'", normalized)
        self.assertIn('B["计算 r_i = (short - long) / (long + ε)"]', normalized)
        self.assertIn('C{"M_i ≥ θ ?"}', normalized)

    def test_model_ids_are_replaced_with_stable_runner_ids(self):
        points = normalize_patent_points([{"id": 7}, {"id": "custom"}, {}])
        self.assertEqual([p["id"] for p in points], ["PP-001", "PP-002", "PP-003"])

    def test_disclosure_contract_accepts_semantic_heading_variants(self):
        variants = [
            """# 技术交底书
## 发明名称
示例名称
## 技术领域
示例领域
## 背景技术
背景正文
## 要解决的技术问题
问题正文
## 技术方案
方案正文
## 有益效果
效果正文
## 具体实施方式
实施正文
""",
            """一、发明名称：示例名称
二、技术领域
示例领域
三、现有技术
背景正文
四、发明要解决的问题
问题正文
五、发明内容
方案正文
六、技术效果：
效果正文
七、实施例
实施正文
""",
            """1. 专利名称：示例名称
2. 所属技术领域
示例领域
3. 现有技术及其缺陷
背景正文
4. 本方案解决的技术问题
问题正文
5. 解决方案
方案正文
6. 本方案的效果
效果正文
7. 补充章节
附加正文
8. 详细实施方式
实施正文
""",
        ]
        for body in variants:
            with self.subTest(body=body[:20]):
                self.assertTrue(normalize_disclosure_markdown(body))

    def test_disclosure_contract_accepts_sanitized_real_pilot_fixture(self):
        fixture = ROOT / "tests/fixtures/disclosure_semantic_contract/real_pilot_sanitized_structure.md"
        normalized = normalize_disclosure_markdown(fixture.read_text(encoding="utf-8"))
        self.assertIn("一种脱敏的示例处理方法", normalized)

    def test_disclosure_contract_reports_missing_and_empty_required_sections(self):
        valid = """## 发明名称
示例名称
## 技术领域
示例领域
## 背景技术
背景正文
## 要解决的技术问题
问题正文
## 技术方案
方案正文
## 有益效果
效果正文
## 具体实施方式
实施正文
"""
        for marker, expected in (
            ("## 技术方案\n方案正文\n", "TECHNICAL_SOLUTION"),
            ("## 具体实施方式\n实施正文\n", "EMBODIMENTS"),
        ):
            with self.subTest(section=expected), self.assertRaises(DisclosureSemanticContractError) as caught:
                normalize_disclosure_markdown(valid.replace(marker, ""))
            self.assertIn(expected, caught.exception.missing_sections)

        with self.assertRaises(DisclosureSemanticContractError) as caught:
            normalize_disclosure_markdown(valid.replace("## 技术方案\n方案正文", "## 技术方案"))
        self.assertIn("TECHNICAL_SOLUTION", caught.exception.missing_sections)
        self.assertIn("TECHNICAL_SOLUTION", caught.exception.empty_sections)

    def _env(self, td: str, **extra: str) -> dict[str, str]:
        env = {
            "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
            "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
            "PATENT_AGENT_FAKE_MODE": "1",
            "PATENT_AGENT_SKIP_DOCX": "1",
        }
        env.update(extra)
        return env

    def test_interrupt_resume_and_artifact_hash(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "PATENT_AGENT_FAKE_MODE": "1",
                "PATENT_AGENT_SKIP_DOCX": "1",
            },
            clear=False,
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            run_id, code = runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=True)
            self.assertEqual(code, WAITING_FOR_INPUT)
            waiting = status_payload(config, run_id)
            self.assertEqual(waiting["pending_action"], "PATENT_POINT_SELECTION")
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with self.assertRaisesRegex(
                ParseError,
                "selection response is required",
            ):
                runner.resume(run_id)
            self.assertEqual(runner.resume(run_id, response), 0)
            completed = status_payload(config, run_id)
            self.assertEqual(completed["status"], "demo_completed_with_fixture")
            self.assertEqual(completed["search_mode"], "fake")
            manifest = read_json(config.runs_dir / run_id / "artifacts/manifest.json")
            self.assertEqual(len(manifest["markdown"]["sha256"]), 64)
            self.assertEqual(
                manifest["classification"],
                ["demo", "fixture_based", "quality_warning"],
            )
            self.assertEqual(manifest["docx"]["visual_qa_status"], "not_run")
            self.assertIn("effective_font", manifest["docx"])
            self.assertIn("font_fallback_used", manifest["docx"])
            for name in (
                "difference_analysis",
                "claim_plan",
                "claims_json",
                "claims_markdown",
                "claim_validation",
                "disclosure_evidence_review_json",
                "disclosure_evidence_review_markdown",
                "claim_evidence_review_json",
                "claim_evidence_review_markdown",
            ):
                self.assertEqual(len(manifest[name]["sha256"]), 64)
            self.assertEqual(completed["claims"]["claim_count"], 6)
            self.assertTrue(completed["claim_validation"]["passed"])
            self.assertEqual(
                completed["release_readiness"]["status"],
                "human_claim_evidence_review_required",
            )
            self.assertTrue(
                completed["release_readiness"][
                    "human_disclosure_evidence_review_required"
                ]
            )
            disclosure_review = read_json(
                config.runs_dir
                / run_id
                / "artifacts"
                / "disclosure_evidence_review.json"
            )
            self.assertEqual(
                disclosure_review["schema_version"],
                "disclosure_evidence_review_v1",
            )
            self.assertFalse(
                disclosure_review["automatic_support_decision"]
            )
            self.assertEqual(disclosure_review["section_count"], 4)
            self.assertTrue(
                all(
                    entry["review_verdict"] == "REVIEW_REQUIRED"
                    and entry["candidate_evidence"]
                    and all(
                        candidate["paragraph_id"].startswith("P-")
                        for candidate in entry["candidate_evidence"]
                    )
                    for entry in disclosure_review["entries"]
                )
            )
            review = read_json(
                config.runs_dir
                / run_id
                / "artifacts"
                / "claim_evidence_review.json"
            )
            self.assertFalse(review["automatic_support_decision"])
            self.assertTrue(review["entries"])
            self.assertTrue(
                all(
                    entry["review_verdict"] == "REVIEW_REQUIRED"
                    for entry in review["entries"]
                )
            )
            timings = completed["stage_timings"]
            self.assertTrue(timings)
            self.assertTrue(
                all(row["outcome"] == "completed" for row in timings)
            )
            self.assertTrue(
                all(row["elapsed_seconds"] is not None for row in timings)
            )
            self.assertTrue(
                set(completed["completed_stages"]).issubset(
                    {row["stage"] for row in timings}
                )
            )
            summary = status_summary_payload(config, run_id)
            self.assertEqual(summary["status"], "demo_completed_with_fixture")
            self.assertEqual(summary["claims"]["count"], 6)
            self.assertTrue(summary["claims"]["validation_passed"])
            self.assertEqual(
                summary["next_action"],
                "complete_human_evidence_review",
            )
            self.assertGreaterEqual(summary["total_elapsed_seconds"], 0)
            self.assertIsNotNone(summary["slowest_stage"])
            self.assertIn("claims_json", summary["key_artifacts"])

    def test_revalidate_creates_revision_without_external_calls_or_parent_mutation(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            response = (
                ROOT
                / "demo_cases"
                / "fictional_adaptive_cache"
                / "patent_point_selection_response.example.json"
            )
            parent_run_id, code = runner.start(
                ROOT / "demo_cases/fictional_adaptive_cache",
                fake=True,
            )
            self.assertEqual(code, WAITING_FOR_INPUT)
            self.assertEqual(runner.resume(parent_run_id, response), 0)
            parent_run_path = config.runs_dir / parent_run_id
            parent_state_sha256 = hashlib.sha256(
                (parent_run_path / "run.json").read_bytes()
            ).hexdigest()
            parent_prior_sha256 = hashlib.sha256(
                (
                    parent_run_path
                    / "prior_art"
                    / "query_results.json"
                ).read_bytes()
            ).hexdigest()
            invalid_claims_path = Path(td) / "invalid-claims.json"
            invalid_claims_path.write_text("{", encoding="utf-8")
            run_names_before_invalid = {
                path.name for path in config.runs_dir.iterdir()
            }
            with self.assertRaises(ParseError):
                runner.revalidate(
                    parent_run_id,
                    claims_file=invalid_claims_path,
                )
            self.assertEqual(
                {path.name for path in config.runs_dir.iterdir()},
                run_names_before_invalid,
            )
            revised_claims = read_json(
                parent_run_path / "artifacts" / "claims.json"
            )
            revised_claims["claims"][0]["text"] = (
                revised_claims["claims"][0]["text"].rstrip("。；") + "；"
            )
            revised_claims_path = Path(td) / "revised-claims.json"
            revised_claims_path.write_text(
                json.dumps(revised_claims, ensure_ascii=False),
                encoding="utf-8",
            )

            with patch.object(
                runner,
                "_model",
                side_effect=AssertionError("revalidate must not call a model"),
            ), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=AssertionError(
                    "revalidate must not call CNIPA"
                ),
            ):
                revision_run_id, revision_code = runner.revalidate(
                    parent_run_id,
                    claims_file=revised_claims_path,
                )

            self.assertEqual(revision_code, 0)
            self.assertNotEqual(revision_run_id, parent_run_id)
            self.assertEqual(
                hashlib.sha256(
                    (parent_run_path / "run.json").read_bytes()
                ).hexdigest(),
                parent_state_sha256,
            )
            self.assertEqual(
                hashlib.sha256(
                    (
                        parent_run_path
                        / "prior_art"
                        / "query_results.json"
                    ).read_bytes()
                ).hexdigest(),
                parent_prior_sha256,
            )
            revision = status_payload(config, revision_run_id)
            self.assertEqual(revision["parent_run_id"], parent_run_id)
            self.assertEqual(
                revision["external_checks"],
                {
                    "qwen": "not_called_rework",
                    "cnipa": "reused_from_parent",
                },
            )
            reuse = revision["external_evidence_reuse"]
            self.assertEqual(
                reuse["new_external_calls"],
                {"qwen": 0, "cnipa": 0},
            )
            self.assertEqual(
                reuse["parent_run_id"],
                parent_run_id,
            )
            revision_path = config.runs_dir / revision_run_id
            for relative, expected in reuse[
                "reused_artifact_sha256"
            ].items():
                self.assertEqual(
                    hashlib.sha256(
                        (revision_path / relative).read_bytes()
                    ).hexdigest(),
                    expected,
                )
            manifest = read_json(
                revision_path / "artifacts" / "manifest.json"
            )
            self.assertEqual(
                manifest["external_evidence_reuse"]["parent_run_id"],
                parent_run_id,
            )
            self.assertEqual(
                manifest["rework_artifacts"]["claims"]["source"],
                "supplied_revision",
            )
            self.assertTrue(
                manifest["rework_artifacts"]["claims"]["changed"]
            )
            self.assertTrue(
                all(
                    manifest["rework_artifacts"][name]["source"]
                    == "parent_run"
                    and manifest["rework_artifacts"][name]["changed"]
                    is False
                    for name in ("disclosure_sections", "claim_plan")
                )
            )
            self.assertEqual(
                manifest["claim_evidence_review_json"][
                    "release_status"
                ],
                "human_review_required",
            )
            self.assertEqual(
                manifest["disclosure_evidence_review_json"][
                    "release_status"
                ],
                "human_review_required",
            )
            (
                parent_run_path
                / "artifacts"
                / "difference_analysis.json"
            ).write_text("{}\n", encoding="utf-8")
            with self.assertRaises(InputChangedError):
                runner.revalidate(parent_run_id)

    def test_invalid_patent_point_selection_is_rejected(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ, self._env(td), clear=False
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            run_id, code = runner.start(
                ROOT / "demo_cases/fictional_adaptive_cache", fake=True
            )
            self.assertEqual(code, WAITING_FOR_INPUT)
            invalid_response = Path(td) / "invalid-selection.json"
            invalid_response.write_text(
                json.dumps({"selected_ids": ["PP-999"]}),
                encoding="utf-8",
            )
            with self.assertRaises(ParseError) as caught:
                runner.resume(run_id, invalid_response)
            self.assertIn("unknown patent point id", str(caught.exception))
            self.assertEqual(status_payload(config, run_id)["status"], "failed")

    def test_resume_skips_completed_difference_analysis_and_claim_plan(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, self._env(td), clear=False):
            config = replace(
                load_config(fake_mode=True),
                workflow_mode="strict",
            )
            runner = PatentRunner(config)
            first_model = RecordingModel(fail_once_at="TASK:CLAIM_DRAFTING")
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=first_model):
                run_id, _ = runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=True)
                with self.assertRaises(RuntimeError):
                    runner.resume(run_id, response)
            failed_state = status_payload(config, run_id)
            self.assertIn("analyze_prior_art_differences", failed_state["completed_stages"])
            self.assertIn("build_claim_plan", failed_state["completed_stages"])
            self.assertNotIn("draft_claims", failed_state["completed_stages"])
            disclosure_prompt = next(
                prompt
                for prompt in first_model.user_prompts
                if "TASK:DISCLOSURE_SECTIONS" in prompt
            )
            self.assertIn(
                "derived summaries, not authority for new",
                disclosure_prompt,
            )
            self.assertIn(
                "Never derive new weights, durations, or thresholds",
                disclosure_prompt,
            )
            plan_prompt = next(
                prompt
                for prompt in first_model.user_prompts
                if "TASK:CLAIM_PLAN" in prompt
            )
            self.assertIn(
                "must be explicitly stated in CASE MATERIALS",
                plan_prompt,
            )
            self.assertIn(
                "CASE MATERIALS:",
                plan_prompt,
            )
            self.assertIn(
                "derived summaries, not authority for new technical",
                plan_prompt,
            )
            self.assertIn(
                'do not strengthen "threshold" into "dynamic threshold"',
                plan_prompt,
            )

            resumed_model = RecordingModel()
            with patch.object(runner, "_model", return_value=resumed_model):
                self.assertEqual(runner.resume(run_id), 0)
            self.assertNotIn("TASK:DIFFERENCE_ANALYSIS", resumed_model.markers)
            self.assertNotIn("TASK:CLAIM_PLAN", resumed_model.markers)
            self.assertIn("TASK:CLAIM_DRAFTING", resumed_model.markers)
            claim_prompt = next(
                prompt
                for prompt in resumed_model.user_prompts
                if "TASK:CLAIM_DRAFTING" in prompt
            )
            self.assertIn(
                "depends_on must be a JSON array of integers",
                claim_prompt,
            )
            self.assertIn(
                "it may reuse that feature_id",
                claim_prompt,
            )
            self.assertIn(
                "Omit a dependent claim rather than inventing",
                claim_prompt,
            )
            self.assertIn(
                'do not strengthen "threshold" into "dynamic threshold"',
                claim_prompt,
            )
            query_prompt = next(
                prompt
                for prompt in first_model.user_prompts
                if "TASK:PRIOR_ART_QUERIES" in prompt
            )
            self.assertIn(
                "Preserve the literal technical nouns and operations",
                query_prompt,
            )
            self.assertIn(
                "Do not spend the query budget on near-duplicate synonyms",
                query_prompt,
            )

    def test_status_reads_legacy_v1_run_without_migration(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, self._env(td), clear=False):
            config = load_config(fake_mode=True)
            run_id = "legacy-v1"
            run_dir = config.runs_dir / run_id
            run_dir.mkdir(parents=True)
            legacy = {
                "schema_version": "run_state_v1",
                "run_id": run_id,
                "status": "completed",
                "current_stage": "completed",
                "completed_stages": ["export_results"],
                "pending_action": None,
                "provider_mode": "fake",
                "search_mode": "fake",
                "external_checks": {},
                "error": None,
                "artifacts": {},
                "quality_gate": {},
                "warnings": [],
            }
            (run_dir / "run.json").write_text(json.dumps(legacy), encoding="utf-8")
            payload = status_payload(config, run_id)
            self.assertEqual(payload["status"], "completed")
            self.assertIsNone(payload["difference_analysis"])
            self.assertIsNone(payload["claim_plan"])
            self.assertIsNone(payload["claims"])

    def test_run_snapshot_change_blocks_resume(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            case_dir = Path(td) / "case"
            case_dir.mkdir()
            material = case_dir / "material.md"
            material.write_text("有效材料" * 40, encoding="utf-8")
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            run_id, _ = runner.start(case_dir, fake=True)
            (config.runs_dir / run_id / "inputs/material.md").write_text("tampered", encoding="utf-8")
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with self.assertRaises(InputChangedError):
                runner.resume(run_id, response)

    def test_resume_uses_snapshot_after_original_case_is_deleted(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, self._env(td), clear=False):
            case_dir = Path(td) / "movable-case"
            shutil.copytree(ROOT / "demo_cases/fictional_adaptive_cache", case_dir)
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            run_id, _ = runner.start(case_dir, fake=True)
            shutil.rmtree(case_dir)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            self.assertEqual(runner.resume(run_id, response), 0)
            self.assertEqual(status_payload(config, run_id)["status"], "demo_completed_with_fixture")

    def test_empty_material_stops_before_model_and_partial_empty_continues(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, self._env(td), clear=False):
            config = load_config(fake_mode=True)
            empty_case = Path(td) / "empty"
            empty_case.mkdir()
            (empty_case / "empty.txt").write_text(" \n\t", encoding="utf-8")
            runner = PatentRunner(config)
            with patch.object(runner, "_model", side_effect=AssertionError("model must not be called")):
                with self.assertRaises(ParseError):
                    runner.start(empty_case, fake=True)

            partial = Path(td) / "partial"
            partial.mkdir()
            (partial / "empty.txt").write_text(" \n", encoding="utf-8")
            (partial / "valid.md").write_text("有效技术材料" * 30, encoding="utf-8")
            run_id, code = runner.start(partial, fake=True)
            self.assertEqual(code, WAITING_FOR_INPUT)
            manifest = read_json(config.runs_dir / run_id / "parsed/manifest.json")
            self.assertEqual({row["parse_status"] for row in manifest}, {"parsed", "empty"})

    def test_quantitative_checker_requires_source_or_explicit_unverified_marker(self):
        unsupported = check_quantitative_facts("实测吞吐量达到 500 个/秒。", "材料没有数值")
        self.assertEqual(unsupported[0]["source_status"], "unsupported")
        marked = check_quantitative_facts("示例参数为 500 个/秒，未经实验验证。", "材料没有数值")
        self.assertEqual(marked, [])
        supported_with_spacing = check_quantitative_facts("短窗为5秒。", "短窗可为 5 秒")
        self.assertEqual(supported_with_spacing, [])
        cleaned = sanitize_unsupported_quantitative_facts("实测吞吐量达到 500 个/秒。", "材料没有数值")
        self.assertEqual(check_quantitative_facts(cleaned, "材料没有数值"), [])

    def test_patent_point_grounding_removes_unsupported_numbers_and_validation_claims(self):
        points = normalize_patent_points(
            [
                {
                    "title": "缓存迁移候选方案",
                    "technical_background": "固定阈值可能导致迁移抖动。",
                    "innovation": "短窗为5秒并结合长窗趋势。",
                    "difference": "现有技术未将这些要素联合使用。",
                    "feasibility": "已在原型中验证吞吐量提升37%。",
                }
            ],
            minimum=1,
        )
        grounded, report = ground_patent_points(
            points,
            source_materials="材料明确记载短窗可为 5 秒。",
        )
        serialized = json.dumps(grounded, ensure_ascii=False)
        self.assertEqual(report["status"], "sanitized")
        self.assertNotIn("37%", serialized)
        self.assertNotIn("现有技术未将", serialized)
        self.assertIn("尚未经实验验证", serialized)
        self.assertIn("5秒", serialized)

    def test_cnipa_query_broadening_keeps_a_relevant_core_phrase(self):
        self.assertEqual(
            derive_broader_cnipa_query(
                [
                    "双时间窗热度趋势",
                    "缓存迁移决策",
                    "访问频次比值建模",
                    "动态迁移评分",
                ]
            ),
            "缓存迁移",
        )

    def test_real_zero_results_complete_with_warning_and_fixture_requires_authorization(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(
                td,
                PATENT_AGENT_FAKE_MODE="0",
                QWEN_BASE_URL="https://example.invalid/v1",
                QWEN_MODEL_NAME="qwen-test",
                QWEN_API_KEY="not-a-real-secret",
            ),
            clear=False,
        ):
            config = load_config(fake_mode=False)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            zero = SearchResult("query", "zero_results", 0, [], None, None, 0.01)

            unauthorized = PatentRunner(config)
            with patch.object(unauthorized, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search", return_value=zero
            ) as real_search:
                run_id, _ = unauthorized.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=False)
                self.assertEqual(unauthorized.resume(run_id, response), 0)
                calls_after_completion = real_search.call_count
                self.assertEqual(unauthorized.resume(run_id, response), 0)
                self.assertEqual(real_search.call_count, calls_after_completion)
            real_state = status_payload(config, run_id)
            self.assertEqual(real_state["status"], "completed_with_warnings")
            self.assertEqual(real_state["search_mode"], "real_cnipa")
            self.assertEqual(real_state["external_checks"]["cnipa"], "passed")
            self.assertTrue(any("zero_results" in warning for warning in real_state["warnings"]))
            prior_art = read_json(config.runs_dir / run_id / "prior_art/prior_art.json")
            self.assertEqual(prior_art["records"], [])
            self.assertTrue(prior_art["query_results"])
            self.assertEqual({row["status"] for row in prior_art["query_results"]}, {"zero_results"})
            self.assertFalse(prior_art["fixture_fallback_authorized"])
            difference = read_json(config.runs_dir / run_id / "artifacts/difference_analysis.json")
            self.assertEqual(difference["analysis_status"], "no_comparable_prior_art")
            self.assertEqual(difference["analysis_scope"]["comparable_record_count"], 0)
            self.assertEqual(difference["comparisons"], [])
            self.assertEqual(difference["candidate_distinguishing_features"], [])
            self.assertTrue(difference["claim_drafting_candidates"])
            self.assertIn("不能据此判断", difference["analysis_scope"]["notice"])
            plan = read_json(config.runs_dir / run_id / "artifacts/claim_plan.json")
            self.assertEqual(plan["artifact_metadata"]["analysis_status"], "no_comparable_prior_art")
            self.assertTrue(any("仅基于本方案" in item for item in plan["warnings"]))
            self.assertEqual(real_state["claims"]["claim_count"], 6)
            self.assertTrue(real_state["claim_validation"]["passed"])
            prohibited = (
                "现有技术未披露",
                "现有方案没有涉及",
                "现有技术中不存在",
                "区别于现有技术",
                "具备新颖性",
                "具有创造性",
                "首次提出",
                "尚无相关方案",
            )
            artifact_text = "\n".join(
                [
                    json.dumps(difference, ensure_ascii=False),
                    json.dumps(plan, ensure_ascii=False),
                    (config.runs_dir / run_id / "artifacts/disclosure.md").read_text(encoding="utf-8"),
                    (config.runs_dir / run_id / "artifacts/claims.md").read_text(encoding="utf-8"),
                ]
            )
            self.assertFalse(any(term in artifact_text for term in prohibited))

            authorized = PatentRunner(config)
            with patch.object(authorized, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search", return_value=zero
            ) as search:
                run_id, _ = authorized.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=False)
                self.assertEqual(authorized.resume(run_id, response, allow_fixture_fallback=True), 0)
                calls_after_completion = search.call_count
                self.assertEqual(authorized.resume(run_id, response), 0)
                self.assertEqual(search.call_count, calls_after_completion)
            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "demo_completed_with_fixture")
            self.assertEqual(state["search_mode"], "fixture_after_zero_results")

    def test_query_results_persist_per_query_and_resume_to_partial_no_records(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(
                td,
                PATENT_AGENT_FAKE_MODE="0",
                QWEN_BASE_URL="https://example.invalid/v1",
                QWEN_MODEL_NAME="qwen-test",
                QWEN_API_KEY="not-a-real-secret",
            ),
            clear=False,
        ):
            config = load_config(fake_mode=False)
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=FakeModelAdapter()):
                run_id, _ = runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=False)
            query_results_path = config.runs_dir / run_id / "prior_art/query_results.json"
            first_calls: list[str] = []

            def interrupted_search(query: str) -> SearchResult:
                first_calls.append(query)
                if len(first_calls) == 1:
                    return SearchResult(query, "zero_results", 0, [], None, None, 0.01)
                if len(first_calls) == 2:
                    persisted = read_json(query_results_path)
                    self.assertEqual(persisted["completed_query_count"], 1)
                    self.assertEqual(persisted["aggregate_status"], "in_progress")
                    return SearchResult(
                        query,
                        "timeout",
                        0,
                        [],
                        "TimeoutExpired",
                        f"{query} api_key=not-a-real-secret",
                        0.02,
                    )
                raise RuntimeError("simulated process stop before the final query")

            with patch.object(runner, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=interrupted_search,
            ):
                with self.assertRaises(RuntimeError):
                    runner.resume(run_id, response)

            persisted = read_json(query_results_path)
            self.assertEqual(persisted["completed_query_count"], 2)
            self.assertEqual(
                [row["query_id"] for row in persisted["query_results"]],
                ["Q-001", "Q-002"],
            )
            self.assertEqual(
                [row["status"] for row in persisted["query_results"]],
                ["zero_results", "timeout"],
            )
            self.assertTrue(all(row["completed_at"] for row in persisted["query_results"]))
            self.assertNotIn("not-a-real-secret", persisted["query_results"][1]["error_message"])
            self.assertNotIn(first_calls[1], persisted["query_results"][1]["error_message"])

            resumed_calls: list[str] = []

            def resumed_search(query: str) -> SearchResult:
                resumed_calls.append(query)
                return SearchResult(query, "zero_results", 0, [], None, None, 0.03)

            with patch.object(runner, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=resumed_search,
            ):
                self.assertEqual(runner.resume(run_id), 0)

            self.assertEqual(len(resumed_calls), 1)
            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "completed_with_warnings")
            self.assertEqual(state["search_mode"], "real_cnipa")
            self.assertEqual(state["search_status"], "partial_no_records")
            self.assertEqual(state["external_checks"]["cnipa"], "partial")
            self.assertTrue(any("仅部分完成" in warning for warning in state["warnings"]))

            persisted = read_json(query_results_path)
            self.assertEqual(persisted["completed_query_count"], 3)
            self.assertEqual(persisted["aggregate_status"], "partial_no_records")
            self.assertEqual(
                [row["query_id"] for row in persisted["query_results"]],
                ["Q-001", "Q-002", "Q-003"],
            )
            prior = read_json(config.runs_dir / run_id / "prior_art/prior_art.json")
            self.assertEqual(prior["schema_version"], "prior_art_v3")
            self.assertEqual(prior["search_status"], "partial_no_records")
            self.assertFalse(prior["fixture_fallback_authorized"])
            self.assertIsNone(prior["fixture_fallback_reason"])
            self.assertEqual(prior["records"], [])

            difference = read_json(config.runs_dir / run_id / "artifacts/difference_analysis.json")
            self.assertEqual(
                difference["analysis_status"],
                "search_incomplete_no_comparable_prior_art",
            )
            self.assertEqual(difference["comparisons"], [])
            self.assertEqual(difference["candidate_distinguishing_features"], [])
            self.assertTrue(difference["claim_drafting_candidates"])
            preview = read_json(config.runs_dir / run_id / "artifacts/disclosure_preview.json")
            plan = read_json(config.runs_dir / run_id / "artifacts/claim_plan.json")
            claims = read_json(config.runs_dir / run_id / "artifacts/claims.json")
            validation = read_json(config.runs_dir / run_id / "artifacts/claim_validation.json")
            manifest = read_json(config.runs_dir / run_id / "artifacts/manifest.json")
            disclosure = (config.runs_dir / run_id / "artifacts/disclosure.md").read_text(
                encoding="utf-8"
            )
            claims_markdown = (config.runs_dir / run_id / "artifacts/claims.md").read_text(
                encoding="utf-8"
            )
            self.assertEqual(preview["artifact_metadata"]["search_status"], "partial_no_records")
            self.assertEqual(plan["artifact_metadata"]["search_status"], "partial_no_records")
            self.assertEqual(claims["artifact_metadata"]["search_status"], "partial_no_records")
            self.assertEqual(validation["artifact_metadata"]["search_status"], "partial_no_records")
            self.assertEqual(manifest["search"]["status"], "partial_no_records")
            self.assertIn("本次专利检索仅部分完成", disclosure)
            self.assertIn("本次专利检索仅部分完成", claims_markdown)
            self.assertTrue(state["claim_validation"]["passed"])
            self.assertEqual(state["claims"]["claim_count"], 6)
            self.assertIn(
                "Search status: `partial_no_records`",
                (config.runs_dir / run_id / "phase_result.md").read_text(encoding="utf-8"),
            )

    def test_all_external_search_failures_persist_evidence_and_stop_without_fixture(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(
                td,
                PATENT_AGENT_FAKE_MODE="0",
                QWEN_BASE_URL="https://example.invalid/v1",
                QWEN_MODEL_NAME="qwen-test",
                QWEN_API_KEY="not-a-real-secret",
            ),
            clear=False,
        ):
            config = replace(
                load_config(fake_mode=False),
                workflow_mode="strict",
            )
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=FakeModelAdapter()):
                run_id, _ = runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=False)
            statuses = iter(("timeout", "tool_error", "parse_error"))

            def failed_search(query: str) -> SearchResult:
                status = next(statuses)
                return SearchResult(query, status, 0, [], status, "sanitized failure", 0.01)

            with patch.object(runner, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=failed_search,
            ):
                with self.assertRaises(SearchError):
                    runner.resume(run_id, response)

            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "failed")
            self.assertEqual(state["search_status"], "failed")
            self.assertEqual(state["external_checks"]["cnipa"], "failed")
            query_results = read_json(
                config.runs_dir / run_id / "prior_art/query_results.json"
            )
            self.assertEqual(query_results["completed_query_count"], 3)
            self.assertEqual(query_results["aggregate_status"], "failed")
            prior = read_json(config.runs_dir / run_id / "prior_art/prior_art.json")
            self.assertEqual(prior["search_status"], "failed")
            self.assertFalse(prior["fixture_fallback_authorized"])
            self.assertIsNone(prior["fixture_fallback_reason"])
            self.assertFalse((config.runs_dir / run_id / "artifacts/difference_analysis.json").exists())

    def test_flow_first_all_external_search_failures_complete_without_fixture(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(
                td,
                PATENT_AGENT_FAKE_MODE="0",
                QWEN_BASE_URL="https://example.invalid/v1",
                QWEN_MODEL_NAME="qwen-test",
                QWEN_API_KEY="not-a-real-secret",
            ),
            clear=False,
        ):
            config = load_config(fake_mode=False)
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=FakeModelAdapter()):
                run_id, _ = runner.start(
                    ROOT / "demo_cases/fictional_adaptive_cache",
                    fake=False,
                )
            statuses = iter(("timeout", "tool_error", "parse_error"))

            def failed_search(query: str) -> SearchResult:
                status = next(statuses)
                return SearchResult(
                    query,
                    status,
                    0,
                    [],
                    status,
                    "sanitized failure",
                    0.01,
                )

            with patch.object(
                runner,
                "_model",
                return_value=FakeModelAdapter(),
            ), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=failed_search,
            ):
                self.assertEqual(runner.resume(run_id, response), 0)

            state = status_payload(config, run_id)
            self.assertEqual(state["workflow_mode"], "flow_first")
            self.assertEqual(state["status"], "completed_with_warnings")
            self.assertEqual(state["search_mode"], "real_cnipa")
            self.assertEqual(state["search_status"], "failed")
            self.assertTrue(state["best_effort"]["used"])
            self.assertTrue(state["claim_validation"]["passed"])
            prior = read_json(
                config.runs_dir / run_id / "prior_art/prior_art.json"
            )
            self.assertEqual(prior["records"], [])
            self.assertFalse(prior["fixture_fallback_authorized"])
            self.assertIsNone(prior["fixture_fallback_reason"])
            manifest = read_json(
                config.runs_dir / run_id / "artifacts/manifest.json"
            )
            self.assertEqual(manifest["workflow_mode"], "flow_first")
            self.assertTrue(manifest["best_effort"]["used"])
            self.assertIn("best_effort", manifest["classification"])

    def test_flow_first_claim_model_failure_uses_valid_minimum_claims(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            model = RecordingModel(fail_once_at="TASK:CLAIM_DRAFTING")
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=model):
                run_id, _ = runner.start(
                    ROOT / "demo_cases/fictional_adaptive_cache",
                    fake=True,
                )
                self.assertEqual(runner.resume(run_id, response), 0)
            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "demo_completed_with_fixture")
            self.assertTrue(state["best_effort"]["used"])
            self.assertTrue(state["claim_validation"]["passed"])
            self.assertGreaterEqual(state["claims"]["claim_count"], 1)

    def test_flow_first_model_outage_completes_with_best_effort_artifacts(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=AlwaysFailModel()):
                run_id, code = runner.start(
                    ROOT / "demo_cases/fictional_adaptive_cache",
                    fake=True,
                )
                self.assertEqual(code, WAITING_FOR_INPUT)
                self.assertEqual(runner.resume(run_id, response), 0)
            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "demo_completed_with_fixture")
            self.assertTrue(state["best_effort"]["used"])
            self.assertGreaterEqual(len(state["best_effort"]["events"]), 6)
            self.assertTrue(state["disclosure_sections"]["required_fields_complete"])
            self.assertTrue(state["claim_validation"]["passed"])
            self.assertGreaterEqual(state["claims"]["claim_count"], 1)

    def test_flow_first_rebuilds_claims_after_initial_validation_failure(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=InvalidClaimsModel()):
                run_id, _ = runner.start(
                    ROOT / "demo_cases/fictional_adaptive_cache",
                    fake=True,
                )
                self.assertEqual(runner.resume(run_id, response), 0)
            state = status_payload(config, run_id)
            self.assertTrue(state["best_effort"]["used"])
            self.assertTrue(state["claim_validation"]["passed"])
            self.assertTrue(
                (
                    config.runs_dir
                    / run_id
                    / "artifacts/claim_validation_initial.json"
                ).is_file()
            )

    def test_partial_with_records_uses_saved_records_and_completes_with_warnings(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(
                td,
                PATENT_AGENT_FAKE_MODE="0",
                QWEN_BASE_URL="https://example.invalid/v1",
                QWEN_MODEL_NAME="qwen-test",
                QWEN_API_KEY="not-a-real-secret",
            ),
            clear=False,
        ):
            config = load_config(fake_mode=False)
            runner = PatentRunner(config)
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            with patch.object(runner, "_model", return_value=FakeModelAdapter()):
                run_id, _ = runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=False)
            call_count = 0

            def partial_search(query: str) -> SearchResult:
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    fixture_result = FixtureCnipaAdapter(config.cnipa.fixture).search(query)
                    return SearchResult(
                        query,
                        "success",
                        fixture_result.result_count,
                        fixture_result.records,
                        None,
                        None,
                        0.01,
                    )
                if call_count == 2:
                    return SearchResult(
                        query,
                        "timeout",
                        0,
                        [],
                        "TimeoutExpired",
                        "sanitized timeout",
                        0.02,
                    )
                return SearchResult(query, "zero_results", 0, [], None, None, 0.01)

            with patch.object(runner, "_model", return_value=FakeModelAdapter()), patch(
                "patent_agent.runner.CnipaAdapter.search",
                side_effect=partial_search,
            ):
                self.assertEqual(runner.resume(run_id, response), 0)

            state = status_payload(config, run_id)
            self.assertEqual(state["status"], "completed_with_warnings")
            self.assertEqual(state["search_status"], "partial_with_records")
            difference = read_json(config.runs_dir / run_id / "artifacts/difference_analysis.json")
            self.assertEqual(difference["analysis_status"], "comparison_completed")
            self.assertTrue(difference["comparisons"])
            self.assertTrue(any("仅部分完成" in item for item in difference["limitations"]))
            self.assertTrue(state["claim_validation"]["passed"])

    def test_docx_required_failure_blocks_but_optional_failure_warns(self):
        def failed_export(**kwargs):
            return "suppressed log", "failed"

        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ, self._env(td, PATENT_AGENT_SKIP_DOCX="0"), clear=False
        ), patch("patent_agent.runner.export_markdown_and_docx", side_effect=failed_export):
            response = ROOT / "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json"
            base = load_config(fake_mode=True)
            required_runner = PatentRunner(replace(base, docx_required=True))
            required_id, _ = required_runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=True)
            with self.assertRaises(ExportError):
                required_runner.resume(required_id, response)
            self.assertEqual(status_payload(required_runner.config, required_id)["status"], "failed")

            optional_runner = PatentRunner(replace(base, docx_required=False))
            optional_id, _ = optional_runner.start(ROOT / "demo_cases/fictional_adaptive_cache", fake=True)
            self.assertEqual(optional_runner.resume(optional_id, response), 0)
            docx = status_payload(optional_runner.config, optional_id)["artifacts"]["docx"]
            self.assertFalse(docx["docx_generated"])
            self.assertEqual(docx["visual_qa_status"], "not_run")


if __name__ == "__main__":
    unittest.main()
