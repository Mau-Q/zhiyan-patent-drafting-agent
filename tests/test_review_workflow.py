from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from patent_agent.config import load_config
from patent_agent.errors import ParseError
from patent_agent.review_workflow import (
    prepare_revision_workspace,
    record_review,
    validate_review_decision,
)
from patent_agent.runner import PatentRunner
from patent_agent.utils import read_json, sha256_file, write_json


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "review_decisions"


class ReviewDecisionRegressionTests(unittest.TestCase):
    def expected_review(self) -> dict:
        return {
            "input_sha256": "1" * 64,
            "claims_sha256": "2" * 64,
            "entries": [
                {"feature_id": "TF-001"},
                {"feature_id": "TF-002"},
                {"feature_id": "TF-003"},
            ],
        }

    def test_known_order_and_path_semantic_errors_remain_rework(self):
        normalized = validate_review_decision(
            read_json(FIXTURES / "known_semantic_rework.json"),
            expected_review=self.expected_review(),
        )
        self.assertEqual(normalized["overall_verdict"], "REWORK")
        self.assertEqual(
            [row["verdict"] for row in normalized["entries"]],
            ["UNSUPPORTED", "PARTIAL", "UNSUPPORTED"],
        )

    def test_unsupported_features_cannot_be_labeled_overall_pass(self):
        with self.assertRaises(ParseError) as caught:
            validate_review_decision(
                read_json(FIXTURES / "false_pass_with_unsupported.json"),
                expected_review=self.expected_review(),
            )
        self.assertIn("conflicts with feature verdicts", str(caught.exception))

    def test_review_cannot_claim_legal_opinion_or_hide_extra_fields(self):
        payload = read_json(FIXTURES / "known_semantic_rework.json")
        payload["legal_opinion_provided"] = True
        with self.assertRaises(ParseError):
            validate_review_decision(
                payload,
                expected_review=self.expected_review(),
            )
        payload["legal_opinion_provided"] = False
        payload["professional_approval"] = True
        with self.assertRaises(ParseError):
            validate_review_decision(
                payload,
                expected_review=self.expected_review(),
            )
        payload.pop("professional_approval")
        payload["claims_sha256"] = "3" * 64
        with self.assertRaises(ParseError):
            validate_review_decision(
                payload,
                expected_review=self.expected_review(),
            )


