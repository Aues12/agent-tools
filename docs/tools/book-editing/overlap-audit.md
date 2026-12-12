# Overlap Audit

`overlap_audit` — Find exact normalized-title overlaps across manuscript collections.

## Overview

Use the audit when reviewing whether articles appear in more than one book or collection. It identifies candidates for editorial inspection rather than deciding whether repeated publication is appropriate.

## Capabilities

- Compare two or more inventory sources.
- Group matching normalized titles across distinct sources.
- Report article occurrences and inventory warnings.

## Operations

| Operation | Description |
| --- | --- |
| `overlap_audit` | Find exact normalized-title overlaps across manuscript collections. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"overlap_audit","params":{"paths":["/absolute/path/book-one.docx","/absolute/path/book-two.docx"]}}' | python3 book-editing-tools/overlap_audit/tool.py
```

## Inputs and Outputs

Supply at least two source paths through `paths`. Each source can be a DOCX, Markdown file, or Markdown directory. Set `recursive: true` for nested Markdown directories.

The result contains source counts, `exact_title_overlaps` with article occurrences, and `warnings`.

## Behaviour and Constraints

- Read-only.
- Only exact normalized-title overlaps across distinct sources are reported.
- Matching titles do not establish identical article bodies or editorial intent.
- This is not a fuzzy title or semantic text similarity analysis.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)
- [Edition Diff](edition-diff.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/overlap_audit/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/overlap_audit)
