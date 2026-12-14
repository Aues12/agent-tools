# index_audit

Audit the saved entries of an automatic Word table of contents (TOC).

## Overview

Use this tool to check whether the saved TOC covers the article headings in
the same DOCX. It locates Word's `TOC` field independently of the visible
caption. For a manually maintained series index such as
`Yazı Serileri Dizini`, use [`custom_index_audit`](custom-index-audit.md).

## Capabilities

- List all saved TOC entries in Word order.
- Measure article coverage and identify unlisted headings.
- Report unresolved targets, repeated matches, and differences in heading order.

## Operations

`index_audit` compares one saved automatic TOC with the DOCX article headings.

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` reads a JSON request and writes a JSON response. |
| `python_api` | `tool.py` exposes `run(payload)` with the same request and response. |

## Usage

From the repository root, substitute an existing source path.

```bash
printf '%s\n' '{"operation":"index_audit","params":{"path":"/absolute/path/book.docx"}}' |
  python3 book-editing-tools/index_audit/tool.py
```

## Inputs and Outputs

Heading 1 is the default article level. Set `article_level: 2` when Heading 1
marks parts and Heading 2 marks articles.

- `entries` lists every saved TOC entry in its original order, including
  duplicates, unresolved entries, and entries at other heading levels.
  Each entry contains `title`, `page_text`, `anchor`, and `paragraph`.
  The page label and bookmark anchor can be `null`. `entry_count` is the
  length of this list.
- `covered_items` counts unique article headings that match saved entries.
  `unlisted` gives article headings with no confirmed match.
- `matched_entries` includes the TOC and heading paragraph indexes and any
  saved page label. Paragraph indexes are 1-based source positions.
  To read a matched article's body, pass its `paragraph` to
  [`manuscript_extract_article`](manuscript-extract-article.md).
- `unmatched_entries` includes missing or ambiguous heading targets and
  cached titles that differ from their bookmarked headings.
- `other_heading_entries` lists resolved entries at other recognized heading
  levels. `duplicate_heading_paragraphs` and `order_inversions` identify
  repeated matches and adjacent reversals among the unique article matches.

## Behaviour and Constraints

The audit is read-only and expects one automatic TOC field in the document
body. If it has no saved entries, update and save the table in Word.

If a TOC entry has a link, the audit follows it to the heading and compares
the two titles. If there is no link, the entry matches only when one heading
has the same title after ignoring differences such as case, spaces, and
punctuation.

The audit also reports when Word has marked the TOC for an update. It reads
any page number saved after a tab in the entry. To check whether that number
agrees with the final layout, compare it with a rendered document such as a
PDF.

## Implementation notes

A DOCX stores field instructions and their saved results in
`word/document.xml`. The source reader extracts the TOC entries and heading
targets from that XML. The audit then checks the saved links, titles, and
order against those headings.

## Further Reading

- [Local contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/index_audit/SKILL.yaml)
- [Source directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/index_audit)
- [Python audit reference](../../api-reference/book-editing/audit-core.md#audit_core.index_audit)
- [Word TOC source reader](../../api-reference/book-editing/manuscript-sources.md#manuscript_sources.read_word_toc)
