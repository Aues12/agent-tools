# Call Graph

`call_graph` extracts deterministic local function call relationships from semantic AST trees.

## Overview

Call Graph provides a structural view of how functions and methods invoke one another.

It is useful for navigating source code, inspecting local dependencies, and exploring the hierarchical organization of functions.

## Capabilities

- Identify functions and methods.
- Extract direct function calls.
- Distinguish local and external calls.
- Identify graph roots and leaves.
- Compute architectural levels.
- Produce a readable call tree.

## Operations

| Operation | Description |
| --- | --- |
| `build_call_graph` | Extract a call graph from an existing semantic AST. |
| `parse_and_build_call_graph` | Parse source and extract a call graph through the parent tool. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `parent_stdin_json` | `../semantic_ast.py` |
| `python_api` | `call_graph.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"parse_and_build_call_graph","params":{"source":"def main():\n    helper()\n\ndef helper():\n    pass\n"}}' | python3 file-tools/semantic_ast/semantic_ast.py
```

The corresponding readable call tree is:

```text
main
└── helper
```

## Inputs and Outputs

The `build_call_graph` operation accepts a semantic AST through the `tree` parameter.

The combined operation accepts Python source text or a file path.

The resulting graph includes:

- Nodes.
- Edges.
- Roots.
- Leaves.
- A readable call tree.

## Architectural Levels

The `level` attribute represents the longest local call-path height beneath a function.

For acyclic call relationships:

- Leaf functions have level 1.
- Calling functions have a level equal to one plus the maximum level of their local callees.

![Acyclic call graph: main at level 3 calls process at level 2, which calls read and write at level 1.](../images/call-graph-levels.svg)

Functions involved in a call cycle are grouped into a strongly connected component and assigned the same architectural level. During call tree rendering, repeated nodes along the current path are marked as cycles and traversal stops at that point.

Grouping is used for level computation only; individual nodes and edges remain in the graph output.

## Behaviour and Constraints

- Deterministic and read-only.
- Extracts static local call relationships.
- Resolves local `self.method()` calls where possible.
- Does not model dynamic dispatch or runtime behaviour.

The resulting graph represents statically identifiable relationships, not a complete record of runtime execution.

## Related Tools

- [AST Parsing](ast-parsing.md) produces the input tree.
- [Semantic AST](index.md) provides the unified interface.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_ast/call_graph/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_ast/call_graph)
