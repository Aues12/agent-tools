# AST Parsing

`ast_parsing` transforms Python source into normalized semantic AST trees.

## Overview

AST Parsing provides the structural foundation for Semantic AST analysis.

Its output serves as an intermediate representation that can be consumed by other tools without repeatedly parsing the original source code.

## Capabilities

- Parse Python source text.
- Parse Python files.
- Preserve source locations.
- Optionally include original source text.

## Operations

| Operation | Description |
| --- | --- |
| `parse_source` | Parse source text directly. |
| `parse_file` | Read and parse a Python file. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `ast_parser.py` |
| `python_api` | `ast_parser.py` |

The operations are also accessible through the parent Semantic AST interface.

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"parse_source","params":{"source":"x = 1"}}' | python3 file-tools/semantic_ast/ast_parsing/ast_parser.py
```

## Inputs and Outputs

| Parameter | Description |
| --- | --- |
| `source` | Python source text. |
| `path` | File path or optional source identifier. |
| `encoding` | File encoding, defaulting to UTF-8. |
| `include_source` | Include original source. Defaults to `false`. |

Both operations return a normalized semantic AST module tree.

The module representation includes structural information such as:

- Module type and language.
- Source path.
- Line range and line count.
- Docstring.
- Body.
- Statistics.

## Behaviour and Constraints

- Deterministic and read-only.
- Line numbering starts at 1.
- End-line values are inclusive.
- Invalid Python source produces an error.

## Related Tools

- [Compression](compression.md) reduces semantic AST structures.
- [Call Graph](call-graph.md) extracts local call relationships.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_ast/ast_parsing/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_ast/ast_parsing)
