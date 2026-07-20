from __future__ import annotations

import json
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

from patent_agent.adapters.fake import FakeModelAdapter, _fake_disclosure_sections
from patent_agent.adapters.qwen import ModelResult
from patent_agent.config import load_config
from patent_agent.disclosure import (
    DisclosureSections,
    basic_disclosure_content_check,
    merge_and_validate_disclosure_sections,
    parse_disclosure_draft,
    render_disclosure_markdown,
    sanitize_disclosure_quantitative_facts,
)
from patent_agent.errors import DisclosureSectionRecoveryError, ParseError
from patent_agent.runner import PatentRunner, status_payload
from patent_agent.utils import read_json, write_json


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "demo_cases/fictional_adaptive_cache"
RESPONSE = CASE / "patent_point_selection_response.example.json"


class StructuredModel:
    def __init__(self, initial: dict, recovery: dict | None = None):
        self.delegate = FakeModelAdapter()
        self.initial = initial
        self.recovery = recovery
        self.markers: list[str] = []
        self.recovery_prompts: list[str] = []

    def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature=None,
        max_tokens=None,
    ) -> ModelResult:
        marker = next(
            (
                line.strip()
                for line in user_prompt.splitlines()
                if line.startswith("TASK:")
            ),
            "",
        )
        self.markers.append(marker)
        if marker == "TASK:DISCLOSURE_SECTIONS":
            return ModelResult(dict(self.initial), "scripted", None)
        if marker == "TASK:DISCLOSURE_SECTION_RECOVERY":
            self.recovery_prompts.append(user_prompt)
            return ModelResult(dict(self.recovery or {}), "scripted", None)
        return self.delegate.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )


class DisclosureContractTests(unittest.TestCase):
    def test_all_required_fields_are_valid(self):
        sections = DisclosureSections.model_validate(_fake_disclosure_sections())
        self.assertTrue(sections.technical_solution)
        self.assertTrue(sections.embodiments)

    def test_missing_required_field_fails_final_validation(self):
        raw = _fake_disclosure_sections()
        raw.pop("technical_field")
        draft, missing, _normalizations = parse_disclosure_draft(raw)
        self.assertEqual(missing, ["technical_field"])
        with self.assertRaises(DisclosureSectionRecoveryError):
            merge_and_validate_disclosure_sections(draft)

    def test_empty_required_field_is_treated_as_missing(self):
        raw = _fake_disclosure_sections()
        raw["beneficial_effects"] = "  "
        _draft, missing, _normalizations = parse_disclosure_draft(raw)
        self.assertEqual(missing, ["beneficial_effects"])

    def test_empty_optional_drawing_description_passes(self):
        raw = _fake_disclosure_sections()
        raw["drawing_description"] = ""
        self.assertEqual(
            DisclosureSections.model_validate(raw).drawing_description,
            "",
        )

    def test_code_fence_is_rejected(self):
        raw = _fake_disclosure_sections()
        raw["technical_solution"] = "```mermaid\nA --> B\n```"
        with self.assertRaises(ValidationError):
            DisclosureSections.model_validate(raw)

    def test_markdown_heading_is_rejected(self):
        raw = _fake_disclosure_sections()
        raw["background"] = "## 背景技术\n已有系统执行缓存迁移。"
        with self.assertRaises(ValidationError):
            DisclosureSections.model_validate(raw)

    def test_non_json_object_and_non_string_are_rejected(self):
        with self.assertRaises(ParseError):
            parse_disclosure_draft("not-json")
        raw = _fake_disclosure_sections()
        raw["background"] = ["not", 1]
        with self.assertRaises(ParseError):
            parse_disclosure_draft(raw)

    def test_string_arrays_are_joined_with_auditable_normalization(self):
        raw = _fake_disclosure_sections()
        raw["technical_problem"] = ["问题一。", "问题二。"]
        raw["beneficial_effects"] = ["效果一。", "效果二。"]

        draft, missing, normalizations = parse_disclosure_draft(raw)

        self.assertEqual(missing, [])
        self.assertEqual(draft.technical_problem, "问题一。\n问题二。")
        self.assertEqual(draft.beneficial_effects, "效果一。\n效果二。")
        self.assertEqual(
            normalizations,
            [
                {
                    "rule": "string_array_to_text",
                    "field": "technical_problem",
                    "item_count": 2,
                },
                {
                    "rule": "string_array_to_text",
                    "field": "beneficial_effects",
                    "item_count": 2,
                },
            ],
        )

    def test_extra_field_and_explanatory_preface_are_rejected(self):
        raw = _fake_disclosure_sections()
        raw["markdown"] = "# forbidden"
        with self.assertRaises(ParseError):
            parse_disclosure_draft(raw)
        raw = _fake_disclosure_sections()
        raw["background"] = "以下是背景技术：已有系统执行缓存迁移。"
        with self.assertRaises(ParseError):
            parse_disclosure_draft(raw)


