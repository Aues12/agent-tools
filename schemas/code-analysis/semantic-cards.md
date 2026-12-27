# Semantic Cards and Relations

## semantic_cards Result

A semantic cards result represents navigable cards and separate relation
records.

Required fields:

```text
type       string  Must be "semantic_cards"
language   string
root_ids   array
cards      array
relations  array
stats      object
```

Common fields:

```text
path  string|null
```

## Semantic Card

A Semantic Card is a localized interface to an observation target such as a
module, class, function, block, or statement.

Required fields:

```text
id              string
kind            string
title           string
depth           integer
level           integer
parent_id       string|null
children        array
qualified_name  string
trace           object
```

Common fields:

```text
surface  object
detail   object
```

Semantic Cards results with `id_version: 2` use `module:<path>` and
`<kind>:<path>::<local-name>`. Use the normalized AST path relative to the
agent-tools repository when inside it. Keep absolute paths outside it and
relative paths supplied in a prebuilt AST. Percent-encode the POSIX path
as UTF-8, leaving slashes and URI unreserved characters intact. Reserve
`<memory>` for pathless input, scoped to a single result. Preserve the
extension, punctuation and directory boundaries. Local names include
enclosing scopes and duplicate suffixes. Blocks and statements may use lines.
Use emitted IDs for all references within a result. Dotted qualified names
can collide. Do not join legacy IDs to new IDs by string substitution.

When requested, documented module, class and function cards may include
`surface.summary` and `detail.documentation`. The original `detail.docstring`
is preserved. Parameter `type` and `return_type` come from source annotations.
Section entries use `documented_type` for types stated in the docstring.

`depth` comes from structural traversal.

`level` comes from relation analysis where available. For function cards, it
should come from call graph height. Non-function container cards may lift level
from their children.

Minimum example:

```json
{
  "id": "function:example.py::main",
  "kind": "function",
  "title": "main",
  "depth": 1,
  "level": 3,
  "parent_id": "module:example.py",
  "children": [],
  "qualified_name": "example.main",
  "trace": {
    "path": "example.py",
    "line": 1,
    "end_line": 5
  }
}
```

## Semantic Relation

A semantic relation connects cards or links a card to an external target.

Required fields:

```text
kind       string
source_id  string
```

Target fields:

```text
target_id  string  Internal card target
target     string  External named target
```

At least one target field should normally be present.

Common fields:

```text
label  string
trace  object
```

Common relation kinds:

```text
contains
imports
inherits
calls
```
