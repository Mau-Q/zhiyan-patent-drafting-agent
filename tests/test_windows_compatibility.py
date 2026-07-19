from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from patent_agent.platform_support import (
    _normalized_font_labels,
    find_mermaid_cli,
    find_puppeteer_browser,
    interpreter_kind,
    virtualenv_python,
)
from scripts.bootstrap import _supported_python
from scripts.run_demo import parse_json_output


class WindowsCompatibilityTests(unittest.TestCase):
    def test_native_windows_interpreter_is_distinguished_from_mingw(self):
        if os.name == "nt":
            self.assertIn(interpreter_kind(), {"native_windows", "windows_non_native"})
        else:
            self.assertEqual(interpreter_kind(), "posix")

    def test_virtualenv_python_accepts_native_windows_layout(self):
        with tempfile.TemporaryDirectory() as td:
            expected = Path(td) / "Scripts" / "python.exe"
            expected.parent.mkdir()
            expected.touch()
            self.assertEqual(virtualenv_python(Path(td)), expected)

    def test_virtualenv_python_accepts_posix_or_msys_layout(self):
        with tempfile.TemporaryDirectory() as td:
            expected = Path(td) / "bin" / "python"
            expected.parent.mkdir()
            expected.touch()
            self.assertEqual(virtualenv_python(Path(td)), expected)

    def test_mermaid_cli_detects_windows_cmd_shim(self):
        with tempfile.TemporaryDirectory() as td:
            tools = Path(td)
            cmd = tools / "node_modules" / ".bin" / "mmdc.cmd"
            cmd.parent.mkdir(parents=True)
            cmd.touch()
            self.assertEqual(find_mermaid_cli(tools), cmd)

    def test_puppeteer_browser_detects_windows_executable(self):
        with tempfile.TemporaryDirectory() as td:
            tools = Path(td)
            browser = tools / ".puppeteer-cache" / "chrome" / "win64-1" / "chrome-win64" / "chrome.exe"
            browser.parent.mkdir(parents=True)
            browser.touch()
            if os.name == "nt":
                self.assertEqual(find_puppeteer_browser(tools), browser)

    def test_windows_registry_font_labels_are_normalized(self):
        labels = _normalized_font_labels("Microsoft YaHei & Microsoft YaHei UI (TrueType)")
        self.assertIn("microsoft yahei", labels)
        self.assertIn("microsoft yahei ui", labels)

    def test_bootstrap_python_range_matches_project_contract(self):
        self.assertFalse(_supported_python((3, 11)))
        self.assertTrue(_supported_python((3, 12)))
        self.assertTrue(_supported_python((3, 14)))
        self.assertFalse(_supported_python((3, 15)))

    def test_run_demo_json_parser_requires_object(self):
        self.assertEqual(parse_json_output('{"run_id":"r1"}')["run_id"], "r1")
        with self.assertRaises(RuntimeError):
            parse_json_output("[]")


if __name__ == "__main__":
    unittest.main()
