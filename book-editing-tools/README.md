# Book editing tools

Small tools for recurring manuscript work. Read-only tools use Python 3.11+
and the standard library. DOCX assembly additionally needs `python-docx`
(`uv sync --locked --extra book-editing`). Place a request on stdin and read a
JSON envelope on stdout. Assembly and replacement can create new files after
validation. For a large Markdown archive, pass `limit` and `offset` to
`manuscript_inventory`. `count` gives the full count and `next_offset` gives
the next starting position.

| Tool | Input | Result |
| --- | --- | --- |
| `manuscript_inventory` | DOCX, MD, or Markdown directory | Article headings, dates, order, body hashes, warnings |
| `index_audit` | DOCX with a saved automatic Word table of contents | Article coverage, unresolved targets, and order differences |
| [`manuscript_extract_article`](manuscript_extract_article/README.md) | DOCX and the selected TOC entry's paragraph | Plain text below the matched article heading |
| `custom_index_audit` | DOCX series index headed “Yazı Serileri Dizini” by default, optionally in a separate DOCX | Unique article coverage, omissions, unresolved entries |
| `chronology_audit` | DOCX, MD, or Markdown directory | Out-of-order pairs and undated articles |
| `overlap_audit` | Two or more manuscripts or collections | Exact normalized-title overlaps |
| `edition_diff` | Old and new manuscript | Added, removed, position changed, and body changed articles |
| `ebook_preflight` | DOCX | Long blank runs and image format/layout candidates |
| `chapter_plan` | Manuscript and explicit ordered part/article plan | Full-coverage, uniqueness, and chronological-order validation |
| `docx_assemble` | DOCX, validated plan, new output path | Dry-run or new chaptered DOCX with article-body verification |
| `manuscript_find_replace` | UTF-8 Markdown or DOCX, exact text | Search contexts, then replace selected matches in a new file |

## Fast agent workflow

1. Run `manuscript_inventory` to confirm article headings and dates. Set `article_level: 2` when Heading 1 denotes parts and Heading 2 denotes articles.
2. Run a focused audit and draft an explicit plan. Treat `warnings`, `unmatched_entries`, and `ambiguous_titles` as unresolved, not as silent matches.
3. Run `chapter_plan` before assembly. Supply exactly one layout: `parts: [{"title": "Part title", "articles": [1, 2]}]` or a flat `articles: [1, 2]`. Article references are source ordinals or unique titles. Every article must occur exactly once; exact-date inversions invalidate the plan. The result reports `layout`, resolved `articles`, and `parts` (empty for flat plans).
4. Run `docx_assemble` first with its default `dry_run: true` **and the intended `output_path`**. The preview checks DOCX structure and returns `preview_sha256`. For a write, pass the same plan, destination, and contents options with `dry_run: false` and `expected_preview_sha256` set to that value. A changed source, plan, destination, or option requires another preview. Inspect the result in Word or a rendered PDF before publication.

Example from repository root:

```bash
printf '%s' '{"operation":"manuscript_inventory","params":{"path":"/absolute/path/book.docx"}}' | python3 book-editing-tools/manuscript_inventory/tool.py
```

Use the matching `operation` and `tool.py` path for each sub-tool. The full parameter and output contract is in each `SKILL.yaml`; runnable request shapes are in each `examples/request.json`. For Python callers, import each sub-tool's `tool.py` and call `run(payload)`, or import the public read-only functions in `common.py` from this directory.

## Code map

| If you need to change… | Start here |
| --- | --- |
| DOCX/Markdown parsing, heading or date recognition | `manuscript_sources.py` |
| Article inventory, pagination, duplicate-title reporting | `inventory_core.py` |
| Index, chronology, overlap, edition, or EPUB audits | `audit_core.py` |
| Read-only JSON dispatch or legacy Python imports | `common.py` (thin compatibility entrypoint) |
| Flat/parted plan types and request validation | `book_model.py`, then `chapter_plan_core.py` |
| DOCX preflight, rearrangement, or output verification | `docx_assemble_core.py`: `_preflight_document`, `_apply_plan`, `_write_verified` |
| One tool's request/response adapter | Its `tool.py`, `SKILL.yaml`, and `tests/` |

Read path: source → inventory → audit/plan → DOCX preflight → plan application → output verification. Public tool names and request/response envelopes are unchanged by the internal split.

## Scope and limits

DOCX extraction reads headings styled as Word Heading 1 or, with `article_level: 2`, Heading 2 (including localized “Başlık”). A DOCX that uses visual formatting instead of heading styles needs manual review. Markdown directories represent one article per `.md` file and read a simple `title`/`date` front matter or first `#` heading. Dates must be standalone `DD.MM.YYYY` paragraphs (optionally marked `[yaklaşık tarih]` or `[y.t.]`) or ISO-style metadata. Approximate dates are reported and inversions involving them are warnings. This is extraction, not full YAML parsing.

Use `index_audit` for Word's automatic TOC field. It reads saved entries and
matches them to Word headings using bookmark targets or unique normalized
titles. Set `article_level: 2` when Heading 1 marks parts. See the
[Word TOC guide](../docs/tools/book-editing/index-audit.md) for scope and results.

Existing series-index callers should change the operation and entrypoint from
`index_audit` to `custom_index_audit`. The request parameters and result fields
stay the same. The [custom index guide](../docs/tools/book-editing/custom-index-audit.md)
describes aliases and unresolved entries.

Overlap detection compares titles. Edition comparison reports article order
and body hash differences for inspection.

DOCX does not contain trustworthy final page positions. Page-number checks therefore require a rendered PDF and are outside this toolset. `ebook_preflight` finds candidates in source DOCX; the resulting EPUB must still be visually checked. Editorial decisions belong in the book's `AGENTS.md` or editorial notes rather than an automatic log.

`docx_assemble` rearranges article XML blocks without editing article prose. For a grouped plan it places article headings under Heading 1 part headings; for a flat plan it keeps articles at Heading 1 with no invented parts. It verifies article titles/body hashes. Its optional contents list is static and deliberately has no page numbers; set `contents_title` for the document language. A single Word automatic TOC before the first article is removed and replaced; recognized manually typed contents headings and unsupported multiple-section layouts are rejected during preview. Other complex front matter, headers, footers, bookmarks, and cross-references require manual inspection. It does not replace visual proofing or editorial review.

## Tests

```bash
python3 book-editing-tools/run_tests.py
```

## Exact text search and replacement

`manuscript_find_replace` exposes `search` and `replace` operations through its own `tool.py`. Search is case-sensitive and literal, returns non-overlapping matches with 1-based IDs and contexts, the source SHA-256, and a token binding the source and query. For replacement, pass these values, the full expected match count, explicit IDs, replacement, and a new output path. Re-run search after any source change. The tool never overwrites a file. See its `examples/` and `SKILL.yaml`.

Markdown is UTF-8 and retains original line endings. DOCX search covers ordinary text runs in the main body and tables only; headers, footers, footnotes, hyperlinks, text boxes, fields and other complex structures are not searched. Paragraphs containing unsupported structures are skipped entirely and reported in warnings. Text cannot match across a paragraph or unsupported structure. A replacement spanning differently formatted runs inherits the first run's formatting. The tool makes minimal changes to document XML, preserves significant text-node spaces, and preserves other ZIP members. Complex documents and the result still require visual inspection; PDF and Affinity documents are not supported.
