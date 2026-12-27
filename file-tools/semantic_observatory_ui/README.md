# Semantic Observatory UI

This is an optional viewer for saved [Semantic Observatory analysis JSON](../semantic_observatory_pipeline/README.md).
It lets you search code cards and inspect relations, local data flow, source
locations, and any agent-authored role explanations. The UI does not analyze
Python or call a model. The JSON file is the record; the browser also saves the
current display and selections locally so a page reload restores them.

## Open an analysis

From this directory, with Node.js and npm available:

```bash
npm ci
npm run dev
```

From the repository root, `./semantic-observatory view` starts the same viewer
after `npm ci` has installed its dependencies.

Open the Vite address printed in the terminal, then choose **Open analysis
JSON**. The viewer accepts `role-analysis.json` or `observatory.json` directly from
the pipeline's stdout, including the normal `success`/`result` envelope. It
also reads earlier version 1 scene exports so saved work remains viewable.
In Atlas Index, Tab focuses the selected card. The arrow keys move between
cards; Home and End jump to the first and last visible cards.

To produce a new JSON file, follow the [pipeline workflow](../semantic_observatory_pipeline/README.md#analyze-a-file).
Codex can create function interpretations in a separate `llm-recognized-roles.json`
file and use `attach_recognition` to produce `observatory.json`. Reopen that
file to see the updated cards. The browser's local copy is only a convenience;
keep the JSON file to reopen the analysis in another browser or computer.

Run `npm test` for JSON loading checks and `npm run build` for the production
build. The [local instructions](AGENTS.md) describe the viewer's boundaries.

## Structured source documentation

From the repository root, generate a new analysis with the optional analysis extra.

```sh
uv run --locked --extra analysis python semantic-observatory analyze example.py --documentation -o documented.json
```

Open the JSON in Observatory and select a card in Overview. The pipeline option
`include_documentation: true` on `analyze_source` or `analyze_file` adds
`documentation` to documented UI cards. It defaults to false. Source annotations
and docstring types are separate. Expand Original docstring for the full text.
Older files keep their source description. Missing Griffe yields a warning.
