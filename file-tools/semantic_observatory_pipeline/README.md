# Semantic Observatory pipeline

This tool turns one Python file into structured analysis JSON. Codex or another
agent can interpret the result, then attach its function roles and explanations
as a separate record. The tool itself is deterministic: it does not call a
model, start a server, or write a file.

```txt
Python source + role-definition-rules.json → role-analysis.json
LLM interpretation                     → llm-recognized-roles.json
role-analysis.json + llm-recognized-roles.json → observatory.json
```

All operations use the [standard stdin/stdout envelope](../../USE_TOOL.md).
The optional [UI](../semantic_observatory_ui/README.md) opens the saved JSON.

## Analyze a file

From the repository root, with Python 3.11+:

```bash
./semantic-observatory analyze path/to/source.py -o role-analysis.json
./semantic-observatory view
```

The `view` command starts the local Vite viewer. First install its dependencies
once with `cd file-tools/semantic_observatory_ui && npm ci`. Use `--rules PATH`
with `analyze` to select another role definition file. The short command is a
developer convenience; agents can keep using the stdin/stdout contract:

```bash
printf '%s\n' '{"operation":"analyze_file","params":{"path":"file-tools/semantic_observatory_pipeline/examples/basic_usage.py"}}' |
  python3 file-tools/semantic_observatory_pipeline/semantic_observatory_pipeline.py > role-analysis.json
```

`role-analysis.json` is the standard tool response. Its `result` contains:

- `source`: the display path and SHA-256 hash of the decoded source text.
- `artifacts`: canonical semantic AST, cards, data-flow graph, and CPG.
- `ui`: cards and filters prepared for the optional viewer. Their initial
  `role` and `phase` labels are rule-based display hints, not behavioral facts.

The default display rules live in [role-definition-rules.json](role-definition-rules.json).
Edit that file to change keyword precedence, structural roles, fallbacks, or
phase mappings. To use another rules file, pass `rules_path` in `params` for
`analyze_file`, `analyze_source`, or `adapt_for_ui`. Rules are validated before
classification. Saved analysis JSON is not changed when rules are edited.

`analyze_source` accepts source text in the same envelope. By default the
pipeline omits low-level statement and block cards; set `include_statements`
or `include_blocks` to `true` when needed. Canonical artifacts remain separate
from display metadata.

## Attach agent interpretations

After reading the source and analysis, Codex can create a small
`llm-recognized-roles.json` file. It must name the source snapshot it interpreted:

```json
{
  "sourceHash": "<analysis.result.source.contentHash>",
  "functions": {
    "function:example.py::add": {
      "role": "Calculator",
      "description": "Adds two values.",
      "basis": "The return expression sums the two arguments."
    }
  }
}
```

The function ID above is illustrative; copy actual IDs from
`role-analysis.result.ui.semanticCards`. `attach_recognition` requires a matching
`sourceHash`, known function card IDs, and non-empty `role`, `description`, and
`basis` strings. It validates the complete input before returning a new JSON
result. It never changes the supplied analysis or its canonical artifacts.

For example, Codex can send the two saved objects through stdin:

```bash
python3 - <<'PY' | python3 file-tools/semantic_observatory_pipeline/semantic_observatory_pipeline.py > observatory.json
import json

with open("role-analysis.json", encoding="utf-8") as file:
    analysis = json.load(file)["result"]
with open("llm-recognized-roles.json", encoding="utf-8") as file:
    recognition = json.load(file)
print(json.dumps({
    "operation": "attach_recognition",
    "params": {"analysis": analysis, "recognition": recognition},
}))
PY
```

The output keeps observations under `result.artifacts` and interpretations
under `result.recognition`. Matching UI cards project the agent's role,
description, and short basis. Their `phase` is `null`; untouched cards keep
their rule-based labels. Source docstrings remain separate in
`sourceDescription`.

## Scope and provenance

The rule-based `classification` record remains on every UI card, even after an
agent interpretation is attached. It identifies the fallback method
`flat_view_role_phase_v1`, its name or kind hints, candidates, and limitations.
It is not an independent confirmation of the agent's interpretation.

`source.contentHash` identifies the analyzed UTF-8 source text, not tool
versions, analysis options, or correctness. For file analysis, Python's text
reading normalizes newlines before hashing; the hash is not of the original
file bytes. Keep the source and its revision when reproducibility matters.
See [Epistemic Grounding](../../memory/semantic_observatory/epistemic-grounding.md)
for the distinction between observation and interpretation.

Run `python3 -m unittest discover -s file-tools/semantic_observatory_pipeline/tests`
for the tool's tests. The [local contract](SKILL.yaml) lists all operations and
side effects.

## Structured source documentation

From the repository root, generate a new analysis with the optional analysis extra.

```sh
uv run --locked --extra analysis python semantic-observatory analyze example.py --documentation -o documented.json
```

Open the JSON in Observatory and select a card in Overview. The pipeline option
`include_documentation: true` on `analyze_source` or `analyze_file` adds
`documentation` to documented UI cards. It defaults to false. Source annotations
and docstring types are separate. Expand Original docstring for the full text.
Older files keep their source description. Missing Griffe yields a warning.
