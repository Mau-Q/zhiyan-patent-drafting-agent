#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_BASENAME = "zhiyan-patent-drafting-agent"
SOURCE_FORBIDDEN_PARTS = {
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


def _run(*args: str, capture: bool = True) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        list(args),
        cwd=ROOT,
        check=True,
        capture_output=capture,
    )


def project_version() -> str:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(payload["project"]["version"])


def require_clean_worktree() -> None:
    proc = _run("git", "status", "--porcelain", "--untracked-files=normal")
    if proc.stdout.strip():
        raise RuntimeError("worktree must be clean before building a delivery archive")


def committed_tar() -> bytes:
    return _run("git", "archive", "--format=tar", "HEAD").stdout


def head_commit() -> str:
    return _run("git", "rev-parse", "HEAD").stdout.decode("ascii").strip()


def head_commit_epoch() -> int:
    return int(_run("git", "show", "-s", "--format=%ct", "HEAD").stdout)


def _zip_datetime(epoch: int) -> tuple[int, int, int, int, int, int]:
    value = datetime.fromtimestamp(epoch, tz=timezone.utc)
    if value.year < 1980:
        return (1980, 1, 1, 0, 0, 0)
    return (value.year, value.month, value.day, value.hour, value.minute, value.second)


def _safe_member_name(name: str) -> str:
    normalized = PurePosixPath(name)
    if normalized.is_absolute() or ".." in normalized.parts or name.startswith(("/", "\\")):
        raise ValueError(f"unsafe archive member: {name}")
    return normalized.as_posix()


def source_inventory(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirnames, filenames in os.walk(root):
        current_path = Path(current)
        dirnames[:] = sorted(
            dirname
            for dirname in dirnames
            if dirname not in SOURCE_FORBIDDEN_PARTS
            and not dirname.endswith(".egg-info")
        )
        for filename in sorted(filenames):
            path = current_path / filename
            relative = path.relative_to(root)
            if (
                path.is_symlink()
                or path.name == ".env"
                or (
                    path.name.startswith(".env.")
                    and path.name != ".env.example"
                )
                or path.name == ".DS_Store"
                or path.suffix.lower() == ".log"
                or any(part in SOURCE_FORBIDDEN_PARTS for part in relative.parts)
                or any(part.endswith(".egg-info") for part in relative.parts)
            ):
                continue
            files.append(path)
    return files


def source_tar(root: Path, *, epoch: int) -> bytes:
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:") as archive:
        for path in source_inventory(root):
            relative = _safe_member_name(path.relative_to(root).as_posix())
            data = path.read_bytes()
            info = tarfile.TarInfo(relative)
            info.size = len(data)
            info.mtime = epoch
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mode = (
                0o755
                if path.suffix.lower() == ".sh"
                or data.startswith(b"#!")
                else 0o644
            )
            archive.addfile(info, io.BytesIO(data))
    return stream.getvalue()


def build_zip_from_tar(
    tar_bytes: bytes,
    output_path: Path,
    *,
    prefix: str,
    epoch: int,
) -> list[str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    names: list[str] = []
    timestamp = _zip_datetime(epoch)
    try:
        with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as source, zipfile.ZipFile(
            temporary,
            mode="w",
            compression=zipfile.ZIP_DEFLATED,
            compresslevel=9,
        ) as target:
            for member in source.getmembers():
                member_name = _safe_member_name(member.name)
                archive_name = f"{prefix}/{member_name}"
                info = zipfile.ZipInfo(
                    archive_name + ("/" if member.isdir() else ""),
                    date_time=timestamp,
                )
                info.create_system = 3
                if member.isdir():
                    info.external_attr = ((stat.S_IFDIR | member.mode) << 16) | 0x10
                    target.writestr(info, b"", compress_type=zipfile.ZIP_STORED)
                elif member.isfile():
                    stream = source.extractfile(member)
                    if stream is None:
                        raise RuntimeError(f"cannot read archived file: {member.name}")
                    info.external_attr = (stat.S_IFREG | member.mode) << 16
                    target.writestr(
                        info,
                        stream.read(),
                        compress_type=zipfile.ZIP_DEFLATED,
                        compresslevel=9,
                    )
                else:
                    raise RuntimeError(f"unsupported Git archive entry type: {member.name}")
                names.append(info.filename)
        os.replace(temporary, output_path)
    finally:
        temporary.unlink(missing_ok=True)
    return names


def verify_extracted_archive(zip_path: Path, *, prefix: str) -> None:
    with tempfile.TemporaryDirectory(prefix="patent-agent-delivery-") as td:
        extraction_root = Path(td)
        with zipfile.ZipFile(zip_path) as archive:
            for info in archive.infolist():
                _safe_member_name(info.filename)
            archive.extractall(extraction_root)
        package_root = extraction_root / prefix
        verify = subprocess.run(
            [sys.executable, str(package_root / "scripts" / "verify_delivery.py")],
            cwd=package_root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={
                **os.environ,
                "PYTHONIOENCODING": "utf-8",
                "PYTHONUTF8": "1",
            },
        )
        if verify.returncode != 0:
            raise RuntimeError(
                "Delivery verifier failed after archive extraction:\n"
                + verify.stdout
                + verify.stderr
            )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="从干净的当前 Git commit 生成 UTF-8 交付 ZIP 和 SHA-256。")
    parser.add_argument("--version", default=None, help="必须与 pyproject.toml 完全一致")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args(argv)

    version = project_version()
    if args.version and args.version != version:
        raise RuntimeError(f"requested version {args.version} does not match project version {version}")
    git_backed = (ROOT / ".git").exists()
    if git_backed:
        require_clean_worktree()
        verify = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_delivery.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={
                **os.environ,
                "PYTHONIOENCODING": "utf-8",
                "PYTHONUTF8": "1",
            },
        )
        if verify.returncode != 0:
            raise RuntimeError(
                "Delivery verifier failed before archive creation:\n"
                + verify.stdout
                + verify.stderr
            )
        tar_bytes = committed_tar()
        epoch = head_commit_epoch()
        commit: str | None = head_commit()
        content_basis = "clean_git_commit"
    else:
        epoch = int(os.environ.get("SOURCE_DATE_EPOCH") or time.time())
        tar_bytes = source_tar(ROOT, epoch=epoch)
        commit = None
        content_basis = "filtered_source_tree_without_git_metadata"

    output_dir = args.output_dir.expanduser().resolve()
    prefix = f"{ARCHIVE_BASENAME}-v{version}"
    zip_path = output_dir / f"{prefix}.zip"
    names = build_zip_from_tar(
        tar_bytes,
        zip_path,
        prefix=prefix,
        epoch=epoch,
    )
    with zipfile.ZipFile(zip_path) as archive:
        corrupt = archive.testzip()
    if corrupt:
        raise RuntimeError(f"archive CRC validation failed: {corrupt}")
    verify_extracted_archive(zip_path, prefix=prefix)

    digest = sha256_file(zip_path)
    sha_path = output_dir / f"{prefix}.sha256"
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    payload = {
        "status": "passed",
        "version": version,
        "commit": commit,
        "content_basis": content_basis,
        "zip": os.fspath(zip_path),
        "sha256_file": os.fspath(sha_path),
        "sha256": digest,
        "entry_count": len(names),
        "top_level": prefix,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
