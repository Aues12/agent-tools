# Skill Contracts

A skill contract describes a reusable procedure, including its inputs, expected outputs, workflow steps, supporting tools, and validation criteria.

Each skill declares its contract in a local `SKILL.yaml` file with `type: skill`.

## Contract Structure

| Field | Purpose |
| --- | --- |
| `name` | Skill identifier |
| `type` | Component type (`skill`) |
| `purpose` | Description of the workflow's purpose |
| `inputs` | Required and optional inputs |
| `outputs` | Expected results or artifacts |
| `tools` | Tools available to the workflow |
| `steps` | Procedural instructions |
| `validation` | Criteria for evaluating the outcome |
| `status` | Development and stability status |

Additional fields may define default values, preferences, validation strategies, and workflow-specific conventions.

## Workflow Structure

A skill organizes a procedure around a defined purpose.

```text
Skill
├── Purpose
├── Inputs
│   ├── Required
│   └── Optional
├── Tools
├── Steps
├── Outputs
└── Validation
```

The workflow steps describe how the inputs can be processed to produce the expected outputs. Validation defines the conditions against which the outcome is evaluated.

## Contract Example

The following is a simplified excerpt from the `notes_to_semantic_graph` skill contract.

```yaml
name: notes_to_semantic_graph
type: skill
purpose: Construct and review semantic graphs from readable sources, research, and clearly identified agent interpretations.
status: experimental

inputs:
  required:
    - graph_id
    - output_path
  optional:
    - source_paths
    - title
    - focus_question
    - validation_strategy

defaults:
  validation_strategy: post_hoc_validation

outputs:
  - semantic_graph v0.1.0 JSON at output_path
  - concise review report next to the graph JSON

tools:
  - semantic_graph

steps:
  - Explore
  - Model
  - Construct
  - Validate
  - Review
```

![Example workflow: Explore, Model, Construct, Validate, Review.](images/example-workflow.svg)

In the full contract, each step contains detailed procedural instructions, and the validation section defines structural, evidential, and domain-specific checks.

## Procedural Instructions

Skill steps should be sufficiently explicit for an agent to follow without reconstructing the entire procedure from first principles.

A step may involve:

- Examining inputs or existing artifacts.
- Performing reasoning or making a contextual decision.
- Selecting and invoking a tool.
- Inspecting intermediate results.
- Validating or revising an outcome.

Not every step requires a tool invocation. Some steps describe reasoning, interpretation, or review.

## Tool References

The `tools` field identifies capabilities that may support the workflow.

```text
Skill
    ├── Step A ──► Agent Action
    ├── Step B ──► Tool A
    ├── Step C ──► Tool B
    └── Step D ──► Review
```

A tool retains its own contract independently of the skill that references it.

The skill describes when and why a capability may be used. The tool contract describes how that capability can be accessed and what operations it supports.

## Validation

Validation criteria define how the outcome of a workflow is evaluated.

Depending on the skill, validation may include:

| Validation Domain | Example |
| --- | --- |
| Structural | An artifact conforms to its expected schema. |
| Behavioural | Relevant tests pass. |
| Evidential | Claims are consistent with their sources. |
| Domain-specific | Results satisfy the requirements of the task. |

Validation criteria are distinct from validation strategies. Criteria define what must be checked, while strategies may determine when and how those checks are performed.

For example, a skill may support incremental validation or post-hoc validation without changing its underlying validation criteria.

## Contract and Execution

A skill contract describes a procedure rather than an executable program.

```text
Skill Contract
    └── describes ──► Procedure

Agent
    └── carries out ──► Procedure

Tools
    └── perform ──► Operations

Validation
    └── evaluates ──► Outcome
```

The contract provides procedural guidance while allowing the agent to interpret the current context, select appropriate actions, and revisit earlier steps when necessary.

## Further Reading

- [Skill Specification](https://github.com/Aues12/agent-tools/blob/main/standards/SKILL_SPEC.md)
- [Tool Contracts](tool-contracts.md)
