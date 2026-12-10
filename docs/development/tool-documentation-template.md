# Tool Documentation Template

Use this template when documenting a tool. Retain the core sections and include extended sections where they improve understanding or usability.

See the [Tool Documentation Specification](https://github.com/Aues12/agent-tools/blob/main/standards/TOOL_DOCUMENTATION_SPEC.md) for the governing standard.

## Markdown Template

~~~~markdown
# Tool Name

A concise description of the tool and the capability it provides.

## Overview

Explain the purpose of the tool, the problem it addresses, and the context in which it is useful.

## Capabilities

Describe the principal capabilities of the tool.

## Operations

| Operation | Description |
| --- | --- |
| `operation_name` | Description of the operation |

## Interfaces

Describe only the supported access mechanisms, such as JSON, Python API, or command-line interfaces.

## Usage

Provide a minimal working example demonstrating the primary use of the tool.

Additional examples may demonstrate alternative interfaces or more advanced operations.

## Inputs and Outputs

Describe expected inputs and returned results or generated artifacts.

Include parameter tables and output examples where useful.

## Behaviour and Constraints

Describe relevant determinism, side effects, validation, limitations, and failure conditions.

## Related Tools

Identify complementary tools and explain their relationship to the current tool.

## Further Reading

- Local tool contract (SKILL.yaml)
- Source directory
- Relevant specifications
- API Reference, where available
~~~~

## Adapting the Template

The core sections are Overview, Capabilities, Operations, Interfaces, Usage, and Further Reading.

Inputs and Outputs, Behaviour and Constraints, and Related Tools are extended sections. Include important constraints even if they are described within another section.

For complex tools, consider additional sections or subordinate pages for Data Model, Architecture, and Advanced Usage.

Remove instructional placeholders before publishing and verify examples against the current implementation.
