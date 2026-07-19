from __future__ import annotations

import io
import stat
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.build_delivery import (
    build_zip_from_tar,
    source_inventory,
    source_tar,
)


def _tar_fixture(name: str = "docs/效果说明.md") -> bytes:
    payload = "中文交付内容\n".encode()
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        info = tarfile.TarInfo(name)
        info.mode = 0o755
        info.size = len(payload)
        archive.addfile(info, io.BytesIO(payload))
    return stream.getvalue()


class BuildDeliveryTests(unittest.TestCase):
    def test_build_zip_preserves_utf8_name_content_and_mode(self):
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "delivery.zip"
            names = build_zip_from_tar(
                _tar_fixture(),
                output,
                prefix="agent-v1.0.1",
                epoch=1_700_000_000,
            )
            with zipfile.ZipFile(output) as archive:
                name = "agent-v1.0.1/docs/效果说明.md"
                info = archive.getinfo(name)
                self.assertEqual(archive.read(name).decode(), "中文交付内容\n")
                self.assertTrue(info.flag_bits & 0x800)
                self.assertEqual((info.external_attr >> 16) & 0o777, 0o755)
                self.assertIsNone(archive.testzip())
        self.assertEqual(names, ["agent-v1.0.1/docs/效果说明.md"])

    def test_build_zip_rejects_parent_path(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                build_zip_from_tar(
                    _tar_fixture("../escape.txt"),
                    Path(td) / "delivery.zip",
                    prefix="agent-v1.0.1",
                    epoch=1_700_000_000,
                )

    def test_source_inventory_and_tar_exclude_runtime_and_secret_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "scripts").mkdir()
            (root / "scripts" / "run.sh").write_text(
                "#!/bin/sh\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("ok\n", encoding="utf-8")
            (root / ".env.example").write_text("KEY=<example>\n", encoding="utf-8")
            (root / ".env").write_text("KEY=secret\n", encoding="utf-8")
            (root / "runs").mkdir()
            (root / "runs" / "state.json").write_text("{}", encoding="utf-8")
            (root / "package.egg-info").mkdir()
            (root / "package.egg-info" / "PKG-INFO").write_text(
                "metadata",
                encoding="utf-8",
            )

            names = {
                path.relative_to(root).as_posix()
                for path in source_inventory(root)
            }
            self.assertEqual(
                names,
                {".env.example", "README.md", "scripts/run.sh"},
            )

            payload = source_tar(root, epoch=1_700_000_000)
            with tarfile.open(fileobj=io.BytesIO(payload), mode="r:") as archive:
                tar_names = set(archive.getnames())
                mode = archive.getmember("scripts/run.sh").mode
            self.assertEqual(tar_names, names)
            self.assertEqual(mode, 0o755)


if __name__ == "__main__":
    unittest.main()
