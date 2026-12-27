# Future Improvements

This file is the canonical roadmap for future work, deferred architecture, and
long-term improvement ideas. Candidates are exploratory, not implementation
commitments. Existing capabilities are distinguished from proposed extensions.

Last reviewed: 2026-12-14.

## 1. Repository Priorities

- Continue applying and refining the contracts in `standards/`.
- Improve documentation, examples, tests, and post-hoc verification.
- Apply [CODE_DOCUMENTATION_SPEC.md](memory/procedural/documentation/CODE_DOCUMENTATION_SPEC.md) and `TOOL_DOCUMENTATION_SPEC.md`:
  explanatory sufficiency, high information density, low cognitive burden,
  and minimal working examples that are verified where possible.
- Mature registry metadata, existing tool discovery, contract validation,
  and registry synchronization. Keep discovery behavior and documentation aligned.
- Improve templates and draft `create_tool` / `create_skill` workflows.
- Explore a tool opportunity discovery capability: identify recurring procedures
  that could become reusable tools.
- Keep standalone tools independent of any mandatory host runtime.

## 2. Candidate Tool Families

The following 24 candidates form an exploratory inventory. Names, boundaries,
dependencies, and implementation order remain open.

### data-tools

Enable agents to discover, access, inspect, and prepare real-world data.

| Candidate | Purpose |
| --- | --- |
| `data_source_discovery` | Discover available, authorized data sources. |
| `data_source_inspect` | Inspect a selected source and its structure. |
| `database_schema` | Extract tables, columns, constraints, and relationships. |
| `sql_query` | Execute bounded SQL queries. |
| `data_extract` | Retrieve data from a source. |
| `data_profile` | Inspect types, distributions, missingness, and quality. |
| `data_validate` | Validate data against explicit rules. |
| `data_transform` | Apply explicit data transformations. |
| `data_load` | Load data into a target system. |
| `data_schema_diff` | Compare schemas across versions or sources. |
| `data_lineage` | Track recorded data origins and transformations. |
| `semantic_data_graph` | Represent data relationships and recognize semantic roles. |

Discovery identifies available sources; inspection describes a selected source;
extraction retrieves its data. Keep these responsibilities distinct.

#### Data access architecture

Separate source-specific adapters from domain computations through explicit
data contracts. A statistical or inventory tool should not need to know whether
its input originated in PostgreSQL, Oracle, Excel, or an API.

Start with structured files (CSV, JSON, Excel, Parquet as needed), SQLite,
DuckDB, and subsequently PostgreSQL. Consider APIs, other databases, object
storage, warehouses, and streams only when concrete use cases justify them.

Prefer lightweight or optional dependencies. Use authorized source discovery,
read-only access by default, least-privilege credentials, bounded queries,
timeouts, and explicit authorization for mutations. Never expose credentials
in tool outputs or logs. Record provenance, schema, and relevant execution
parameters; distinguish observed relationships from inferred semantic roles.
Deterministic processing does not imply that live source data is immutable.

A possible initial slice is discovery, schema inspection, SQL querying,
profiling, and validation. A real-data pilot could use the
[UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail)
to practice extraction, relational modeling, SQL transformations, and demand
analysis. Do not assume that sales data contains inventory or cost parameters
needed for optimization.

### statistical-tools

Provide modular, deterministic, agent-callable statistical procedures in the
style of SPSS, using existing numerical libraries where appropriate.

| Candidate | Purpose |
| --- | --- |
| `descriptive_summary` | Descriptive statistics. |
| `t_test` | T-tests. |
| `anova` | Analysis of variance. |
| `correlation` | Correlation analysis. |
| `regression` | Regression analysis. |

Keep computation, reusable skill workflows, and interpretation separate.
Document assumptions, missing-data handling, statistical conventions, and
numerical tolerances. Validate results against trusted reference examples.
Avoid unnecessary heavyweight dependencies.

### supply-chain-tools

