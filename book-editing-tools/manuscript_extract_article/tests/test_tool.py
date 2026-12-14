"""Verify TOC selection, read-only extraction, and error responses."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.sax.saxutils import escape
from zipfile import ZipFile

TOOL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL_DIR))
from tool import run
from manuscript_sources import W


def paragraph(value, *, style="", bookmark=None):
    properties = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    marker = (
        f'<w:bookmarkStart w:id="{bookmark}" w:name="_Toc{bookmark}"/>'
        if bookmark is not None
        else ""
    )
    return (
        f"<w:p>{properties}{marker}"
        f'<w:r><w:t xml:space="preserve">{escape(value)}</w:t></w:r></w:p>'
    )


def toc(title, bookmark=None):
    label = f"<w:r><w:t>{escape(title)}</w:t></w:r>"
    if bookmark is not None:
        label = f'<w:hyperlink w:anchor="_Toc{bookmark}">{label}</w:hyperlink>'
    return f'<w:p><w:fldSimple w:instr="TOC">{label}</w:fldSimple></w:p>'


class ExtractArticleTests(unittest.TestCase):
    def request(self, body, *, via_cli=False, **params):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "book.docx"
            with ZipFile(source, "w") as archive:
                archive.writestr(
                    "word/document.xml",
                    f'<w:document xmlns:w="{W[1:-1]}"><w:body>{body}</w:body></w:document>',
                )
            original = source.read_bytes()
            request = {
                "operation": "manuscript_extract_article",
                "params": {"path": str(source), "toc_paragraph": 1, **params},
            }
            if via_cli:
                process = subprocess.run(
                    [sys.executable, str(TOOL_DIR / "tool.py")],
                    input=json.dumps(request),
                    capture_output=True,
                    text=True,
                    check=True,
                )
                response = json.loads(process.stdout)
            else:
                response = run(request)
            self.assertEqual(source.read_bytes(), original)
            return response

    def test_toc_paragraph_resolves_to_bookmarked_heading(self):
        body = (
            paragraph("İçindekiler")
            + toc("Yazı", 2)
            + paragraph("Yazı", style="Heading1", bookmark=1)
            + paragraph("First article")
            + paragraph("Yazı", style="Heading1", bookmark=2)
            + paragraph("  Gövde  ")
            + paragraph("")
            + paragraph("Ara başlık", style="Heading2")
            + paragraph("Son paragraf")
            + paragraph("Next article", style="Heading1")
            + paragraph("Next body")
        )
        response = self.request(body, toc_paragraph=2, via_cli=True)
        self.assertTrue(response["success"], response["message"])
        self.assertEqual(response["result"], "  Gövde  \n\nAra başlık\nSon paragraf")

    def test_heading_two_body_stops_at_next_part(self):
        body = (
            toc("Article")
            + paragraph("Part", style="Heading1")
            + paragraph("Article", style="Heading2")
            + paragraph("Content")
            + paragraph("Next part", style="Heading1")
            + paragraph("Part introduction")
            + paragraph("Next article", style="Heading2")
        )
        response = self.request(body, article_level=2)
        self.assertTrue(response["success"], response["message"])
        self.assertEqual(response["result"], "Content")
        response = self.request(body)
        self.assertFalse(response["success"])
        self.assertIn("Expected Heading 1", response["message"])

    def test_document_end_and_empty_article(self):
        body = toc("Article") + paragraph("Article", style="Heading1")
        for text, expected in [
            ("", ""),
            (paragraph("Final paragraph"), "Final paragraph"),
        ]:
            with self.subTest(expected=expected):
                response = self.request(body + text)
                self.assertTrue(response["success"], response["message"])
                self.assertEqual(response["result"], expected)

    def test_unresolved_toc_targets(self):
        heading = paragraph("Article", style="Heading1")
        for body, message in [
            (toc("Article", 8) + heading, "missing_target"),
            (toc("Article") + heading * 2, "ambiguous"),
            (heading, "No automatic Word TOC"),
        ]:
            with self.subTest(message=message):
                response = self.request(body)
                self.assertFalse(response["success"])
                self.assertIsNone(response["result"])
                self.assertIn(message, response["error"]["message"])

    def test_invalid_toc_paragraph(self):
        body = toc("Article") + paragraph("Article", style="Heading1")
        for selection, message in [
            (True, "positive integer"),
            (0, "positive integer"),
            (2, "No TOC entry"),
        ]:
            with self.subTest(selection=selection):
                response = self.request(body, toc_paragraph=selection)
                self.assertFalse(response["success"])
                self.assertIn(message, response["message"])
