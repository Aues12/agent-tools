# Chapter Plan

`chapter_plan` — Validate an explicitly authored article arrangement before assembly.

## Overview

Check an editorial plan for full, unique and chronologically consistent article coverage. The tool validates a supplied arrangement rather than inventing chapters or selecting an order.

## Capabilities

- Resolve article references by source ordinal or unique normalized title.
- Validate flat and grouped layouts.
- Detect omitted, repeated, unknown or ambiguous article references.
- Report date inversions and undated articles.

## Operations

| Operation | Description |
| --- | --- |
| `chapter_plan` | Validate an explicitly authored article arrangement before assembly. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"chapter_plan","params":{"path":"/absolute/path/book.docx","parts":[{"title":"Part One","articles":[1,2]},{"title":"Part Two","articles":[3]}]}}' | python3 book-editing-tools/chapter_plan/tool.py
```

## Inputs and Outputs

Supply exactly one layout: a flat `articles` list or ordered `parts` with titles and article lists. The example assumes a three-article source. References are one-based source ordinals or unique titles.

A flat plan can be expressed as:

```json
{"operation":"chapter_plan","params":{"path":"/absolute/path/book.docx","articles":[1,2,3]}}
```

The result contains the resolved `layout`, `articles`, `parts`, source digest, counts, `valid`, `errors` and `warnings`.

## Behaviour and Constraints

- Read-only; source articles must appear exactly once.
- Duplicate part titles and unresolved references invalidate the plan.
- With `strict_chronology: true` (default), inversions between exact dates are errors. Other inversions and undated articles are warnings.
- With strict chronology disabled, inversions are warnings rather than errors.
- A structurally valid plan is not necessarily an editorially approved plan.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)
- [Chronology Audit](chronology-audit.md)
- [DOCX Assemble](docx-assemble.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/chapter_plan/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/chapter_plan)
