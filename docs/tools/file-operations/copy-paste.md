# Copy Paste

`copy_paste` provides deterministic text transfer operations for file-based workflows.

## Overview

Copy Paste allows callers to read, locate, extract, and insert text without manually processing entire files.

Its operations can be combined into larger workflows involving document editing, source code manipulation, and text transfer between files.

## Capabilities

- Read text files.
- Locate exact text matches.
- Extract specified line ranges.
- Insert text at specified line positions.

## Operations

| Operation | Description |
| --- | --- |
| `read_file` | Read the contents of a text file. |
| `find_text` | Locate occurrences of a text string. |
| `extract_range` | Extract an inclusive line range. |
| `insert_text` | Insert text before a specified line. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `copy_paste.py` |
| `python_api` | `tool.py` |

## Usage

### Read a File

From the repository root:

```bash
echo '{"operation":"read_file","params":{"path":"README.md"}}' | python3 file-tools/copy_paste/copy_paste.py
```

### Locate Text

```json
{
  "operation": "find_text",
  "params": {
    "file": "README.md",
    "text": "tool"
  }
}
```

### Extract a Line Range

```json
{
  "operation": "extract_range",
  "params": {
    "file": "README.md",
    "start": 1,
    "end": 5
  }
}
```

### Insert Text

```json
{
  "operation": "insert_text",
  "params": {
    "file": "notes.txt",
    "line": 3,
    "content": "New line\n"
  }
}
```

The insertion example assumes that `notes.txt` exists and contains a valid insertion position.

## Inputs and Outputs

| Operation | Required Parameters | Result |
| --- | --- | --- |
| `read_file` | `path` | File content |
| `find_text` | `file`, `text` | Match count and positions |
| `extract_range` | `file`, `start`, `end` | Extracted text |
| `insert_text` | `file`, `line`, `content` | Write confirmation |

All operations support an optional `encoding` parameter, defaulting to UTF-8.

The `find_text` operation also supports `allow_overlap`, which defaults to `false`.

## Behaviour and Constraints

- Line numbering starts at 1.
- Extracted line ranges include both endpoints.
- Text is inserted before the specified line.
- Inserting at `line_count + 1` appends text to the file.
- Reading, searching, and extraction are read-only operations.
- `insert_text` modifies the specified target file.

The tool provides text manipulation primitives rather than a complete document editing workflow.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/copy_paste/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/copy_paste)