class StructuredRecoveryTests(unittest.TestCase):
    def test_no_missing_fields_need_no_recovery(self):
        draft, missing, _normalizations = parse_disclosure_draft(
            _fake_disclosure_sections()
        )
        self.assertEqual(missing, [])
        sections = merge_and_validate_disclosure_sections(draft)
        self.assertEqual(sections.title, _fake_disclosure_sections()["title"])

    def test_one_missing_field_is_merged(self):
        raw = _fake_disclosure_sections()
        original_solution = raw["technical_solution"]
        raw.pop("technical_field")
        draft, _missing, _normalizations = parse_disclosure_draft(raw)
        sections = merge_and_validate_disclosure_sections(
            draft,
            {"technical_field": "恢复后的技术领域。"},
        )
        self.assertEqual(sections.technical_field, "恢复后的技术领域。")
        self.assertEqual(sections.technical_solution, original_solution)

    def test_multiple_missing_fields_require_exact_response(self):
        raw = _fake_disclosure_sections()
        raw.pop("beneficial_effects")
        raw.pop("embodiments")
        draft, missing, _normalizations = parse_disclosure_draft(raw)
        self.assertEqual(missing, ["beneficial_effects", "embodiments"])
        with self.assertRaises(DisclosureSectionRecoveryError):
            merge_and_validate_disclosure_sections(
                draft,
                {"beneficial_effects": "只有一个字段。"},
            )

    def test_recovery_does_not_accept_empty_or_fenced_body(self):
        for body in ("", "```json\n{}\n```"):
            raw = _fake_disclosure_sections()
            raw.pop("technical_field")
            draft, _missing, _normalizations = parse_disclosure_draft(raw)
            with self.subTest(body=body), self.assertRaises(
                DisclosureSectionRecoveryError
            ):
                merge_and_validate_disclosure_sections(
                    draft,
                    {"technical_field": body},
                )


class DisclosureRenderAndCheckTests(unittest.TestCase):
    def setUp(self):
        self.sections = DisclosureSections.model_validate(
            _fake_disclosure_sections()
        )

    def test_fixed_heading_order_and_title(self):
        markdown = render_disclosure_markdown(self.sections)
        headings = [
            f"# {self.sections.title}",
            "## 一、技术领域",
            "## 二、背景技术",
            "## 三、要解决的技术问题",
            "## 四、技术方案",
            "## 五、有益效果",
            "## 六、附图说明",
            "## 七、具体实施方式",
        ]
        positions = [markdown.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))

    def test_model_body_is_preserved_and_no_fence_is_added(self):
        markdown = render_disclosure_markdown(self.sections)
        self.assertIn(self.sections.technical_solution, markdown)
        self.assertNotIn("```", markdown)

    def test_empty_drawing_description_uses_deterministic_text(self):
        raw = _fake_disclosure_sections()
        raw["drawing_description"] = ""
        markdown = render_disclosure_markdown(
            DisclosureSections.model_validate(raw)
        )
        self.assertIn("## 六、附图说明\n\n本阶段未生成附图。", markdown)

    def test_search_metadata_is_rendered_outside_model_sections(self):
        markdown = render_disclosure_markdown(
            self.sections,
            search_limitation="本次检索仅部分完成。",
        )
        self.assertIn("> 检索限制：本次检索仅部分完成。", markdown)

    def test_basic_check_passes_grounded_sections(self):
        report = basic_disclosure_content_check(
            self.sections,
            source_materials="\n".join(
                _fake_disclosure_sections().values()
            ),
            prior_art={"search_status": "complete_with_records", "records": []},
        )
        self.assertTrue(report["passed"])
        self.assertTrue(report["warnings"])

    def test_basic_check_blocks_unsupported_measured_number(self):
        raw = _fake_disclosure_sections()
        raw["beneficial_effects"] = "实测吞吐量提升 37%。"
        report = basic_disclosure_content_check(
            DisclosureSections.model_validate(raw),
            source_materials="无对应实验数据。",
            prior_art={"search_status": "complete_zero_results", "records": []},
        )
        self.assertFalse(report["passed"])
        self.assertEqual(
            report["issues"][0]["rule"],
            "unsupported_quantitative_fact",
        )

    def test_basic_check_blocks_unsupported_bare_counts_and_example_literals(self):
        raw = _fake_disclosure_sections()
        raw["embodiments"] = (
            "例如，来源集合为['Unlisted-A', 'Unlisted-B']，"
            "两类来源的目标数量分别为150和150。"
        )
        report = basic_disclosure_content_check(
            DisclosureSections.model_validate(raw),
            source_materials="材料未给出具体来源名称或数量。",
            prior_art={"search_status": "complete_with_records", "records": []},
        )
        self.assertFalse(report["passed"])
        self.assertIn(
            "unsupported_quantitative_fact",
            {issue["rule"] for issue in report["issues"]},
        )
        self.assertIn(
            "unsupported_illustrative_literal",
            {issue["rule"] for issue in report["issues"]},
        )

    def test_structured_quantitative_sanitizer_changes_only_unsupported_fields(self):
        raw = _fake_disclosure_sections()
        raw["beneficial_effects"] = "实测吞吐量提升 37%。"
        sections, changed = sanitize_disclosure_quantitative_facts(
            DisclosureSections.model_validate(raw),
            source_materials="无对应实验数据。",
        )
        self.assertEqual(changed, ["beneficial_effects"])
        self.assertNotIn("37%", sections.beneficial_effects)
        self.assertEqual(
            sections.technical_solution,
            _fake_disclosure_sections()["technical_solution"],
        )

    def test_basic_check_blocks_zero_result_conclusion(self):
        raw = _fake_disclosure_sections()
        raw["background"] = "本次查询表明不存在现有技术。"
        report = basic_disclosure_content_check(
            DisclosureSections.model_validate(raw),
            source_materials="",
            prior_art={"search_status": "partial_no_records", "records": []},
        )
        self.assertFalse(report["passed"])
        self.assertIn(
            "unsupported_prior_art_conclusion",
            {issue["rule"] for issue in report["issues"]},
        )

    def test_basic_check_blocks_unknown_publication_or_link(self):
        raw = _fake_disclosure_sections()
        raw["background"] = "可参见 CN123456789A 和 https://invalid.example/patent。"
        report = basic_disclosure_content_check(
            DisclosureSections.model_validate(raw),
            source_materials="",
            prior_art={"search_status": "complete_with_records", "records": []},
        )
        self.assertFalse(report["passed"])
        self.assertIn(
            "unknown_publication_or_link",
            {issue["rule"] for issue in report["issues"]},
        )

    def test_basic_check_accepts_traceable_publication_and_link(self):
        raw = _fake_disclosure_sections()
        raw["background"] = (
            "当前记录包括 CN123456789A，来源为 https://example.test/patent。"
        )
        report = basic_disclosure_content_check(
            DisclosureSections.model_validate(raw),
            source_materials="",
            prior_art={
                "search_status": "complete_with_records",
                "records": [
                    {
                        "publication_number": "CN123456789A",
                        "source_url": "https://example.test/patent",
                    }
                ],
            },
        )
        self.assertTrue(report["passed"])


