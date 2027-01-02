# Agent Tools

Welcome to the Agent Tools documentation.

Agent Tools is an experimental collection of independent, reusable Python tools and skills designed for humans and AI agents.

## Overview

- [Introduction](overview/index.md) — Learn what Agent Tools is and what it offers.
- [Design Philosophy](overview/design-philosophy.md) — Explore the ideas behind the project.

## Getting Started

- [Installation](getting-started/installation.md) — Set up your local environment.
- [First Tool Call](getting-started/first-tool-call.md) — Execute a tool and inspect its response.
- [Discovering Tools](getting-started/discovering-tools.md) — Find tools relevant to your task.

## Architecture

- [System Architecture](architecture/system-architecture.md) — Explore the repository organization and component relationships.
- [Tool Contracts](architecture/tool-contracts.md) — Understand interfaces, operations, parameters, and declared behaviour.
- [Skill Contracts](architecture/skill-contracts.md) — Understand workflows and validation criteria.
- [Registry](architecture/registry.md) — Explore discovery metadata and registry synchronization.

## Tools

- [Tool Discovery](tools/file-operations/tool-discovery.md) — Discover registered tools and inspect their contracts.
- [Copy Paste](tools/file-operations/copy-paste.md) — Read, locate, extract, and insert text.
- [Rename Files](tools/file-operations/rename-files.md) — Preview and apply filename replacements.

- [AST Dump](tools/code-analysis/ast-dump.md) — Inspect native Python AST representations.
- [Semantic AST](tools/code-analysis/semantic-ast/index.md) — Parse and analyze normalized code structures.
- [Semantic Cards](tools/code-analysis/semantic-cards.md) — Navigate localized code representations and relationships.
- [Semantic CFG](tools/code-analysis/semantic-cfg.md) — Analyze local control flow within functions.
- [Semantic DFG](tools/code-analysis/semantic-dfg.md) — Analyze local value dependencies and transformations.
- [Semantic Observatory Pipeline](tools/code-analysis/semantic-observatory-pipeline.md) — Analyze one Python file and prepare Observatory UI data.

- [Semantic Graph](tools/graph-tools/semantic-graph.md) — Build and save a graph in a terminal session.

- [Book Editing](tools/book-editing/index.md) — Inspect, audit, compare, plan and safely edit manuscripts.

- [Semantic Graph Viewer](tools/visual-tools/semantic-graph-viewer.md) — Explore graph relationships and study cards in your browser.

## API Reference

- [Book Editing API Reference](api-reference/book-editing/index.md) — Explore Python functions and data models generated from source docstrings.

## Project Status

The project and its documentation are under active development.

[GitHub Repository](https://github.com/Aues12/agent-tools)
