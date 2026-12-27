# Code Property Graph (CPG)

## semantic_cpg Result

A semantic CPG result represents a unified graph surface over semantic AST, CFG,
DFG, and call graph outputs.

Required fields:

```text
type    string  Must be "semantic_code_property_graph"
nodes   array   Unified CPG nodes
edges   array   Unified CPG edges
stats   object  Summary counts
```

Common fields:

```text
language    string
path        string|null
warnings    array
provenance  object
```

`semantic_cpg` is intentionally a merger and provenance-preserving analysis
surface. It does not replace the source analysis schemas and does not perform
type inference, symbolic execution, runtime tracing, or path feasibility
proofs.

## semantic_cpg Node

A semantic CPG node wraps a structural unit or a node from an upstream analysis.

Required fields:

```text
id      string
kind    string
label   string
origin  object
```

Common fields:

```text
scope       string|null
trace       object
properties  object
```

`origin.tool` identifies the upstream source, such as `semantic_ast`,
`semantic_cfg`, `semantic_dfg`, `call_graph`, or `semantic_cpg` for merge-created
links.

Common node kinds:

```text
module
class
function
ast_statement
control_entry
control_exit
control_statement
control_branch
control_loop
control_join
control_return
control_raise
control_jump
value_parameter
value_binding
value_literal
value_call_result
value_return
value_unknown
```

## semantic_cpg Edge

A semantic CPG edge represents containment, local control flow, local data flow,
local calls, or cross-analysis correspondence.

Required fields:

```text
source  string
target  string
kind    string
origin  object
```

Common fields:

```text
condition   string|null
trace       object
properties  object
```

Common edge kinds:

```text
contains
has_cfg_node
has_dfg_node
calls
control_next
control_branch_true
control_branch_false
control_loop_body
control_loop_exit
control_loop_back
control_break
control_continue
control_return
control_exception
data_depends_on
data_produces
data_returns
data_passes_to_call
corresponds_to
```

`corresponds_to` edges should include an origin reason such as
`same_source_span`. They connect related upstream analysis nodes without
collapsing them into a single node.
