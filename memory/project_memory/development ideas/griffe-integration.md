# Griffe Integration & Documentation-Driven Code Analysis

*Design Note — agent-tools, 2026-12-24*

Companion to [Code Analysis & Graph Visualization Architecture](code-analysis-and-visualization.md).

## 1. Repository findings

- [Semantic AST parser](../../../file-tools/semantic_ast/ast_parsing/ast_parser.py) already extracts module, class and function docstrings using `ast.get_docstring`, and removes docstring statements from executable bodies.
- [Semantic Cards](../../../file-tools/semantic_cards/tool.py) already provides qualified names, string card IDs, surface, detail, trace, depth, level, containment, calls, imports and inheritance relations. Module/class/function details include raw docstrings; function details include argument names, return representation and decorators.
- [Call Graph](../../../file-tools/semantic_ast/call_graph/call_graph.py) consumes normalized AST and uses local qualified function names, paths and line ranges.
- [Semantic DFG](../../../docs/tools/code-analysis/semantic-dfg.md) and [Semantic CFG](../../../docs/tools/code-analysis/semantic-cfg.md) already exist and consume normalized AST. Both are local to function scopes.
- [Viewer parser](../../../visual-tools/semantic_graph_viewer/src/data/graph.ts) currently accepts only semantic_graph v0.1.0, with positive integer node and edge IDs and attributes. Code analysis outputs cannot be passed directly to it.
- [pyproject.toml](../../../pyproject.toml) declares mkdocstrings[python] in the docs group; [uv.lock](../../../uv.lock) resolves mkdocstrings-python 2.0.11 and griffelib 2.4.1. The latter wheel is approximately 173 kB compressed and has no dependencies listed in its lock entry. This is not an installed-size measurement.
- [mkdocs.yml](../../../mkdocs.yml) uses Google-style docstrings and book-editing-tools as the Python handler search path. [Code Documentation Specification](../../../standards/CODE_DOCUMENTATION_SPEC.md) likewise specifies Google-style docstrings.

## 2. Design choice: enrich rather than replace

Preserve Semantic AST as the structural foundation of the existing analysis tools. Griffe is complementary: structured documentation parsing, API-level symbol metadata, signatures, annotations, attributes and base-class information. It is not a replacement for statement-level AST, call, control-flow or data-flow analysis.

Start with a small documentation adapter consuming existing raw docstrings and normalizing Google-style sections (summary, description, parameters, returns, raises, attributes). Evaluate Griffe's standalone docstring parser and API model against the locked version before selecting exact API calls. For richer package-level extraction, evaluate static loading with runtime inspection disabled; do not import or execute analyzed code.

Preserve raw docstrings and distinguish documented claims from structural facts and inferred relationships. Missing or malformed documentation must not prevent structural analysis. Keep parser warnings and unmatched sections where practical.

## 3. Proposed architecture

```text
Python Source
  ├── Semantic AST ── Call Graph / CFG / DFG
  │       └── Semantic Cards
  └── Griffe documentation / API extraction
             ↓
      Documentation Adapter
             ↓
      Enriched Semantic Cards / Code Symbol Index
             ↓
      Graph Registry + graph-specific adapters
             ↓
      Viewer
```

Initially enrich existing card detail rather than introducing a second independent card system. A shared Code Symbol Index may emerge from the existing symbol-bearing cards as cross-file analysis grows. Keep a separate symbol index contract if useful; statement and value nodes are not necessarily code symbols.

Illustrative enrichment (not a finalized schema):

```json
{
  "id": "function:inventory.calculate_stock",
  "kind": "function",
  "qualified_name": "inventory.calculate_stock",
  "detail": {
    "docstring": "Calculate the remaining inventory.",
    "documentation": {
      "summary": "Calculate the remaining inventory.",
      "parameters": [],
      "returns": null
    }
  },
  "trace": {"path": "inventory.py", "line": 1}
}
```

Use surface for concise presentation and detail for expanded documentation. Keep source traceability and avoid inventing missing explanations.

## 4. Identity and graph contracts

Existing card IDs use kind:qualified_name, whereas call graph IDs are local names and viewer IDs are integers. Define a repository-relative module/symbol identity policy before cross-graph joins. Use source path, qualified name and location to disambiguate where necessary; do not assume Griffe import paths match existing path-derived names, especially with hyphenated tool directories, nested definitions and duplicate names. Retain original IDs and map to viewer-local IDs without losing symbol identity.

DFG/CFG nodes represent values and control points, not necessarily functions/classes. Link them to their owning function where appropriate. Preserve graph-specific meanings of depth, level and flow_level.

Graph Registry should dispatch by actual input type/version, validate native contracts, and adapt to a common presentation model. Preserve existing semantic_graph support. No need to rewrite analysis engines or force their native contracts into a single format immediately.

## 5. Object & Type Graph

Existing Semantic Cards already extracts inheritance and containment. Reuse these and evaluate Griffe for richer class/attribute/annotation/base information. A dedicated object/type graph tool can combine those facts with AST-derived instantiation and reference evidence. Do not infer composition, protocol conformance or runtime object relationships solely from annotations.

## 6. Dependency strategy

Evaluate the existing locked griffelib distribution rather than blindly adding a second Griffe package. If the adapter imports it directly, declare an explicit optional analysis dependency or suitable dependency group, rather than relying on the docs group's transitive dependency. Verify the installed import/API and version compatibility. Keep base tools functional without it if enrichment is optional. MkDocs itself is not needed at analysis runtime.

## 7. Proposed implementation sequence

1. Prototype structured docstring parsing on existing Semantic AST output.
2. Add optional documentation enrichment to Semantic Cards with tests for Google-style, missing and malformed docstrings.
3. Define shared symbol identity and test cross-file collisions and nested definitions.
4. Adapt existing Call Graph to the viewer through a Graph Registry; preserve semantic_graph compatibility.
5. Add adapters for existing DFG and CFG, retaining graph-specific metadata.
6. Evaluate richer Griffe API extraction and develop Object & Type Graph.
7. Introduce shared Code Symbol Index and cross-graph navigation when justified.

Validate deterministic output, source traceability, no execution of analyzed source, backwards compatibility and graceful fallback. Test on existing agent-tools modules (including book-editing-tools and file-tools).

## 8. Status

Repository source, documentation, configuration and lockfile inspected. No prototype executed; Griffe API compatibility, extraction coverage and runtime dependency cost remain to be validated. This is a development idea, not an approved specification or implementation change.
