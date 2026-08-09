from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COPY_IGNORE = shutil.ignore_patterns(
    ".git",
    ".venv",
    ".bootstrap-cache",
    ".python-runtime",
    ".env",
    ".DS_Store",
    ".pytest_cache",
    ".playwright-cli",
    ".puppeteer-cache",
    "__pycache__",
    "*.egg-info",
    "build",
    "dist",
    "local_cases",
    "node_modules",
    "outputs",
    "runs",
)


class DeliveryVerifierTests(unittest.TestCase):
    def _copy_source_package(self, destination: Path) -> Path:
        package = destination / "package"
        shutil.copytree(ROOT, package, ignore=COPY_IGNORE)
        return package

    def _verify(self, package: Path) -> tuple[subprocess.CompletedProcess[str], dict]:
        proc = subprocess.run(
            [sys.executable, "scripts/verify_delivery.py"],
            cwd=package,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
        return proc, json.loads(proc.stdout)

    @staticmethod
    def _check(payload: dict, name: str) -> dict:
        return next(row for row in payload["checks"] if row["name"] == name)

    def test_clean_source_package_passes(self):
        with tempfile.TemporaryDirectory() as td:
            package = self._copy_source_package(Path(td))
            proc, payload = self._verify(package)

        self.assertEqual(proc.returncode, 0)
        self.assertEqual(payload["status"], "passed")

    def test_source_package_rejects_forbidden_directory(self):
        with tempfile.TemporaryDirectory() as td:
            package = self._copy_source_package(Path(td))
            forbidden = package / "runs"
            forbidden.mkdir()
            (forbidden / "should-not-ship.txt").write_text("fixture", encoding="utf-8")

            proc, payload = self._verify(package)

        self.assertEqual(proc.returncode, 1)
        check = self._check(payload, "forbidden_content_absent")
        self.assertFalse(check["passed"])
        self.assertIn("runs", check["detail"])

    def test_env_example_rejects_key_shaped_value(self):
        with tempfile.TemporaryDirectory() as td:
            package = self._copy_source_package(Path(td))
            env_example = package / ".env.example"
            text = env_example.read_text(encoding="utf-8")
            key_shaped_fixture = "sk-" + ("A" * 24)
            env_example.write_text(
                text.replace("QWEN_API_KEY=", f"QWEN_API_KEY={key_shaped_fixture}"),
                encoding="utf-8",
            )

            proc, payload = self._verify(package)

        self.assertEqual(proc.returncode, 1)
        check = self._check(payload, "no_obvious_secrets")
        self.assertFalse(check["passed"])
        self.assertIn(".env.example", check["detail"])


if __name__ == "__main__":
    unittest.main()
