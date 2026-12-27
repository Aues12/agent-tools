# Source Input and Semantic AST

## Source Input

Source input is usually not a schema result, but tools should represent it with
explicit fields when needed.

Common fields:

```text
source   string  Python source text
path     string  Optional source path
encoding string  File encoding, default utf-8 when applicable
```

## semantic_ast Result

A semantic AST result represents parsed source structure.

Required fields:

```text
type      string  Usually "module" for root results
language  string  Source language, currently "python"
body      array   Child semantic AST nodes
stats     object  Summary counts
```

Common fields:

```text
path        string|null
line        integer
end_line    integer
line_count  integer
docstring   string|null
```

Minimum example:

```json
{
  "type": "module",
  "language": "python",
  "path": "example.py",
  "line": 1,
  "end_line": 10,
  "body": [],
  "stats": {}
}
```

## semantic_ast Node

A semantic AST node represents one parsed structural unit.

Required fields:

```text
type  string
```

Common fields:

```text
name       string
line       integer
end_line   integer
body       array
docstring  string|null
```

Node-specific fields are allowed. For example, function nodes may include
`args`, class nodes may include `bases`, and import-from nodes may include
Python's relative import `level`.
