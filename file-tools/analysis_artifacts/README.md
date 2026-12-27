# analysis_artifacts

Save a JSON analysis result once and reuse it across sessions. For example,
you can reopen a [symbol index](../code_symbol_index/README.md) to find a
function without rebuilding the index or sending it through an agent's context.

Each saved result is an **artifact**. The tool stores the result under
`.analysis/` in your project and records its ID, path and checksums in
`.analysis/manifest.json`. You choose when to run the analysis and when to
save its output. Only `save_artifact` writes files.

## Save and reopen a result

Use Python 3.11+ with the standard library. [tool.py](tool.py) reads one JSON
request from stdin and writes one JSON response to stdout. Each invocation
starts a new process, so use the same trusted `project_root` across calls.

Try this request in an empty directory. The example saves a small project-wide
measurement. For a real analysis, put the producing tool's `result` object in
`params.artifact` and leave out the surrounding response envelope.

```json
{
  "operation": "save_artifact",
  "params": {
    "project_root": ".",
    "artifact": {"type": "metrics", "functions": 3},
    "producer": "example"
  }
}
```

The response gives you two ways to locate the saved result.

```json
{
  "success": true,
  "message": "save_artifact completed",
  "result": {
    "artifact_id": "metrics:project",
    "path": ".analysis/project/metrics.json",
    "status": "created"
  },
  "meta": {"operation": "save_artifact"}
}
```

Use the **ID** to load the result in a later call. Keep the **path** if you
plan to use a [Python file reference](#use-a-file-reference-in-python).

```json
{
  "operation": "load_artifact",
  "params": {"project_root": ".", "artifact_id": "metrics:project"}
}
```

To run both requests from the repository root in a temporary project, use
the bundled [save](examples/save_artifact.json) and [load](examples/load_artifact.json)
examples. The second response returns `{"type": "metrics", "functions": 3}`
in `result`.

```sh
tool_dir="$PWD/file-tools/analysis_artifacts"
project=$(mktemp -d) && (
  cd "$project" || exit 1
  python3 "$tool_dir/tool.py" < "$tool_dir/examples/save_artifact.json"
  python3 "$tool_dir/tool.py" < "$tool_dir/examples/load_artifact.json"
)
```

## Decide whether to reuse a result

Use [list_artifacts](examples/list_artifacts.json) to find IDs without reading
the saved payloads. Filter by `type`, `source` or `scope`. Use
[check_artifact](examples/check_artifact.json) for two independent checks.

| Question | Field | How to interpret it |
| --- | --- | --- |
| Is the saved file intact? | `integrity` | `valid` means the bytes match the manifest. Loading fails for `invalid` or `missing` files. |
| Does the source still match? | `freshness` | `fresh` means the source matches the save-time snapshot. Changed or missing sources are `stale`. Project-wide results are `unknown`. |

**An intact result can be stale.** Loading verifies integrity and type.
If your task requires current data, check freshness before reuse.

- For a **module**, add an existing project-relative `source` such as
  `"pkg/tool.py"` when saving. Pass `source_hash` captured at analysis time
  to detect edits between analysis and saving.
- For a **project**, omit `source`. The tool does not track dependencies
  across files. Changes to analysis settings and tool versions also fall
  outside the freshness check.

Each type and source pair has one saved result. Changing `parameters` does
not create a separate copy. Set `overwrite: true` only when you intend to
replace the registered result.

## Use a file reference in Python

With `file-tools` on your Python import path, the shared helper accepts either
an inline result or a reference to a file registered in the project manifest.
This example reuses the measurement saved above. From the same shell, start Python in the
temporary project with the following command.

```sh
(cd "$project" && PYTHONPATH="$tool_dir/.." python3)
```

```python
from analysis_artifacts import resolve_artifact

metrics = resolve_artifact(
    {"$ref": ".analysis/project/metrics.json"},
    project_root=".",
    expected_type="metrics",
)
print(metrics["functions"])  # 3
```

Resolve the reference before passing the result to another tool. Existing
consumers do not expand `$ref` automatically.

## Further reading

- [Operation parameters and return types](SKILL.yaml)
- [Storage layout, identity rules and recovery after interrupted writes](../../standards/ANALYSIS_ARTIFACT_SPEC.md)
- [Implementation](tool.py) and [tests](tests/test_tool.py)