Provide reusable domain computations over explicit, source-independent data
contracts for supply chain and ERP use cases.

| Candidate | Purpose |
| --- | --- |
| `abc_analysis` | ABC classification. |
| `xyz_analysis` | XYZ classification. |
| `demand_classification` | ADI/CV² demand classification. |
| `demand_forecasting` | Demand forecasting. |
| `lot_sizing` | Lot sizing, e.g. Wagner–Whitin and Silver–Meal. |
| `inventory_optimization` | Inventory optimization. |
| `production_planning` | Production planning. |

Define required units, time periods, costs, constraints, and assumptions
explicitly. Keep algorithms independently testable and separate from ERP
connectivity. Use data-tools where source access or preparation is required.

## 3. Code Analysis and Semantic Visualization

Build on the existing semantic AST, call graph, CFG, DFG, CPG, semantic graph,
semantic cards, observatory pipeline, and graph viewer capabilities.

- Extend repository-wide dependency and code graphs, cycle analysis, dead-code
  discovery, centrality, execution-path tracing, and multi-file flow analysis
  where current coverage is insufficient.
- Explore semantic compression, chunking, embeddings, retrieval-oriented
  indexing, repository summaries, and multi-resolution views.
- Explore a unified code graph only after identifying gaps in existing graph
  representations; avoid duplicating existing capabilities.
- Improve graph navigation and visualization, including progressive disclosure
  and semantic zoom.
- Preserve semantic graph JSON as an interchange representation; explore
  event-driven updates without coupling analyzers to a particular UI.
- Distinguish recognition from definition: deterministic structural facts
  should remain separate from AI-inferred semantic roles. Prefer concise role
  names, with supporting explanations and evidence available when needed.

## 4. Architecture Research

### Fractal Architecture and Continuity Across Abstraction

Explore recurring design principles across scales: core identity, recursive
wholeness, purposeful differentiation, boundaries and relations, growth,
validation, and navigability. Architectural cores may emerge upwards or
downwards; fractality does not require rigid directory nesting.

Preserve traceability between conceptual cores, specifications, implementation
symbols, and tests through stable identifiers and explicit mappings. Keep
conceptual architecture distinct from the physical file tree.

### Code Writing Workbench (exploratory)

Explore a human-guided architecture tree, specification pane, and agent
assistant, with optional graph and zoomable canvas views. Agents may propose
subcores, contracts, and implementation mappings for human review. Preserve
continuity from high-level concepts to actual code and validation artifacts.
This is a possible separate application or integration, not a required tool
runtime.

### Optional host integration

There is no mandatory executable runtime in this repository. External hosts
can call independent tools through documented interfaces and coordinate skills.

Planning, task queues, event processing, execution history, permission policy,
memory-aware workflows, and multi-model coordination remain possible host
concerns. Start with concrete integration needs. Potential adapters include
Python, Bash, Git, Codex, and local model runtimes.

### Registry

Extend the existing registry and loader where callers need stronger validation,
discovery, and version handling. Executor metadata remains optional future work;
an executor registry is not a prerequisite for independent tools.

### Memory and state

Keep long-lived repository knowledge separate from transient host execution
state and tool logic. Explore procedural memory, semantic knowledge, project
memory, task history, and preferences where useful. Host state may include
active project, branch, task, skill, recent tool calls, and modified files.
Event-driven state updates are a possible host design.

## 5. Meta-Skills and Selection Tools

The current meta-skills are drafts. Explore executable workflows only where
they add value without requiring a central runtime.

Reduce manual line-number reasoning through semantic locators/selectors that
narrow targets before mutation. Explore a reusable locator such as
`find_block`, subject to existing capability overlap. Favor reliability,
determinism, token efficiency, and small-model usability.

## 6. Roadmap Maintenance

Move implemented capabilities out of the candidate inventory once their
contracts, examples, tests, and registry entries are in place. Retain remaining
improvement ideas as extensions of existing capabilities. Revisit candidate
boundaries and priorities as concrete use cases emerge.
