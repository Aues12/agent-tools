"""Audit manuscript inventories and inspect DOCX structures for ebook review."""

from __future__ import annotations

from collections import Counter, defaultdict
from difflib import get_close_matches
from pathlib import Path

from inventory_core import inventory
from manuscript_sources import (
    _is_heading_one,
    _title_variants,
    normalize,
    read_docx,
    read_docx_article,
    read_word_toc,
)


def index_audit(path: str, *, article_level: int = 1) -> dict:
    """Compare a saved automatic Word TOC with the manuscript's article headings.

    Use a Word bookmark target when present and require the cached title to
    match the target. Entries without links can match a unique normalized
    heading title. Page labels are the values saved in the document.

    Args:
        path: DOCX containing an automatic Word TOC and the article headings.
        article_level: Word heading level that identifies articles (1 or 2).

    Returns:
        Saved TOC entries in Word order, article coverage, unlisted headings,
        unmatched and out-of-scope entries, duplicate matches, order inversions,
        and warnings.

    Raises:
        ValueError: The heading level or DOCX is invalid, or the TOC is unavailable.
    """
    if type(article_level) is not int or article_level not in {1, 2}:
        raise ValueError("article_level must be 1 or 2")
    document = read_word_toc(path)
    headings = document["headings"]
    articles = [
        heading for heading in headings if heading["heading_level"] == article_level
    ]
    by_bookmark = defaultdict(list)
    by_title = defaultdict(list)
    for heading in headings:
        for bookmark in heading["bookmarks"]:
            by_bookmark[bookmark].append(heading)
        by_title[normalize(heading["title"])].append(heading)

    matches, unmatched, other_levels = [], [], []
    first_matches = {}
    for entry in document["entries"]:
        key = normalize(entry["title"])
        anchor = entry["anchor"]
        candidates = by_bookmark[anchor] if anchor else by_title[key]
        if len(candidates) != 1:
            reason = (
                "ambiguous"
                if candidates
                else "missing_target"
                if anchor
                else "unmatched"
            )
            unmatched.append({**entry, "reason": reason})
            continue
        heading = candidates[0]
        if normalize(heading["title"]) != key:
            unmatched.append(
                {**entry, "reason": "title_mismatch", "target_title": heading["title"]}
            )
            continue
        match = {
            **entry,
            "heading_paragraph": heading["paragraph"],
            "heading_level": heading["heading_level"],
        }
        if heading["heading_level"] == article_level:
            matches.append(match)
            first_matches.setdefault(heading["paragraph"], match)
        else:
            other_levels.append(match)

    counts = Counter(match["heading_paragraph"] for match in matches)
    in_toc_order = list(first_matches.values())
    inversions = [
        {"earlier_in_toc": left, "later_in_toc": right}
        for left, right in zip(in_toc_order, in_toc_order[1:])
        if left["heading_paragraph"] > right["heading_paragraph"]
    ]
    warnings = []
    if document["dirty"]:
        warnings.append("Word marks the saved TOC as needing an update")
    if not articles:
        warnings.append(f"No Heading {article_level} paragraphs found")
    return {
        "source": document["path"],
        "article_level": article_level,
        "entries": document["entries"],
        "entry_count": len(document["entries"]),
        "total_items": len(articles),
        "covered_items": len(counts),
        "coverage_percent": round(100 * len(counts) / len(articles), 2)
        if articles
        else 0,
        "unlisted": [
            {key: value for key, value in heading.items() if key != "bookmarks"}
            for heading in articles
            if heading["paragraph"] not in counts
        ],
        "matched_entries": matches,
        "unmatched_entries": unmatched,
        "other_heading_entries": other_levels,
        "duplicate_heading_paragraphs": [
            key for key, count in counts.items() if count > 1
        ],
        "order_inversions": inversions,
        "warnings": warnings,
    }


