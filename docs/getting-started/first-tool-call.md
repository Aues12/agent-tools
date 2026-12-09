# First Tool Call

Most tools in Agent Tools receive JSON input through stdin and return a JSON response through stdout.

Let us use the `copy_paste` tool to find a specific text in a file.

## Prepare the Input

A typical tool request consists of two fields:

- `operation`: the task to be performed.
- `params`: the parameters required for that task.

```json
{
  "operation": "find_text",
  "params": {
    "file": "AGENTS.md",
    "text": "Agent-Agnostic Principle"
  }
}
```

## Execute the Tool

From the repository root, run:

```bash
printf '%s' '{"operation":"find_text","params":{"file":"AGENTS.md","text":"Agent-Agnostic Principle"}}' | python3 file-tools/copy_paste/copy_paste.py
```

## Inspect the Response

The tool returns a structured JSON response.

A typical response contains the following fields:

- `success`: whether the operation was successful.
- `message`: a description of the outcome.
- `result`: the result of the operation.
- `meta`: additional information.

In this example, the result contains the location of the matching text, using 1-based line and column numbers.

If an operation fails, the response contains `success: false` and an `error` object.

The supported operations, parameters, and response fields of each tool are documented in its local contract.

## Other Interfaces

JSON input through stdin is a common interface, but it is not the only one. Depending on the tool, Python APIs and command-line interfaces may also be available.
