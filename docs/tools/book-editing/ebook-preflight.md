# Ebook Preflight

`ebook_preflight` — Inspect DOCX source structures for potential EPUB conversion issues.

## Overview

Use preflight before converting a manuscript to an ebook. It identifies review candidates in the source package without rendering or producing an EPUB.

## Capabilities

- Detect long runs of blank paragraphs.
- Flag EMF, WMF and SVG media for review.
- Report floating images.
- Return document metadata and image counts.

## Operations

| Operation | Description |
| --- | --- |
| `ebook_preflight` | Inspect DOCX source structures for potential EPUB conversion issues. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"ebook_preflight","params":{"path":"/absolute/path/ebook-master.docx"}}' | python3 book-editing-tools/ebook_preflight/tool.py
```

## Inputs and Outputs

Accepts a DOCX file. The optional `blank_threshold` is the minimum consecutive blank paragraph count to report (default 4, minimum 2).

The result includes paragraph and media counts, inline and floating image counts, default language and `issues`.

| Issue code | Meaning |
| --- | --- |
| `long_blank_runs` | Consecutive blank paragraphs exceed or meet the threshold. |
| `review_media_format` | EMF, WMF or SVG media require review. |
| `floating_images` | Floating image structures were detected. |

## Behaviour and Constraints

- Read-only; no conversion or remediation is performed.
- Flags are candidates, not proof of conversion failures.
- The resulting EPUB must be checked separately for layout, images and text fidelity.

## Related Tools

- [Manuscript Inventory](manuscript-inventory.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/ebook_preflight/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/ebook_preflight)
