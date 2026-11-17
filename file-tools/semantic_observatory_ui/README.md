# Semantic Observatory UI

This is an optional viewer for saved [Semantic Observatory analysis JSON](../semantic_observatory_pipeline/README.md).
It lets you search code cards and inspect relations, local data flow, source
locations, and any agent-authored role explanations. The UI does not analyze
Python, call a model, or save semantic data. The JSON file is the record.

## Open an analysis

From this directory, with Node.js and npm available:

```bash
npm ci
npm run dev
```

Open the Vite address printed in the terminal, then choose **Open analysis
JSON**. The viewer accepts `analysis.json` or `observatory.json` directly from
the pipeline's stdout, including the normal `success`/`result` envelope. It
also reads earlier version 1 scene exports so saved work remains viewable.

To produce a new JSON file, follow the [pipeline workflow](../semantic_observatory_pipeline/README.md#analyze-a-file).
Codex can create function interpretations in a separate `recognition.json`
file and use `attach_recognition` to produce `observatory.json`. Reopen that
file to see the updated cards. No browser cache or local API server is needed.

Run `npm test` for JSON loading checks and `npm run build` for the production
build. The [local instructions](AGENTS.md) describe the viewer's boundaries.
