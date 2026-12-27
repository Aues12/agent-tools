# Book editing improvement ideas

## Extract a selected article from a Word manuscript

Implemented in [manuscript_extract_article](manuscript_extract_article/README.md)
on 2026-12-14 (`6d3f99f`). Original proposal follows.

Add a read-only tool that returns the full text of one article selected from
the automatic table of contents. Resolve the selected entry to its article
heading, then return the article as plain text.

Investigate reusing [`read_docx()`](manuscript_sources.py) for paragraph
extraction and the inventory's existing heading-based logic for article
boundaries. For a matched TOC entry, use `heading_paragraph` to locate the
article heading. The `paragraph` value identifies the TOC entry itself.
Report missing or ambiguous matches so the caller can resolve the selection.
