# Semantic Graph Viewer

Explore a `semantic_graph` v0.1.0 JSON file in your browser and follow relationships between nodes.

## Overview

Use the viewer to check how a workflow fits together or trace a concept back to its sources. The canvas shows the graph as a whole. Select a node to see its original ID, attributes and connections in the **Inspector**.

## Capabilities

- Find nodes by label, kind or ID and narrow the index by kind.
- Follow incoming and outgoing relationships, including cycles.
- Switch from **Classic** to **Study** to preview notes and read linked sources.

## Operations

| Task | Action |
| --- | --- |
| Open a graph | Choose **Load JSON graph** in **Index** or drop one JSON file onto the viewer. |
| Trace a relationship | Select a node, then choose an **Incoming** or **Outgoing** entry in the Inspector to visit the other endpoint. |
| Navigate by keyboard | Focus the canvas and use the arrow keys to select nearby nodes. In **Node index**, the arrows move through the list. |
| Read a card | Choose **Options → Study**. Hover for a preview, select a node, then activate it again to open its card. Press Escape to return to the graph. |
| Try a bundled graph | Choose **Options → Open study example** for working memory or **Open default example** for the BookBarcode workflow. Either replaces the current graph. |

## Interfaces

The viewer is a standalone React application. Start it with npm and use its browser controls. It reads a graph object directly, without a tool request or response envelope.

## Usage

From the repository root, use Node.js 24 or newer and npm to run the viewer and its tests.

```bash
cd visual-tools/semantic_graph_viewer
npm ci
npm run dev
```

Open the local URL printed by Vite. Opening `index.html` directly skips the TypeScript build.

Save the following as `workflow.json` and drop it onto the viewer.

```json
{
  "type": "semantic_graph",
  "version": "0.1.0",
  "graph_id": "workflow",
  "title": "Editorial workflow",
  "attributes": {},
  "revision": 3,
  "next_node_id": 3,
  "next_edge_id": 2,
  "nodes": [
    {"unique_id": 1, "label": "Draft", "kind": "step", "attributes": {}},
    {"unique_id": 2, "label": "Review", "kind": "step", "attributes": {}}
  ],
  "edges": [
    {"unique_id": 1, "source": 1, "target": 2, "kind": "precedes", "attributes": {}}
  ]
}
```

Select **Draft**. The Inspector should show one outgoing relationship to **Review**. Follow it to see the same relationship listed as incoming on **Review**.

To validate the application and build the static site, run these commands in a second terminal from the viewer directory.

```bash
npm test
npm run typecheck
npm run build
```

## Behaviour and Constraints

- **Validation** checks the graph before replacing the current view. If loading fails, check the error in **Index**. Node IDs must be unique among nodes, and edge IDs among edges. Both endpoints must reference existing nodes.
- **Study cards** use optional `attributes.card` content supplied by the graph author. Malformed card fields or card source URLs outside HTTP(S) prevent loading, even in Classic mode.
- **Local storage** retains the graph contents and view settings across refreshes. Clear the site's browser data to remove the saved session. If storage is unavailable or full, the viewer warns you and continues in memory.
- **Read-only display** preserves source records and endpoint order. Searching, filtering and moving around the canvas leave the input file unchanged.

## Further Reading

- [Semantic graph data contract](https://github.com/Aues12/agent-tools/blob/main/schemas/graphs/semantic-graph.md)
- [Viewer guide and Study card conventions](https://github.com/Aues12/agent-tools/blob/main/visual-tools/semantic_graph_viewer/README.md)
- [Viewer source](https://github.com/Aues12/agent-tools/tree/main/visual-tools/semantic_graph_viewer/src) and [input validator](https://github.com/Aues12/agent-tools/blob/main/visual-tools/semantic_graph_viewer/src/data/graph.ts)
- [Semantic Graph tool](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_graph/README.md) for creating and updating graphs
