from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docx import Document
from docx.oxml.ns import qn
from PIL import Image, ImageDraw

from patent_agent.docx_qa import (
    _has_cjk_font_evidence,
    _page_metrics,
    _sha256,
    _validate_review,
    run_docx_qa,
)
from patent_agent.errors import ParseError
from patent_agent.exporter import (
    apply_standard_business_brief,
    resolve_docx_font,
)


class DocxQaTests(unittest.TestCase):
    def test_page_metrics_distinguish_blank_content_and_edge_overflow(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            blank = root / "blank.png"
            centered = root / "centered.png"
            edge = root / "edge.png"
            Image.new("RGB", (400, 500), "white").save(blank)

            centered_image = Image.new("RGB", (400, 500), "white")
            ImageDraw.Draw(centered_image).rectangle(
                (100, 100, 300, 300),
                fill="black",
            )
            centered_image.save(centered)

            edge_image = Image.new("RGB", (400, 500), "white")
            ImageDraw.Draw(edge_image).rectangle(
                (0, 100, 200, 300),
                fill="black",
            )
            edge_image.save(edge)

            self.assertTrue(_page_metrics(blank)["blank"])
            self.assertFalse(_page_metrics(centered)["blank"])
            self.assertFalse(
                _page_metrics(centered)["touches_page_edge"]
            )
            self.assertTrue(_page_metrics(edge)["touches_page_edge"])

    def test_cjk_font_evidence_rejects_latin_only_substitution(self):
        self.assertFalse(
            _has_cjk_font_evidence(
                ["BAAAAA+LinuxLibertineG", "CAAAAA+LiberationSerif"]
            )
        )
        self.assertTrue(
            _has_cjk_font_evidence(
                ["BAAAAA+HiraginoSans-W7", "CAAAAA+ArialUnicodeMS"]
            )
        )

    def test_visual_review_requires_hash_and_every_page(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            docx = root / "sample.docx"
            Document().save(docx)
            review = root / "review.json"
            payload = {
                "schema_version": "docx_visual_review_v1",
                "reviewer_type": "gpt_visual",
                "docx_sha256": _sha256(docx),
                "overall_verdict": "pass",
                "pages": [
                    {
                        "page_number": 1,
                        "verdict": "pass",
                        "issues": [],
                    },
                    {
                        "page_number": 2,
                        "verdict": "pass",
                        "issues": [],
                    },
                ],
                "notes": "逐页检查完成",
            }
            review.write_text(
                json.dumps(payload, ensure_ascii=False),
                encoding="utf-8",
            )
            validated = _validate_review(
                review,
                docx_sha256=_sha256(docx),
                page_count=2,
            )
            self.assertEqual(validated["overall_verdict"], "pass")

            payload["pages"].pop()
            review.write_text(
                json.dumps(payload, ensure_ascii=False),
                encoding="utf-8",
            )
            with self.assertRaises(ParseError):
                _validate_review(
                    review,
                    docx_sha256=_sha256(docx),
                    page_count=2,
                )

    def test_font_resolution_uses_installed_macos_fallback(self):
        def available(name: str):
            return (name == "PingFang SC", "fixture")

        with patch(
            "patent_agent.exporter.font_available",
            side_effect=available,
        ), patch("patent_agent.exporter.sys.platform", "darwin"):
            resolution = resolve_docx_font("Noto Sans CJK SC")
        self.assertEqual(resolution.effective_font, "PingFang SC")
        self.assertFalse(resolution.configured_font_available)
        self.assertTrue(resolution.fallback_used)

    def test_qa_output_must_stay_in_ignored_output_root(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            docx = root / "sample.docx"
            Document().save(docx)
            with self.assertRaises(ParseError):
                run_docx_qa(
                    docx,
                    output_dir=root / "tracked",
                    allowed_output_root=root / "outputs",
                )

    def test_business_brief_keeps_headings_and_table_rows_together(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(
            "os.environ",
            {"PATENT_AGENT_DOCX_FONT": "Fixture CJK"},
            clear=False,
        ), patch(
            "patent_agent.exporter.font_available",
            return_value=(True, "fixture"),
        ):
            path = Path(td) / "sample.docx"
            document = Document()
            document.add_heading("标题", level=1)
            table = document.add_table(rows=2, cols=2)
            table.cell(0, 0).text = "表头"
            table.cell(1, 0).text = "内容"
            document.save(path)
            apply_standard_business_brief(path)

            rendered = Document(path)
            heading = rendered.paragraphs[0]
            self.assertTrue(heading.paragraph_format.keep_with_next)
            self.assertTrue(heading.paragraph_format.keep_together)
            for row in rendered.tables[0].rows:
                self.assertIsNotNone(
                    row._tr.get_or_add_trPr().find(qn("w:cantSplit"))
                )
            self.assertIsNotNone(
                rendered.tables[0]
                .rows[0]
                ._tr.get_or_add_trPr()
                .find(qn("w:tblHeader"))
            )


if __name__ == "__main__":
    unittest.main()
