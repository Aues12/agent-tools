"""Check read-only audits against native Word TOC fields."""

from pathlib import Path
import sys
import tempfile
import unittest
from xml.sax.saxutils import escape
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common import run_request
from manuscript_sources import W


def field_char(kind, attributes=""):
    return f'<w:r><w:fldChar w:fldCharType="{kind}" {attributes}/></w:r>'


def text(value):
    return f'<w:r><w:t xml:space="preserve">{escape(value)}</w:t></w:r>'


def heading(value, bookmark, level=1):
    return (
        f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/></w:pPr>'
        f'<w:bookmarkStart w:id="{bookmark}" w:name="_Toc{bookmark}"/>'
        f'{text(value)}<w:bookmarkEnd w:id="{bookmark}"/></w:p>'
    )


def row(value, bookmark):
    return f'<w:hyperlink w:anchor="_Toc{bookmark}">{text(value)}</w:hyperlink>'


class ToolTests(unittest.TestCase):
    def audit(self, body, **params):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "book.docx"
            document = (
                f'<w:document xmlns:w="{W[1:-1]}"><w:body>{body}</w:body></w:document>'
            )
            with ZipFile(source, "w") as archive:
                archive.writestr("word/document.xml", document)
            original = source.read_bytes()
            response = run_request(
                "index_audit",
                {"operation": "index_audit", "params": {"path": str(source), **params}},
            )
            self.assertEqual(source.read_bytes(), original)
            return response

    def test_multiline_word_field_follows_bookmarks_and_skips_nested_field_code(self):
        toc_start = (
            field_char("begin", 'w:dirty="true"')
            + "<w:r><w:instrText> TO</w:instrText></w:r>"
            + '<w:r><w:instrText>C \\o "1-2" </w:instrText></w:r>'
            + field_char("separate")
        )
        simple_page = (
            '<w:fldSimple w:instr="PAGEREF _Toc3">' + text("iv") + "</w:fldSimple>"
        )
        body = (
            "<w:sdt><w:sdtContent>"
            f"<w:p>{toc_start}{row('Repeated', 3)}<w:r><w:tab/></w:r>{simple_page}</w:p>"
            f"<w:p>{row('Repeated', 2)}</w:p>"
            f"<w:p>{row('Part', 1)}</w:p>"
            f"<w:p>{row('Repeated', 2)}</w:p>"
            f"<w:p>{row('Old title', 4)}</w:p>"
            f"<w:p>{row('Lost target', 99)}{field_char('end')}</w:p>"
            "</w:sdtContent></w:sdt>"
            + heading("Part", 1)
            + heading("Repeated", 2, level=2)
            + heading("Repeated", 3, level=2)
            + heading("Current title", 4, level=2)
        )
        response = self.audit(body, article_level=2)
        self.assertTrue(response["success"], response["message"])
        result = response["result"]
        self.assertEqual((result["covered_items"], result["total_items"]), (2, 3))
        self.assertEqual(result["entry_count"], 6)
        self.assertEqual(
            result["entries"],
            [
                {
                    "title": "Repeated",
                    "page_text": "iv",
                    "anchor": "_Toc3",
                    "paragraph": 1,
                },
                {
                    "title": "Repeated",
                    "page_text": None,
                    "anchor": "_Toc2",
                    "paragraph": 2,
                },
                {"title": "Part", "page_text": None, "anchor": "_Toc1", "paragraph": 3},
                {
                    "title": "Repeated",
                    "page_text": None,
                    "anchor": "_Toc2",
                    "paragraph": 4,
                },
                {
                    "title": "Old title",
                    "page_text": None,
                    "anchor": "_Toc4",
                    "paragraph": 5,
                },
                {
                    "title": "Lost target",
                    "page_text": None,
                    "anchor": "_Toc99",
                    "paragraph": 6,
                },
            ],
        )
        self.assertEqual(result["matched_entries"][0]["page_text"], "iv")
        self.assertIsNone(result["matched_entries"][1]["page_text"])
        self.assertEqual(result["other_heading_entries"][0]["title"], "Part")
        self.assertEqual(result["unlisted"][0]["title"], "Current title")
        self.assertEqual(
            [x["reason"] for x in result["unmatched_entries"]],
            ["title_mismatch", "missing_target"],
        )
        self.assertEqual(len(result["order_inversions"]), 1)
        self.assertEqual(len(result["duplicate_heading_paragraphs"]), 1)
        self.assertEqual(len(result["warnings"]), 1)

    def test_simple_toc_field_matches_a_unique_title_without_a_bookmark(self):
        body = f'<w:p><w:fldSimple w:instr="TOC">{text("One")}</w:fldSimple></w:p>'
        response = self.audit(body + heading("One", 1))
        self.assertTrue(response["success"], response["message"])
        self.assertEqual(response["result"]["coverage_percent"], 100)

    def test_custom_index_is_not_a_word_toc(self):
        body = (
            heading("Yazı Serileri Dizini", 1)
            + f"<w:p>{text('One')}<w:r><w:tab/></w:r>{text('1')}</w:p>"
        )
        response = self.audit(body)
        self.assertFalse(response["success"])
        self.assertIn("No automatic Word TOC", response["message"])

    def test_unavailable_toc_is_reported(self):
        empty = '<w:p><w:fldSimple w:instr="TOC"/></w:p>'
        multiple = (
            f'<w:p><w:fldSimple w:instr="TOC">{text("One")}</w:fldSimple></w:p>' * 2
        )
        incomplete = f"<w:p>{field_char('begin')}<w:r><w:instrText>TOC</w:instrText></w:r>{field_char('separate')}</w:p>"
        for body, message in [
            (empty, "no saved entries"),
            (multiple, "found multiple"),
            (incomplete, "incomplete"),
        ]:
            with self.subTest(message=message):
                response = self.audit(body)
                self.assertFalse(response["success"])
                self.assertIn(message, response["message"])

    def test_old_options_and_invalid_article_level_are_rejected(self):
        for params in ({"index_heading": "İçindekiler"}, {"article_level": True}):
            with self.subTest(params=params):
                self.assertFalse(self.audit("", **params)["success"])
