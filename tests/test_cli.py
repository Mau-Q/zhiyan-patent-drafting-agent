from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from patent_agent.adapters.cnipa import SearchResult
from patent_agent.cli import build_parser, main
from patent_agent.config import load_config
from patent_agent.doctor import is_supported_python, run_doctor


class CliTests(unittest.TestCase):
    def test_doctor_python_range_matches_project_contract(self):
        self.assertFalse(is_supported_python((3, 11)))
        self.assertTrue(is_supported_python((3, 12)))
        self.assertTrue(is_supported_python((3, 14)))
        self.assertFalse(is_supported_python((3, 15)))

    def test_required_routes_parse(self):
        parser = build_parser()
        self.assertEqual(parser.parse_args(["doctor", "--fake"]).command, "doctor")
        self.assertEqual(parser.parse_args(["run", "--fake", "--case", "demo"]).command, "run")
        self.assertEqual(parser.parse_args(["status", "--run-id", "r1"]).command, "status")
        summary = parser.parse_args(["status", "--run-id", "r1", "--summary"])
        self.assertTrue(summary.summary)
        resume_without_response = parser.parse_args(["resume", "--run-id", "r1"])
        self.assertIsNone(resume_without_response.response)
        self.assertEqual(parser.parse_args(["resume", "--run-id", "r1", "--response", "selection.json"]).command, "resume")
        self.assertEqual(
            parser.parse_args(
                [
                    "revalidate",
                    "--run-id",
                    "r1",
                    "--claims",
                    "claims.json",
                ]
            ).command,
            "revalidate",
        )
        self.assertEqual(
            parser.parse_args(
                ["prepare-revision", "--run-id", "r1"]
            ).command,
            "prepare-revision",
        )
        self.assertEqual(
            parser.parse_args(
                [
                    "record-review",
                    "--run-id",
                    "r1",
                    "--review",
                    "review.json",
                ]
            ).command,
            "record-review",
        )
        self.assertEqual(
            parser.parse_args(
                [
                    "run",
                    "--fake",
                    "--workflow-mode",
                    "strict",
                    "--case",
                    "demo",
                ]
            ).workflow_mode,
            "strict",
        )
        benchmark = parser.parse_args(
            [
                "benchmark-cnipa",
                "--fixture",
                "--strategy",
                "baseline",
            ]
        )
        self.assertEqual(benchmark.command, "benchmark-cnipa")
        self.assertTrue(benchmark.fixture)
        self.assertEqual(benchmark.strategy, ["baseline"])
        qa_docx = parser.parse_args(
            [
                "qa-docx",
                "--docx",
                "draft.docx",
                "--review",
                "review.json",
            ]
        )
        self.assertEqual(qa_docx.command, "qa-docx")
        self.assertEqual(qa_docx.review, Path("review.json"))

    def test_fixture_fallback_help_includes_zero_results_and_failures(self):
        parser = build_parser()
        subparsers = next(action for action in parser._actions if action.dest == "command")
        for command in ("run", "resume"):
            command_parser = subparsers.choices[command]
            fallback = next(
                action
                for action in command_parser._actions
                if action.dest == "allow_cnipa_fixture_fallback"
            )
            self.assertIn("零结果或失败", fallback.help)

    def test_status_summary_does_not_require_model_configuration(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            config = load_config(require_model=False)
            expected = {"run_id": "r1", "status": "completed"}
            with patch(
                "patent_agent.cli.load_config",
                return_value=config,
            ) as loader, patch(
                "patent_agent.cli.status_summary_payload",
                return_value=expected,
            ) as summary:
                self.assertEqual(
                    main(["status", "--run-id", "r1", "--summary"]),
                    0,
                )
            self.assertFalse(loader.call_args.kwargs["require_model"])
            summary.assert_called_once_with(config, "r1")

    def test_smoke_cnipa_does_not_require_qwen_configuration(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            config = load_config(require_model=False)
            zero = SearchResult("缓存调度", "zero_results", 0, [], None, None, 0.01)
            with patch("patent_agent.cli.load_config", return_value=config) as loader, patch(
                "patent_agent.cli.CnipaAdapter.search", return_value=zero
            ):
                self.assertEqual(main(["smoke-cnipa", "--query", "缓存调度"]), 0)
            self.assertFalse(loader.call_args.kwargs["require_model"])

    def test_fixture_benchmark_does_not_require_qwen_or_live_cnipa(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            config = load_config(require_model=False)
            output = Path(td) / "benchmark.json"
            with patch(
                "patent_agent.cli.load_config",
                return_value=config,
            ) as loader, patch(
                "patent_agent.cli.CnipaAdapter.search",
                side_effect=AssertionError("fixture benchmark must not call CNIPA"),
            ):
                code = main(
                    [
                        "benchmark-cnipa",
                        "--fixture",
                        "--benchmark",
                        str(root / "benchmarks/cnipa_recall_v1.json"),
                        "--fixture-results",
                        str(
                            root
                            / "benchmarks/fixtures/cnipa_recall_fixture_v1.json"
                        ),
                        "--strategy",
                        "baseline",
                        "--output",
                        str(output),
                    ]
                )
            self.assertEqual(code, 0)
            self.assertTrue(output.is_file())
            self.assertFalse(loader.call_args.kwargs["require_model"])

    def test_review_workflow_commands_do_not_require_model_configuration(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            config = load_config(require_model=False)
            with patch(
                "patent_agent.cli.load_config",
                return_value=config,
            ) as loader, patch(
                "patent_agent.cli.prepare_revision_workspace",
                return_value={"status": "revision_workspace_prepared"},
            ) as prepare:
                self.assertEqual(
                    main(["prepare-revision", "--run-id", "r1"]),
                    0,
                )
            self.assertFalse(loader.call_args.kwargs["require_model"])
            prepare.assert_called_once_with(
                config,
                "r1",
                output_dir=None,
            )

            with patch(
                "patent_agent.cli.load_config",
                return_value=config,
            ) as loader, patch(
                "patent_agent.cli.record_review",
                return_value={"status": "review_recorded"},
            ) as record:
                self.assertEqual(
                    main(
                        [
                            "record-review",
                            "--run-id",
                            "r1",
                            "--review",
                            "review.json",
                        ]
                    ),
                    0,
                )
            self.assertFalse(loader.call_args.kwargs["require_model"])
            record.assert_called_once_with(
                config,
                "r1",
                Path("review.json"),
                output_dir=None,
            )

    def test_qa_docx_does_not_require_model_configuration(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            config = load_config(require_model=False)
            output = Path(td) / "qa"
            with patch(
                "patent_agent.cli.load_config",
                return_value=config,
            ) as loader, patch(
                "patent_agent.cli.run_docx_qa",
                return_value={
                    "status": "manual_review_required",
                    "report_path": str(output / "report.json"),
                },
            ) as qa:
                code = main(
                    [
                        "qa-docx",
                        "--docx",
                        "draft.docx",
                        "--output-dir",
                        str(output),
                    ]
                )
            self.assertEqual(code, 0)
            self.assertFalse(loader.call_args.kwargs["require_model"])
            qa.assert_called_once_with(
                Path("draft.docx"),
                output_dir=output,
                allowed_output_root=config.outputs_dir,
                review_path=None,
                timeout=120,
            )

    def test_doctor_skip_qwen_marks_both_qwen_checks_skipped(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            os.environ,
            {
                "PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs"),
                "PATENT_AGENT_OUTPUTS_DIR": str(Path(td) / "outputs"),
                "QWEN_BASE_URL": "",
                "QWEN_MODEL_NAME": "",
                "QWEN_API_KEY": "",
            },
            clear=False,
        ):
            payload = run_doctor(load_config(require_model=False), skip_qwen=True)
        qwen = {row["name"]: row["status"] for row in payload["checks"] if row["name"].startswith("qwen_")}
        self.assertEqual(qwen, {"qwen_configuration": "skipped", "qwen_connectivity": "skipped"})


if __name__ == "__main__":
    unittest.main()
