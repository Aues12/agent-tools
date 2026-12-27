# Griffe Integration & Documentation-Driven Code Analysis

*Design Note — agent-tools, 2026-12-24; revised 2026-12-25*

## 1. Overview & Motivation

Griffe is a Python library for extracting and structuring information about code components, including their documentation, signatures and type annotations. It also supports the Python documentation ecosystem used by MkDocs and mkdocstrings.

In agent-tools, we already extract docstrings from source code and include them in Semantic Cards. However, a raw docstring is primarily a block of text. Griffe could turn its contents into structured information that a human or an agent can explore: what a function does, what its parameters mean, what it returns and which exceptions it documents.

The immediate objective is to make Semantic Cards more informative and easier to read, without replacing the existing code analysis mechanisms.

**Design choice: enrich rather than replace.**

Related notes: [Code Analysis & Graph Visualization Architecture](code-analysis-and-visualization.md) and [Code Symbol Index & Multi-File Analysis](code-symbol-index-and-multi-file-analysis.md).

## 2. Current System

Our existing tools already provide much of the structural foundation:

| Component | Responsibility |
|---|---|
| Semantic AST | Extracts code structure and raw docstrings. |
| Semantic Cards | Represents code components and their relationships through cards. |
| Call Graph | Analyzes local function calls. |
| Semantic DFG / CFG | Analyzes data flow and control flow within function scopes. |
| Graph Viewer | Presents semantic graphs visually. |

Griffe would complement these tools with structured documentation and richer API-level metadata. It would not replace statement-level AST, call, control-flow or data-flow analysis.

## 3. Proposed Integration

Start with a small documentation adapter that receives the raw docstrings already extracted by Semantic AST. The adapter uses Griffe to parse Google-style documentation into sections such as summary, description, parameters, returns, raises and attributes.

```text
Python Source
  └── Semantic AST
        ├── Call Graph / CFG / DFG
        └── Semantic Cards
              ↑
        Documentation Adapter (Griffe)
              │
        Existing raw docstrings

Enriched Semantic Cards and analysis graphs
  └── Graph Registry (schema validation and profile selection)
        └── Viewer
```

Initially, Griffe should enrich existing cards rather than create a second independent card system. The card's surface can present a short summary, while its detail provides the full structured documentation. This follows Progressive Disclosure: readers can choose how deeply to inspect a component.

Preserve raw docstrings alongside structured information. Distinguish documented claims from structural facts and inferred relationships. Missing or malformed documentation must not prevent structural analysis; retain parser warnings and unmatched sections where practical.

## 4. Illustrative Example

Consider a function whose docstring describes its purpose, parameters and return value:

```python
def calculate_stock(demand: int, supply: int) -> int:
    """Calculate the remaining inventory.

    Args:
        demand: Total product demand.
        supply: Available product supply.

    Returns:
        Remaining inventory quantity.
    """
    return supply - demand
```

Instead of displaying the entire docstring as a single text block, the card could present its summary first and expose parameter and return descriptions when expanded.

An illustrative enriched card (not a finalized schema):

```json
{
  "id": "function:inventory.calculate_stock",
  "kind": "function",
  "qualified_name": "inventory.calculate_stock",
  "detail": {
    "docstring": "Calculate the remaining inventory.\n\nArgs:\n    demand: Total product demand.\n    supply: Available product supply.\n\nReturns:\n    Remaining inventory quantity.",
    "documentation": {
      "summary": "Calculate the remaining inventory.",
      "parameters": [
        {"name": "demand", "type": "int", "description": "Total product demand."},
        {"name": "supply", "type": "int", "description": "Available product supply."}
      ],
      "returns": {
        "type": "int",
        "description": "Remaining inventory quantity."
      }
    }
  },
  "trace": {"path": "inventory.py", "line": 1}
}
```

Types in this example come from source annotations; descriptions come from the docstring. Preserve source traceability and do not invent missing explanations.

## 5. Future Applications

Beyond docstring parsing, Griffe's API model could provide richer signatures, annotations, attributes and base-class information through static package-level extraction.

**Object & Type Graph.** Existing Semantic Cards already extracts inheritance and containment. A dedicated object/type graph could reuse these facts, enrich them with Griffe metadata and combine them with AST-derived instantiation and reference evidence. Do not infer composition, protocol conformance or runtime object relationships solely from annotations.

**Multi-file analysis.** As analysis expands to packages and projects, a Code Symbol Index could provide shared identity and indexed access to existing symbol-bearing cards. It should be an information access layer, not another independent information producer. Griffe may support richer API extraction and symbol resolution, but cross-file relationships require their own analysis and validation. See the companion multi-file analysis note.

