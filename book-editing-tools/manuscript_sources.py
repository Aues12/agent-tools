"""Read manuscript structure and saved Word fields from source files.

DOCX readers extract paragraphs, styles, and field results from WordprocessingML
inside the ZIP package. Markdown readers supply text and article metadata.
The records support inventory and audits without running Word or paginating it.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
from typing import Any
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
DATE_LINE = re.compile(
    r"^\s*(\d{1,2})[./-](\d{1,2})[./-](\d{4})(?:\s*\[(yaklaşık tarih|y\.t\.)\])?\s*$",
    re.I,
)
ISO_DATE = re.compile(r"^\s*(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$", re.I)


def normalize(value: str) -> str:
    """Build a title key by folding case, accents, and Turkish dotless i.

    Apply Unicode compatibility decomposition and keep only alphanumeric
    characters, which also removes spaces and punctuation.
    """
    folded = unicodedata.normalize("NFKD", value).casefold().replace("ı", "i")
    return "".join(c for c in folded if c.isalnum())


def _title_variants(value: str) -> set[str]:
    """Strip a numbered series prefix and include an alias without the subtitle."""
    base = re.sub(r"^\s*\d+\.\s*İlke\s*[—–:-]\s*", "", value, flags=re.I)
    without_subtitle = re.sub(r"\s*\[[^]]+\]\s*$", "", base)
    return {normalize(base), normalize(without_subtitle)}


def require_path(value: str, *, directory: bool = False) -> Path:
    """Resolve a non-blank path string and require an existing file or directory.

    Expand `~` before resolving the path. Set `directory` to require a
    directory. Raise `ValueError` for invalid input or the wrong path kind.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A non-empty path is required")
    path = Path(value).expanduser().resolve()
    if directory and not path.is_dir():
        raise ValueError(f"Not a directory: {path}")
    if not directory and not path.is_file():
        raise ValueError(f"Not a file: {path}")
    return path


def _paragraph_text(paragraph: ET.Element) -> str:
    """Extract DOCX text, preserving tab and line-break markers."""
    parts = []
    for branch in paragraph:
        if branch.tag == W + "pPr":
            continue
        for child in branch.iter():
            if child.tag == W + "t":
                parts.append(child.text or "")
            elif child.tag == W + "tab":
                parts.append("\t")
            elif child.tag == W + "br":
                parts.append("\n")
    return "".join(parts)


def _style_names(archive: zipfile.ZipFile) -> dict[str, str]:
    """Map DOCX style IDs to names, if the styles part exists."""
    if "word/styles.xml" not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read("word/styles.xml"))
    result = {}
    for style in root.iter(W + "style"):
        name = style.find(W + "name")
        if name is not None:
            result[style.get(W + "styleId", "")] = name.get(W + "val", "")
    return result


def _paragraph_record(element: ET.Element, index: int, names: dict[str, str]) -> dict:
    """Extract paragraph text and resolve the style ID for heading recognition."""
    properties = element.find(W + "pPr")
    style = properties.find(W + "pStyle") if properties is not None else None
    outline = properties.find(W + "outlineLvl") if properties is not None else None
    style_id = style.get(W + "val", "") if style is not None else ""
    return {
        "index": index,
        "text": _paragraph_text(element),
        "style_id": style_id,
        "style_name": names.get(style_id, style_id),
        "outline_level": outline.get(W + "val") if outline is not None else None,
    }


