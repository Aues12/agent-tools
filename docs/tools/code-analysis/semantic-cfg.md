# Semantic CFG

`semantic_cfg` builds deterministic local control-flow graphs from Python semantic AST structures.

## Overview

Semantic CFG represents the possible transfers of control within individual Python functions.

While Call Graph describes relationships between functions, Control Flow Graph describes how execution may proceed within a function.

It provides a structural representation of branches, loops, termination points, and changes in local execution flow.

![Conceptual comparison of inter-function call relationships and intra-function control flow.](images/call-graph-vs-cfg.svg)

## Capabilities

- Construct function-level control-flow graphs.
- Identify entry and exit points.
- Represent conditional branches and join points.
- Represent loops and their back edges.
- Identify control transfers such as `return`, `raise`, `break`, and `continue`.
- Produce compact human-readable summaries.
- Report limitations through structured warnings.

## Operations

| Operation | Description |
| --- | --- |
| `build_cfg` | Build control-flow graphs from an existing semantic AST. |
| `build_cfg_from_source` | Parse Python source and build control-flow graphs. |
| `build_cfg_from_file` | Parse a Python file and build control-flow graphs. |
| `summarize_cfg` | Convert CFG results into human-readable summaries. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `semantic_cfg.py` |
| `python_api` | `tool.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"build_cfg_from_source","params":{"source":"def choose(flag):\n    if flag:\n        return 1\n    return 0\n","path":"example.py"}}' | python3 file-tools/semantic_cfg/semantic_cfg.py
```

The corresponding Python function is:

```python
def choose(flag):
    if flag:
        return 1
    return 0
```

The resulting graph represents two possible execution paths, depending on the condition.

![Control-flow representation of choose(flag), including the if join node.](images/cfg-example.svg)

## Data Model

The `control_flow_graph` result contains individual function graphs, analysis warnings, and aggregate statistics.

Each function graph contains:

| Component | Purpose |
| --- | --- |
| `entry` | Function entry point. |
| `exit` | Function exit point. |
| `nodes` | Statements and structural control-flow points. |
| `edges` | Possible transfers of control between nodes. |
| `warnings` | Reported limitations of the analysis, when present. |

Nodes contain identifiers, kinds, labels, scope information, and source locations where applicable.

Edges identify source and target nodes, the kind of control transfer, and an optional condition.

### Control Flow Relationships

| Edge Kind | Meaning |
| --- | --- |
| `next` | Sequential control flow. |
| `branch_true` | True branch of a condition. |
| `branch_false` | False branch of a condition. |
| `loop_body` | Entry into a loop body. |
| `loop_back` | Return to the loop header. |
| `loop_exit` | Exit from a loop condition. |
| `return` | Transfer to the function exit. |
| `exception` | Modeled exceptional control flow. |
| `break` | Transfer out of a loop. |
| `continue` | Transfer to the loop header. |

## Architecture

Semantic CFG consumes normalized semantic AST trees rather than parsing Python syntax independently.

The graph builder constructs local control-flow representations. The summarizer provides a compact textual representation of the resulting graphs.

![Python source to semantic AST, CFG builder, control flow graph, and optional summary.](images/semantic-cfg-architecture.svg)

## Behaviour and Constraints

- Deterministic and read-only.
- Local to Python function scopes.
- Uses 1-based, inclusive source line ranges.
- Exception handling and asynchronous loops are partially modeled and may produce warnings.
- Does not perform interprocedural analysis, symbolic execution, type inference, SSA construction, runtime tracing, or path feasibility proofs.

The graph represents statically modeled control-flow possibilities, not a verified record of runtime execution.

## Related Tools

- [AST Parsing](semantic-ast/ast-parsing.md) produces the normalized input structures.
- [Call Graph](semantic-ast/call-graph.md) describes call relationships between functions.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_cfg/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_cfg)
