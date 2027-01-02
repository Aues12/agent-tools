# Semantic Observatory Pipeline

`semantic_observatory_pipeline` analyzes one Python file or source string and prepares JSON for Semantic Observatory.

## Overview

Use the pipeline to inspect a function's structure and local data flow together. The response keeps the analysis artifacts separate from the cards displayed in the UI, so you can change display rules or add an interpretation while preserving the original analysis.

## Capabilities

- Combine a [semantic AST](semantic-ast/index.md), [semantic cards](semantic-cards.md), a [data-flow graph](semantic-dfg.md) and a code property graph (CPG).
- Prepare searchable cards and filters for the Observatory UI.
- Check externally authored function interpretations against the source snapshot and function IDs.

## Operations

| Operation | Inputs and result |
| --- | --- |
| `analyze_source` | Analyze Python text in `source`. Optional `path` and `display_path` identify the source. |
| `analyze_file` | Read one local `path` using `encoding` (UTF-8 by default) and return the full analysis. |
| `adapt_for_ui` | Convert existing `semantic_cards` and an optional `data_flow_graph` into UI data. |
| `attach_recognition` | Combine an existing `analysis` with a `recognition` object and return an annotated copy. |

## Interfaces

All four operations accept [standard JSON requests](../../architecture/tool-contracts.md) through `semantic_observatory_pipeline.py`. Python callers can use the functions directly or pass a request to `run` in `tool.py`. The repository wrapper `./semantic-observatory analyze` also supports file analysis.

## Usage

From the repository root with Python 3.11 or later, analyze the bundled Python example. The shell saves the response to `role-analysis.json`, overwriting that path if it exists.

```bash
printf '%s\n' '{"operation":"analyze_file","params":{"path":"file-tools/semantic_observatory_pipeline/examples/basic_usage.py"}}' |
  python3 file-tools/semantic_observatory_pipeline/semantic_observatory_pipeline.py > role-analysis.json
python3 - <<'PY'
import json
from pathlib import Path

response = json.loads(Path("role-analysis.json").read_text(encoding="utf-8"))
if not response["success"]:
    raise SystemExit(response["error"])
print(sorted(response["result"]["artifacts"]))
PY
```

Expected output:

```text
['data_flow_graph', 'semantic_ast', 'semantic_cards', 'semantic_cpg']
```

Open the saved response in the [Semantic Observatory UI](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_observatory_ui/README.md) or inspect `result.ui.semanticCards` directly.

## Inputs and Outputs

Both analysis operations omit statement and block cards by default. Enable `include_statements` or `include_blocks` for more detail. Set `include_documentation` to `true` with the analysis extra installed (`uv sync --locked --extra analysis`) to extract structured Google docstrings. Line ranges are 1-based and inclusive.

For `attach_recognition`, pass the saved response's `result` as `analysis`. Set `recognition.sourceHash` to `analysis.source.contentHash` and key `recognition.functions` by function card ID. Each entry supplies a role, description and basis. The tool rejects mismatched hashes and unknown function IDs. The returned `recognition` record and matching UI cards carry the interpretations. The canonical `artifacts` stay unchanged.

## Behaviour and Constraints

The pipeline reads source and rule files locally. It writes no files and calls no model. The source hash identifies decoded text after newline normalization. Keep the analysis options and rules alongside the source for reproducibility.

The initial UI roles and phases are rule-based hints. Inspect a card's `classification` for the basis and limitations of those labels. Pass `rules_path` to either analysis operation or `adapt_for_ui` to select a different rules file.

## Further Reading

- [Tool contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_observatory_pipeline/SKILL.yaml)
- [Source and recognition workflow](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_observatory_pipeline)
- [Python example with function recognition](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_observatory_pipeline/examples/basic_usage.py)
