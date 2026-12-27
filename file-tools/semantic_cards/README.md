# semantic_cards

Build deterministic semantic cards from Python semantic AST trees.

## What it does

- Uses `semantic_ast` as the source of truth for parsing
- Preserves containment through `parent_id` and `children`
- Emits graph-friendly `contains` relations separately
- Adds deterministic `imports`, `inherits`, and local `calls` relations
- Distinguishes structural `depth` from architectural `level`
- Keeps source audit data in `trace` instead of embedding source text
- Avoids expression-level cards in the first version
- Provides compact semantic views over existing card output

## Conceptual Alignment

In Semantic Observatory terms:

- A module, class, function, block, or statement is an observation target.
- A Semantic Card is a localized interface to that target.
- `semantic_ast` provides structural localization.
- `call_graph` provides relation localization.
- `semantic_cards` provides card/interface localization.
- `semantic_view` provides presentation localization.

## ID Standard

New results declare `id_version: 2`. IDs preserve the source path, including
directory punctuation, extensions and package initializers. The module has no
local suffix. See [identity rules](../../schemas/code-analysis/semantic-cards.md#semantic-card).
Pass the emitted ID to views and recognition requests. Old saved sets remain
readable with their own IDs. Regenerate cards and renew references before
combining files. The dotted `qualified_name` remains a display and search field.

```text
{kind}:{encoded_path}[::{local_name}]
```

Examples:

```text
module:file-tools/semantic_ast/tool.py
function:file-tools/semantic_ast/tool.py::run
class:file-tools/semantic_ast/parser.py::Parser
statement:file-tools/semantic_ast/tool.py::run@L74
```

Source location lives in `trace`:

```json
{
  "trace": {
    "path": "file-tools/semantic_ast/tool.py",
    "line": 62,
    "end_line": 91
  }
}
```

## Depth and Level

Semantic cards expose two separate vertical measurements:

- `depth`: structural nesting from the semantic AST containment tree
- `level`: architectural height from the local call graph

For function cards, `level` is the longest call-path height beneath that
function. Leaf functions have `level: 1`; callers have
`1 + max(callee levels)`.

## Entry points

- `tool.py`: core implementation and canonical import target
- `semantic_cards.py`: executable stdin/stdout JSON entrypoint

## Supported operations

### `cards_from_source`

```json
{
  "operation": "cards_from_source",
  "params": {
    "source": "def helper():\n    return 1\n",
    "path": "example.py",
    "include_statements": true
  }
}
```

### `cards_from_file`

```json
{
  "operation": "cards_from_file",
  "params": {
    "path": "file-tools/semantic_ast/tool.py",
    "encoding": "utf-8",
    "include_statements": true
  }
}
```

### `build_cards`

```json
{
  "operation": "build_cards",
  "params": {
    "tree": {
      "type": "module",
      "language": "python",
      "path": "example.py",
      "line": 1,
      "end_line": 1,
      "body": []
    }
  }
}
```

### `summary_view`

Build a compact overview from an existing semantic card result.

```json
{
  "operation": "summary_view",
  "params": {
    "cards": { "... semantic_cards result ..." },
    "max_relations": 10
  }
}
```

### `tree_view`

Build a compact text containment tree from an existing semantic card result.

```json
{
  "operation": "tree_view",
  "params": {
    "cards": { "... semantic_cards result ..." },
    "max_depth": 3,
    "include_statements": false,
    "include_blocks": false
  }
}
```

### `card_view`

Build a compact view for one card from an existing semantic card result.

```json
{
  "operation": "card_view",
  "params": {
    "cards": { "... semantic_cards result ..." },
    "card_id": "function:sample.py::main"
  }
}
```

## Output shape

```json
{
  "type": "semantic_cards",
  "language": "python",
  "path": "example.py",
  "id_version": 2,
  "root_ids": ["module:example.py"],
  "cards": [],
  "relations": [],
  "stats": {}
}
```

## Validation

```bash
python3 -m unittest discover -s file-tools/semantic_cards/tests
```

## Optional Google docstring parsing

From the repository root, run the example with the analysis extra.

```sh
uv run --locked --extra analysis python file-tools/semantic_cards/semantic_cards.py < file-tools/semantic_cards/examples/documentation.json
```

Set `include_documentation` to `true` on `cards_from_source`, `cards_from_file`
or `build_cards`. The default is false. Griffe parses existing AST docstrings
without importing the analyzed code. Cards without docstrings stay unchanged.

- `surface.summary` holds the first line. `detail.docstring` retains the original AST text.
- `detail.documentation` can include summary, description and lists of parameters,
  returns, raises and attributes. Each entry includes a description and may
  include a name and a docstring-derived `documented_type`.
- Parameter `type` and overall `return_type` use supported source annotations
  (names, dotted names, constants, generic types and unions) when available.
- `card_view` exposes the short summary and the structured documentation.
- Missing Griffe or a parser exception produces `documentation.warnings`.
  Malformed sections can yield partial results with Griffe diagnostics on stderr.
  Unsupported section kinds appear in `unparsed_sections`.

Run the full suite with `uv run --locked --extra analysis python -m unittest discover -s file-tools/semantic_cards/tests`.
