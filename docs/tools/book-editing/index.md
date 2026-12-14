# Book Editing

Book Editing tools support recurring manuscript inspection, comparison, editorial planning and controlled file creation.

## Overview

The family comprises eleven independent, deterministic tools. Inspection and
planning are read-only. The two writing tools create new output files.

## Tools

| Tool | Purpose |
| --- | --- |
| [Manuscript Inventory](manuscript-inventory.md) | Extract a structured inventory of articles from a manuscript or Markdown collection. |
| [Word Table of Contents Audit](index-audit.md) | Check a saved automatic Word TOC against article headings. |
| [Manuscript Extract Article](manuscript-extract-article.md) | Read the plain text under the heading matched to a selected Word TOC entry. |
| [Custom Index Audit](custom-index-audit.md) | Measure article coverage in a DOCX series index. |
| [Chronology Audit](chronology-audit.md) | Identify date inversions and undated articles without reordering the manuscript. |
| [Overlap Audit](overlap-audit.md) | Find exact normalized-title overlaps across manuscript collections. |
| [Edition Diff](edition-diff.md) | Compare the structure and article body digests of two manuscript editions. |
| [Ebook Preflight](ebook-preflight.md) | Inspect DOCX source structures for potential EPUB conversion issues. |
| [Chapter Plan](chapter-plan.md) | Validate an explicitly authored article arrangement before assembly. |
| [DOCX Assemble](docx-assemble.md) | Apply an explicit chapter plan to a new DOCX with preview-bound safeguards. |
| [Manuscript Find and Replace](manuscript-find-replace.md) | Search literal manuscript text and replace only explicitly selected matches in a new file. |

## Working with Manuscripts

Use inventory first to understand source structure. Choose focused audits according to the editorial question. For rearrangement, validate an explicit plan, preview DOCX assembly and inspect the verified output. For text correction, search, review and select matches before replacement.

![Manuscript inspection and controlled editing workflow.](images/book-editing-workflow.svg)

These are possible workflows, not mandatory sequences for every manuscript.

## Common Input Conventions

- DOCX articles are recognised by Word Heading 1 or Heading 2 styles, including localised Başlık styles. Use `article_level: 2` where supported if Heading 1 denotes parts.
- Markdown inventory sources use one article per file. A simple title/date front matter or initial level-one heading supplies metadata.
- Dates are recognised from standalone DD.MM.YYYY paragraphs, optionally marked as approximate, or ISO-style metadata.
- Warnings and ambiguous matches require review rather than silent acceptance.

Input support differs by tool. See the individual page for the applicable formats and parameters.

## Interfaces and Dependencies

Each tool exposes a JSON stdin/stdout interface through its own `tool.py` and a Python `run(payload)` entrypoint. Read-only tools use Python 3.11+ and the standard library. DOCX Assemble additionally requires the optional book-editing dependencies.

See [Installation](../../getting-started/installation.md) for project setup.

## Implementation Structure

Each Book Editing tool exposes its operations through its own `tool.py`
entrypoint. The entrypoint passes the request to Python functions that read the
manuscript, build an inventory, run an audit, or validate a plan. Several tools
reuse these functions. For example, `manuscript_sources.py` reads DOCX and
Markdown files, while `inventory_core.py` builds the article inventory used by
chronology checks, edition comparisons, and chapter planning.

`manuscript_extract_article` illustrates this reuse. Its entrypoint sends the
request through `common.py` to `audit_core.py`, where `index_audit()` resolves
the selected Word table-of-contents entry to a heading. The operation then calls
`read_docx_article()` in `manuscript_sources.py` to read the text below that
heading. Article extraction and inventory share the same rule for identifying
the next heading at the same or a higher level.

See the [Book Editing API Reference](../../api-reference/book-editing/index.md)
for the Python modules and functions behind the tool entrypoints.

## Verification Boundaries

Extraction and hash comparison do not establish final typesetting quality. DOCX source positions are not reliable printed page positions. EPUB conversion and rendered-document checks remain separate tasks.

Run the family tests from the repository root:

```bash
python3 book-editing-tools/run_tests.py
```

## Further Reading

- [Book Editing Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools)
- [Tool Contracts](../../architecture/tool-contracts.md)
