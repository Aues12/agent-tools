import assert from "node:assert/strict";
import test from "node:test";
import { hashSource, listScenes, loadLastScene, loadScene, parseScene, saveScene, sceneKey } from "./sceneStore.js";

function storage() {
  const entries = new Map();
  return {
    get length() { return entries.size; },
    key(index) { return [...entries.keys()][index] ?? null; },
    getItem(key) { return entries.get(key) ?? null; },
    setItem(key, value) { entries.set(key, value); },
  };
}

function scene(hash, name = "sample.py") {
  return {
    type: "semantic_observatory_scene",
    version: 1,
    source: { contentHash: hash, displayName: name },
    ui: { semanticCards: [{ id: "function:sample.run", title: "run", kind: "function", role: "Runner", source: { line: 1, endLine: 2, path: "sample.py" } }], filterOptions: {}, stats: { cards: 1 } },
    edits: { "function:sample.run": { role: "Coordinator", description: "Coordinates work." } },
    view: { selectedId: "function:sample.run" },
    savedAt: "2026-11-17T00:00:00.000Z",
  };
}

test("saved scenes round-trip without model execution and keep corrections", async () => {
  const hash = await hashSource("abc");
  assert.equal(hash, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
  const saved = scene(hash);
  const local = storage();
  const key = saveScene(saved, local);
  assert.deepEqual(loadScene(key, local), saved);
  assert.deepEqual(loadLastScene(local), saved);
  assert.equal(listScenes(local)[0].name, "sample.py");
  assert.notEqual(sceneKey(scene(hash, "other.py").source), key);
  assert.notEqual(sceneKey(scene("a".repeat(64)).source), key);
});

test("invalid imported scenes are rejected", () => {
  assert.throws(() => parseScene("not json"), /valid JSON/);
  assert.throws(() => parseScene(JSON.stringify({ type: "semantic_observatory_scene", version: 1 })), /not a supported/);
  const broken = scene("a".repeat(64));
  broken.ui.semanticCards[0].source = null;
  assert.throws(() => parseScene(JSON.stringify(broken)), /not a supported/);
});
