# Custom Index Audit

`custom_index_audit` — Measure article coverage in a DOCX series index.

## Overview

Compare an extracted manuscript inventory with tab-separated title and page entries in a series index. The result distinguishes confirmed coverage from unresolved entries.

This operation was previously called `index_audit`. Series-index callers
should update the operation and entrypoint to `custom_index_audit`. The
parameters and result fields are unchanged. For a native Word TOC, use
[Word Table of Contents Audit](index-audit.md).

## Capabilities

- Calculate unique article coverage and coverage percentage.
- Find articles missing from the index.
- Report unmatched, ambiguous and duplicate index entries.
- Identify conservative alias matches separately.

## Operations

| Operation | Description |
| --- | --- |
| `custom_index_audit` | Measure article coverage in a DOCX series index. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"custom_index_audit","params":{"path":"/absolute/path/book-with-index.docx"}}' | python3 book-editing-tools/custom_index_audit/tool.py
```

## Inputs and Outputs

By default, the index is read from the source DOCX under the heading `Yazı Serileri Dizini`. Use `index_heading` for a different heading and `index_path` for a separate index DOCX. Entries consist of title and page text separated by a tab; extraction stops at the next level-one heading.

Key result fields include `total_items`, `covered_items`, `coverage_percent`, `unlisted`, `unmatched_entries`, `alias_matches`, and `duplicate_entry_keys`.

## Behaviour and Constraints

- Read-only; a missing index heading is an error.
- Exact normalized titles are tried first; conservative aliases are considered only when no exact match exists.
- Only unique matches count toward coverage. Similarity suggestions do not establish coverage.
- Repeated index references do not increase unique article coverage.
- Page text is extracted, not checked against final printed page positions.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/custom_index_audit/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/custom_index_audit)
