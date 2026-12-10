# Tool Discovery

`tool_discovery` provides read-only access to registered tools and their local contracts.

## Overview

Tool Discovery helps callers identify available tools, explore their capabilities, and retrieve the technical information needed to use them.

It combines registry metadata with information from local `SKILL.yaml` contracts.

## Capabilities

- List registered tools.
- Search tools by keywords or capability.
- Inspect individual tool contracts.
- Identify inconsistencies between registry entries and local contracts.

## Operations

| Operation | Description |
| --- | --- |
| `list_tools` | List all registered tools. |
| `search_tools` | Search tools by query or capability. |
| `inspect_tool` | Retrieve detailed information about a named tool. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool_discovery.py` |
| `python_api` | `tool.py` |

The tool requires PyYAML.

## Usage

Run the following commands from the repository root.

### List Tools

```bash
echo '{"operation":"list_tools","params":{}}' | python3 file-tools/tool_discovery/tool_discovery.py
```

### Search Tools

```bash
echo '{"operation":"search_tools","params":{"query":"call graph"}}' | python3 file-tools/tool_discovery/tool_discovery.py
```

### Inspect a Tool

```bash
echo '{"operation":"inspect_tool","params":{"name":"copy_paste"}}' | python3 file-tools/tool_discovery/tool_discovery.py
```

## Inputs and Outputs

| Operation | Parameters |
| --- | --- |
| `list_tools` | None |
| `search_tools` | `query`, `capability` |
| `inspect_tool` | `name` |

Search requires at least one of `query` or `capability`.

Inspection returns detailed metadata, including supported interfaces, operation parameters, side effects, and metadata issues.

## Behaviour and Constraints

- Discovery is deterministic and read-only.
- Keyword search uses lexical matching rather than semantic inference.
- Search results include tools with zero matching terms.
- Results are ordered by lexical match ratio when a query is supplied.
- Capability-only searches retain registry order.
- Metadata inconsistencies are reported rather than automatically corrected.

Search results provide discovery information, not a determination of which tool is most suitable for a task.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/tool_discovery/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/tool_discovery)
- [Registry](../../architecture/registry.md)
