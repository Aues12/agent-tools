# Schema Specification

## Purpose

This document defines the stable semantic data shapes used by agent-tools.

It is a data contract, not a philosophical model. Conceptual background belongs
in `memory/semantic_observatory/`; this file describes the JSON-compatible
structures that tools and agents may rely on.

The schema standard covers the current code-understanding pipeline:

```text
Python source
  ↓
semantic_ast
  ↓
semantic_cfg / semantic_dfg
  ↓
call_graph
  ↓
semantic_cpg
  ↓
semantic_cards
  ↓
semantic_view
```

## General Rules

Semantic data should be:

* JSON-compatible.
* deterministic where practical.
* explicit about source location.
* stable enough for smaller models and runtimes to consume.
* narrow enough to avoid exposing incidental implementation details.

Line numbers are 1-based and `end_line` is inclusive.

Tools may omit empty values such as `null`, `[]`, and `{}` when their local
contract allows it.

Source text should not be embedded unless explicitly requested by the caller.

Schemas describe the stable minimum surface. Tools may include additional fields
when documented locally.

## Pipeline Semantics

Each pipeline stage is a localization of the same underlying code artifact:

```text
source text      = textual localization
semantic_ast     = structural localization
semantic_cfg     = control-flow localization
semantic_dfg     = value-flow localization
call_graph       = relation localization
semantic_cpg     = unified analysis localization
semantic_cards   = card/interface localization
semantic_view    = presentation localization
```

`semantic_graph` is separate from this extraction pipeline. It stores a small,
caller-authored general graph and does not infer graph meaning from source code.

## Compatibility Rules

Schema changes should be treated as compatibility-sensitive.

Additive fields are preferred.

Renaming or removing stable fields requires updating:

* local README files
* relevant tests
* registry metadata when applicable
* this schema specification

When conceptual terminology changes, implementation schemas should change only
after the data contract is clear.

## Data models

See the [schema directory](../schemas/README.md) for individual data contracts.
