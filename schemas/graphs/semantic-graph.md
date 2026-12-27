# Semantic Graph

## semantic_graph Result

A semantic graph represents caller-supplied entities and relations. The v0.1.0
base model imposes no direction, acyclicity, or domain rules. Only structural
fields are standardized; `kind` values remain open strings so an LLM or
workflow can introduce vocabulary as needed.

Required graph fields:

```text
type          string   Must be "semantic_graph"
version       string   Schema version; "0.1.0" for this contract
graph_id      string   Stable graph identifier
title         string or null
attributes    object
revision      integer  Increases after each mutation
next_node_id  integer  Next graph-local node identity
next_edge_id  integer  Next graph-local edge identity
nodes         array
edges         array
```

Required node fields:

```text
unique_id   integer  Positive and unique among nodes in the graph
label       string
kind        string
attributes  object
```

Required edge fields:

```text
unique_id   integer  Positive and unique among edges in the graph
source      integer  Existing node unique_id
target      integer  Existing node unique_id
kind        string
label       string or omitted
attributes  object
```

Node and edge counters form separate namespaces, start at 1, and move
monotonically. `source` and `target` preserve endpoint order, but the base model
does not interpret this order as direction. Cycles, self-loops, and parallel
edges are valid at this layer. Specialized graph models may add stricter rules
in later schema versions.

The expected transformations are:

```text
source path                  -> semantic_ast.path
semantic_ast.path            -> semantic_card.trace.path
semantic_ast line/end_line   -> semantic_card.trace.line/end_line
semantic_card.trace          -> semantic_view.location
semantic AST containment     -> card.parent_id and card.children
semantic AST containment     -> contains relations
semantic AST statements      -> semantic_cfg nodes and edges
semantic AST expressions     -> semantic_dfg nodes and edges
call_graph edges             -> calls relations
call_graph node.level        -> function card.level
semantic_cfg node.depth      -> local structural depth for CFG consumers
semantic_dfg node.flow_level -> value-flow distance for DFG consumers
semantic_dfg node.depth      -> local structural depth for DFG consumers
semantic_cpg origin          -> analysis provenance for projection consumers
semantic_cpg corresponds_to  -> source-span links between analysis nodes
AST traversal depth          -> card.depth
```

`depth` and `level` must not be collapsed:

```text
depth = structural nesting in a containment tree
level = architectural height in a relation graph
```

DFG value-flow position uses `flow_level` instead of `level` so it is not
confused with call graph or card architectural height.

DFG nodes may also expose `depth`, which is local structural nesting inside the
function DFG. Parameters usually have `depth: 0`; top-level statements inside a
function usually produce nodes with `depth: 1`; nested block statements increase
that value.

CFG nodes may also expose `depth`, which is local structural nesting inside the
function CFG. Entry and exit nodes usually have `depth: 0`; top-level statements
inside a function usually have `depth: 1`; nested branch and loop body nodes
increase that value.
