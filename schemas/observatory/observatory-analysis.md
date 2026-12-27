# Observatory Analysis

## Observatory analysis result

`analyze_file` and `analyze_source` return a `semantic_observatory_analysis`
object in the tool response's `result` field. Its top-level fields are listed
below.

| Field | Contents |
| --- | --- |
| `type` | `semantic_observatory_analysis` |
| `language` | Source language, currently `python` |
| `source` | Source path, display name, and content hash |
| `artifacts` | `semantic_ast`, `semantic_cards`, `data_flow_graph`, and `semantic_cpg` |
| `ui` | Display cards at `ui.semanticCards`, filter options, phase symbols, and counts |
| `stats` | Counts for the analysis and display cards |
| `recognition` | Optional agent interpretations added by `attach_recognition` |

When reading a complete tool response, find the display cards at
`result.ui.semanticCards`. See the [Observatory UI card](observatory-card.md#observatory-ui-card)
schema.

### Source identity and role labels

The `semantic_observatory_analysis` envelope adds a source snapshot identity:

```text
source.contentHash  SHA-256 hex digest of analyzed text encoded as UTF-8
source.hashBasis    sha256:utf8-decoded-source
```

This identifies the decoded source, not file bytes or tool configuration. File
reads may normalize newlines. The hash is scoped to the enclosing analysis; a
card exported separately must retain its source context to identify a snapshot.

UI cards add `classification` alongside their compatible `role`/`phase` labels:

```text
method       flat_view_role_phase_v1
scope        card_display
targetId     adapted card identifier
role         value, status, basis, evidence, candidates, ambiguous
phase        value, status, basis, dependsOn
limitations  array of strings
```

`role.status` is `heuristic` or `fallback`. `role.basis` is `card_kind`,
`statement_title`, `title_substring`, or `fallback`. `evidence` contains `kind`
and `title`; each candidate contains `value` and matching `keywords`. Candidates
are ordered by rule precedence; ambiguity means multiple candidate roles, not
multiple verified responsibilities. `phase.status` is `derived`, with
`basis: role_mapping` and `dependsOn: role`. Phase inherits role limitations.

These are presentation records, not a universal epistemic claim schema. They
are absent from canonical semantic cards. Standalone adaptation has no source
text and does not fabricate snapshot identity. Consumers of older payloads
without these fields should treat provenance as unavailable.

### Agent interpretations

`attach_recognition` adds `recognition.sourceHash` and
`recognition.functions` to the analysis result. The hash must match
`source.contentHash`. Each entry in `functions` is keyed by an existing
function card ID and contains `role`, `description`, and `basis`.

On matching display cards, the tool sets `recognition.method` to `agent`,
uses the supplied role and description, and clears `phase` to `null`.
The original `classification` and canonical `artifacts` are preserved.
See the [pipeline guide](../../file-tools/semantic_observatory_pipeline/README.md#attach-agent-interpretations).
