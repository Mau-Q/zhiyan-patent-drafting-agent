#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = {
    "AGENTS.md",
    "README.md",
    "QUICK_START.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "pyproject.toml",
    "requirements.lock",
    ".env.example",
    "config.example.yaml",
    "docs/README.md",
    "docs/DELIVERY_GUIDE.md",
    "docs/WINDOWS_COMPATIBILITY_REFACTOR_PLAN.md",
    "demo_cases/fictional_adaptive_cache/case.yaml",
    "demo_cases/fictional_adaptive_cache/materials/technical_overview.md",
    "demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json",
    "patent_agent/__init__.py",
    "patent_agent/disclosure.py",
    "patent_agent/claim_workflow.py",
    "patent_agent/cli.py",
    "patent_agent/platform_support.py",
    "patent_agent/fixtures/cnipa_hits.json",
    "scripts/bootstrap.py",
    "scripts/bootstrap.ps1",
    "scripts/bootstrap.sh",
    "scripts/build_delivery.py",
    "scripts/run_demo.py",
    "scripts/run_demo.ps1",
    "scripts/run_demo.sh",
    "scripts/verify_repository.py",
    "scripts/verify_delivery.py",
    "vendor/patent-disclosure-skill/LICENSE",
    "vendor/patent-disclosure-skill/SKILL.md",
    "vendor/patent-disclosure-skill.upstream.json",
    "vendor/patent-disclosure-skill/tools/package.json",
    "vendor/patent-disclosure-skill/tools/package-lock.json",
}
FORBIDDEN_PARTS = {
    ".git",
    ".venv",
    ".python-runtime",
    ".bootstrap-cache",
    ".puppeteer-cache",
    "build",
    "node_modules",
    "dist",
    "runs",
    "local_cases",
    "outputs",
    "__pycache__",
    ".pytest_cache",
}
TEXT_SUFFIXES = {
    "",
    ".cfg",
    ".ini",
    ".json",
    ".lock",
    ".md",
    ".py",
    ".ps1",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
ABSOLUTE_USER_PATH = re.compile(r"/(?:Users|home)/[^/\s]+/")
SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}\b", re.IGNORECASE),
)
API_KEY_ASSIGNMENT = re.compile(
    r"(?im)^[ \t]*(?:QWEN|CHUNK_QA_MODEL|DASHSCOPE)_API_KEY[ \t]*[=:][ \t]*[\"']?([^\"'\s,}]+)"
)
UPSTREAM_COMMIT = "e4bcb12d02490e8b44e5c9c7cd574644dd70da41"


