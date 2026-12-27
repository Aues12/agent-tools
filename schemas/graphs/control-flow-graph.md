# Control Flow Graph (CFG)

## semantic_cfg Result

A semantic CFG result represents local function-level control flow.

Required fields:

```text
type       string  Must be "control_flow_graph"
language   string  Source language, currently "python"
functions  array   Function-level CFG records
stats      object  Summary counts
```

Common fields:

```text
path      string|null
warnings  array
```

`semantic_cfg` is intentionally local and deterministic. It does not perform
type inference, interprocedural analysis, runtime tracing, symbolic execution,
path feasibility proofs, or SSA construction.

## semantic_cfg Function

A semantic CFG function record describes possible execution transitions inside
one local function or method.

Required fields:

```text
id              string
name            string
qualified_name  string
entry           string
exit            string
nodes           array
edges           array
```

Common fields:

```text
path      string|null
line      integer
end_line  integer
exits     array
warnings  array
```

## semantic_cfg Node

A semantic CFG node represents an entry point, exit point, statement, branch,
loop, jump, return, raise, or join point.

Required fields:

```text
id     string
kind   string
label  string
scope  string
```

Common fields:

```text
depth     integer
line      integer
end_line  integer
```

Common node kinds:

```text
entry
exit
statement
branch
loop
return
raise
break
continue
join
```

## semantic_cfg Edge

A semantic CFG edge represents a possible transfer of control.

Required fields:

```text
source  string  Source CFG node id
target  string  Target CFG node id
kind    string
```

Common fields:

```text
condition  string|null
lineno     integer
```

Common edge kinds:

```text
next
branch_true
branch_false
loop_body
loop_exit
loop_back
break
continue
return
exception
```
