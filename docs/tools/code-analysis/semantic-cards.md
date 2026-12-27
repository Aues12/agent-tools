# Semantic Cards

`semantic_cards` constructs deterministic, navigable representations of Python code through semantic cards and relations.

## Overview

A Semantic Card is a localized interface to a code component. It provides a compact representation of an observation target while preserving its structural context, relationships, and source traceability.

Semantic Cards use Semantic AST as their structural foundation and Call Graph as their source of local function call relationships.

## Capabilities

- Represent modules, classes, functions, blocks, and statements as cards.
- Preserve structural containment.
- Extract deterministic relationships between code components.
- Distinguish structural depth from architectural level.
- Preserve source traceability without embedding original source text.
- Generate compact views at different levels of detail.

## Operations

| Operation | Description |
| --- | --- |
| `build_cards` | Build cards from an existing semantic AST. |
| `cards_from_source` | Parse Python source and build cards. |
| `cards_from_file` | Parse a Python file and build cards. |
| `summary_view` | Produce a compact overview of existing cards. |
| `tree_view` | Produce a structural containment tree. |
| `card_view` | Inspect an individual card and its relations. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `semantic_cards.py` |
| `python_api` | `tool.py` |

## Usage

From the repository root:

```bash
printf '%s' '{"operation":"cards_from_source","params":{"source":"def helper():\n    return 1\n","path":"example.py"}}' | python3 file-tools/semantic_cards/semantic_cards.py
```

The result contains semantic cards, relations, root identifiers, and statistics.

Statement and block cards can be excluded through the `include_statements` and `include_blocks` parameters.

## Data Model

### Card Structure

A Semantic Card contains several complementary dimensions of information.

| Field | Purpose |
| --- | --- |
| `id` | Card identity. |
| `kind` | Type of code component. |
| `title` | Readable component name. |
| `qualified_name` | Dotted display name, potentially shared by different files. |
| `depth` | Structural nesting. |
| `level` | Architectural height. |
| `parent_id` | Containing card, when present. |
| `children` | Contained cards. |
| `surface` | Compact presentation information. |
| `detail` | Component-specific information. |
| `trace` | Original source location. |

### Card Identity

Card identifiers follow the semantic form:

```text
{kind}:{encoded_path}[::{local_name}]
```

Examples:

```text
module:example.py
class:example.py::Parser
function:example.py::Parser.parse
statement:example.py::Parser.parse@L12
```

Version 2 preserves the file path. Duplicate local identities receive a numerical suffix. Copy IDs from the current result when querying a view.

Source locations are preserved separately through the `trace` field, which may contain the source path, starting line, and ending line.

### Relations

Relations are represented independently of cards.

| Relation | Meaning |
| --- | --- |
| `contains` | Structural containment. |
| `calls` | Local function call. |
| `inherits` | Class inheritance. |
| `imports` | Import dependency. |

Containment is also preserved through the `parent_id` and `children` fields, allowing both tree-based and graph-based navigation.

## Structural Depth and Architectural Level

Semantic Cards distinguish two independent measurements.

**Depth** describes the position of a card within the containment hierarchy. The module begins at depth 0, and each containment step increases depth by one.

**Level** describes architectural height derived from local function call relationships.

For function cards, levels are obtained from the Call Graph. For non-function cards, the level is the maximum level of their children, or 1 when no child level is available.

Functions may therefore occupy the same structural depth while having different architectural levels.

![Structural depth and architectural level: main and helper are siblings in the containment tree, but main calls helper and has a higher architectural level.](images/depth-and-level.svg)

## Semantic Views

Semantic Views provide compact presentations of existing semantic card data without reconstructing the underlying cards.

| View | Purpose |
| --- | --- |
| Summary View | Inspect the overall card collection and a limited selection of relations. |
| Tree View | Navigate the containment hierarchy with configurable depth and statement visibility. |
| Card View | Inspect a selected card and its relations. |

These views support progressive disclosure by allowing callers to inspect a collection before requesting more localized information.

## Architecture

Semantic Cards build upon two existing analytical capabilities:

- Semantic AST provides structural localization.
- Call Graph provides relation localization.

Semantic Cards provide card and interface localization, while Semantic Views provide presentation localization.

![Semantic AST provides structure to Call Graph and Semantic Cards; Call Graph provides local relations to Semantic Cards; Semantic Views consume cards.](images/semantic-cards-architecture.svg)

The underlying representation remains separate from its presentation.

## Behaviour and Constraints

- Deterministic and read-only.
- Supports Python semantic AST structures.
- Uses 1-based source line numbering with inclusive ranges.
- Expression-level cards are intentionally excluded.
- LLM annotation and semantic similarity are outside the scope of this tool.
- Call relationships are limited to statically identifiable local calls.
- If call graph extraction fails, cards may still be generated without call relations, with function levels defaulting to 1.
- Semantic View operations require existing semantic card output.

## Related Tools

- [Semantic AST](semantic-ast/index.md)
- [AST Parsing](semantic-ast/ast-parsing.md)
- [Call Graph](semantic-ast/call-graph.md)

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/semantic_cards/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/semantic_cards)