def read_docx(path: str | Path) -> dict:
    """Read paragraph, style, and media information from a DOCX package.

    Paragraph records follow body XML order, include table paragraphs, and
    use one-based indexes. The result also contains package media paths,
    inline and floating image counts, and the default language if present.

    Raises:
        ValueError: The path is invalid or the DOCX package cannot be parsed.
    """
    path = require_path(str(path))
    if path.suffix.lower() != ".docx":
        raise ValueError(f"Expected .docx: {path}")
    try:
        with zipfile.ZipFile(path) as archive:
            root = ET.fromstring(archive.read("word/document.xml"))
            names = _style_names(archive)
            body = root.find(W + "body")
            if body is None:
                raise ValueError("DOCX has no document body")
            # Table paragraphs are included in document order, which also keeps
            # captions and index entries visible to audits.
            paragraphs = [
                _paragraph_record(element, index, names)
                for index, element in enumerate(body.iter(W + "p"), 1)
            ]
            media = sorted(
                n
                for n in archive.namelist()
                if n.startswith("word/media/") and not n.endswith("/")
            )
            anchors = sum(1 for _ in root.iter(WP + "anchor"))
            inline = sum(1 for _ in root.iter(WP + "inline"))
            language = None
            if "word/styles.xml" in archive.namelist():
                styles = ET.fromstring(archive.read("word/styles.xml"))
                default = styles.find(
                    "./"
                    + W
                    + "docDefaults/"
                    + W
                    + "rPrDefault/"
                    + W
                    + "rPr/"
                    + W
                    + "lang"
                )
                if default is not None:
                    language = default.get(W + "val")
            return {
                "path": str(path),
                "paragraphs": paragraphs,
                "media": media,
                "floating_images": anchors,
                "inline_images": inline,
                "default_language": language,
            }
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ValueError(f"Invalid DOCX: {path}: {exc}") from exc


@dataclass
class _WordField:
    """Track an open Word field from its instruction to its saved result.

    Several instruction runs may contribute to one field. After its separator,
    visible content is part of the saved result. A TOC field also accumulates
    parsed entries until its end marker.
    """

    instruction: str = ""
    in_result: bool = False
    dirty: bool = False
    entries: list[dict] = field(default_factory=list)

    @property
    def is_toc(self) -> bool:
        """Identify a TOC by its field instruction."""
        return self.instruction.strip().upper().split(maxsplit=1)[:1] == ["TOC"]


def _toc_events(element: ET.Element) -> Iterator[tuple[str | None, Any]]:
    """Yield field boundaries, instruction fragments, text, and bookmark anchors.

    Emit begin, instruction, separator, and end events for a simple field so
    the reader can handle both Word field forms with the same stack. Boundary
    events can carry an XML element. Text and anchor events carry strings or
    an absent anchor value.
    """
    for node in element:
        kind = node.tag.removeprefix(W)
        if kind in {"pPr", "rPr", "p"}:
            continue
        if kind == "fldSimple":
            yield "begin", node
            yield "instruction", node.get(W + "instr", "")
            yield "separate", None
            yield from _toc_events(node)
            yield "end", None
        elif kind == "fldChar":
            yield node.get(W + "fldCharType"), node
        elif kind == "instrText":
            yield "instruction", node.text or ""
        elif kind in {"t", "tab", "br", "cr"}:
            yield (
                "text",
                {"tab": "\t", "br": "\n", "cr": "\n"}.get(kind, node.text or ""),
            )
        elif kind == "hyperlink":
            yield "anchor", node.get(W + "anchor")
            yield from _toc_events(node)
        else:
            yield from _toc_events(node)


def _word_toc(
    body: ET.Element, names: dict[str, str]
) -> tuple[list[_WordField], list[dict]]:
    """Collect completed TOC fields and eligible heading targets in body order.

    Exclude paragraphs belonging to the TOC from the source headings so
    cached entries cannot count as their own targets.
    """
    # Word can open a TOC in one paragraph and close it several paragraphs
    # later. Keep the stack across paragraphs so nested page-reference fields
    # can close without ending the outer TOC.
    fields: list[_WordField] = []
    tables: list[_WordField] = []
    headings = []
    for index, paragraph in enumerate(body.iter(W + "p"), 1):
        table = next((item for item in reversed(fields) if item.is_toc), None)
        in_toc = table is not None
        pieces = []
        anchor = None
        for event, value in _toc_events(paragraph):
            if event == "begin":
                fields.append(
                    _WordField(dirty=value.get(W + "dirty") in {"1", "true", "on"})
                )
            elif fields and event == "instruction":
                fields[-1].instruction += value
            elif fields and event == "separate":
                fields[-1].in_result = True
                if fields[-1].is_toc:
                    table = fields[-1]
                    in_toc = True
            elif fields and event == "end":
                closed = fields.pop()
                if closed.is_toc:
                    closed.in_result = False
                    tables.append(closed)
                    in_toc = True
            elif table is not None and table.in_result and fields[-1].in_result:
                if event == "anchor" and value:
                    anchor = value
                elif event == "text":
                    pieces.append(value)
        if table is not None and (cached := "".join(pieces).strip()):
            title, separator, page = cached.rpartition("\t")
            table.entries.append(
                {
                    "title": title.strip() if separator else cached,
                    "page_text": page.strip() if separator else None,
                    "anchor": anchor,
                    "paragraph": index,
                }
            )
        if not in_toc:
            record = _paragraph_record(paragraph, index, names)
            level = _heading_level(record)
            if level is not None and record["text"].strip():
                headings.append(
                    {
                        "title": record["text"].strip(),
                        "paragraph": index,
                        "heading_level": level,
                        "bookmarks": [
                            node.get(W + "name")
                            for node in paragraph.iter(W + "bookmarkStart")
                        ],
                    }
                )
    if any(item.is_toc for item in fields):
        raise ValueError("Word TOC field is incomplete")
    return tables, headings


