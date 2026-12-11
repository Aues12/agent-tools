# Semantic AST

`semantic_ast` provides a unified interface for semantic AST parsing, compression, and local call graph extraction.

## Overview

Semantic AST transforms Python source code into structured representations suitable for navigation and analysis.

It acts as a dispatcher, exposing the capabilities of independently implemented sub-tools through a shared interface.

## Capabilities

- Parse Python source into normalized semantic AST trees.
- Reduce semantic AST structures into compact representations.
- Extract local function call relationships.
- Combine parsing and analysis in a single request.

## Architecture

| Sub-tool | Responsibility |
| --- | --- |
| [AST Parsing](ast-parsing.md) | Construct normalized semantic AST trees. |
| [Compression](compression.md) | Reduce trees to selected semantic information. |
| [Call Graph](call-graph.md) | Extract local function call relationships. |

Compression and Call Graph consume semantic AST structures produced by AST Parsing.

![Python source is parsed into a semantic AST tree consumed by Compression and Call Graph.](../images/semantic-ast-architecture.svg)

Each sub-tool remains independently testable.

## Operations

| Operation | Description |
| --- | --- |
| `parse_source` | Parse Python source text. |
| `parse_file` | Parse a Python file. |
| `compress_ast` | Compress an existing semantic AST. |
| `build_call_graph` | Extract a call graph from an existing tree. |
| `parse_and_compress` | Parse and compress in one request. |
| `parse_and_build_call_graph` | Parse and extract a call graph in one request. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `semantic_ast.py` |
| `python_api` | `tool.py` |

Combined operations are exposed through the JSON interface.

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"parse_source","params":{"source":"x = 1"}}' | python3 file-tools/semantic_ast/semantic_ast.py
```

## Behaviour and Constraints

- Deterministic and read-only.
- Supports Python source code.
- Uses 1-based line numbering and inclusive end-line values.
- Original source inclusion is optional and disabled by default.
- Invalid source produces structured errors.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_ast/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_ast)
