#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "vendor" / "patent-disclosure-skill" / "tools"

sys.path.insert(0, str(ROOT))

from patent_agent.platform_support import find_npm_executable, interpreter_kind, virtualenv_python  # noqa: E402


def _supported_python(version_info: tuple[int, ...] | object) -> bool:
    version = tuple(version_info[:2])  # type: ignore[index]
    return (3, 12) <= version < (3, 15)


def _run(label: str, argv: list[str], *, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    print(f"[bootstrap] {label}")
    subprocess.run(argv, cwd=cwd, env=env, check=True)


def _safe_recreate(venv_dir: Path) -> None:
    resolved_root = ROOT.resolve()
    resolved = venv_dir.resolve()
    if resolved.parent != resolved_root:
        raise RuntimeError(f"refusing to recreate a virtual environment outside the repository root: {resolved}")
    if resolved.exists():
        shutil.rmtree(resolved)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="跨平台安装专利撰写 Agent 的锁定依赖。")
    parser.add_argument("--venv", type=Path, default=ROOT / ".venv", help="虚拟环境目录，默认 .venv")
    parser.add_argument("--recreate", action="store_true", help="安全删除并重建仓库根目录下的虚拟环境")
    parser.add_argument("--skip-node", action="store_true", help="跳过 npm ci，仅用于诊断")
    parser.add_argument("--skip-browser", action="store_true", help="跳过 Playwright Chromium，仅用于诊断")
    args = parser.parse_args(argv)

    if not _supported_python(sys.version_info):
        raise RuntimeError("Python 3.12, 3.13, or 3.14 is required")
    if os.name == "nt" and interpreter_kind() != "native_windows":
        raise RuntimeError(
            "Windows 安装需要原生 CPython（sysconfig platform 为 win-amd64/arm64）；"
            "当前解释器属于 MSYS/MinGW，无法使用锁文件中的标准 Windows Wheel。"
        )

    venv_dir = args.venv.expanduser()
    if not venv_dir.is_absolute():
        venv_dir = (ROOT / venv_dir).resolve()
    if args.recreate:
        _safe_recreate(venv_dir)

    _run("创建/更新虚拟环境", [sys.executable, "-m", "venv", str(venv_dir)])
    python = virtualenv_python(venv_dir)
    _run(
        "安装带 Hash 的 Python 锁定依赖",
        [str(python), "-m", "pip", "install", "--require-hashes", "-r", str(ROOT / "requirements.lock")],
    )
    _run("安装项目", [str(python), "-m", "pip", "install", "--no-deps", str(ROOT)])
    _run("检查 Python 依赖一致性", [str(python), "-m", "pip", "check"])

    if not args.skip_node:
        npm = find_npm_executable()
        if not npm:
            raise RuntimeError("Node.js npm 未找到；Windows 请确认 npm.cmd 可用")
        node_env = dict(os.environ)
        node_env["PUPPETEER_CACHE_DIR"] = str(TOOLS_DIR / ".puppeteer-cache")
        _run("安装锁定的 Node/Mermaid 依赖", [npm, "ci"], cwd=TOOLS_DIR, env=node_env)
        node = shutil.which("node")
        puppeteer_installer = TOOLS_DIR / "node_modules" / "puppeteer" / "install.mjs"
        if not node or not puppeteer_installer.is_file():
            raise RuntimeError("Puppeteer 安装入口缺失，无法安装 Mermaid 所需浏览器")
        _run(
            "显式安装 Puppeteer Chrome（兼容 npm 脚本安全策略）",
            [node, str(puppeteer_installer)],
            cwd=TOOLS_DIR,
            env=node_env,
        )

    if not args.skip_browser:
        _run("安装 Playwright Chromium", [str(python), "-m", "playwright", "install", "chromium"])

    print("[bootstrap] 安装完成；未创建或修改 .env。")
    print(f"[bootstrap] Python: {python}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