def read_word_toc(path: str) -> dict:
    """Read one saved automatic Word TOC and its document heading targets.

    Args:
        path: Source DOCX path.

    Returns:
        A mapping with the resolved `path`, saved `entries`, Word's update
        flag (`dirty`), and source `headings`. Entries carry the saved title,
        page label, bookmark anchor, and 1-based DOCX paragraph index.

    Raises:
        ValueError: The package is invalid or a single populated TOC is unavailable.
    """
    source = require_path(path)
    if source.suffix.lower() != ".docx":
        raise ValueError(f"Expected .docx: {source}")
    try:
        with zipfile.ZipFile(source) as archive:
            body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")
            if body is None:
                raise ValueError("DOCX has no document body")
            tables, headings = _word_toc(body, _style_names(archive))
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ValueError(f"Invalid DOCX: {source}: {exc}") from exc
    if not tables:
        raise ValueError("No automatic Word TOC field found in the document body")
    if len(tables) != 1:
        raise ValueError("Expected one automatic Word TOC field; found multiple")
    if not tables[0].entries:
        raise ValueError("Word TOC has no saved entries; update and save it in Word")
    return {
        "path": str(source),
        "entries": tables[0].entries,
        "dirty": tables[0].dirty,
        "headings": headings,
    }


def _is_heading_one(paragraph: dict) -> bool:
    """Return whether a DOCX paragraph record resolves to heading level 1."""
    return _heading_level(paragraph) == 1


def _heading_level(paragraph: dict) -> int | None:
    """Recognize levels 1–3 from English or Turkish styles, then outline level."""
    style = normalize(paragraph["style_name"])
    for level in (1, 2, 3):
        if style in {f"heading{level}", f"baslik{level}"}:
            return level
    outline = paragraph["outline_level"]
    if outline in {"0", "1", "2"}:
        return int(outline) + 1
    return None


def _heading_section_end(
    paragraphs: list[dict], start: int, level: int, limit: int
) -> int:
    """Find the first peer or parent heading, or return the exclusive limit."""
    return next(
        (
            i
            for i in range(start + 1, limit)
            if (heading_level := _heading_level(paragraphs[i])) is not None
            and heading_level <= level
        ),
        limit,
    )


def read_docx_article(path: str, heading_paragraph: int, article_level: int) -> str:
    """Read the paragraphs below a resolved 1-based DOCX article heading.

    Join the body paragraphs with newlines, keeping blank paragraphs and
    subordinate headings. Raise ValueError if the heading is unavailable.
    """
    paragraphs = read_docx(path)["paragraphs"]
    start = heading_paragraph - 1
    if (
        not 0 <= start < len(paragraphs)
        or _heading_level(paragraphs[start]) != article_level
    ):
        raise ValueError(f"Article heading not found at paragraph {heading_paragraph}")
    stop = _heading_section_end(paragraphs, start, article_level, len(paragraphs))
    return "\n".join(p["text"] for p in paragraphs[start + 1 : stop])


def _date_details(text: str) -> tuple[str | None, str | None]:
    """Parse a calendar date and its precision, or return two `None` values."""
    match = ISO_DATE.match(text)
    if match:
        y, m, d = map(int, match.groups())
        status = "exact"
    else:
        match = DATE_LINE.match(text)
        if not match:
            return None, None
        d, m, y = map(int, match.groups()[:3])
        status = "approximate" if match.group(4) else "exact"
    try:
        return date(y, m, d).isoformat(), status
    except ValueError:
        return None, None


