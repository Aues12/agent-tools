# Semantic Observatory UI

Semantic Observatory UI helps you explore what a Python file contains and how
its functions relate. It turns the [pipeline's analysis](../semantic_observatory_pipeline/README.md)
into searchable cards, relations, data-flow details, and source locations. When
a model is configured, the cards can also show its suggested roles and
descriptions. You can correct those suggestions in the UI.

## Start locally

From this directory, with Python 3.11+, Node.js, and npm available:

```bash
npm ci
npm run dev:all
```

Open the Vite address printed in the terminal and choose a `.py` file. The
launcher starts both the browser UI and the local analysis API. Model setup is
optional; without it, cards use clearly labelled rule-based role suggestions.
See [model recognition setup](../semantic_observatory_pipeline/README.md#optional-model-recognition)
if you want model suggestions.

## Save and reopen a scene

After analysis, the UI saves its cards, suggestions, corrections, and current
view in browser storage. Reloading the page restores the last scene. Choosing
the same file again opens the saved analysis without calling the API or model;
the file name and source content must both match. A changed file is analyzed
again.

Use **Export scene** to download a JSON copy and **Open scene JSON** to reopen
one. **Saved scenes** lists snapshots kept by this browser. To refresh an
interpretation, choose the `.py` file and then click **Analyze again**. After a
page reload, you must choose the file before that button becomes available.

A scene stores UI-ready data, including source docstrings and model text. It
does not store the full Python source or the pipeline's canonical artifacts.
Browser storage has a size limit, so export JSON if you need a portable copy.
The cache key uses the source text's SHA-256 hash and file name; it does not
track model or tool versions. Use **Analyze again** when those change and you
want a new interpretation. The UI currently reads version 1 scene files.

## For developers

Run `npm test` for scene persistence checks and `npm run build` for the
production build. The [local instructions](AGENTS.md) explain the UI's role and
boundaries; the [pipeline README](../semantic_observatory_pipeline/README.md)
documents the analysis payload and its provenance.