class ReviewWorkflowIntegrationTests(unittest.TestCase):
    def _env(self, td: str) -> dict[str, str]:
        return {
            "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
            "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
            "PATENT_AGENT_FAKE_MODE": "1",
            "PATENT_AGENT_SKIP_DOCX": "1",
        }

    def _completed_fake_run(self, config) -> tuple[str, Path]:
        runner = PatentRunner(config)
        run_id, code = runner.start(
            ROOT / "demo_cases" / "fictional_adaptive_cache",
            fake=True,
        )
        self.assertEqual(code, 10)
        response = (
            ROOT
            / "demo_cases"
            / "fictional_adaptive_cache"
            / "patent_point_selection_response.example.json"
        )
        self.assertEqual(runner.resume(run_id, response), 0)
        return run_id, config.runs_dir / run_id

    def test_prepare_and_record_review_do_not_modify_parent_run(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            run_id, run_path = self._completed_fake_run(config)
            parent_hashes = {
                relative: hashlib.sha256((run_path / relative).read_bytes()).hexdigest()
                for relative in (
                    "run.json",
                    "artifacts/manifest.json",
                    "artifacts/claims.json",
                    "artifacts/claim_evidence_review.json",
                )
            }

            workspace = prepare_revision_workspace(config, run_id)
            workspace_path = Path(workspace["output_dir"])
            self.assertTrue(
                workspace_path.resolve().is_relative_to(
                    config.outputs_dir.resolve()
                )
            )
            self.assertEqual(workspace["external_calls"], {"qwen": 0, "cnipa": 0})
            for name in (
                "disclosure_sections.json",
                "claim_plan.json",
                "claims.json",
                "disclosure_evidence_review.json",
                "disclosure_evidence_review.md",
                "claim_evidence_review.json",
                "claim_evidence_review.md",
                "REVISION_GUIDE.md",
                "workspace_manifest.json",
            ):
                self.assertTrue((workspace_path / name).is_file(), name)
            workspace_manifest = read_json(
                workspace_path / "workspace_manifest.json"
            )
            self.assertEqual(workspace_manifest["parent_run_id"], run_id)
            self.assertEqual(
                workspace_manifest["external_calls"],
                {"qwen": 0, "cnipa": 0},
            )
            for name, metadata in workspace_manifest["files"].items():
                self.assertEqual(
                    sha256_file(workspace_path / name),
                    metadata["sha256"],
                )

            expected_review = read_json(
                run_path / "artifacts" / "claim_evidence_review.json"
            )
            decision = {
                "schema_version": "claim_evidence_decision_v1",
                "reviewer_type": "owner_accepted_gpt",
                "reviewer_label": "独立 GPT 复核，由项目所有者接受",
                "reviewed_at": "2026-07-20T00:00:00Z",
                "input_sha256": expected_review["input_sha256"],
                "claims_sha256": expected_review["claims_sha256"],
                "overall_verdict": "PASS",
                "legal_opinion_provided": False,
                "entries": [
                    {
                        "feature_id": row["feature_id"],
                        "verdict": "SUPPORTED",
                        "note": "材料位置已逐项核对。",
                    }
                    for row in expected_review["entries"]
                ],
                "notes": "项目 Gate 复核，不构成法律意见。",
            }
            decision_path = Path(td) / "review.json"
            decision_path.write_text(
                json.dumps(decision, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            recorded = record_review(config, run_id, decision_path)
            record_path = Path(recorded["review_record"])
            self.assertEqual(recorded["overall_verdict"], "PASS")
            self.assertEqual(recorded["reviewer_type"], "owner_accepted_gpt")
            self.assertFalse(recorded["parent_run_modified"])
            self.assertFalse(recorded["legal_opinion_provided"])
            self.assertEqual(
                recorded["review_record_sha256"],
                sha256_file(record_path),
            )
            review_record = read_json(record_path)
            self.assertFalse(review_record["reviewer_identity_verified"])
            self.assertFalse(review_record["automatic_support_decision"])
            self.assertEqual(
                review_record["source_review_sha256"],
                sha256_file(record_path.parent / "submitted_review.json"),
            )
            review_manifest = read_json(
                record_path.parent / "review_manifest.json"
            )
            for name, metadata in review_manifest["files"].items():
                self.assertEqual(
                    sha256_file(record_path.parent / name),
                    metadata["sha256"],
                )

            for relative, expected_hash in parent_hashes.items():
                self.assertEqual(
                    hashlib.sha256((run_path / relative).read_bytes()).hexdigest(),
                    expected_hash,
                )

    def test_output_directory_must_be_new_and_inside_outputs(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            run_id, run_path = self._completed_fake_run(config)
            with self.assertRaises(ParseError):
                prepare_revision_workspace(
                    config,
                    run_id,
                    output_dir=Path(td) / "outside",
                )
            existing = config.outputs_dir / "existing"
            existing.mkdir(parents=True)
            with self.assertRaises(ParseError):
                prepare_revision_workspace(
                    config,
                    run_id,
                    output_dir=existing,
                )
            review_path = (
                run_path / "artifacts" / "claim_evidence_review.json"
            )
            review = read_json(review_path)
            review["claims_sha256"] = "0" * 64
            write_json(review_path, review)
            manifest_path = run_path / "artifacts" / "manifest.json"
            manifest = read_json(manifest_path)
            manifest["claim_evidence_review_json"]["sha256"] = sha256_file(
                review_path
            )
            write_json(manifest_path, manifest)
            with self.assertRaises(ParseError) as caught:
                prepare_revision_workspace(config, run_id)
            self.assertIn(
                "claims_sha256 does not match",
                str(caught.exception),
            )

    def test_prepare_rejects_internally_inconsistent_disclosure_locator(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            self._env(td),
            clear=False,
        ):
            config = load_config(fake_mode=True)
            run_id, run_path = self._completed_fake_run(config)
            locator_path = (
                run_path
                / "artifacts"
                / "disclosure_evidence_review.json"
            )
            locator = read_json(locator_path)
            locator["disclosure_sections_sha256"] = "0" * 64
            write_json(locator_path, locator)
            manifest_path = run_path / "artifacts" / "manifest.json"
            manifest = read_json(manifest_path)
            manifest["disclosure_evidence_review_json"][
                "sha256"
            ] = sha256_file(locator_path)
            write_json(manifest_path, manifest)

            with self.assertRaises(ParseError) as caught:
                prepare_revision_workspace(config, run_id)

            self.assertIn(
                "disclosure evidence hash does not match",
                str(caught.exception),
            )


if __name__ == "__main__":
    unittest.main()
