# code_symbol_index

Build a read-only, in-memory index of modules, classes and functions across
one project's [Semantic Cards](../semantic_cards/README.md) results.

## Operations and interfaces

Use Python functions in [tool.py](tool.py) or send one JSON request on stdin.

| Operation | Input | Result |
| --- | --- | --- |
| [build_index](examples/build_index.json) | `cards` as one result or a nonempty list of results | A JSON index with type, version and symbols keyed by ID |
| [find_symbol](examples/find_symbol.json) | `index`, `id` | One record, or a lookup error |
| [search_symbols](examples/search_symbols.json) | `index`, optional `name`, `kind`, `parent_id`, `scope` | Matching records in ID order, possibly empty |

Search combines exact, case-sensitive filters. Omit filters to list everything.
Use `kind="module"` for modules, `parent_id` for immediate members and `scope`
for all descendants excluding the scope itself. Unknown scope IDs fail.
Methods and nested functions use kind `function`. Blocks and statements are
skipped when identifying the closest enclosing symbol.

## JSON stdin / stdout

Send one JSON object with `operation` and `params` to `tool.py` on standard
input, then close stdin. The tool writes one JSON response to standard output.

1. Pass the `result` from Semantic Cards, or an array of such results, as
   `params.cards` in [build_index](examples/build_index.json).
2. Reuse the **build_index response's `result`** as `params.index` for every
   [find_symbol](examples/find_symbol.json) or [search_symbols](examples/search_symbols.json)
   request. The CLI keeps no state between requests.

### Request (stdin)

This complete request finds functions named `run` inside the example module.

```json
{
  "operation": "search_symbols",
  "params": {
    "index": {
      "type": "code_symbol_index",
      "version": "0.1.0",
      "symbols": {
        "function:example.py::run": {
          "id": "function:example.py::run",
          "name": "run",
          "qualified_name": "example.run",
          "kind": "function",
          "parent_id": "module:example.py",
          "source": {
            "path": "example.py",
            "line": 1,
            "end_line": 1
          }
        },
        "module:example.py": {
          "id": "module:example.py",
          "name": "example",
          "qualified_name": "example",
          "kind": "module",
          "parent_id": null,
          "source": {
            "path": "example.py",
            "line": 1,
            "end_line": 1
          }
        }
      }
    },
    "name": "run",
    "kind": "function",
    "scope": "module:example.py"
  }
}
```

### Response (stdout)

```json
{
  "success": true,
  "message": "search_symbols completed",
  "result": [
    {
      "id": "function:example.py::run",
      "name": "run",
      "qualified_name": "example.run",
      "kind": "function",
      "parent_id": "module:example.py",
      "source": {
        "path": "example.py",
        "line": 1,
        "end_line": 1
      }
    }
  ],
  "meta": {
    "operation": "search_symbols"
  }
}
```

A successful search with no matches returns `result: []` and exit code 0.
An unknown ID in `find_symbol` produces `success: false`, a `message`,
an `error` object with `type` and `message`, and exit code 1.

### Run the example

From the repository root, use shell redirection to send the same request to stdin.

```sh
python3 file-tools/code_symbol_index/tool.py < file-tools/code_symbol_index/examples/search_symbols.json
```

## Python API

Build once and reuse the result in Python. File reading belongs to the caller.

```python
from pathlib import Path
from semantic_cards.tool import cards_from_file
from code_symbol_index.tool import build_index, find_symbol, search_symbols

paths = sorted(Path("file-tools").glob("*/tool.py"))
cards = [cards_from_file(p, include_statements=False, include_blocks=False) for p in paths]
index = build_index(cards)
for hit in search_symbols(index, name="run", kind="function"):
    print(hit["id"], hit["source"]["line"])
print(find_symbol(index, "module:file-tools/semantic_cards/tool.py"))
```

Run with `PYTHONPATH=file-tools`. Direct lookup uses the ID map and filtered searches scan records.

## Data and limits

Supply path-backed results with `id_version: 2` and one module per result.
Use consistent path roots and block settings. Duplicate IDs, missing parents,
cycles and invalid line ranges are rejected at build time. Records retain
`id`, `name` (card title), `qualified_name`, `kind`, `parent_id` and
`source` (path, line and end_line, 1-based inclusive). Names can collide.
Keep the original cards for documentation and relations.

No source parsing, file writes, freshness checks or import resolution.
See [SKILL.yaml](SKILL.yaml) and [card identity](../../schemas/code-analysis/semantic-cards.md#semantic-card).