def _date_from_text(text: str) -> str | None:
    """Return the recognized date as an ISO string, or None if absent."""
    return _date_details(text)[0]


def _item(
    title: str,
    source: str,
    ordinal: int,
    paragraph: int | None,
    body: list[str],
    when: str | None,
    *,
    date_status: str | None = None,
    part: str | None = None,
    heading_level: int | None = None,
) -> dict:
    """Build an article record and hash its stripped, non-blank body lines."""
    content = "\n".join(s.strip() for s in body if s.strip())
    return {
        "id": f"{source}#{ordinal}",
        "title": title.strip(),
        "date": when,
        "date_status": date_status,
        "part": part,
        "heading_level": heading_level,
        "source": source,
        "ordinal": ordinal,
        "paragraph": paragraph,
        "body_sha256": sha256(content.encode("utf-8")).hexdigest(),
        "body_characters": len(content),
    }


def _docx_items(path: Path, *, article_level: int = 1) -> tuple[list[dict], list[str]]:
    """Collect heading-delimited articles, stopping at a recognized index.

    Use the last standalone date in each article and warn when the article
    contains multiple distinct dates.
    """
    doc = read_docx(path)
    paragraphs = doc["paragraphs"]
    boundary = next(
        (
            i
            for i, p in enumerate(paragraphs)
            if normalize(p["text"]) == normalize("Yazı Serileri Dizini")
        ),
        len(paragraphs),
    )
    heads = [
        i
        for i, p in enumerate(paragraphs[:boundary])
        if _heading_level(p) == article_level
    ]
    warnings = []
    if not heads:
        warnings.append(
            f"No Heading {article_level} paragraphs found; check the DOCX heading styles"
        )
    items = []
    for n, start in enumerate(heads):
        stop = _heading_section_end(paragraphs, start, article_level, boundary)
        section = paragraphs[start + 1 : stop]
        dates = [_date_details(p["text"]) for p in section if p["text"].strip()]
        dates = [x for x in dates if x[0]]
        if len({x[0] for x in dates}) > 1:
            warnings.append(
                f"Multiple standalone dates under heading {n + 1}: {paragraphs[start]['text']}"
            )
        body = [p["text"] for p in section]
        part = (
            next(
                (
                    p["text"].strip()
                    for p in reversed(paragraphs[:start])
                    if _heading_level(p) == article_level - 1
                ),
                None,
            )
            if article_level > 1
            else None
        )
        items.append(
            _item(
                paragraphs[start]["text"],
                str(path),
                n + 1,
                paragraphs[start]["index"],
                body,
                dates[-1][0] if dates else None,
                date_status=dates[-1][1] if dates else None,
                part=part,
                heading_level=article_level,
            )
        )
    return items, warnings


def _frontmatter(text: str) -> dict[str, str]:
    """Extract simple single-line key-value metadata after an opening `---`."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    result = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        match = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if match:
            result[match.group(1)] = match.group(2).strip().strip("'\"")
    return result


def _markdown_item(path: Path, ordinal: int) -> tuple[dict, list[str]]:
    """Build one record from a Markdown file and warn about filename titles.

    Prefer the frontmatter title over a level-one heading or the filename.
    If the metadata date is absent or invalid, look in the last 12 lines.
    """
    text = path.read_text(encoding="utf-8-sig")
    meta = _frontmatter(text)
    heading = next(
        (
            m.group(1).strip()
            for line in text.splitlines()
            if (m := re.match(r"^#\s+(.+)$", line))
        ),
        None,
    )
    title = meta.get("title") or heading or path.stem
    date_value = _date_from_text(meta.get("date", ""))
    if not date_value:
        date_value = next(
            (x for line in text.splitlines()[-12:] if (x := _date_from_text(line))),
            None,
        )
    warnings = [] if meta.get("title") or heading else [f"Title from filename: {path}"]
    return _item(
        title,
        str(path),
        ordinal,
        1 if heading else None,
        text.splitlines(),
        date_value,
        date_status="exact" if date_value else None,
    ), warnings
