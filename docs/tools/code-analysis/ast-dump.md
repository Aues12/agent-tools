# AST Dump

`ast_dump` exposes canonical Python abstract syntax tree (AST) representations.

## Overview

AST Dump provides direct access to Python's native `ast.dump()` output. It is useful for inspecting the syntactic structure of Python code without introducing a custom representation.

## Capabilities

- Inspect Python source text.
- Inspect Python files.
- Include AST node attributes when requested.
- Configure output indentation.

## Operations

| Operation | Description |
| --- | --- |
| `dump_source` | Produce an AST dump from source text. |
| `dump_file` | Produce an AST dump from a Python file. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `ast_dump.py` |
| `python_api` | `tool.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"dump_source","params":{"source":"x = 1"}}' | python3 file-tools/ast_dump/ast_dump.py
```

## Inputs and Outputs

| Parameter | Description |
| --- | --- |
| `source` | Python source text for `dump_source`. |
| `path` | File path or optional source identifier. |
| `encoding` | File encoding, defaulting to UTF-8. |
| `include_attributes` | Include AST attributes. Defaults to `false`. |
| `indent` | Output indentation. Defaults to `2`. |

Both operations return canonical Python AST dump output.

## Behaviour and Constraints

- Deterministic and read-only.
- Uses Python's native AST representation.
- Invalid Python syntax produces an error.
- Does not perform semantic compression or call graph extraction.

## Related Tools

[Semantic AST](semantic-ast/index.md) provides a normalized representation designed for code navigation and further analysis.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/ast_dump/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/ast_dump)
- [Python AST Documentation](https://docs.python.org/3/library/ast.html)
