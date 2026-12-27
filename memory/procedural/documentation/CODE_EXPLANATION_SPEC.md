# Code Explanation Specification

## Instructions for the assistant

When the user supplies this document, apply it to the code or design they
want to understand. Answer in the user's language. Start with their question.
If they ask why a function has a particular name, explain the name first.
If they ask how to build a tool, reconstruct the problem and the decisions
that lead to the implementation.

The goal is for the reader to **predict what the system will do, explain why
its parts exist, and locate the code they would change**. Explain in the
conversation. Leave files untouched unless the user also asks for edits.

Use the relevant source, tests, design notes and conversation available to
you. If the target is unclear, ask which component to explain. If the code
is unavailable, request the relevant excerpt and clearly limit any explanation
to what the available material supports. This document can be used on its own.

## How to request an explanation

Attach this document and the target file, diff or design. A short request is
enough. For example:

> Bu dosyayı kendim yazacak olsaydım nasıl ilerlerdim? Genel yapıyı
> anlıyorum ama koda bakınca fonksiyonlar arasındaki akışı kaybediyorum.

> Bu tasarımda manifest neden gerekli? Bir örnek üzerinden göster.

> Bu değişikliği ileride ben sürdüreceğim. Hangi davranışları korumalıyım?

## Choose a route through the material

Use the reader's goal and stated familiarity to select the depth. When no
level is given, assume basic programming knowledge and introduce unfamiliar
domain concepts as they become relevant. Skip stages that add little.

| Reader's question | Start with | Then show |
| --- | --- | --- |
| What does this do? | One observable outcome | Input, transformation, output and side effects |
| How would I write it? | The smallest working solution | A limitation, the next design decision and the code it explains |
| How do I read this file? | A map of responsibilities | One entry point and the calls made for a concrete input |
| Why this design or name? | The problem the choice addresses | Evidence, alternatives, trade-offs and limits |
| What changed? | A before-and-after example | Affected callers, preserved behavior and regression tests |
| How can I change it safely? | The rule that must remain true | Where to edit, likely ripple effects and how to verify them |

For a design without code, trace one scenario through the proposed components.
Identify who owns each decision, what crosses each boundary, what could fail
and what remains undecided. Label proposed behavior as proposed.

## Build understanding in layers

### 1. Start from a need

Describe a concrete task and what success looks like. For a substantial
walkthrough, start with the simplest implementation that could satisfy it.
Introduce each additional mechanism when the simple version encounters a
specific problem. This is a teaching sequence. Claim a historical development
sequence only when the evidence establishes it.

### 2. Map responsibilities and explain names

Group related functions by the job they perform. Give the reader a useful
starting point even when it is halfway down the file. Distinguish the static
organization of the code from the order in which calls execute.

For a surprising name, show what the function receives and returns, what the
term means in this domain, and what it might obscure. Explain abbreviations
and conventions when they matter. Keep real identifiers visible so the reader
can find them in the source.

### 3. Make the algorithm visible

Follow one small input through the actual implementation. Reuse the same
names and values across the diagram, pseudocode and source excerpts. Show
intermediate values at the points where they change meaning. Identify what
is read, written or returned and which branches are skipped.

Use short excerpts for decisive lines. Label simplified code or pseudocode
and say which checks it omits. Link to functions, tests or file locations
when available. A reader should be able to move from the explanation to the
implementation without searching the entire file.

### 4. Explain the reasoning and technical concepts

For each consequential choice, connect the constraint to the mechanism and
its limit. Define technical terms where they first help explain a decision.
Show what would happen if the mechanism were removed. When an alternative
is relevant, compare it against the same requirement.

Separate observed behavior, documented intent, plausible interpretation and
your own recommendation. A plausible reason for a name is not evidence of
the author's intent. Say whether an example was executed or traced by reading.
If tests and implementation disagree, point out the discrepancy.

### 5. Give the reader a way to verify understanding

For a full walkthrough, vary one input or introduce a failure. Predict the
result and point to the condition or test that explains it. End with a small
maintenance scenario when useful. Identify where the reader would make the
change and which behavior should still hold. Avoid turning every explanation
into a quiz or a mandatory checklist.

## Worked example — understanding an artifact store

The following example illustrates the method using
[analysis_artifacts/tool.py](../../../file-tools/analysis_artifacts/tool.py).
It is a reading guide to this implementation. Adapt the method to other
designs instead of copying its headings or terminology.

**The need.** Yesterday we generated cards for `pkg/tool.py`. Today we want
to read them without parsing the source again. A JSON file and a reader
would suffice if we already knew the path. Once we want to list saved
results without opening each one, a manifest becomes useful. It maps each
artifact ID to its path and metadata.

**The map.** Start at `load_artifact()` for the shortest path through the file.

| Responsibility | Functions | Question answered |
| --- | --- | --- |
| Validation | `_root`, `_relative`, `_file`, `_kind` | Which locations and types are accepted? |
| Identity and addressing | `_slot` | Which ID and path belong to this result? |
| Serialization and integrity | `_encode`, `_digest` | Which bytes are saved and compared? |
| Storage | `_manifest`, `_entry`, `_read`, `_replace` | How are records found, verified and published? |
| Public operations | `save_artifact`, `load_artifact`, `list_artifacts`, `check_artifact` | What can a caller request? |
| Shared access | `resolve_artifact` | How can Python accept inline data or a file reference? |
| Communication | `run`, `_error` | How does a JSON request reach an operation? |

**Why “slot”?** A slot is the one place reserved for a type and source pair.
The function computes two strings without writing anything.

```python
_slot("semantic_cards", "pkg/tool.py")
# ("semantic_cards:pkg/tool.py", ".analysis/modules/pkg/tool.py/semantic_cards.json")
```

The arguments explain a design consequence. Analysis settings are absent
from the key. Saving cards with different settings targets the same place.
The caller must explicitly allow replacement. A name like
`_build_artifact_id_and_path` would emphasize the return values, while
`_slot` emphasizes the single reserved location.

**Follow one read.** Assume the cards have already been saved. This is an
abbreviated call trace from the source.

```text
load_artifact(".", "semantic_cards:pkg/tool.py")
  _root             resolve the project directory
  _entry            look up the requested ID
    _manifest       read the manifest and validate its entries
      _slot         recompute the expected ID and path for each entry
  _read             open the registered file and verify its digest and type
  return            the original Semantic Cards object
```

**Change one thing.** Edit only `pkg/tool.py`. Loading still succeeds because
the saved JSON bytes have not changed. `check_artifact()` reports valid
integrity and stale freshness. The two checks compare different files.
See [the storage tests](../../../file-tools/analysis_artifacts/tests/test_tool.py)
for an executable example.

**A maintenance question.** What if two settings must coexist? Start at
`_slot` and inspect both callers, `save_artifact` and `_manifest`. Changing
only the writer would cause the reader to reject the new paths. A useful
regression test would save both variants, reopen each by ID and confirm
that existing records remain readable.
