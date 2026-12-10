# Rename Files

`rename_files` provides deterministic filename replacement within a specified directory.

## Overview

Rename Files supports consistent filename transformations across multiple files.

It separates planning from mutation through a dry-run option, allowing proposed changes to be reviewed before they are applied.

## Capabilities

- Replace substrings in filenames.
- Scan directories recursively when requested.
- Filter files by extension.
- Restrict operations to explicit target files.
- Preview proposed changes.
- Detect rename conflicts.

## Operations

| Operation | Description |
| --- | --- |
| `rename_files` | Plan or apply filename replacements. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `rename_files.py` |
| `python_api` | `tool.py` |

## Usage

### Preview a Rename Plan

From the repository root:

```bash
echo '{"operation":"rename_files","params":{"directory":"./tmp","find_text":"draft","replace_text":"final"}}' | python3 file-tools/rename_files/rename_files.py
```

This example assumes that the `tmp` directory exists.

For example, a matching file may be included in the proposed plan as:

```text
chapter_draft.md → chapter_final.md
```

No files are renamed because `dry_run` defaults to `true`.

### Apply Changes

After reviewing the proposed changes, the caller may submit a request with `dry_run` set to `false`.

```json
{
  "operation": "rename_files",
  "params": {
    "directory": "./tmp",
    "find_text": "draft",
    "replace_text": "final",
    "dry_run": false
  }
}
```

## Inputs and Outputs

| Parameter | Required | Default |
| --- | --- | --- |
| `directory` | Yes | — |
| `find_text` | Yes | — |
| `replace_text` | No | Empty string |
| `recursive` | No | `false` |
| `dry_run` | No | `true` |
| `extensions` | No | — |
| `targets` | No | — |

The result describes proposed or applied renames, skipped files, and detected conflicts.

## Behaviour and Constraints

- Operations remain within the specified directory boundary.
- Filename transformations are deterministic.
- Dry-run operations do not modify files.
- Conflicts are reported before mutation.
- Existing files are not overwritten to resolve conflicts.

Reviewing a dry-run result before applying changes is recommended.

## Further Reading

- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/file-tools/rename_files/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/file-tools/rename_files)
