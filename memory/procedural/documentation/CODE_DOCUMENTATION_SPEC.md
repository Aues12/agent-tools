# Code Documentation Specification

## 1. Purpose

Code documentation should enable humans and agents to understand not only what the code does, but also the knowledge, reasoning, and design decisions embodied in its implementation.

Source code should serve as both an executable implementation and a medium through which technical knowledge can be discovered.

This is particularly important in agent-assisted development, where the person maintaining a codebase may not have participated in writing every part of it.

## 2. Human Rediscoverability

Code should be documented so that a reader unfamiliar with its domain, technologies, and design decisions can progressively reconstruct an understanding of its implementation.

Do not assume that the reader already possesses all the knowledge required to understand the code.

Documentation should help the reader discover:

- What is being worked on.
- What technologies are being used.
- Why those technologies and approaches were chosen.
- How the underlying mechanisms operate.
- How those mechanisms are expressed in code.

The objective is not to explain every line, but to make the knowledge necessary for understanding the implementation discoverable.

### Explanatory Sufficiency

Provide the minimum explanation necessary for meaningful understanding, while making deeper knowledge discoverable when needed.

Documentation should reduce cognitive burden, not increase it.

Aim for high information density and low cognitive load. Place explanations at the level where they are needed, avoid unnecessary repetition, and link to deeper knowledge rather than expanding every local explanation.

## 3. Dimensions of Understanding

Code documentation should address the following dimensions where relevant:

| Dimension | Purpose |
| --- | --- |
| Domain Knowledge | Explain the nature and structure of the objects being processed. |
| Technology Knowledge | Explain the role of relevant libraries, formats, protocols, and technical mechanisms. |
| Design Rationale | Explain why a particular implementation approach was chosen. |
| Algorithmic Understanding | Explain how the underlying procedure or transformation works. |
| Implementation | Explain how the procedure is realized in source code. |

These dimensions are complementary rather than mandatory documentation sections.

The depth of explanation should depend on the complexity of the implementation and the knowledge required to understand it.

## 4. Information Boundaries

Distribute information according to its scope and level of abstraction.

| Information | Primary Location |
| --- | --- |
| Tool purpose, capabilities, and usage | Tool documentation |
| Domain knowledge and implementation approach | Implementation Notes |
| Module identity, responsibilities, and design intent | Module-level docstrings |
| Class identity and responsibilities | Class docstrings |
| Function behaviour and technical interface | Function docstrings and type annotations |
| Local mechanisms, assumptions, and design decisions | Inline comments |
| Function signatures and technical reference | Generated API Reference |
| Shared architectural principles | Architecture documentation |

Avoid unnecessary duplication. However, limited repetition is acceptable when it provides essential context for understanding a local implementation.

Use links to connect related information at appropriate levels of abstraction.

## 5. Module-Level Docstrings

A module-level docstring should establish the identity and context of the module before the reader encounters its implementation.

Where relevant, explain:

- The purpose and principal responsibilities of the module.
- The domain objects it operates on.
- The principal technologies and their roles.
- The general implementation approach.
- Important design principles and constraints.

Prefer a coherent explanation over an exhaustive inventory of functions.

The reader should be able to form an initial understanding of the module as a whole before examining its individual components.

## 6. Function and Class Docstrings

Use docstrings to describe the purpose, behaviour, and technical interfaces of functions and classes.

Follow the Google-style docstring convention for Python.

Include relevant information about:

- Parameters.
- Return values.
- Exceptions.
- Side effects.
- Preconditions and assumptions.
- Important behavioural constraints.

Use type annotations to make technical interfaces explicit.

For non-trivial functions, explain the general mechanism when understanding the signature and return value alone is insufficient.

Do not introduce undocumented guarantees or describe behaviour that the implementation does not support.

## 7. Inline Comments

Inline comments should make locally relevant knowledge and reasoning visible.

Comments are particularly useful when:

- A technical mechanism may be unfamiliar to the reader.
- The implementation depends on a non-obvious property of a data format or library.
- An algorithm requires explanation.
- The order of operations is significant.
- A design decision protects an important invariant.
- An apparently simpler alternative would compromise an intended property.
- An implementation has a meaningful limitation or trade-off.

Do not merely restate what is already evident from the syntax.

### Example: Insufficient Explanation

```python
# Create a new ZIP archive.
buf = io.BytesIO()
```

This comment describes the immediate operation but does not establish its context or significance.

### Example: Contextual Explanation

```python
# A DOCX file is a ZIP package containing XML documents,
# images, styles, and other resources.
#
# Reconstruct the package in memory so that only the main
# document XML needs to be replaced. Unrelated archive
# member contents can be copied without editing them.

buf = io.BytesIO()
```

This explanation connects domain knowledge, technology, and design intent to the local implementation.

### Example: Algorithmic Explanation

