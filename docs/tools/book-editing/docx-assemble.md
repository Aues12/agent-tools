# DOCX Assemble

`docx_assemble` — Apply an explicit chapter plan to a new DOCX with preview-bound safeguards.

## Overview

Rearrange article XML blocks according to a validated flat or grouped plan while preserving article prose. Preview the intended output before authorizing a new file.

## Capabilities

- Validate the plan and preflight the source structure.
- Preview assembly without writing a file.
- Create a new DOCX with the requested article and part order.
- Verify article titles and body hashes in the output.
- Provide an optional static, unpaged contents list.

## Operations

| Operation | Description |
| --- | --- |
| `docx_assemble` | Apply an explicit chapter plan to a new DOCX with preview-bound safeguards. |

## Interfaces

| Interface | Entrypoint |
| --- | --- |
| `stdin_json` | `tool.py` |
| `python_api` | `tool.py` (`run(payload)`) |

## Usage

From the repository root, substitute an existing source path:

```bash
printf '%s' '{"operation":"docx_assemble","params":{"path":"/absolute/path/book.docx","output_path":"/absolute/path/book-with-parts.docx","parts":[{"title":"Part One","articles":[1,2]}],"dry_run":true,"contents_title":"Contents"}}' | python3 book-editing-tools/docx_assemble/tool.py
```

## Inputs and Outputs

Install the optional book-editing dependencies if needed:

```bash
pip install -e '.[book-editing]'
```

Supply exactly one layout, using the same article references as Chapter Plan. The example assumes a two-article source. The default `dry_run: true` returns a preview report and `preview_sha256`.

To create the output, repeat the same request with `dry_run: false` and `expected_preview_sha256` equal to the returned preview digest. Include the intended output path in the preview.

![Preview-bound assembly workflow.](images/verified-assembly.svg)

## Behaviour and Constraints

- Writes only to a new output DOCX; existing files are not overwritten.
- A changed source, plan, destination or contents option requires a new preview.
- Grouped layouts use Heading 1 for parts and Heading 2 for articles; flat layouts retain Heading 1 articles without invented parts.
- The default contents mode is `static_unpaged`. The contents title is configurable; page numbers are not generated.
- A single automatic Word TOC before the first article can be replaced. Recognised manually typed contents headings and unsupported multiple-section layouts are rejected during preview.
- Complex front matter, headers, footers, bookmarks and cross-references require manual inspection.
- Verify the result in Word or a rendered PDF before publication.

## Implementation notes

Preflight checks that the article blocks in Word match the inventory used
by the plan. Assembly moves those XML blocks as units. The tool reopens the
temporary output and checks that its titles and body hashes match the plan
order before creating the requested destination.

See the [Python API reference](../../api-reference/book-editing/docx-assemble-core.md).

## Related Tools

- [Chapter Plan](chapter-plan.md)
- [Manuscript Inventory](manuscript-inventory.md)
- [Ebook Preflight](ebook-preflight.md)

## Further Reading

- [Book Editing Overview](index.md)
- [Local Contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/docx_assemble/SKILL.yaml)
- [Source Directory](https://github.com/Aues12/agent-tools/tree/main/book-editing-tools/docx_assemble)