## 6. Technical Considerations

### Repository evidence

The original repository inspection established the following:

- [Semantic AST parser](../../../file-tools/semantic_ast/ast_parsing/ast_parser.py) extracts module, class and function docstrings using `ast.get_docstring` and removes docstring statements from executable bodies.
- [Semantic Cards](../../../file-tools/semantic_cards/tool.py) provides qualified names, string card IDs, surface, detail, trace, depth, level, containment, calls, imports and inheritance relations. Module/class/function details include raw docstrings; function details include argument names, return representation and decorators.
- [Call Graph](../../../file-tools/semantic_ast/call_graph/call_graph.py) consumes normalized AST and uses local qualified function names, paths and line ranges.
- [Semantic DFG](../../../docs/tools/code-analysis/semantic-dfg.md) and [Semantic CFG](../../../docs/tools/code-analysis/semantic-cfg.md) consume normalized AST and are local to function scopes.
- [Viewer parser](../../../visual-tools/semantic_graph_viewer/src/data/graph.ts) accepts semantic_graph v0.1.0 with positive integer node and edge IDs and attributes. Existing code analysis outputs cannot be passed directly to it.
- [mkdocs.yml](../../../mkdocs.yml) uses Google-style docstrings and book-editing-tools as the Python handler search path. The [Code Documentation Specification](../../procedural/documentation/CODE_DOCUMENTATION_SPEC.md) likewise specifies Google-style docstrings.

### Identity and graph contracts

Existing card IDs use kind:qualified_name, call graph IDs use local names, and viewer IDs are integers. Before cross-graph joins, define a repository-relative module/symbol identity policy. Use source path, qualified name and location to disambiguate where necessary. Do not assume Griffe import paths match existing path-derived names, particularly with hyphenated tool directories, nested definitions and duplicate names.

The viewer should accept graph node IDs directly and preserve shared symbol references. DFG/CFG nodes represent values and control points, not necessarily code symbols; link them to their owning function where appropriate. Preserve graph-specific meanings of depth, level and flow_level.

Follow the [graph architecture decision](code-analysis-feasibility.md). Producers emit specialized Graph schemas directly. The registry selects the schema and profile by graph type and version. Document breaking changes in a new contract version and explain how to regenerate older artifacts.

### Dependency and extraction strategy

[pyproject.toml](../../../pyproject.toml) declares mkdocstrings[python] in the docs group. At the original inspection, [uv.lock](../../../uv.lock) resolved mkdocstrings-python 2.0.11 and griffelib 2.4.1. The latter wheel was approximately 173 kB compressed, with no dependencies listed in its lock entry. This is not an installed-size measurement.

Evaluate the existing locked griffelib distribution rather than blindly adding a second Griffe package. Verify the installed import/API and version compatibility, including the standalone docstring parser and API model, before selecting exact calls.

If the adapter imports it directly, declare an explicit optional analysis dependency or suitable dependency group instead of relying on the docs group's transitive dependency. Keep base tools functional without it if enrichment is optional. MkDocs itself is not needed at analysis runtime.

For richer package-level extraction, evaluate static loading with runtime inspection disabled. Do not import or execute analyzed code.

## 7. Implementation Roadmap

1. Prototype structured docstring parsing on existing Semantic AST output.
2. Add optional documentation enrichment to Semantic Cards, testing Google-style, missing and malformed docstrings.
3. Define shared symbol identity and test cross-file collisions and nested definitions.
4. Implement the shared Graph and Code Graph schemas, then produce and display Call Graph directly through the registry.
5. Update DFG and CFG producers to emit their specialized schemas, retaining graph-specific metadata.
6. Evaluate richer Griffe API extraction and develop Object & Type Graph.
7. Introduce shared Code Symbol Index and cross-graph navigation when justified.

Validate deterministic output, source traceability, no execution of analyzed source, explicit graph version handling and graceful documentation fallback. Test on existing agent-tools modules, including book-editing-tools and file-tools.

## 8. Status

Repository source, documentation, configuration and lockfile were inspected for the original note. An isolated test with griffelib 2.4.1 parsed text, parameters and returns from a Google-style docstring extracted by Semantic AST. Standalone parsing warned about missing types despite source annotations. Join annotations from Semantic AST. Broader coverage and runtime cost remain untested.

Steps 1–2 are implemented in [Semantic Cards](../../../file-tools/semantic_cards/README.md#optional-google-docstring-parsing).
Use the analysis extra and set `include_documentation` to true. The implementation
uses lists for returns and a separate `return_type` for the source annotation.
The remaining roadmap items are proposals.
