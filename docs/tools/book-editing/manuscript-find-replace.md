# Manuscript Find and Replace

`manuscript_find_replace` — Search literal manuscript text and replace only explicitly selected matches in a new file.

## Overview

Separate discovery of text occurrences from authorization to edit them. The search result binds subsequent replacement to the source and query, reducing the risk of unintended changes.

## Capabilities

- Search case-sensitive, literal, non-overlapping matches.
- Return match contexts, locations and one-based match IDs.
- Bind replacement to a source digest and search token.
- Replace only selected matches in a new Markdown or DOCX file.

## Operations

| Operation | Description |
| --- | --- |
| `search` | Locate exact text matches and return review information. |
| `replace` | Apply explicitly selected replacements to a new file. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"search","params":{"path":"/absolute/path/book.md","query":"varlıkı"}}' | python3 book-editing-tools/manuscript_find_replace/tool.py
```

## Inputs and Outputs

The search returns contexts, match identities, source SHA-256, search token and scope warnings. Review the matches before selecting IDs.

A replacement request has the following shape. Substitute the actual digest, token, count and selected IDs returned by the search.

```json
{"operation":"replace","params":{"path":"/absolute/path/book.md","query":"varlıkı","replacement":"varlığı","source_sha256":"digest-from-search","search_token":"token-from-search","expected_count":2,"match_ids":[1],"output_path":"/absolute/path/book-corrected.md"}}
```

The replacement result reports the new file digest and selected replacement count.

![Search, review, selection and guarded replacement.](images/guarded-replacement.svg)

## Behaviour and Constraints

- Search is read-only; replacement creates a new file and refuses to overwrite an existing path.
- Re-run search after any source change. The full expected match count and explicit selection are required.
- UTF-8 Markdown retains original line endings.
- DOCX search covers ordinary text runs in the main body and tables. Headers, footers, footnotes, hyperlinks, fields, text boxes and other complex structures are outside the search scope.
- Paragraphs containing unsupported structures are skipped and reported. Matches cannot span paragraphs or unsupported structures.
- A replacement spanning differently formatted runs inherits the first run's formatting. Other ZIP members are preserved.
- PDF and Affinity files are not supported. Inspect the output visually.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)
- [Edition Diff](edition-diff.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/manuscript_find_replace/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/manuscript_find_replace)
