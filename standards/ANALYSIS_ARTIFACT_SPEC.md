# Analysis artifacts v0.1.0

An artifact is one producer result, a JSON object with a lowercase snake_case
`type`. Store the result unchanged as JSON, without the invocation envelope.
Producer fields including `id_version` are opaque. The manifest has its own
`schema_version`. Both files use sorted UTF-8 JSON with a trailing newline.

## Identity and storage

An existing project directory owns one `.analysis/manifest.json`. Its
`artifacts` object maps IDs to metadata. Each (type, source) has one current
slot irrespective of parameters. No source means project scope. The literal
source name `project` is reserved. Use exact, project-relative POSIX paths,
including punctuation and extensions, without dot segments or symlinks.
Module sources must exist at save time. The caller supplies the trusted root.

| Input | ID | File relative to project root |
| --- | --- | --- |
| Module | `semantic_cards:pkg/a.py` | `.analysis/modules/pkg/a.py/semantic_cards.json` |
| AST (wire type module) | `module:pkg/a.py` | `.analysis/cache/semantic_ast/pkg/a.py/module.json` |
| Project index | `code_symbol_index:project` | `.analysis/indexes/code_symbol_index.json` |
| Project graph | `call_graph:project` | `.analysis/graphs/call_graph.json` |
| Other project data | `metrics:project` | `.analysis/project/metrics.json` |

Project types ending in `_index` or `_graph` use the corresponding directories.
Each entry contains type, scope, source (nullable), path, producer (nullable),
parameters, artifact_hash and source_hash (nullable). Hashes are lowercase
SHA-256 of actual file bytes. Paths are derived from identity on every read.

## Lifecycle

Only save writes files. Existing slots require explicit overwrite. Serialize
writers with a project lock, replace files atomically and restore the previous
artifact if manifest publication fails. A process crash between replacements
can leave an orphan or hash mismatch. Inspect the files and remove a stale
lock directory only after confirming there is no writer. No automatic cleanup.

Load verifies the recorded hash and type. Check reports integrity independently
of freshness. A module is fresh when source bytes match the save-time snapshot.
Pass the hash captured at analysis time to save to reject intervening edits.
A missing source is stale. Project freshness is unknown without dependency
tracking. Neither parameters nor tool versions are checked for freshness.
A stale artifact remains readable. List reads metadata only.

## Shared input contract

A consumer explicitly resolves a designated parameter with
`resolve_artifact(value, project_root=..., expected_type=...)`. Accept either
an inline object of the expected type or exactly
`{"$ref": ".analysis/indexes/code_symbol_index.json"}`. Resolve only paths
registered in that project's manifest, using the same checks as load. No
recursive expansion, arbitrary file reads, remote URLs or logical references.
Consumers opt in individually. The four storage operations are independent of
the pipeline's execution, persistence and response policies.
