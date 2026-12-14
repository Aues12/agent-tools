# Manuscript Inventory

`manuscript_inventory` — Extract a structured inventory of articles from a manuscript or Markdown collection.

## Overview

Use the inventory as the starting point for manuscript review. It exposes article identities, titles, dates, order, source positions and body digests without modifying the source.

## Capabilities

- Read DOCX, UTF-8 Markdown files, and directories of Markdown files.
- Identify article headings, dates and duplicate titles.
- Return source locations and body hashes.
- Paginate large inventories while preserving source ordinals.

## Operations

| Operation | Description |
| --- | --- |
| `manuscript_inventory` | Extract a structured inventory of articles from a manuscript or Markdown collection. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"manuscript_inventory","params":{"path":"/absolute/path/book.docx","article_level":1}}' | python3 book-editing-tools/manuscript_inventory/tool.py
```

## Inputs and Outputs

For DOCX, select `article_level: 1` or `2` according to the heading hierarchy. Each Markdown file represents one article. Directory sources are read in sorted file order; set `recursive: true` to include nested Markdown files.

The result contains `items`, the full `count`, `duplicate_titles`, `warnings`, and pagination metadata.

Mark a standalone date as approximate with `[yaklaşık tarih]` or `[y.t.]`, as in `03.02.2024 [y.t.]`.

For a large collection, supply a zero-based `offset` and positive `limit`. Continue using `next_offset` until it is null. Article ordinals remain one-based and refer to the full inventory.

## Behaviour and Constraints

- Read-only; no editorial decisions are made.
- Visual heading formatting without recognised Word heading styles requires manual review.
- Missing or uncertain metadata and duplicate titles require attention before downstream processing.
- Body digests are not semantic summaries or rendered page positions.

## Related Tools

- [Chapter Plan](chapter-plan.md)
- [Chronology Audit](chronology-audit.md)
- [Edition Diff](edition-diff.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/manuscript_inventory/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/manuscript_inventory)
