#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "demo_cases" / "fictional_adaptive_cache"
RESPONSE = CASE / "patent_point_selection_response.example.json"


def _environment() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "patent_agent", *args],
        cwd=ROOT,
        env=_environment(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _print_result(result: subprocess.CompletedProcess[str]) -> None:
    if result.stdout:
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="" if result.stderr.endswith("\n") else "\n")


def parse_json_output(text: str) -> dict[str, Any]:
    payload = json.loads(text)
    if not isinstance(payload, dict):
        raise RuntimeError("CLI output was not a JSON object")
    return payload


def _require_success(label: str, result: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    _print_result(result)
    if result.returncode != 0:
        raise RuntimeError(f"{label} failed with exit code {result.returncode}")
    return parse_json_output(result.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="跨平台执行 Fake 人工中断与跨进程 Resume Demo。")
    parser.add_argument("--workflow-mode", choices=("flow_first", "strict"), default="flow_first")
    args = parser.parse_args(argv)

    _require_success("doctor --fake", _run(["doctor", "--fake"]))

    start = _run(
        [
            "run",
            "--fake",
            "--workflow-mode",
            args.workflow_mode,
            "--case",
            os.fspath(CASE),
        ]
    )
    _print_result(start)
    if start.returncode != 10:
        raise RuntimeError(f"Fake Demo did not pause for patent-point selection; exit code={start.returncode}")
    start_payload = parse_json_output(start.stdout)
    run_id = str(start_payload.get("run_id") or "")
    if not run_id:
        raise RuntimeError("Fake Demo start output did not contain run_id")

    print(f"[run_demo] 继续带明确 Fixture 标记的 Demo Run：{run_id}")
    _require_success(
        "resume",
        _run(["resume", "--run-id", run_id, "--response", os.fspath(RESPONSE)]),
    )
    status = _require_success("status", _run(["status", "--run-id", run_id]))
    if status.get("status") != "demo_completed_with_fixture":
        raise RuntimeError(f"unexpected final status: {status.get('status')}")

    manifest_path = ROOT / "runs" / run_id / "artifacts" / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("Fake Demo did not produce artifacts/manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    classification = manifest.get("classification")
    if "fixture" not in json.dumps(classification, ensure_ascii=False).casefold():
        raise RuntimeError("Fake Demo manifest did not retain Fixture classification")

    print(f"[run_demo] PASS run_id={run_id} status=demo_completed_with_fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