def package_inventory() -> tuple[list[Path], list[Path]]:
    if (ROOT / ".git").exists():
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
            capture_output=True,
            check=True,
        )
        paths = [ROOT / raw.decode("utf-8") for raw in proc.stdout.split(b"\0") if raw]
        return paths, paths

    package_paths: list[Path] = []
    package_entries: list[Path] = []
    for current, dirnames, filenames in os.walk(ROOT):
        current_path = Path(current)
        for dirname in sorted(dirnames):
            package_entries.append(current_path / dirname)
        for filename in sorted(filenames):
            path = current_path / filename
            package_entries.append(path)
            if not any(part in FORBIDDEN_PARTS for part in path.relative_to(ROOT).parts):
                package_paths.append(path)
        dirnames[:] = [
            dirname
            for dirname in dirnames
            if dirname not in FORBIDDEN_PARTS and not dirname.endswith(".egg-info")
        ]
    return sorted(package_paths), sorted(package_entries)


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main() -> int:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object = "") -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    paths, entries = package_inventory()
    rel_paths = {relative(path) for path in paths}
    rel_entries = {relative(path) for path in entries}

    missing = sorted(REQUIRED_FILES - rel_paths)
    check("required_files", not missing, missing)

    forbidden = sorted(
        rel for rel in rel_entries
        if Path(rel).name == ".env"
        or (Path(rel).name.startswith(".env.") and Path(rel).name != ".env.example")
        or any(part in FORBIDDEN_PARTS for part in Path(rel).parts)
        or any(part.endswith(".egg-info") for part in Path(rel).parts)
        or Path(rel).name == ".DS_Store"
        or rel.endswith(".log")
    )
    check("forbidden_content_absent", not forbidden, forbidden)

    license_text = (ROOT / "vendor/patent-disclosure-skill/LICENSE").read_text(
        encoding="utf-8", errors="replace"
    ) if (ROOT / "vendor/patent-disclosure-skill/LICENSE").is_file() else ""
    check("vendor_mit_license", "MIT License" in license_text)

    provenance_file = ROOT / "vendor/patent-disclosure-skill.upstream.json"
    try:
        provenance = json.loads(provenance_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        provenance = {}
    check("vendor_upstream_commit", provenance.get("commit") == UPSTREAM_COMMIT)

    lock_text = (ROOT / "requirements.lock").read_text(encoding="utf-8", errors="replace") if (ROOT / "requirements.lock").is_file() else ""
    check("python_lock_is_hashed", "--hash=sha256:" in lock_text and "-e file:" not in lock_text and " @ file:" not in lock_text)

    package_json = ROOT / "vendor/patent-disclosure-skill/tools/package.json"
    package_lock = ROOT / "vendor/patent-disclosure-skill/tools/package-lock.json"
    check("node_lock_present", package_json.is_file() and package_lock.is_file())

    path_hits: list[str] = []
    secret_hits: list[str] = []
    for path in paths:
        if (
            path.name != ".env.example"
            and path.suffix.lower() not in TEXT_SUFFIXES
        ) or path.stat().st_size > 2_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = relative(path)
        if ABSOLUTE_USER_PATH.search(text):
            path_hits.append(rel)
        assignment_values = [match.group(1).casefold() for match in API_KEY_ASSIGNMENT.finditer(text)]
        unsafe_assignment = any(
            value
            and not any(marker in value for marker in ("fake", "test", "example", "not-a-real", "your-", "${", "<"))
            for value in assignment_values
        )
        if any(pattern.search(text) for pattern in SECRET_PATTERNS) or unsafe_assignment:
            secret_hits.append(rel)
    check("no_developer_absolute_paths", not path_hits, sorted(set(path_hits)))
    check("no_obvious_secrets", not secret_hits, sorted(set(secret_hits)))

    disclosure_file = ROOT / "patent_agent/disclosure.py"
    disclosure_text = disclosure_file.read_text(encoding="utf-8", errors="replace") if disclosure_file.is_file() else ""
    check("structured_disclosure_contract", "class DisclosureSections" in disclosure_text)

    claims_file = ROOT / "patent_agent/claim_workflow.py"
    claims_text = claims_file.read_text(encoding="utf-8", errors="replace") if claims_file.is_file() else ""
    check("claim_validation_present", "def validate_claims" in claims_text)

    notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8", errors="replace") if (ROOT / "THIRD_PARTY_NOTICES.md").is_file() else ""
    check("third_party_notice_complete", UPSTREAM_COMMIT in notices and "MIT" in notices and "package-lock.json" in notices)

    sys.path.insert(0, str(ROOT))
    modules_ok = all(importlib.util.find_spec(name) is not None for name in ("patent_agent", "patent_agent.runner", "patent_agent.claim_workflow"))
    check("core_import", modules_ok)

    child_env = dict(os.environ)
    child_env["PYTHONIOENCODING"] = "utf-8"
    child_env["PYTHONUTF8"] = "1"
    help_proc = subprocess.run(
        [sys.executable, "-m", "patent_agent", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=child_env,
    )
    check("cli_help", help_proc.returncode == 0 and "resume" in help_proc.stdout and "Fixture" in help_proc.stdout)

    version_ok = False
    expected_version = ""
    try:
        import patent_agent

        project = tomllib.loads(
            (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        )
        expected_version = str(project["project"]["version"])
        version_ok = patent_agent.__version__ == expected_version
    except Exception:
        pass
    check(
        "version_matches_pyproject",
        version_ok,
        {"expected": expected_version} if expected_version else "",
    )

    payload = {
        "status": "passed" if all(bool(row["passed"]) for row in checks) else "failed",
        "root": os.fspath(ROOT),
        "content_basis": "git_index_and_unignored_files" if (ROOT / ".git").exists() else "source_tree_files",
        "checks": checks,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
