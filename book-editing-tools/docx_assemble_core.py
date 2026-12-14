"""Apply a validated chapter plan to a new DOCX.

Preflight locates the article blocks before rearrangement. Assembly moves
whole XML elements to preserve their content and verifies a temporary copy
before publishing the destination.
"""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

from chapter_plan_core import validate_plan
from common import inventory, normalize, require_path


def assemble(
    path: str,
    parts: list[dict] | None = None,
    *,
    articles: list[int | str] | None = None,
    output_path: str | None = None,
    expected_preview_sha256: str | None = None,
    article_level: int = 1,
    dry_run: bool = True,
    toc_mode: str = "static_unpaged",
    contents_title: str = "Contents",
) -> dict:
    """Preview or create a new DOCX after validating the source and plan.

    Assembly requires a source with a single final section. Writing requires
    a preview digest for the same source, resolved plan, destination, and
    options. Before publishing the new file, compare article titles and body
    text digests against the source. The resulting layout needs visual review.

    Args:
        path: Source DOCX to read.
        parts: Ordered titled groups with article references. Provide either
            `parts` or `articles`.
        articles: Ordered article references for a flat plan.
        output_path: New `.docx` path in an existing directory. Required when
            writing and needed in the preview to obtain a matching digest.
        expected_preview_sha256: Digest from the preview, required for writing.
        article_level: Source heading level that starts each article (1 or 2).
        dry_run: Validate and return preview metadata without writing a file.
        toc_mode: Insert a static, unpaged contents list with `static_unpaged`
            or omit it with `none`.
        contents_title: Non-blank title for the static contents list.

    Returns:
        Preview digest, article and part counts, layout, paths, and warnings.
        A write result also includes the output SHA-256.

    Raises:
        ValueError: The plan, options, source structure, or destination fails
            validation, the preview digest differs, or output verification fails.
    """
    if not isinstance(dry_run, bool):
        raise ValueError("dry_run must be a boolean")
    if toc_mode not in {"none", "static_unpaged"}:
        raise ValueError("toc_mode must be none or static_unpaged")
    if not isinstance(contents_title, str) or not contents_title.strip():
        raise ValueError("contents_title must be non-empty text")
    plan = validate_plan(path, parts, articles=articles, article_level=article_level)
    if not plan["valid"]:
        raise ValueError(f"Invalid chapter plan: {plan['errors']}")
    if article_level not in (1, 2):
        raise ValueError("article_level must be 1 or 2")
    source = require_path(path)
    if source.suffix.lower() != ".docx":
        raise ValueError("docx_assemble requires a DOCX source")
    destination = _destination(source, output_path)
    doc, groups, old_part_heads, toc_blocks, source_items = _preflight_document(
        source, plan, article_level
    )
    preview_sha256 = _preview_digest(
        plan, destination, toc_mode, contents_title.strip()
    )
    preflight_warnings = ["Source automatic TOC will be replaced"] if toc_blocks else []
    if dry_run:
        return {
            "dry_run": True,
            "source": str(source),
            "source_sha256": plan["source_sha256"],
            "preview_sha256": preview_sha256,
            "output_path": str(destination) if destination else None,
            "layout": plan["layout"],
            "article_count": plan["planned_count"],
            "part_count": len(plan["parts"]),
            "toc_mode": toc_mode,
            "warnings": plan["warnings"] + preflight_warnings,
        }
    if destination is None:
        raise ValueError("output_path is required when dry_run is false")
    if expected_preview_sha256 != preview_sha256:
        raise ValueError(
            "expected_preview_sha256 does not match source, plan, destination, or options; rerun dry-run"
        )

    target_article_level = _apply_plan(
        doc,
        groups,
        old_part_heads,
        toc_blocks,
        plan,
        article_level,
        toc_mode,
        contents_title.strip(),
    )
    article_count, output_sha256 = _write_verified(
        doc, destination, source_items, plan, target_article_level
    )
    return {
        "dry_run": False,
        "source": str(source),
        "source_sha256": plan["source_sha256"],
        "preview_sha256": preview_sha256,
        "layout": plan["layout"],
        "output_path": str(destination),
        "output_sha256": output_sha256,
        "article_count": article_count,
        "part_count": len(plan["parts"]),
        "toc_mode": toc_mode,
        "warnings": plan["warnings"]
        + (["Replaced source automatic TOC"] if toc_blocks else [])
        + ["Render the DOCX for visual and pagination review"],
    }


def _destination(source: Path, output_path: str | None) -> Path | None:
    """Resolve an optional destination and require a new DOCX path."""
    if output_path is None:
        return None
    destination = Path(output_path).expanduser().resolve()
    if destination.suffix.lower() != ".docx":
        raise ValueError("output_path must end in .docx")
    if destination == source:
        raise ValueError("output_path must differ from source")
    if not destination.parent.is_dir():
        raise ValueError("output parent directory does not exist")
    if destination.exists():
        raise ValueError("output_path already exists; overwriting is not supported")
    return destination


