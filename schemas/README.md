# Schemas

See the [schema specification](../standards/SCHEMA_SPEC.md) for shared rules,
pipeline semantics and compatibility requirements.

## Source code and cards

- [Source input, Semantic AST result and nodes](code-analysis/semantic-ast.md)
- [Semantic Cards](code-analysis/semantic-cards.md) · [Card identity](code-analysis/semantic-cards.md#semantic-card) · [Relations](code-analysis/semantic-cards.md#semantic-relation)
- [Semantic View](code-analysis/semantic-view.md) · [Summary](code-analysis/semantic-view.md#summary_view) · [Tree](code-analysis/semantic-view.md#tree_view) · [Card](code-analysis/semantic-view.md#card_view)

## Graphs

- [Semantic Graph](graphs/semantic-graph.md) for caller-authored graphs
- [Call Graph](graphs/call-graph.md)
- [Data Flow Graph (DFG)](graphs/data-flow-graph.md)
- [Control Flow Graph (CFG)](graphs/control-flow-graph.md)
- [Code Property Graph (CPG)](graphs/code-property-graph.md)

## Observatory

- [Analysis result](observatory/observatory-analysis.md) · [Source identity and role labels](observatory/observatory-analysis.md#source-identity-and-role-labels) · [Agent interpretations](observatory/observatory-analysis.md#agent-interpretations)
- [UI card](observatory/observatory-card.md) · [JSON Schema](observatory/observatory-card.schema.json)

## Other analysis outputs

| Operation | Result `type` | Contents |
| --- | --- | --- |
| [`adapt_for_ui`](../file-tools/semantic_observatory_pipeline/README.md) | `semantic_observatory_ui_data` | The same display data found in an analysis result's `ui` field |
| [`summarize_cfg`](../file-tools/semantic_cfg/README.md#summarize_cfg) | `control_flow_summary` | Control-flow counts and per-function summaries |
| [`summarize_dfg`](../file-tools/semantic_dfg/README.md#quick-start) | `data_flow_summary` | Data-flow counts and per-function summaries |
| [`summarize_cpg`](../file-tools/semantic_cpg/README.md#summarize_cpg) | `semantic_cpg_summary` | Node and edge counts by kind |
