# manuscript_extract_article

Return the plain text under one article heading selected from a saved automatic
Word table of contents (TOC).

## Overview

Use this tool when you have selected an article in a DOCX and want its full
body text. Run [`index_audit`](index-audit.md) on the same document to find the
saved TOC entry and its source position.

## Capabilities

- Resolve the selected TOC entry to its article heading using the same matching
  rules as `index_audit`.
- Return the paragraphs below that heading, preserving blank paragraphs and
  subordinate headings.

## Operations

| Operation | Description |
| --- | --- |
| `manuscript_extract_article` | Read the body text of one TOC-selected DOCX article. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` reads a JSON request and writes a JSON response. |
| `python_api` | `tool.py` exposes `run(payload)` with the same request and response. |

## Usage

In the `index_audit` result, find the article in `matched_entries` and use its
`paragraph` value as `toc_paragraph`. The `paragraph` field identifies the TOC
entry. The `heading_paragraph` field identifies the heading in the document body.

From the repository root, substitute the DOCX path and the selected entry's
paragraph number.

```bash
printf '%s\n' '{"operation":"manuscript_extract_article","params":{"path":"/absolute/path/book.docx","toc_paragraph":5}}' |
  python3 book-editing-tools/manuscript_extract_article/tool.py
```

## Inputs and Outputs

| Parameter | Description |
| --- | --- |
| `path` | Path to a DOCX with one automatic TOC containing saved entries. |
| `toc_paragraph` | Positive, 1-based DOCX paragraph position of the selected TOC entry. |
| `article_level` | Article heading level. Defaults to `1`. Use `2` for Heading 2 articles and pass the same level to `index_audit`. |

On success, the JSON `result` is a plain string containing the paragraphs
after the selected heading. Extraction ends before the next heading of the
same or a higher level, or at the end of the document. An article with no body
returns an empty string.

## Behaviour and Constraints

The tool is read-only. It returns an error if the TOC entry is missing, its
target is unresolved or ambiguous, or the target is outside the requested
article heading level. If Word has no saved TOC entries, update the TOC and
save the DOCX before retrying.

## Further Reading

- [Local contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/manuscript_extract_article/SKILL.yaml)
- [Source directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/manuscript_extract_article)
- [Python API reference](../../api-reference/book-editing/audit-core.md#audit_core.manuscript_extract_article)