def manuscript_extract_article(
    path: str, *, toc_paragraph: int, article_level: int = 1
) -> str:
    """Return the text below the heading selected by a saved Word TOC entry.

    Use the same entry matching rules as `index_audit`.

    Args:
        path: DOCX containing one automatic Word TOC with saved entries.
        toc_paragraph: One-based `paragraph` of the selected TOC entry in
            `index_audit`.
        article_level: Word heading level that identifies articles (1 or 2).

    Returns:
        Plain text below the selected heading up to the next heading of the
        same or a higher level, or the document end. An empty body returns
        an empty string.

    Raises:
        ValueError: The input or TOC is invalid, the entry is absent or
            unresolved, or the target is outside the requested heading level.
    """
    if type(toc_paragraph) is not int or toc_paragraph < 1:
        raise ValueError("toc_paragraph must be a positive integer")
    audit = index_audit(path, article_level=article_level)
    for match in audit["matched_entries"]:
        if match["paragraph"] == toc_paragraph:
            return read_docx_article(
                audit["source"], match["heading_paragraph"], article_level
            )
    for entry in audit["unmatched_entries"]:
        if entry["paragraph"] == toc_paragraph:
            raise ValueError(
                f"TOC entry at paragraph {toc_paragraph} could not be resolved "
                f"({entry['reason']})"
            )
    for entry in audit["other_heading_entries"]:
        if entry["paragraph"] == toc_paragraph:
            raise ValueError(
                f"TOC entry at paragraph {toc_paragraph} points to Heading "
                f"{entry['heading_level']}. Expected Heading {article_level}"
            )
    raise ValueError(f"No TOC entry at paragraph {toc_paragraph}")


def custom_index_audit(
    path: str,
    *,
    index_path: str | None = None,
    index_heading: str = "Yazı Serileri Dizini",
) -> dict:
    """Measure how many manuscript articles are represented in a DOCX index.

    Read tab-separated title and page text after `index_heading`, stopping
    at the next level-one heading. Match normalized titles first, then try known
    aliases. Report ambiguous and unmatched entries with possible matches.

    Args:
        path: Manuscript file or Markdown directory to inventory.
        index_path: DOCX containing the index. Defaults to `path`.
        index_heading: Heading text identifying the index.

    Returns:
        Coverage counts and percentage, unlisted articles, unmatched entries,
        alias matches, duplicate index keys, and inventory warnings.

    Raises:
        ValueError: The DOCX is invalid or the index heading is missing.
    """
    main = inventory(path)
    document = read_docx(index_path or path)
    paragraphs = document["paragraphs"]
    start = next(
        (
            i
            for i, p in enumerate(paragraphs)
            if normalize(p["text"]) == normalize(index_heading)
        ),
        None,
    )
    if start is None:
        raise ValueError(f"Index heading not found: {index_heading}")
    entries = []
    for p in paragraphs[start + 1 :]:
        if _is_heading_one(p):
            break
        if "\t" not in p["text"]:
            continue
        title, page = p["text"].split("\t", 1)
        if title.strip():
            entries.append(
                {
                    "title": title.strip(),
                    "page_text": page.strip(),
                    "paragraph": p["index"],
                }
            )
    by_name = defaultdict(list)
    for item in main["items"]:
        by_name[normalize(item["title"])].append(item)
    matches, unknown = [], []
    for entry in entries:
        candidates = by_name.get(normalize(entry["title"]), [])
        match_type = "exact"
        if not candidates:
            variants = _title_variants(entry["title"])
            candidates = [
                item
                for item in main["items"]
                if variants & _title_variants(item["title"])
            ]
            match_type = "alias"
        if len(candidates) == 1:
            matches.append(
                {**entry, "item_id": candidates[0]["id"], "match_type": match_type}
            )
        else:
            suggestions = get_close_matches(
                normalize(entry["title"]), list(by_name), n=3, cutoff=0.72
            )
            unknown.append(
                {
                    **entry,
                    "reason": "ambiguous" if candidates else "unmatched",
                    "suggestions": [by_name[k][0]["title"] for k in suggestions],
                }
            )
    matched = {x["item_id"] for x in matches}
    duplicate_entries = [
        title
        for title, count in Counter(normalize(x["title"]) for x in entries).items()
        if count > 1
    ]
    return {
        "source": main["source"],
        "index_source": document["path"],
        "total_items": main["count"],
        "entry_count": len(entries),
        "covered_items": len(matched),
        "coverage_percent": round(100 * len(matched) / main["count"], 2)
        if main["count"]
        else 0,
        "unlisted": [x for x in main["items"] if x["id"] not in matched],
        "unmatched_entries": unknown,
        "alias_matches": [x for x in matches if x["match_type"] == "alias"],
        "duplicate_entry_keys": duplicate_entries,
        "warnings": main["warnings"],
    }


