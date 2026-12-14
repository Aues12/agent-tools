# Design Choice - Declarative Logic Extraction

## Core Principle

Extract declaratively expressible logic from executable code into explicit, structured, and independently inspectable representations.

## Separation of Responsibilities

- **YAML:** Domain knowledge, method definitions, assumptions, rules, and configuration.
- **JSON Schema:** Structural contracts, constraints, and validation.
- **Executable Code:** Computation, procedural logic, and runtime-dependent operations.

## Objectives

- Reduce unnecessary code complexity.
- Make domain knowledge independently discoverable.
- Enable agents to understand capabilities without inspecting implementation details.
- Preserve traceability between established knowledge and its computational implementation.
- Facilitate reuse of common logical structures.

## Design Constraints

- Extract complexity rather than merely relocate it.
- Avoid turning declarative definitions into an implicit programming language.
- Maintain a single source of truth for each definition.
- Validate declarative definitions themselves.
- Keep computational implementations independently testable.

## Initial Application

The `statistical-tools` family provides a natural application of this principle, since statistical procedures already possess formally established input structures, methodological variations, assumptions, and mathematical definitions.

## Relation to Continuity Across Abstraction

Declarative representations establish an inspectable intermediate layer between domain knowledge and executable implementations, preserving continuity across different levels of abstraction.
