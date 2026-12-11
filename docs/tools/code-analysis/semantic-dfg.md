# Semantic DFG

`semantic_dfg` builds deterministic local data-flow graphs from Python semantic AST structures.

## Overview

Semantic DFG represents how values enter, transform, and leave individual Python functions.

While Control Flow Graph describes possible transfers of control, Data Flow Graph describes dependencies between values.

It provides a structural representation of value origins, transformations, and dependencies within a local function scope.

## Capabilities

- Construct function-level data-flow graphs.
- Identify value origins and dependencies.
- Represent value transformations through operations and function calls.
- Identify function inputs and returned values.
- Preserve static attribute paths.
- Calculate local value-flow levels.
- Produce compact human-readable summaries.

## Operations

| Operation | Description |
| --- | --- |
| `build_dfg` | Build data-flow graphs from an existing semantic AST. |
| `build_dfg_from_source` | Parse Python source and build data-flow graphs. |
| `build_dfg_from_file` | Parse a Python file and build data-flow graphs. |
| `summarize_dfg` | Convert DFG results into human-readable summaries. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `semantic_dfg.py` |
| `python_api` | `tool.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"build_dfg_from_source","params":{"source":"def parse_file(path):\n    text = read_file(path)\n    tree = ast.parse(text)\n    return tree\n","path":"example.py"}}' | python3 file-tools/semantic_dfg/semantic_dfg.py
```

The corresponding Python function is:

```python
def parse_file(path):
    text = read_file(path)
    tree = ast.parse(text)
    return tree
```

The data-flow relationships can be summarized as:

```text
path -> text via read_file
text -> tree via ast.parse
tree -> return_value via return
```

![Data dependencies and transformations within a function.](images/dfg-example.svg)

## Data Model

The result contains individual function-level data-flow graphs.

Each function graph may contain:

| Component | Purpose |
| --- | --- |
| `nodes` | Values, bindings, inputs, outputs, and dependencies. |
| `edges` | Relationships between values. |
| `returns` | Identifiers associated with returned values. |
| `warnings` | Reported limitations of the analysis. |

Nodes contain identifiers, names, kinds, scope information, structural depth, flow level, and source locations where applicable.

Edges identify source and target nodes, the relationship kind, and the associated operation where available.

### Flow Level and Depth

Semantic DFG distinguishes value-flow distance from structural nesting.

| Property | Meaning |
| --- | --- |
| `flow_level` | Local value-flow distance. |
| `depth` | Structural nesting within a function. |

For the preceding example:

| Value | Flow Level |
| --- | --- |
| `path` | 0 |
| `text` | 1 |
| `tree` | 2 |
| `return_value` | 3 |

Function parameters have a structural depth of 0, top-level body nodes have a depth of 1, and nested block nodes have greater depths.

![Conceptual illustration of independent flow level and structural depth.](images/dfg-flow-level-and-depth.svg)

DFG `flow_level` should not be confused with Semantic Cards `level`, which represents architectural height derived from relation analysis.

### Attribute Dependencies

Static attribute reads preserve their complete attribute paths.

For example:

```python
available = self.width_mm - config.margin.left_mm
```

Both attribute paths can be represented as source nodes contributing to `available`.

These nodes use `kind: "attribute"`.

Dynamic receiver resolution remains outside the scope of the analysis.

## Architecture

Semantic DFG consumes normalized semantic AST trees rather than parsing Python syntax independently.

The graph builder constructs local data-flow representations. The summarizer provides compact textual representations of the resulting graphs.

![From source code to data-flow representation and optional summary.](images/semantic-dfg-architecture.svg)

## Behaviour and Constraints

- Deterministic and read-only.
- Local to Python function scopes.
- Uses 1-based, inclusive source line ranges.
- Does not perform type inference, interprocedural analysis, SSA construction, runtime tracing, or symbolic phase inference.
- Does not attempt dynamic receiver resolution.

The graph represents statically extracted value dependencies rather than observed runtime values.

## Related Tools

- [AST Parsing](semantic-ast/ast-parsing.md) produces the normalized input structures.
- [Semantic CFG](semantic-cfg.md) represents local control flow.
- [Semantic Cards](semantic-cards.md) provides localized code representations and architectural relationships.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_dfg/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_dfg)