def chronology_audit(
    path: str, *, recursive: bool = False, article_level: int = 1
) -> dict:
    """Report date inversions and undated articles in inventory order.

    Compare consecutive dated articles, skipping undated ones. Approximate
    dates participate in the comparison using their recorded values.

    Args:
        path: DOCX, Markdown file, or directory of Markdown files.
        recursive: Include nested Markdown files when `path` is a directory.
        article_level: DOCX heading level that starts each article (1 or 2).

    Returns:
        Article counts, undated articles, inverted date pairs, and warnings.
    """
    data = inventory(path, recursive=recursive, article_level=article_level)
    items = data["items"]
    undated = [
        {"title": x["title"], "ordinal": x["ordinal"]} for x in items if not x["date"]
    ]
    inversions = []
    previous = None
    for item in items:
        if item["date"]:
            if previous and item["date"] < previous["date"]:
                inversions.append(
                    {
                        "earlier_in_book": {
                            "title": previous["title"],
                            "date": previous["date"],
                            "ordinal": previous["ordinal"],
                        },
                        "later_in_book": {
                            "title": item["title"],
                            "date": item["date"],
                            "ordinal": item["ordinal"],
                        },
                    }
                )
            previous = item
    return {
        "source": data["source"],
        "count": data["count"],
        "dated_count": len(items) - len(undated),
        "undated": undated,
        "inversions": inversions,
        "warnings": data["warnings"],
    }


def overlap_audit(paths: list[str], *, recursive: bool = False) -> dict:
    """Find normalized titles that occur in more than one manuscript source.

    The result lists title matches and their occurrences for review. Matching
    titles alone do not establish that the article bodies are identical.

    Args:
        paths: A list of at least two source paths accepted by `inventory`.
        recursive: Include nested Markdown files in directory sources.
    """
    if not isinstance(paths, list) or len(paths) < 2:
        raise ValueError("paths must contain at least two manuscript paths")
    sources = [inventory(p, recursive=recursive) for p in paths]
    by_name = defaultdict(list)
    for source in sources:
        for item in source["items"]:
            by_name[normalize(item["title"])].append((source["source"], item))
    exact = []
    for group in by_name.values():
        if len({collection for collection, _ in group}) > 1:
            exact.append(
                {
                    "title": group[0][1]["title"],
                    "occurrences": [item for _, item in group],
                }
            )
    return {
        "sources": [{"path": s["source"], "count": s["count"]} for s in sources],
        "exact_title_overlaps": sorted(exact, key=lambda x: normalize(x["title"])),
        "warnings": [w for s in sources for w in s["warnings"]],
        "note": "Title matches are candidates; this does not prove identical text or editorial intent.",
    }


