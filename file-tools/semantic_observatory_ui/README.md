# Semantic Observatory UI

Run `npm run dev:all` to start the local API and Vite UI. Upload a `.py` file
to analyze it. The UI saves a scene containing the UI-ready cards, source
fingerprint, model suggestions, user corrections, and current view in browser
storage. The raw Python source and full canonical analysis artifacts are not
stored in the scene.

On reload, the last scene is restored. Uploading the same filename and source
content opens its saved scene without calling the API or model. If the file
changes, the UI analyzes it again. **Analyze again** explicitly refreshes the
current file. **Export scene** downloads a portable JSON snapshot; **Open scene
JSON** imports one. Browser storage can be limited, so export is the durable
copy option. Imported scenes and browser storage contain source docstrings and
model-generated text; handle them as source-derived data.

The cache key uses the SHA-256 of the uploaded UTF-8 source text and its file
name. It does not include model or tool versions. Use **Analyze again** when
those change and you want a fresh interpretation. JSON scenes are versioned;
the UI currently reads version 1.

Run `npm test` for scene persistence checks and `npm run build` for the UI
production build.