def _preflight_document(source: Path, plan: dict, article_level: int):
    """Locate article blocks and check that the source can be rearranged.

    Compare article headings against the inventory and verify that the
    source digest still matches the validated plan before assembly starts.

    Args:
        source: Path to the source DOCX.
        plan: Validated plan containing the source count and digest.
        article_level: Word heading level that identifies source articles.

    Returns:
        A tuple containing the loaded document, article XML blocks in source
        order, existing part heading elements, automatic TOC elements, and
        source inventory items.

    Raises:
        ValueError: python-docx is unavailable, the document structure is
            unsupported, or the headings or source digest fail verification.
    """
    try:
        from docx import Document
        from docx.oxml.ns import qn
        from docx.text.paragraph import Paragraph
    except ImportError as exc:
        raise ValueError(
            "python-docx is required; install the book-editing extra"
        ) from exc
    doc = Document(source)
    body = doc.element.body
    paragraph_tag = qn("w:p")
    section_tag = qn("w:sectPr")
    sections = [element for element in body if element.tag == section_tag]
    if len(doc.sections) != 1 or len(sections) != 1 or body[-1] is not sections[0]:
        raise ValueError("Only a single final DOCX section is supported")

    groups, current, old_part_heads = [], None, []
    for element in list(body):
        if element.tag == section_tag:
            continue
        if element.tag == paragraph_tag:
            paragraph = Paragraph(element, doc._body)
            level = _paragraph_heading_level(paragraph)
            if article_level == 2 and level == 1:
                old_part_heads.append(element)
                current = None
                continue
            if level == article_level:
                current = []
                groups.append(current)
        if current is not None:
            current.append(element)
    if len(groups) != plan["source_count"]:
        raise ValueError("DOCX article headings do not match the validated inventory")
    preface = list(body)[: list(body).index(groups[0][0])] if groups else []
    if groups:
        for element in preface:
            if element.tag == paragraph_tag and normalize(
                Paragraph(element, doc._body).text
            ) in {"contents", "tableofcontents", "icindekiler", "icindekilertablosu"}:
                raise ValueError(
                    "Existing contents list requires manual review before assembly"
                )
    toc_blocks = [
        element
        for element in body
        if element.tag == qn("w:sdt")
        and any("TOC " in (node.text or "") for node in element.iter(qn("w:instrText")))
    ]
    if any(element not in preface for element in toc_blocks):
        raise ValueError(
            "Automatic table of contents outside the preface requires manual review"
        )
    if len(toc_blocks) > 1:
        raise ValueError("Multiple automatic tables of contents require manual review")
    source_items = inventory(str(source), article_level=article_level)["items"]
    for item, group in zip(source_items, groups):
        if Paragraph(group[0], doc._body).text != item["title"]:
            raise ValueError(f"DOCX article order changed near {item['title']}")
    if sha256(source.read_bytes()).hexdigest() != plan["source_sha256"]:
        raise ValueError("Source changed during preflight; rerun preview")
    return doc, groups, old_part_heads, toc_blocks, source_items


def _apply_plan(
    doc,
    groups,
    old_part_heads,
    toc_blocks,
    plan: dict,
    article_level: int,
    toc_mode: str,
    contents_title: str,
) -> int:
    """Rewrite heading styles and move whole article XML blocks into plan order."""
    from docx.enum.style import WD_STYLE_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor
    from docx.text.paragraph import Paragraph

    body = doc.element.body
    paragraph_tag = qn("w:p")
    _ensure_heading_styles(doc, WD_STYLE_TYPE, Pt, RGBColor)
    target_article_level = 2 if plan["layout"] == "parts" else 1
    for group in groups:
        Paragraph(group[0], doc._body).style = doc.styles[
            f"Heading {target_article_level}"
        ]
        for element in group[1:]:
            if element.tag == paragraph_tag:
                paragraph = Paragraph(element, doc._body)
                if _paragraph_heading_level(paragraph) == article_level + 1:
                    paragraph.style = doc.styles[f"Heading {target_article_level + 1}"]
    for group in groups:
        for element in group:
            body.remove(element)
    for element in old_part_heads:
        if element.getparent() is body:
            body.remove(element)
    for element in toc_blocks:
        body.remove(element)
    if toc_mode == "static_unpaged":
        _add_contents(
            doc,
            body,
            plan,
            contents_title,
            OxmlElement,
            Paragraph,
            WD_STYLE_TYPE,
            Pt,
            RGBColor,
        )

    insertion = len(body) - 1
    if plan["layout"] == "parts":
        for part in plan["parts"]:
            element = OxmlElement("w:p")
            paragraph = Paragraph(element, doc._body)
            paragraph.style = doc.styles["Heading 1"]
            paragraph.add_run(part["title"])
            paragraph.paragraph_format.page_break_before = True
            paragraph.paragraph_format.keep_with_next = True
            body.insert(insertion, element)
            insertion += 1
            for article in part["articles"]:
                for element in groups[article["ordinal"] - 1]:
                    body.insert(insertion, element)
                    insertion += 1
    else:
        for article in plan["articles"]:
            for element in groups[article["ordinal"] - 1]:
                body.insert(insertion, element)
                insertion += 1
    if (
        body[-2].tag == paragraph_tag
        and not Paragraph(body[-2], doc._body).text.strip()
    ):
        body.remove(body[-2])
    return target_article_level


