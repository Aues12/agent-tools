# Tool Documentation Specification

## Purpose

Tool documentation should help humans and agents understand and use a tool without reconstructing its behaviour from source code or reading its entire contract.

## Core Sections

Each tool page should include:

| Section | Purpose |
| --- | --- |
| Overview | Explain the purpose and context of the tool. |
| Capabilities | Describe its principal capabilities. |
| Operations | Identify available actions. |
| Interfaces | Describe supported access mechanisms. |
| Usage | Provide a minimal working example. |
| Further Reading | Link to the local contract, source, and relevant documentation. |

Use the tool name as the page title and include a concise introductory description.

## Extended Sections

Include additional sections when useful:

- Inputs and Outputs
- Behaviour and Constraints
- Related Tools
- Data Model
- Architecture
- Advanced Usage

Behaviour and Constraints may describe determinism, side effects, validation, limitations, and failure conditions. Document material constraints even when a separate section is unnecessary.

## Information Boundaries

| Information | Primary Location |
| --- | --- |
| Purpose, capabilities, and usage examples | Tool documentation |
| Machine-readable technical contract | Local SKILL.yaml |
| Function signatures and return types | API Reference |
| Implementation details | Source code |
| Shared architectural rules | Architecture documentation |
| Multi-tool procedures | Skill documentation |

Avoid unnecessary duplication. Link to more detailed information at the appropriate level of abstraction.

## Progressive Disclosure

Begin with the purpose and principal capabilities of the tool. Introduce technical details as needed for practical use.

Simple tools may be documented on a single page. More complex tools may use subordinate pages for data models, operations, architecture, or advanced usage. Preserve a recognizable core structure without imposing uniform length or depth.

Each tool page should be understandable independently, with links to relevant prerequisites and related components.

## Visual Documentation

Use diagrams when they materially improve understanding.

Diagrams may be used to illustrate:

- Architectural relationships.
- Transformations between representations.
- Distinctions between related concepts.

Prefer SVG for static diagrams.

Prefer simplicity and clarity over visual complexity.

Visual documentation should follow the same principles of progressive disclosure as textual documentation. Each diagram should match the abstraction level of the section in which it appears.

Avoid decorative, redundant, or unnecessarily detailed diagrams.

Diagrams are encouraged where useful, but are not mandatory.

## Accuracy and Validation

- Derive operations, interfaces, parameters, and declared behaviour from the current local contract and implementation.
- Include only supported interfaces.
- Provide simple, executable usage examples. Verify them if possible.
- Distinguish implemented behaviour from planned capabilities.
- Report relevant limitations and unverified examples.
- Keep links and navigation consistent with the repository structure.

## Template

See [Tool Documentation Template](../docs/development/tool-documentation-template.md).
