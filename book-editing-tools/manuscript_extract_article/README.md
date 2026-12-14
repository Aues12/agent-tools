# manuscript_extract_article

Read one article from a DOCX with a saved automatic Word table of contents.
Run `index_audit` on the same file and pass the selected entry's `paragraph`
as `toc_paragraph`. Set `article_level` to 2 if Heading 1 denotes parts.

`result` is a string containing the text after the selected heading and up to
the next heading of the same or a higher level, or the document end. It
preserves paragraph breaks, blank paragraphs, and subheadings. An empty body
returns an empty string. Missing or ambiguous matches return an error.

Run from the repository root after setting the DOCX path and TOC paragraph in
the example request.

```bash
python3 book-editing-tools/manuscript_extract_article/tool.py < book-editing-tools/manuscript_extract_article/examples/request.json
```

Python callers can import the [entrypoint](tool.py) and call `run(payload)`
with the same request. See the [contract](SKILL.yaml) and the
[Word TOC audit guide](../../docs/tools/book-editing/index-audit.md).