def _write_verified(
    doc,
    destination: Path,
    source_items: list[dict],
    plan: dict,
    target_article_level: int,
) -> tuple[int, str]:
    """Verify a saved temporary DOCX before publishing it.

    Rebuild the inventory at the target heading level and compare titles and
    body digests in plan order. Create a hard link from the verified file in
    the destination directory so publication fails if the destination exists.
    """
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".docx-assemble-",
            suffix=".docx",
            dir=destination.parent,
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
        doc.save(temporary)
        after = inventory(str(temporary), article_level=target_article_level)["items"]
        expected = [
            source_items[article["ordinal"] - 1] for article in plan["articles"]
        ]
        if len(after) != len(expected) or any(
            actual["title"] != original["title"]
            or actual["body_sha256"] != original["body_sha256"]
            for actual, original in zip(after, expected)
        ):
            raise ValueError("Output verification failed: an article body changed")
        os.link(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return len(after), sha256(destination.read_bytes()).hexdigest()


def _preview_digest(
    plan: dict, destination: Path | None, toc_mode: str, contents_title: str
) -> str:
    """Hash the resolved plan, source digest, destination, and contents options."""
    subject = {
        "source_sha256": plan["source_sha256"],
        "layout": plan["layout"],
        "parts": [
            {
                "title": part["title"],
                "ordinals": [article["ordinal"] for article in part["articles"]],
            }
            for part in plan["parts"]
        ],
        "articles": [article["ordinal"] for article in plan["articles"]],
        "article_level": plan["article_level"],
        "output_path": str(destination) if destination else None,
        "toc_mode": toc_mode,
        "contents_title": contents_title,
    }
    canonical = json.dumps(
        subject, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return sha256(canonical.encode("utf-8")).hexdigest()


def _paragraph_heading_level(paragraph) -> int | None:
    """Recognize English and Turkish heading style names for levels 1–3."""
    name = paragraph.style.name.lower().replace(" ", "")
    for level in (1, 2, 3):
        if name in {f"heading{level}", f"başlık{level}"}:
            return level
    return None


def _ensure_heading_styles(doc, style_type, pt, rgb):
    """Apply assembly typography to heading styles, adding Heading 3 if needed."""
    if "Heading 3" not in doc.styles:
        style = doc.styles.add_style("Heading 3", style_type.PARAGRAPH)
        style.base_style = doc.styles["Heading 2"]
    for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 11)):
        style = doc.styles[name]
        style.font.name = "Cambria"
        style.font.size = pt(size)
        style.font.bold = True
        style.font.color.rgb = rgb(0, 0, 0)
        style.paragraph_format.keep_with_next = True


def _add_contents(
    doc, body, plan, contents_title, element_class, paragraph_class, style_type, pt, rgb
):
    """Prepend styled contents paragraphs in plan order without page numbers."""
    heading = doc.styles.add_style("Book Contents Title", style_type.PARAGRAPH)
    heading.font.name = "Cambria"
    heading.font.size = pt(16)
    heading.font.bold = True
    heading.font.color.rgb = rgb(0, 0, 0)
    lines = doc.styles.add_style("Book Contents Entry", style_type.PARAGRAPH)
    lines.font.name = "Cambria"
    lines.font.size = pt(10)
    lines.font.color.rgb = rgb(0, 0, 0)
    lines.paragraph_format.space_after = pt(2)
    entries = [(contents_title, True)]
    if plan["layout"] == "parts":
        for part in plan["parts"]:
            entries.append((part["title"], True))
            entries.extend((article["title"], False) for article in part["articles"])
    else:
        entries.extend((article["title"], True) for article in plan["articles"])
    for index, (title, strong) in enumerate(entries):
        element = element_class("w:p")
        paragraph = paragraph_class(element, doc._body)
        paragraph.style = heading if index == 0 else lines
        paragraph.paragraph_format.left_indent = pt(0 if strong else 14)
        run = paragraph.add_run(title)
        run.bold = strong and index != 0
        body.insert(index, element)