class StructuredRunnerTests(unittest.TestCase):
    def _env(self, td: str) -> dict[str, str]:
        return {
            "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
            "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
            "PATENT_AGENT_FAKE_MODE": "1",
            "PATENT_AGENT_SKIP_DOCX": "1",
        }

    def _run(self, td: str, model: StructuredModel):
        config = load_config(fake_mode=True)
        runner = PatentRunner(config)
        with patch.object(runner, "_model", return_value=model):
            run_id, _code = runner.start(CASE, fake=True)
            result = runner.resume(run_id, RESPONSE)
        return config, runner, run_id, result

    def test_runner_uses_structured_path_without_recovery(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            model = StructuredModel(_fake_disclosure_sections())
            config, _runner, run_id, result = self._run(td, model)
            self.assertEqual(result, 0)
            state = status_payload(config, run_id)
            self.assertEqual(
                state["disclosure_generation_mode"],
                "structured_sections",
            )
            self.assertEqual(state["section_recovery"]["status"], "not_needed")
            self.assertNotIn("TASK:DISCLOSURE", model.markers)
            self.assertNotIn("TASK:SELF_CHECK", model.markers)
            self.assertNotIn("TASK:REVISE_DISCLOSURE", model.markers)

    def test_runner_requests_only_missing_fields_once(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            raw = _fake_disclosure_sections()
            raw.pop("technical_field")
            raw.pop("embodiments")
            model = StructuredModel(
                raw,
                {
                    "technical_field": "恢复后的技术领域。",
                    "embodiments": "恢复后的具体实施方式。",
                },
            )
            config, _runner, run_id, result = self._run(td, model)
            self.assertEqual(result, 0)
            self.assertEqual(
                model.markers.count("TASK:DISCLOSURE_SECTION_RECOVERY"),
                1,
            )
            requested_line = next(
                line
                for line in model.recovery_prompts[0].splitlines()
                if line.startswith("MISSING SECTION FIELDS: ")
            )
            self.assertEqual(
                json.loads(requested_line.split(": ", 1)[1]),
                ["technical_field", "embodiments"],
            )
            recovery = status_payload(config, run_id)["section_recovery"]
            self.assertEqual(recovery["status"], "passed")

    def test_runner_does_not_call_legacy_markdown_functions(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            model = StructuredModel(_fake_disclosure_sections())
            with (
                patch(
                    "patent_agent.runner.normalize_model_markdown_document",
                    side_effect=AssertionError("legacy normalizer called"),
                ),
                patch(
                    "patent_agent.runner.normalize_disclosure_markdown",
                    side_effect=AssertionError("legacy parser called"),
                ),
                patch(
                    "patent_agent.runner.merge_disclosure_sections",
                    side_effect=AssertionError("legacy merge called"),
                ),
            ):
                _config, _runner, _run_id, result = self._run(td, model)
            self.assertEqual(result, 0)

    def test_runner_artifacts_hashes_and_claims_are_complete(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            model = StructuredModel(_fake_disclosure_sections())
            config, _runner, run_id, result = self._run(td, model)
            self.assertEqual(result, 0)
            run = config.runs_dir / run_id
            manifest = read_json(run / "artifacts/manifest.json")
            self.assertEqual(
                manifest["disclosure_sections"]["path"],
                "artifacts/disclosure_sections.json",
            )
            self.assertEqual(
                manifest["markdown"]["path"],
                "artifacts/disclosure.md",
            )
            self.assertEqual(len(manifest["markdown"]["sha256"]), 64)
            state = status_payload(config, run_id)
            self.assertEqual(state["claims"]["claim_count"], 6)
            self.assertTrue(state["claim_validation"]["passed"])

    def test_failed_recovery_is_not_called_again_on_resume(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            raw = _fake_disclosure_sections()
            raw.pop("technical_field")
            model = StructuredModel(raw, {"technical_field": ""})
            config = replace(
                load_config(fake_mode=True),
                workflow_mode="strict",
            )
            runner = PatentRunner(config)
            with patch.object(runner, "_model", return_value=model):
                run_id, _code = runner.start(CASE, fake=True)
                with self.assertRaises(DisclosureSectionRecoveryError):
                    runner.resume(run_id, RESPONSE)
                with self.assertRaises(DisclosureSectionRecoveryError):
                    runner.resume(run_id, RESPONSE)
            self.assertEqual(
                model.markers.count("TASK:DISCLOSURE_SECTION_RECOVERY"),
                1,
            )

    def test_flow_first_incomplete_recovery_builds_minimum_disclosure(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            raw = _fake_disclosure_sections()
            raw.pop("technical_field")
            model = StructuredModel(raw, {"technical_field": ""})
            config = load_config(fake_mode=True)
            runner = PatentRunner(config)
            with patch.object(runner, "_model", return_value=model):
                run_id, _code = runner.start(CASE, fake=True)
                self.assertEqual(runner.resume(run_id, RESPONSE), 0)
            state = status_payload(config, run_id)
            self.assertEqual(
                state["section_recovery"]["status"],
                "best_effort_completed",
            )
            self.assertTrue(state["best_effort"]["used"])
            self.assertTrue(state["claim_validation"]["passed"])

    def test_flow_first_recovers_unsupported_structured_quantitative_facts_once(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            raw = _fake_disclosure_sections()
            raw["beneficial_effects"] = "实测吞吐量提升 37%。"
            model = StructuredModel(raw)
            config, _runner, run_id, result = self._run(td, model)
            self.assertEqual(result, 0)
            run = config.runs_dir / run_id
            report = read_json(
                run / "artifacts/basic_disclosure_content_check.json"
            )
            self.assertTrue(report["passed"])
            self.assertEqual(report["recovery"]["status"], "passed")
            self.assertEqual(
                report["recovery"]["changed_fields"],
                ["beneficial_effects"],
            )
            self.assertTrue(
                (
                    run
                    / "artifacts/basic_disclosure_content_check_initial.json"
                ).is_file()
            )
            self.assertNotIn(
                "37%",
                (
                    run / "artifacts/disclosure_sections.json"
                ).read_text(encoding="utf-8"),
            )
            state = status_payload(config, run_id)
            self.assertTrue(state["best_effort"]["used"])
            self.assertEqual(
                state["quality_gate"]["self_check_round_count"],
                2,
            )

    def test_legacy_run_status_is_read_only(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            run_id = "legacy-run"
            run = config.runs_dir / run_id
            run.mkdir(parents=True)
            write_json(
                run / "run.json",
                {
                    "schema_version": "run_state_v1",
                    "run_id": run_id,
                    "status": "failed",
                    "current_stage": "generate_disclosure",
                    "completed_stages": [],
                    "error": {"message": "legacy markdown failure"},
                    "artifacts": {},
                },
            )
            status = status_payload(config, run_id)
            self.assertEqual(
                status["disclosure_generation_mode"],
                "legacy_markdown",
            )
            self.assertEqual(status["error"]["message"], "legacy markdown failure")
            with self.assertRaises(ParseError):
                PatentRunner(config).resume(run_id, RESPONSE)
