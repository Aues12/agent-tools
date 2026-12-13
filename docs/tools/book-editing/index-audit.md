# Word Table of Contents Audit

`index_audit` checks the saved entries of an automatic Word table of contents
against article headings in the same DOCX. The tool identifies the Word
`TOC` field independently of its visible caption.

## Run the audit

From the repository root, substitute an existing source path.

```bash
printf '%s\n' '{"operation":"index_audit","params":{"path":"/absolute/path/book.docx"}}' |
  python3 book-editing-tools/index_audit/tool.py
```

Heading 1 is the default article level. Set `article_level: 2` when Heading 1
marks parts and Heading 2 marks articles. Use
[`custom_index_audit`](custom-index-audit.md) for a manually maintained series
index such as `Yazı Serileri Dizini`.

## Read the result

- `covered_items` counts unique article headings that match saved entries.
  `unlisted` gives article headings with no confirmed match.
- `matched_entries` includes the TOC and heading paragraph indexes and any
  saved page label. Paragraph indexes are 1-based source positions.
- `unmatched_entries` includes missing or ambiguous heading targets and
  cached titles that differ from their bookmarked headings.
- `other_heading_entries` lists resolved entries at other recognized heading
  levels. `duplicate_heading_paragraphs` and `order_inversions` identify
  repeated matches and adjacent reversals among the unique article matches.

Matching uses the bookmark target and normalized title for linked entries.
An unlinked entry can match a unique normalized heading title. The audit
expects one automatic TOC field in the document body and reads its saved
text, including standard tab-separated page labels when present. Update and
save the table in Word if it has no saved entries. The audit reports the
field's update flag when present. It cannot establish whether Word's saved
page labels agree with the final layout.

See the [Python API reference](../../api-reference/book-editing/audit-core.md)
and the [local contract](https://github.com/Aues12/agent-tools/blob/main/book-editing-tools/index_audit/SKILL.yaml).
