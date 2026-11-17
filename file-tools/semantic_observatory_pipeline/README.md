# Semantic Observatory pipeline

`semantic_observatory_pipeline` analyzes one Python source file at a time. It
combines structural analysis tools, preserves their outputs, and prepares cards
for the [Semantic Observatory UI](../semantic_observatory_ui/README.md). Use it
when you want to inspect a file's functions, relationships, and data flow in
one result. Model-backed role recognition is optional.

```txt
source.py
  -> semantic_ast
  -> semantic_cards
  -> semantic_dfg
  -> semantic_cpg
  -> optional function recognition
  -> UI cards
```

## Try it

From the repository root, with Python 3.11+:

```bash
python3 file-tools/semantic_observatory_pipeline/semantic_observatory_pipeline.py <<'JSON'
{
  "operation": "analyze_source",
  "params": {
    "path": "example.py",
    "source": "def add(a, b):\n    return a + b\n"
  }
}
JSON
```

The response contains canonical analysis under `result.artifacts` and cards
under `result.ui`. You can also call the Python API:

```bash
PYTHONPATH=file-tools/semantic_observatory_pipeline python3 - <<'PY'
from tool import analyze_source

result = analyze_source("def add(a, b):\n    return a + b\n", path="example.py")
print([card["name"] for card in result["ui"]["semanticCards"] if card["kind"] == "function"])
PY
```

## What the result contains

`artifacts` holds the original analysis outputs:

```txt
semantic_ast      structural localization
semantic_cards    card/interface localization
data_flow_graph   local value-flow localization
semantic_cpg      unified analysis graph for projection layers
```

`ui` holds cards adapted from semantic cards and DFG data. The CPG remains a
canonical artifact for other projections; this UI does not currently display
it. The pipeline does not mutate source files or the canonical card artifact.

By default, cards focus on modules, classes, and functions:

```txt
include_statements = false
include_blocks     = false
```

This omits low-level statement and control-flow block cards such as `if` and
`try`. Callers can enable them with the two parameters above.

## Optional model recognition

With no model configured, the pipeline suggests roles using card kinds and
function-name keywords. It then maps those roles to display phases. These
labels are presentation hints, not claims that the code behaves as its name
suggests.

To recognize a function's role from its code and context, configure a
chat-completions-compatible endpoint before starting the pipeline or UI server:

```bash
export SEMANTIC_RECOGNITION_URL=http://127.0.0.1:11434/v1/chat/completions
export SEMANTIC_RECOGNITION_MODEL=your-installed-model
```

`SEMANTIC_RECOGNITION_API_KEY` is optional. The URL must be the full endpoint,
not a base URL. When both variables are set, each function sends its source
span, arguments, return annotation, docstring, and card relations to that
endpoint. The model returns a short role, description, and basis. Each function
gets one request with a 20-second timeout. If a request fails or its response
is invalid, that function falls back to the rule-based suggestion.

A model-recognized function has no automatically assigned phase (`phase: null`).
Other cards and fallback functions retain their rule-based display phases.
The model endpoint may receive source-derived text; choose and configure it
accordingly. The UI [saves completed scenes](../semantic_observatory_ui/README.md#save-and-reopen-a-scene)
so reopening one does not repeat model requests.

## Reading a UI card

- `name` is the source name. `role` is the displayed suggestion.
- `sourceDescription` keeps the full docstring content when analyzing source;
  `inferredDescription` holds a model-generated description when available.
  `summary` is a short display preview.
- `recognition` records the pipeline's suggestion method, role, brief basis,
  and model name when used. A failed model request is marked
  `model_unavailable` and uses the rule-based role.
- `classification` always records the legacy deterministic role and phase
  calculation, even when `role` displays a model suggestion. It is not a
  second model opinion.

The UI lets a user correct a displayed role and description. It saves those
corrections in the UI scene, leaving model output, source docstrings, and
canonical artifacts intact. **Analyze again** starts fresh from the source.

## Rule-based classification record

Every UI card includes `classification`, whether or not a model was used. It
records the older rule-based calculation separately from the displayed
`role` and `phase`:

* `method`: `flat_view_role_phase_v1`, identifying the ordered rule set.
* `scope`: `card_display`; `targetId`: the associated card identifier.
* `role`: `value`, `status` (`heuristic` or `fallback`), `basis`, `evidence`,
  ordered `candidates`, and `ambiguous`.
* `phase`: `value`, `status: derived`, `basis: role_mapping`, `dependsOn: role`.
* `limitations`: statements limiting what these labels establish.

Role `basis` is `card_kind`, `statement_title`, `title_substring`, or `fallback`.
Evidence contains the card kind and title. Function-name matching is
case-insensitive and follows a fixed rule order. With no model, for example,
`read_and_build` displays Parser and Understanding; the record also lists the
Builder/build candidate and marks the match ambiguous. A name with no matching
keyword gets a fallback label. This says nothing about what the function
actually does, so the record does not invent a numeric confidence score.

Canonical `artifacts.semantic_cards` remain unannotated. The adapter does not
mutate its inputs. The UI shows a brief basis; API consumers can inspect the
full classification record.

## Source snapshot identity

`analyze_source` and `analyze_file` include `source.contentHash`, the SHA-256 hex
digest of the analyzed string encoded as UTF-8, and
`source.hashBasis: sha256:utf8-decoded-source`. It is independent of display path.
For file analysis the string follows the selected decoding and Python text
reading's newline normalization; this is not a hash of original file bytes.
The hash covers source text, not analysis options or tool versions.

A fingerprint identifies content, not its correctness. The pipeline does not
archive source text or check for later changes. The UI compares this hash when
a user chooses a file again, but the hash does not include model or tool
versions. Consumers saving individual cards should retain their parent source
record. Standalone `adapt_for_ui` has no source text, so it emits no source
fingerprint.

See [Epistemic Grounding](../../memory/semantic_observatory/epistemic-grounding.md).
