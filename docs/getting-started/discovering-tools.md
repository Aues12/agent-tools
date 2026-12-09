# Discovering Tools

You do not need to be familiar with every tool in the repository before using Agent Tools.

Tools can be discovered according to the task you want to perform.

## Tool Registry

The [Tool Registry](https://github.com/Aues12/agent-tools/blob/main/registry/tool_registry.json) contains information about the registered tools, their operations, and their supported interfaces.

The registry serves as a common point of reference for both humans and AI agents.

## Tool Discovery

The `tool_discovery` tool provides a programmatic way to search and inspect registered tools.

For example, if you are looking for a tool that can construct a call graph, run the following command from the repository root:

```bash
printf '%s' '{"operation":"search_tools","params":{"query":"call graph"}}' | python3 file-tools/tool_discovery/tool_discovery.py
```

The response provides information about matching tools.

## Understanding a Tool

Once you have discovered a relevant tool, consult its local documentation.

A tool's local directory may contain:

- `README.md` — an introduction and usage guide.
- `SKILL.yaml` — the tool's contract.
- Examples — demonstrations of its usage.
- Tests — validation of its behaviour.
- `AGENTS.md` — instructions for agents working on its implementation.

For ordinary tool usage, it is generally sufficient to read the relevant contract and example.

## Using Agent Tools with AI Agents

An AI agent can follow the same discovery process:

1. Identify the task.
2. Search for a relevant tool.
3. Read its contract and example.
4. Prepare the required input.
5. Execute the tool.
6. Inspect the result.

The agent does not need to load the entire repository into its context to perform an individual task.

The tools are currently experimental and do not provide a guarantee of cross-version API stability.
