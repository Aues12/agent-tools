# System Architecture

## Repository Organization

The repository is organized into functional domains, shared specifications, discovery mechanisms, and development resources.

```text
agent-tools/
├── file-tools/
├── book-editing-tools/
├── visual-tools/
├── skills/
├── standards/
├── registry/
├── meta-tools/
├── meta-skills/
├── templates/
├── memory/
├── semantic-observatory/
├── runtime/
├── agent-playground/
└── docs/
```

Selected directories are shown above.

| Architectural Domain | Components |
| --- | --- |
| Capabilities | File Tools, Book Editing Tools, Visual Tools |
| Procedures | Skills |
| Shared Specifications | Standards |
| Discovery | Registry |
| Development and Maintenance | Meta Tools, Meta Skills, Templates |
| Knowledge | Memory, Semantic Observatory |
| Experimentation | Agent Playground |

## Component Relationships

```text
Standards
    ├── specify ──► Tool Contracts
    └── specify ──► Skill Contracts

Contracts
    ├── describe ──► Tools
    └── describe ──► Skills

Registry
    ├── indexes ──► Tools
    └── indexes ──► Skills

Skills
    └── reference ──► Tools

Meta Tools
    ├── validate ──► Contracts
    └── synchronize ──► Registry
```

![Core architectural relationships among standards, contracts, registry, tools, and skills.](images/component-relationships.svg)

These relationships describe the architectural organization of the repository, rather than a mandatory execution sequence.

## Anatomy of a Tool

```text
tool_name/
├── AGENTS.md
├── SKILL.yaml
├── README.md
├── tool.py
├── examples/
└── tests/
```

| Component | Role |
| --- | --- |
| `AGENTS.md` | Local development instructions |
| `SKILL.yaml` | Tool contract and metadata |
| `README.md` | Human-readable documentation |
| `tool.py` | Implementation or entrypoint |
| `examples/` | Usage examples |
| `tests/` | Behavioural validation |

Entrypoint names and implementation structures may vary between tools. Their supported interfaces are declared in their local contracts.

## Invocation Structure

```text
Caller
  │
  ▼
Interface
  │
  ▼
Operation + Parameters
  │
  ▼
Implementation
  │
  ▼
Result
```

The interface determines how a tool is accessed, while the operation determines what action is performed.

## Extending the Architecture

A new capability is introduced through its implementation, local contract, documentation, examples, tests, and registry entry.

Shared standards establish the conventions that each new component follows. Meta Tools support the validation of contracts and the synchronization of registry metadata.

## Further Reading

- [Tool Specification](https://github.com/Aues12/agent-tools/blob/main/standards/TOOL_SPEC.md)
- [Skill Specification](https://github.com/Aues12/agent-tools/blob/main/standards/SKILL_SPEC.md)
- [Registry](https://github.com/Aues12/agent-tools/blob/main/registry/README.md)
