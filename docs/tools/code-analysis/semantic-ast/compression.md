# Compression

`compression` reduces semantic AST structures into compact deterministic representations.

## Overview

Compression preserves selected semantic information while reducing structural detail.

It is useful when a caller needs a more concise representation of code rather than the complete parser output.

## Capabilities

- Recursively compress semantic AST structures.
- Summarize functions by name, arguments, calls, returns, and line range.
- Summarize classes by name, bases, methods, and line range.
- Reduce simple names and constants to compact scalar values.

## Operations

| Operation | Description |
| --- | --- |
| `compress_ast` | Compress an existing semantic AST structure. |
| `parse_and_compress` | Parse and compress through the parent tool. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `parent_stdin_json` | `../semantic_ast.py` |
| `python_api` | `compression.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"parse_and_compress","params":{"source":"def main():\n    return 1\n"}}' | python3 file-tools/semantic_ast/semantic_ast.py
```

To compress an existing semantic AST, use `compress_ast` with the tree supplied as a parameter.

## Inputs and Outputs

The `compress_ast` operation accepts a semantic AST structure through the `tree` parameter and returns its compressed representation.

The combined `parse_and_compress` operation accepts Python source text or a file path.

## Behaviour and Constraints

- Deterministic and read-only.
- Preserves selected semantic fields rather than complete parser detail.
- Unknown node types use generic compression.
- Parsing and file access are delegated to the parent tool.

## Related Tools

- [AST Parsing](ast-parsing.md) constructs the input representation.
- [Semantic AST](index.md) provides the unified interface.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_ast/compression/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_ast/compression)