```python
# Apply byte patches backwards so that each replacement
# preserves the offsets of patches that have not yet been applied.

for a, b, v in sorted(patches, reverse=True):
    xml = xml[:a] + v + xml[b:]
```

The comment explains why the order of operations matters.

Comment length should be determined by explanatory value rather than a fixed numerical limit.

## 8. Technology Documentation

When an implementation relies on a library, file format, protocol, or technical mechanism that may be unfamiliar to the reader, provide sufficient context to understand its role.

Where relevant, explain:

- What the technology is.
- What responsibility it fulfils in the implementation.
- Why it was selected.
- Which properties of the technology the implementation relies upon.

For example, explaining that `zipfile` opens a DOCX package is more meaningful when the reader also understands that DOCX is a ZIP-based document format.

Do not reproduce entire external library manuals. Explain the technology in the context of its use and link to authoritative documentation when further knowledge is useful.

## 9. Implementation Notes

Tool documentation may include an Implementation Notes section when understanding the implementation requires knowledge beyond the tool's functional interface.

This section may explain:

- Relevant domain knowledge.
- Principal technologies and dependencies.
- Internal representations.
- Transformations between representations.
- Architectural and algorithmic decisions.
- Alternatives and trade-offs.
- Important implementation limitations.

For complex tools, Implementation Notes may be expanded into subordinate documentation pages.

The section should provide a conceptual bridge between tool usage and source code.

## 10. Progressive Disclosure

Documentation should allow the reader to move progressively from general understanding to technical detail.

Begin with the identity and purpose of a component. Introduce the knowledge required to understand its internal mechanisms, followed by the details of its implementation.

Do not require the reader to understand the entire implementation before understanding an individual component.

Simple components may require only concise docstrings. Complex components may require explanatory comments, implementation notes, diagrams, and dedicated documentation pages.

Preserve consistency of principle without imposing uniformity of length.

## 11. Continuity Across Abstraction

Preserve meaningful connections between different levels of understanding.

The reader should be able to trace:

- A design principle to the architectural decision that embodies it.
- An architectural decision to the responsible component.
- A component's responsibility to its functions and algorithms.
- An algorithm to its concrete implementation.

Conversely, a reader examining a local implementation should be able to discover the broader purpose it serves.

Documentation should prevent the loss of design meaning as the reader moves between levels of abstraction.

## 12. Visual Documentation

Use diagrams when they materially improve understanding of an implementation.

Diagrams may illustrate:

- Internal data structures.
- Relationships between components.
- File and document structures.
- Data transformations.
- Algorithmic processes.
- Boundaries between implementation layers.

Prefer SVG for static diagrams.

Prefer simplicity and clarity over visual complexity.

Diagrams should complement textual explanations rather than duplicate them.

## 13. Generated API Reference

Generate technical API documentation from source code wherever practical.

Use function signatures, type annotations, and docstrings as the primary sources of technical reference information.

For Python, use the project's existing MkDocs and mkdocstrings configuration.

Select documented modules, classes, and functions deliberately. Automatic generation does not require exposing every internal helper.

Distinguish implementation-level interfaces from supported public tool contracts.

Avoid manually duplicating information that can be reliably generated from source code.

## 14. Agent-Assisted Development

Agents should treat documentation as an integral part of implementation rather than an optional task performed after development.

When creating or modifying code, agents should:

- Preserve relevant domain and technology knowledge.
- Make significant design decisions understandable.
- Explain non-obvious implementation mechanisms.
- Record important assumptions and invariants.
- Update documentation affected by implementation changes.
- Distinguish verified behaviour from intended or unverified behaviour.

When modifying existing code, agents should consider the documented design rationale before replacing or simplifying an implementation.

Documentation should support both human understanding and continuity between agent-assisted development sessions.

## 15. Accuracy and Validation

Documentation must remain grounded in the actual implementation.

- Verify explanations against source code and applicable contracts.
- Distinguish observed behaviour from intended behaviour.
- Do not invent historical design motivations.
- Identify meaningful limitations and trade-offs.
- Update comments and docstrings when their corresponding implementation changes.
- Validate examples and generated documentation if possible.
- Report relevant unverified claims and validation limitations.

Treat documentation build warnings as opportunities to identify inconsistencies or missing technical information rather than suppressing them by default.

## 16. Review Criteria

When reviewing code documentation, consider the following questions:

- Can the reader understand the nature of the objects being processed?
- Can the reader understand the role of unfamiliar technologies?
- Are significant implementation decisions explained?
- Are non-obvious algorithms and mechanisms understandable?
- Are important assumptions and constraints visible?
- Can the reader move between conceptual and implementation-level understanding?
- Does the documentation accurately reflect the current code?
- Is the information placed at an appropriate level of abstraction?
- Does each explanation contribute to understanding without unnecessary cognitive load?

The objective is meaningful understanding, not maximum comment density or docstring coverage.

## Related Standards

- [Tool Documentation Specification](../../../standards/TOOL_DOCUMENTATION_SPEC.md)
