# Book Editing Tools

Inspect Word and Markdown manuscripts, compare editions, and validate editorial
plans. Inspection and planning are read-only. DOCX assembly and text replacement
create new files and preserve the source.

## Quick start

Use Python 3.11 or newer. From the repository root, substitute your DOCX path and run:

```bash
printf '%s\n' '{"operation":"manuscript_inventory","params":{"path":"/absolute/path/book.docx"}}' |
  python3 book-editing-tools/manuscript_inventory/tool.py
```

The JSON response lists article headings, dates, and source positions. If
Heading 1 marks parts and Heading 2 marks articles, pass `"article_level": 2`
in `params`.

DOCX assembly also requires `python-docx`. Install it with
`uv sync --locked --extra book-editing`.

## Choose a tool

| I want to… | Tool guide |
| --- | --- |
| List articles, dates, and source positions | [`manuscript_inventory`](../docs/tools/book-editing/manuscript-inventory.md) |
| Check Word’s automatic table of contents against the manuscript | [`index_audit`](../docs/tools/book-editing/index-audit.md) |
| Read the text below a heading selected from Word’s table of contents | [`manuscript_extract_article`](../docs/tools/book-editing/manuscript-extract-article.md) |
| Check article coverage in a manually maintained series index | [`custom_index_audit`](../docs/tools/book-editing/custom-index-audit.md) |
| Find date inversions and undated articles | [`chronology_audit`](../docs/tools/book-editing/chronology-audit.md) |
| Find matching article titles across collections | [`overlap_audit`](../docs/tools/book-editing/overlap-audit.md) |
| Compare article order and body changes across editions | [`edition_diff`](../docs/tools/book-editing/edition-diff.md) |
| Inspect DOCX features that may affect EPUB conversion | [`ebook_preflight`](../docs/tools/book-editing/ebook-preflight.md) |
| Validate a proposed article order or grouping | [`chapter_plan`](../docs/tools/book-editing/chapter-plan.md) |
| Apply a chapter plan to a new DOCX | [`docx_assemble`](../docs/tools/book-editing/docx-assemble.md) |
| Find exact text and replace selected matches in a new file | [`manuscript_find_replace`](../docs/tools/book-editing/manuscript-find-replace.md) |

- **Read an article.** Run `index_audit` and pass the selected entry’s
  `paragraph` as `toc_paragraph` to `manuscript_extract_article`.
- **Assemble a manuscript.** Validate the plan, then preview it with the intended
  output path. Writing requires the matching preview digest.
- **Replace selected text.** Search the source, review the matches, and pass
  their IDs with the search token and source digest. Search again after any
  source change.
- **Update an older series-index call.** Use `custom_index_audit` as both the
  operation and the tool directory. Existing parameters and result fields still apply.

Each tool directory contains a `SKILL.yaml` contract and an `examples/`
directory. Python callers can use the tool’s `run(payload)` with the same
request shape. The [Book Editing overview](../docs/tools/book-editing/index.md)
covers shared input conventions and what needs visual verification.

## Navigate the code

Each tool exposes its operations through its own `tool.py`. Tools can reuse
the same Python functions. For example, article extraction and inventory
share the rule for where a heading’s section ends.

| If you are changing… | Start here |
| --- | --- |
| Source parsing, headings, or date recognition | [`manuscript_sources.py`](manuscript_sources.py) |
| Article inventory or pagination | [`inventory_core.py`](inventory_core.py) |
| Audit rules or TOC-based article selection | [`audit_core.py`](audit_core.py) |
| Shared JSON dispatch for read-only tools | [`common.py`](common.py) |
| Plan data or validation | [`book_model.py`](book_model.py) and [`chapter_plan_core.py`](chapter_plan_core.py) |
| DOCX preview, assembly, or verification | [`docx_assemble_core.py`](docx_assemble_core.py) |
| Text search or replacement | [`manuscript_find_replace/core.py`](manuscript_find_replace/core.py) |

See [AGENTS.md](AGENTS.md) for development rules and the
[Python API reference](../docs/api-reference/book-editing/index.md) for module
and function details.

Run the Book Editing tests from the repository root:

```bash
python3 book-editing-tools/run_tests.py
```
