# Chronology Audit

`chronology_audit` — Identify date inversions and undated articles without reordering the manuscript.

## Overview

Review the chronology of articles in existing inventory order before deciding whether an editorial rearrangement is necessary.

## Capabilities

- Compare consecutive dated articles in inventory order.
- Report date inversions and undated articles.
- Return inventory warnings for review.

## Operations

| Operation | Description |
| --- | --- |
| `chronology_audit` | Identify date inversions and undated articles without reordering the manuscript. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"chronology_audit","params":{"path":"/absolute/path/book.docx"}}' | python3 book-editing-tools/chronology_audit/tool.py
```

## Inputs and Outputs

Accepts DOCX, Markdown files, or Markdown directories. Use `article_level` to select DOCX heading level and `recursive` to include nested Markdown files.

The result contains `count`, `dated_count`, `undated`, `inversions`, and `warnings`. Each inversion identifies the earlier and later articles in the inventory, their dates and ordinals.

## Behaviour and Constraints

- Read-only; articles are not sorted or rewritten.
- Undated articles are skipped during consecutive dated-article comparisons.
- Approximate dates participate using their recorded values; inspect extraction warnings.
- The report does not establish whether the existing editorial order is inappropriate.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)
- [Chapter Plan](chapter-plan.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/chronology_audit/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/chronology_audit)
