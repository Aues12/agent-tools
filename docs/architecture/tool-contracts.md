# Tool Contracts

A tool contract describes how a tool can be accessed, what operations it supports, and what behaviour the caller can expect from it.

Each tool declares its contract in a local `SKILL.yaml` file.

## Contract Structure

| Field | Purpose |
| --- | --- |
| `name` | Tool identifier |
| `type` | Component type (`tool`) |
| `capability` | Capability provided by the tool |
| `purpose` | Description of the tool's purpose |
| `interfaces` | Supported access mechanisms |
| `operations` | Available actions |
| `side_effects` | Declared read and write behaviour |
| `status` | Development and stability status |

Additional fields may describe determinism, limitations, failure modes, validation procedures, and tool-specific conventions.

## Interfaces and Operations

Interfaces and operations represent two distinct aspects of a tool contract.

```text
Tool
├── Interfaces
│   ├── stdin_json
│   └── python_api
└── Operations
    ├── Operation A
    ├── Operation B
    └── Operation C
```

An interface describes **how** a tool can be accessed.

An operation describes **what** a tool can perform.

A single operation may be accessible through multiple interfaces. Each operation declares its supported interfaces through the `available_via` field.

## Contract Example

The following is an excerpt from the `semantic_cards` tool contract.

```yaml
name: semantic_cards
type: tool
capability: semantic_code_navigation
purpose: Build deterministic semantic cards and relations from Python semantic AST trees.
status: experimental
deterministic: true

interfaces:
  - name: stdin_json
    entrypoint: semantic_cards.py
    transport: stdin_json

  - name: python_api
    entrypoint: tool.py
    callables:
      - cards_from_file

operations:
  - name: cards_from_file
    available_via:
      - stdin_json
      - python_api
    params:
      path:
        type: string
        required: true
      encoding:
        type: string
        required: false
        default: utf-8
      include_statements:
        type: boolean
        required: false
        default: true
      include_blocks:
        type: boolean
        required: false
        default: true
    returns:
      type: object
      description: Parsed semantic cards result.
```

## Operation Parameters

Each operation declares its own input parameters and expected return value.

| Field | Meaning |
| --- | --- |
| `type` | Expected data type |
| `required` | Whether the parameter must be supplied |
| `default` | Default value, where applicable |

For JSON-based invocation, the caller constructs a request using the operation name and its parameters.

```json
{
  "operation": "cards_from_file",
  "params": {
    "path": "example.py",
    "include_statements": false
  }
}
```

The remaining optional parameters use their declared defaults.

![Tool access, operation selection, parameters, and implementation.](images/tool-invocation.svg)

## Side Effects

A contract explicitly declares whether a tool reads or modifies external resources.

For example, the `cards_from_file` operation reads a Python source file without modifying it.

```yaml
side_effects:
  reads:
    - cards_from_file reads the provided file path.
  writes: []
```

This information allows callers to distinguish analytical operations from operations that modify files or other resources.

## Contract and Implementation

The contract describes the expected behaviour of a tool. The implementation performs that behaviour.

```text
SKILL.yaml
    ├── declares ──► Interfaces
    ├── declares ──► Operations
    ├── declares ──► Parameters
    ├── declares ──► Return Values
    └── declares ──► Side Effects

Implementation
    └── realizes ──► Declared Behaviour

Tests
    └── verify ──► Implemented Behaviour
```

The contract is descriptive metadata; it does not itself execute operations or enforce runtime behaviour.

The `contract_validator` meta tool supports static validation of local contracts and examples. Behavioural verification is performed through the tool's tests.

## Further Reading

- [Tool Specification](https://github.com/Aues12/agent-tools/blob/main/standards/TOOL_SPEC.md)
- [Interface Specification](https://github.com/Aues12/agent-tools/blob/main/standards/INTERFACE_SPEC.md)
- [Schema Specification](https://github.com/Aues12/agent-tools/blob/main/standards/SCHEMA_SPEC.md)
