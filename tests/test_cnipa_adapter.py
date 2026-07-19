from __future__ import annotations

import unittest
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

from patent_agent.adapters.cnipa import CnipaAdapter, dedupe_records, normalize_hit
from patent_agent.config import CnipaConfig


class CnipaAdapterTests(unittest.TestCase):
    def _adapter(self, td: str) -> CnipaAdapter:
        tool = Path(td) / "cnipa.py"
        tool.write_text("# fixture", encoding="utf-8")
        return CnipaAdapter(CnipaConfig(tool, 7, 8, False, Path(td) / "fixture.json"))

    def test_normalizes_contract_and_deduplicates_publication_number(self):
        first = normalize_hit({"pub_number": "CN123A", "title": "甲", "link": "http://epub.cnipa.gov.cn/patent/CN123A"})
        duplicate = normalize_hit({"pub_number": "CN123A", "title": "重复"})
        second = normalize_hit({"pub_number": "CN456A", "title": "乙", "abstract": "摘要"})
        rows = dedupe_records([first, duplicate, second])
        self.assertEqual([r.publication_number for r in rows], ["CN123A", "CN456A"])
        self.assertIsNone(rows[0].application_number)
        self.assertEqual(rows[0].source_name, "CNIPA Patent Gazette")
        self.assertTrue(rows[0].retrieved_at.endswith("Z"))

    def test_success_zero_results_dedupe_and_null_fields(self):
        with tempfile.TemporaryDirectory() as td:
            adapter = self._adapter(td)
            hits = (
                'EPUB_HITS_JSON:[{"pub_number":"CN1A","title":"甲"},'
                '{"pub_number":"CN1A","title":"重复"},{"pub_number":"CN2A"}]\n'
            )
            with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, hits, "")):
                result = adapter.search("缓存 调度")
            self.assertEqual(result.status, "success")
            self.assertEqual(result.result_count, 2)
            self.assertIsNone(result.records[1].title)
            with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, "EPUB_HITS_JSON:[]\n", "")):
                zero = adapter.search("无结果")
            self.assertEqual(zero.status, "zero_results")
            self.assertEqual(zero.result_count, 0)

    def test_timeout_network_waf_tool_and_parse_errors_are_distinct(self):
        with tempfile.TemporaryDirectory() as td:
            adapter = self._adapter(td)
            with patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["x"], 7)):
                self.assertEqual(adapter.search("甲").status, "timeout")
            with patch("subprocess.run", side_effect=OSError("network")):
                self.assertEqual(adapter.search("甲").status, "transport_error")
            cases = [
                (subprocess.CompletedProcess([], 1, "", "ERROR: 验证码 WAF"), "waf_or_verification_error"),
                (subprocess.CompletedProcess([], 1, "", "ERROR: unexpected"), "tool_error"),
                (subprocess.CompletedProcess([], 0, "unexpected", ""), "parse_error"),
                (subprocess.CompletedProcess([], 0, "EPUB_HITS_JSON:not-json", ""), "parse_error"),
            ]
            for proc, expected in cases:
                with self.subTest(expected=expected), patch("subprocess.run", return_value=proc):
                    self.assertEqual(adapter.search("甲").status, expected)

    def test_retries_navigation_context_failure_once(self):
        with tempfile.TemporaryDirectory() as td:
            adapter = self._adapter(td)
            navigation = subprocess.CompletedProcess(
                [],
                1,
                "",
                "CNIPA_EPUB_ERROR: Execution context was destroyed, most likely because of a navigation",
            )
            success = subprocess.CompletedProcess(
                [],
                0,
                'EPUB_HITS_JSON:[{"pub_number":"CN1A","title":"甲"}]\n',
                "",
            )
            with patch(
                "subprocess.run",
                side_effect=[navigation, success],
            ) as run:
                result = adapter.search("缓存迁移")
            self.assertEqual(result.status, "success")
            self.assertEqual(result.result_count, 1)
            self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
