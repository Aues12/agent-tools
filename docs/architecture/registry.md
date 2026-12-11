# Registry

The registry provides a centralized index of the tools and skills available within the repository.

It maintains discovery metadata separately from the detailed contracts and implementations of individual components.

## Registry Structure

```text
registry/
├── tool_registry.json
├── skill_registry.json
├── loader.py
└── README.md
```

| Component | Purpose |
| --- | --- |
| `tool_registry.json` | Index of registered tools |
| `skill_registry.json` | Index of registered skills |
| `loader.py` | Python utility for loading registry data |
| `README.md` | Registry documentation |

Both registry files are versioned JSON documents.

## Tool Registry

A tool registry entry contains the metadata necessary to identify, locate, and discover a tool's capabilities.

| Field | Purpose |
| --- | --- |
| `name` | Tool identifier |
| `capability` | Capability provided by the tool |
| `path` | Repository-relative tool directory |
| `operations` | Available actions |
| `interfaces` | Supported access mechanisms |
| `status` | Development and stability status |

The following is a simplified registry entry:

```json
{
  "name": "copy_paste",
  "capability": "transfer",
  "path": "file-tools/copy_paste",
  "status": "experimental",
  "operations": [
    "read_file",
    "find_text",
    "extract_range",
    "insert_text"
  ],
  "interfaces": [
    {
      "name": "stdin_json",
      "entrypoint": "copy_paste.py",
      "transport": "stdin_json"
    }
  ]
}
```

Additional metadata may be present in individual entries.

## Skill Registry

Skill registry entries identify reusable procedures and their locations within the repository.

```json
{
  "name": "notes_to_semantic_graph",
  "path": "skills/notes_to_semantic_graph",
  "status": "experimental"
}
```

The detailed workflow, inputs, outputs, and validation criteria remain in the skill's local contract.

## Registry and Local Contracts

The registry and local contracts serve different levels of information.

```text
Registry
    ├── Tool Entry
    │   └── path ──► Tool Directory
    │                   └── SKILL.yaml
    └── Skill Entry
        └── path ──► Skill Directory
                        └── SKILL.yaml
```

| Information Level | Source |
| --- | --- |
| Discovery metadata | Registry |
| Detailed capability or procedure | Local contract |
| Executable behaviour | Tool implementation |

The registry provides an overview of available components without requiring callers to load their complete contracts.

When additional information is needed, the caller can consult the corresponding local contract.

![Tool discovery through registry, local contract, and implementation.](images/registry-discovery.svg)

## Registry Synchronization

The `registry_sync` meta tool synchronizes discoverable tool metadata with the corresponding local contracts.

```text
Local Tool Contracts
        │
        ▼
   registry_sync
        │
        ▼
  Tool Registry
```

The synchronization process supports three operations:

| Operation | Purpose |
| --- | --- |
| `check` | Detect differences between local contracts and registry entries |
| `plan` | Prepare proposed registry changes |
| `apply` | Apply changes using the digest of a matching plan |

The `check` and `plan` operations are read-only.

Existing registry entries without corresponding local contracts are reported rather than automatically deleted. Additional fields on existing entries are preserved.

The current synchronization mechanism applies to the tool registry.

## Registry Access

Registry data can be loaded programmatically through the registry loader.

The `tool_discovery` tool provides a higher-level interface for listing, searching, and inspecting registered tools together with their local contracts.

The registry itself is a metadata index, not an execution engine.

## Further Reading

- [Discovering Tools](../getting-started/discovering-tools.md)
- [Tool Contracts](tool-contracts.md)
- [Skill Contracts](skill-contracts.md)
- [Registry Specification and Documentation](https://github.com/Aues12/agent-tools/tree/main/registry)
