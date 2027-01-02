# Semantic Graph

`semantic_graph` builds a graph one node or edge at a time and saves it as version 0.1.0 JSON.

## Overview

Use a terminal session to map a workflow, record relationships between concepts or assemble a graph for the [Semantic Graph Viewer](../visual-tools/semantic-graph-viewer.md). You supply the labels and the meaning of each relationship. The tool assigns IDs and checks that every edge connects existing nodes.

## Capabilities

- Keep one active graph in memory across commands.
- Store custom kinds and JSON attributes on records.
- Inspect the current revision, save a snapshot and reopen it in another session.

## Operations

| JSON or Python operation | Session command | Purpose |
| --- | --- | --- |
| `create_graph` | `new --graph-id ID` | Start an empty graph with a nonempty identifier. |
| `add_node` | `add-node --label LABEL` | Create a node and return its assigned ID. |
| `add_edge` | `add-edge --source ID --target ID` | Connect two nodes using their IDs. |

Session commands also include `show` for a summary, `show json` for the complete graph, `save PATH`, `open PATH`, `help` and `exit`. For reusable arguments, pass a JSON object file such as `add-node @file-tools/semantic_graph/examples/add_isbn_node.json`.

## Interfaces

- **Terminal session** runs `semantic_graph.py session` and accepts one command per line.
- **Standard JSON** runs `semantic_graph.py` without arguments. Pass the first response's `result` as `params.graph` for the first addition. After each addition, use `result.graph` for the next request and read the new record from `result.created`.
- **Python** exposes the three operations and the request dispatcher `run` in `tool.py`.

## Usage

From the repository root, create the editorial workflow used in the viewer example. Choose a fresh filename because `save` atomically replaces an existing file.

```bash
python3 file-tools/semantic_graph/semantic_graph.py session <<'END'
new --graph-id workflow --title "Editorial workflow"
add-node --label Draft --kind step
add-node --label Review --kind step
add-edge --source 1 --target 2 --kind precedes
show
save workflow.json
exit
END
```

The summary should read `graph workflow revision 3 nodes 2 edges 1`. Drop `workflow.json` into the [viewer](../visual-tools/semantic-graph-viewer.md#usage) or run `open workflow.json` in a new session to continue editing.

## Behaviour and Constraints

Node IDs and edge IDs each start at 1 and increase independently. In the example, node 1 is **Draft** and edge 1 is the **precedes** relationship. Each addition increments the graph revision.

The graph preserves endpoint order and accepts cycles, self-loops and parallel edges. Your application decides what endpoint order means. A missing endpoint raises a command error and the session stays open. Save before switching graphs or exiting to keep your changes.

## Further Reading

- [Tool contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_graph/SKILL.yaml)
- [Source and session examples](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_graph)
- [Semantic graph data contract](https://github.com/Aues12/agent-tools/blob/main/schemas/graphs/semantic-graph.md)
