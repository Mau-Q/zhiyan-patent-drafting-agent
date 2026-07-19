from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from patent_agent.config import load_config
from patent_agent.errors import ConfigurationError


class ConfigTests(unittest.TestCase):
    def test_real_mode_without_env_or_process_configuration_fails_closed(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {}, clear=True), patch(
            "patent_agent.config.Path.cwd", return_value=Path(td)
        ):
            with self.assertRaises(ConfigurationError) as caught:
                load_config(fake_mode=False)
        self.assertIn("missing configuration", str(caught.exception))

    def test_chunk_qa_aliases_are_recognized(self):
        with tempfile.TemporaryDirectory() as td:
            env_file = Path(td) / ".env"
            env_file.write_text(
                "CHUNK_QA_MODEL_BASE_URL=https://example.invalid/v1\n"
                "CHUNK_QA_MODEL_NAME=qwen-test\n"
                "CHUNK_QA_MODEL_API_KEY=secret-not-printed\n"
                "CHUNK_QA_MODEL_TIMEOUT=12\n"
                "CHUNK_QA_MODEL_RESPONSE_FORMAT=json_object\n",
                encoding="utf-8",
            )
            with patch.dict(os.environ, {"PATENT_AGENT_RUNS_DIR": str(Path(td) / "runs")}, clear=False):
                config = load_config(env_file=env_file)
            self.assertEqual(config.qwen.model, "qwen-test")
            self.assertEqual(config.qwen.timeout_seconds, 12)
            self.assertEqual(config.qwen.api_key_env, "CHUNK_QA_MODEL_API_KEY")
            self.assertIn("CHUNK_QA_MODEL_BASE_URL", config.recognized_qwen_vars)
            self.assertIn("CHUNK_QA_MODEL_RESPONSE_FORMAT", config.recognized_qwen_vars)

    def test_fake_mode_does_not_require_secret(self):
        with patch.dict(os.environ, {"PATENT_AGENT_FAKE_MODE": "1"}, clear=False):
            config = load_config(fake_mode=True)
        self.assertTrue(config.fake_mode)

    def test_flow_first_is_default_and_strict_can_be_selected(self):
        with patch.dict(os.environ, {}, clear=True):
            default = load_config(fake_mode=True)
            strict = load_config(fake_mode=True, workflow_mode="strict")
        self.assertEqual(default.workflow_mode, "flow_first")
        self.assertEqual(strict.workflow_mode, "strict")

    def test_invalid_workflow_mode_is_rejected(self):
        with self.assertRaises(ConfigurationError):
            load_config(fake_mode=True, workflow_mode="unknown")


if __name__ == "__main__":
    unittest.main()
