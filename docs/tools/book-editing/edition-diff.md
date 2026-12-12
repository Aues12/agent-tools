# Edition Diff

`edition_diff` — Compare the structure and article body digests of two manuscript editions.

## Overview

Identify what has been added, removed, repositioned or changed between editions before undertaking a detailed textual review.

## Capabilities

- Identify added and removed article titles.
- Detect changes in article ordinals.
- Detect changes in extracted article body hashes.
- Report ambiguous shared titles.

## Operations

| Operation | Description |
| --- | --- |
| `edition_diff` | Compare the structure and article body digests of two manuscript editions. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"edition_diff","params":{"old_path":"/absolute/path/book-old.docx","new_path":"/absolute/path/book-new.docx"}}' | python3 book-editing-tools/edition_diff/tool.py
```

## Inputs and Outputs

Supply old and new manuscript paths. The optional `old_article_level` and `new_article_level` parameters allow different heading structures in the two DOCX editions.

The result contains `added`, `removed`, `moved`, `body_changed`, `ambiguous_titles`, source counts, and warnings.

## Behaviour and Constraints

- Read-only.
- Articles are matched by normalized title. Shared titles must be unique in both editions for position and body comparisons.
- A title change can appear as removal and addition.
- A changed ordinal does not necessarily mean an intentional rearrangement; insertions can shift positions.
- A changed digest identifies a body difference, not its semantic significance or exact textual edits.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)
- [Overlap Audit](overlap-audit.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/edition_diff/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/edition_diff)
