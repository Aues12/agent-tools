# Call Graph

## call_graph Result

A call graph result represents direct local function-call relationships.

Required fields:

```text
type    string  Must be "call_graph"
nodes   array   Call graph nodes
edges   array   Call graph edges
roots   array   Node ids with no incoming local calls
leaves  array   Node ids with no outgoing local calls
stats   object  Summary counts
```

Common fields:

```text
path  string|null
tree  string
```

## call_graph Node

A call graph node represents one local function or method.

Required fields:

```text
id              string
name            string
qualified_name  string
calls           array
external_calls  array
level           integer
```

Common fields:

```text
scope     string|null
path      string|null
line      integer
end_line  integer
```

`level` is the longest local call-path height beneath the node. Leaf nodes have
`level: 1`.

## call_graph Edge

A call graph edge represents one resolved local call.

Required fields:

```text
caller  string  Source function id
callee  string  Target function id
call    string  Original call surface
```

Edges should refer only to local/internal calls already resolved by the call
graph tool. External calls belong in `external_calls` on the node.
