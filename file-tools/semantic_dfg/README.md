# semantic_dfg

`semantic_dfg` builds deterministic local data-flow graphs from Python semantic
AST trees.

Use it to see where a value enters a function, which values an operation
depends on, and what the function returns. The tool takes normalized output
from [semantic_ast](../semantic_ast/README.md). Source and file operations can
parse the input for you.

Analysis stays within each function. Cross-function tracing, type inference,
runtime tracing, SSA, and symbolic phase inference are outside its scope.
When Python syntax limits the analysis, the result can include a partial graph
and warnings.

## Quick start

From the repository root, use Python 3.11 or later.

```sh
printf '%s\n' '{"operation":"build_dfg_from_file","params":{"path":"file-tools/semantic_dfg/examples/parse_file.py"}}' |
  python3 file-tools/semantic_dfg/semantic_dfg.py
```

The response contains a `data_flow_graph` under `result`, with nodes and edges
grouped by function. See the [DFG specification](../../schemas/graphs/data-flow-graph.md#semantic_dfg-result)
for field definitions.

| Operation | Use it when you have |
| --- | --- |
| `build_dfg` | A normalized semantic AST module tree |
| `build_dfg_from_source` | Python source as text |
| `build_dfg_from_file` | A Python file path |
| `summarize_dfg` | A DFG result you want to read as a text summary |

See [SKILL.yaml](SKILL.yaml) for request parameters and
[examples/basic_usage.py](examples/basic_usage.py) for a Python example that
builds and summarizes a graph.

## Example

Input:

```python
def parse_file(path):
    text = read_file(path)
    tree = ast.parse(text)
    return tree
```

DFG summary:

```text
path -> text via read_file
text -> tree via ast.parse
tree -> return_value via return
```

The generated nodes also include `flow_level`, a DFG-specific value-flow
distance:

```text
path          flow_level 0
text          flow_level 1
tree          flow_level 2
return_value  flow_level 3
```

`flow_level` should not be confused with semantic card `level`, which describes
architectural height from relation analysis.

Nodes also include `depth`, a local structural nesting value:

```text
function parameters  depth 0
top-level body nodes depth 1
nested block nodes   depth 2+
```

Static attribute reads retain their complete path as source nodes:

```text
self.width_mm ───────────→ available
config.margin.left_mm ──→ available
```

These nodes use `kind: "attribute"`. Dynamic receiver resolution remains out
of scope; the analyzer falls back to dependencies it can extract without
guessing.

## Related tools

[Semantic CPG](../semantic_cpg/README.md) combines DFG with other code analyses.
The [Observatory pipeline](../semantic_observatory_pipeline/README.md) uses DFG
to show local value flow alongside semantic cards.

See [AGENTS.md](AGENTS.md) for development instructions and
[IMPROVEMENT_IDEAS.md](IMPROVEMENT_IDEAS.md) for future ideas.
