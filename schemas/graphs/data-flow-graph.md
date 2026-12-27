# Data Flow Graph (DFG)

## semantic_dfg Result

A semantic DFG result represents local function-level value dependencies.

Required fields:

```text
type       string  Must be "data_flow_graph"
language   string  Source language, currently "python"
functions  array   Function-level DFG records
stats      object  Summary counts
```

Common fields:

```text
path      string|null
warnings  array
```

`semantic_dfg` is intentionally local and deterministic. It does not perform
type inference, interprocedural analysis, runtime tracing, SSA construction, or
symbolic phase inference.

## semantic_dfg Function

A semantic DFG function record describes value movement inside one local
function or method.

Required fields:

```text
id              string
name            string
qualified_name  string
nodes           array
edges           array
returns         array
```

Common fields:

```text
path      string|null
line      integer
end_line  integer
warnings  array
```

## semantic_dfg Node

A semantic DFG node represents a value, binding, input, output, literal, call
result, attribute, or unknown dependency.

Required fields:

```text
id     string
name   string
kind   string
scope  string
```

Common fields:

```text
flow_level  integer
depth       integer
lineno      integer
col_offset  integer
```

`flow_level` is the longest upstream value-flow distance inside the local
function DFG. Source-like nodes such as parameters, literals, and unresolved
unknown values usually have `flow_level: 0`. A node produced from upstream
values has `1 + max(source.flow_level)` across incoming DFG edges.

Common node kinds:

```text
parameter
binding
literal
call_result
return_value
attribute
unknown
```

An `attribute` node should preserve the complete statically identifiable path,
such as `self.width_mm` or `config.output.path`. If the receiver cannot be
identified deterministically, producers must not invent a complete path.

## semantic_dfg Edge

A semantic DFG edge represents dependency or production.

Required fields:

```text
source  string  Source DFG node id
target  string  Target DFG node id
kind    string
```

Common fields:

```text
operation  string|null
lineno     integer
```

Common edge kinds:

```text
depends_on
produces
returns
passes_to_call
```
