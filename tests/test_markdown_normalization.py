from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

from patent_agent.errors import MarkdownNormalizationError
from patent_agent.runner import (
    disclosure_missing_sections,
    normalize_disclosure_markdown,
    normalize_model_markdown_document,
)


ROOT = Path(__file__).resolve().parents[1]
LEGACY_DISCLOSURE = """# 技术交底书
## 发明名称
示例名称
## 技术领域
示例领域
## 背景技术
背景正文
## 要解决的技术问题
问题正文
## 技术方案
方案正文
## 有益效果
效果正文
## 具体实施方式
实施正文
"""


class LegacyMarkdownNormalizationTests(unittest.TestCase):
    """Read-compatibility helpers only; new Runs do not call this legacy path."""

    def test_document_without_fence_is_not_changed(self):
        text = "# 标题\n\n正文\n"
        result = normalize_model_markdown_document(text)
        self.assertEqual(result.status, "not_needed")
        self.assertEqual(result.text, text)
        self.assertFalse(result.content_changed)

    def test_balanced_outer_markdown_fence_keeps_existing_semantic_behavior(self):
        wrapped = f"```markdown\n{LEGACY_DISCLOSURE}```\n"
        result = normalize_model_markdown_document(wrapped)
        self.assertEqual(result.status, "not_needed")
        self.assertEqual(
            normalize_disclosure_markdown(result.text),
            LEGACY_DISCLOSURE.strip(),
        )

    def test_unclosed_allowed_outer_fences_are_removed(self):
        body = "# 标题\n\n正文\n"
        for fence in ("```markdown", "```md", "```"):
            with self.subTest(fence=fence):
                result = normalize_model_markdown_document(f"{fence}\n{body}")
                self.assertEqual(result.status, "normalized")
                self.assertEqual(result.text, body)

    def test_middle_unclosed_fence_is_ambiguous(self):
        with self.assertRaises(MarkdownNormalizationError) as caught:
            normalize_model_markdown_document(
                "# 标题\n\n正文\n\n```mermaid\ngraph TD\n"
            )
        self.assertEqual(caught.exception.fence_count, 1)
        self.assertEqual(caught.exception.first_fence_line, 5)

    def test_interleaved_fences_are_ambiguous(self):
        text = "```markdown\n# 标题\n```json\n{}\n```\n"
        with self.assertRaises(MarkdownNormalizationError) as caught:
            normalize_model_markdown_document(text)
        self.assertEqual(caught.exception.fence_count, 3)

    def test_normalization_changes_only_the_outer_fence_line(self):
        body = "\n# 标题\n\n公式 a = b，数字 123 保持不变。\n"
        raw = f"\n```markdown\n{body}"
        result = normalize_model_markdown_document(raw)
        self.assertEqual(result.text, f"\n{body}")
        self.assertEqual(
            result.raw_sha256,
            hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        )
        self.assertEqual(
            result.normalized_sha256,
            hashlib.sha256(result.text.encode("utf-8")).hexdigest(),
        )

    def test_sanitized_fixture_remains_readable(self):
        fixture = (
            ROOT
            / "tests/fixtures/markdown_normalization"
            / "allowed_outer_fence_sanitized.md"
        ).read_text(encoding="utf-8")
        result = normalize_model_markdown_document(fixture)
        missing, _empty = disclosure_missing_sections(result.text)
        self.assertEqual(result.status, "normalized")
        self.assertEqual(missing, [])
