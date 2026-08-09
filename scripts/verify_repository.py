#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "AGENTS.md",
    "README.md",
    "QUICK_START.md",
    "THIRD_PARTY_NOTICES.md",
    ".env.example",
    "config.example.yaml",
    "docs/README.md",
    "docs/PROJECT_STATUS.md",
    "docs/DEVELOPMENT_PLAN.md",
    "docs/CHANGELOG.md",
    "docs/FUTURE_IMPROVEMENTS.md",
    "docs/CNIPA_RECALL_BENCHMARK.md",
    "docs/PHASE_RESULT.md",
    "benchmarks/cnipa_recall_v1.json",
    "benchmarks/fixtures/cnipa_recall_fixture_v1.json",
    "demo_cases/fictional_adaptive_cache/case.yaml",
    "patent_agent/__init__.py",
    "patent_agent/claim_workflow.py",
    "patent_agent/platform_support.py",
    "patent_agent/prompts/difference_analysis.md",
    "patent_agent/prompts/claim_plan.md",
    "patent_agent/prompts/claim_drafting.md",
    "scripts/bootstrap.py",
    "scripts/bootstrap.ps1",
    "scripts/run_demo.py",
    "scripts/run_demo.ps1",
]
UPSTREAM_COMMIT = "e4bcb12d02490e8b44e5c9c7cd574644dd70da41"
UPSTREAM_URL = "https://github.com/handsomestWei/patent-disclosure-skill"


IGNORED_PARTS = {
    ".bootstrap-cache",
    ".git",
    ".puppeteer-cache",
    ".python-runtime",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "local_cases",
    "node_modules",
    "outputs",
    "runs",
}


def package_files() -> set[str]:
    if (ROOT / ".git").is_dir():
        proc = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return set(proc.stdout.splitlines())
    return {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_PARTS for part in path.relative_to(ROOT).parts)
        and not any(part.endswith(".egg-info") for part in path.relative_to(ROOT).parts)
    }


def main() -> int:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    missing = [rel for rel in REQUIRED if not (ROOT / rel).is_file()]
    check("required_files", not missing, ", ".join(missing))

    tracked = package_files()
    secret_files = sorted(p for p in tracked if Path(p).name == ".env" or (Path(p).name.startswith(".env.") and Path(p).name != ".env.example"))
    check("env_not_tracked", not secret_files, ", ".join(secret_files))

    license_path = ROOT / "vendor/patent-disclosure-skill/LICENSE"
    check("vendor_license", license_path.is_file() and "MIT License" in license_path.read_text(encoding="utf-8"))

    provenance_path = ROOT / "vendor/patent-disclosure-skill.upstream.json"
    provenance = json.loads(provenance_path.read_text(encoding="utf-8")) if provenance_path.is_file() else {}
    provenance_ok = provenance.get("repository") == UPSTREAM_URL and provenance.get("commit") == UPSTREAM_COMMIT
    check("vendor_provenance", provenance_ok)

    absolute_hits: list[str] = []
    user_path_pattern = re.compile(r"/(?:Users|home)/[^/\s]+/")
    scan_roots = [ROOT / "patent_agent", ROOT / "scripts", ROOT / "docs"]
    scan_files = [ROOT / "README.md", ROOT / "QUICK_START.md", ROOT / "config.example.yaml", ROOT / ".env.example"]
    for base in scan_roots:
        if base.exists():
            scan_files.extend(p for p in base.rglob("*") if p.is_file() and p.suffix in {".py", ".md", ".yaml", ".yml", ".json"})
    for path in scan_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if user_path_pattern.search(text):
            absolute_hits.append(path.relative_to(ROOT).as_posix())
    check("no_hardcoded_user_paths", not absolute_hits, ", ".join(sorted(set(absolute_hits))))

    check("demo_exists", (ROOT / "demo_cases/fictional_adaptive_cache/materials/technical_overview.md").is_file())
    check("config_examples", (ROOT / ".env.example").is_file() and (ROOT / "config.example.yaml").is_file())

    sys.path.insert(0, str(ROOT))
    try:
        import patent_agent  # noqa: F401
        import patent_agent.cnipa_benchmark  # noqa: F401
        import patent_agent.runner  # noqa: F401
        imported = True
        detail = ""
    except Exception as exc:
        imported = False
        detail = type(exc).__name__
    check("core_import", imported, detail)

    payload = {"status": "passed" if all(item["passed"] for item in checks) else "failed", "checks": checks}
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