def edition_diff(
    old_path: str,
    new_path: str,
    *,
    old_article_level: int = 1,
    new_article_level: int = 1,
) -> dict:
    """Compare two editions by article title, position, and body digest.

    Match articles by normalized title. Compare ordinals and body digests
    only for titles that occur exactly once in each edition. Report other
    shared titles as ambiguous.

    Args:
        old_path: Earlier edition source accepted by `inventory`.
        new_path: Later edition source accepted by `inventory`.
        old_article_level: Heading level delimiting articles in the old DOCX.
        new_article_level: Heading level delimiting articles in the new DOCX.

    Returns:
        Additions, removals, ordinal changes, body digest changes, ambiguous
        titles, and inventory warnings.
    """
    old = inventory(old_path, article_level=old_article_level)
    new = inventory(new_path, article_level=new_article_level)

    def keyed(items):
        result = defaultdict(list)
        for item in items:
            result[normalize(item["title"])].append(item)
        return result

    a, b = keyed(old["items"]), keyed(new["items"])
    shared = a.keys() & b.keys()
    ambiguous = [a[k][0]["title"] for k in shared if len(a[k]) != 1 or len(b[k]) != 1]
    comparable = [k for k in shared if len(a[k]) == len(b[k]) == 1]
    return {
        "old_source": old["source"],
        "new_source": new["source"],
        "old_count": old["count"],
        "new_count": new["count"],
        "added": [x for x in new["items"] if normalize(x["title"]) not in a],
        "removed": [x for x in old["items"] if normalize(x["title"]) not in b],
        "moved": [
            {
                "title": b[k][0]["title"],
                "old_ordinal": a[k][0]["ordinal"],
                "new_ordinal": b[k][0]["ordinal"],
            }
            for k in comparable
            if a[k][0]["ordinal"] != b[k][0]["ordinal"]
        ],
        "body_changed": [
            {
                "title": b[k][0]["title"],
                "old_sha256": a[k][0]["body_sha256"],
                "new_sha256": b[k][0]["body_sha256"],
            }
            for k in comparable
            if a[k][0]["body_sha256"] != b[k][0]["body_sha256"]
        ],
        "ambiguous_titles": ambiguous,
        "warnings": old["warnings"] + new["warnings"],
    }


def ebook_preflight(path: str, *, blank_threshold: int = 4) -> dict:
    """Flag DOCX structures that warrant review before EPUB conversion.

    Report long runs of blank paragraphs, EMF, WMF, or SVG media, and
    floating images. The check inspects the DOCX package without rendering.

    Args:
        path: DOCX to inspect.
        blank_threshold: Minimum number of consecutive blank paragraphs to
            report, as an integer of at least two.

    Returns:
        Source path, paragraph and image counts, default language, and issues.
    """
    if not isinstance(blank_threshold, int) or blank_threshold < 2:
        raise ValueError("blank_threshold must be an integer >= 2")
    doc = read_docx(path)
    paragraphs = doc["paragraphs"]
    gaps, start = [], None
    for p in paragraphs + [{"index": len(paragraphs) + 1, "text": "END"}]:
        if not p["text"].strip():
            if start is None:
                start = p["index"]
        elif start is not None:
            count = p["index"] - start
            if count >= blank_threshold:
                gaps.append({"start_paragraph": start, "count": count})
            start = None
    unsupported = [
        name
        for name in doc["media"]
        if Path(name).suffix.lower() in {".emf", ".wmf", ".svg"}
    ]
    issues = []
    if gaps:
        issues.append({"code": "long_blank_runs", "count": len(gaps), "details": gaps})
    if unsupported:
        issues.append(
            {
                "code": "review_media_format",
                "count": len(unsupported),
                "details": unsupported,
            }
        )
    if doc["floating_images"]:
        issues.append({"code": "floating_images", "count": doc["floating_images"]})
    return {
        "source": doc["path"],
        "paragraph_count": len(paragraphs),
        "media_count": len(doc["media"]),
        "inline_images": doc["inline_images"],
        "floating_images": doc["floating_images"],
        "default_language": doc["default_language"],
        "issues": issues,
        "note": "Preflight flags candidates; verify the rendered EPUB separately.",
    }
