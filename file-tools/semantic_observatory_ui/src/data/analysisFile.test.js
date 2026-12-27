import assert from "node:assert/strict";
import test from "node:test";
import { parseAnalysisFile } from "./analysisFile.js";
import { readSavedView, saveView } from "./viewStorage.js";

const analysis = {
  type: "semantic_observatory_analysis",
  source: { displayName: "example.py" },
  ui: {
    semanticCards: [{ id: "function:example.add", title: "add", kind: "function", role: "Builder", source: { line: 1, endLine: 2 } }],
    filterOptions: { kind: ["all", "function"] },
    phaseSymbols: {},
  },
};

test("opens the standard stdin/stdout tool envelope", () => {
  const data = parseAnalysisFile(JSON.stringify({ success: true, result: analysis }));
  assert.equal(data.sourceName, "example.py");
  assert.equal(data.semanticCards[0].role, "Builder");
});

test("opens an earlier scene export without changing its saved correction", () => {
  const legacy = {
    ...analysis,
    type: "semantic_observatory_scene",
    edits: { "function:example.add": { role: "Calculator", description: "Adds values." } },
  };
  const data = parseAnalysisFile(JSON.stringify(legacy));
  assert.equal(data.semanticCards[0].role, "Calculator");
  assert.equal(data.semanticCards[0].userCorrection.description, "Adds values.");
});

test("rejects errors and malformed analysis", () => {
  assert.throws(() => parseAnalysisFile("not json"), /valid JSON/);
  assert.throws(() => parseAnalysisFile(JSON.stringify({ success: false, message: "bad source" })), /bad source/);
  assert.throws(() => parseAnalysisFile(JSON.stringify({ type: "semantic_observatory_analysis" })), /unsupported card shape/);
});

test("restores the displayed analysis and navigation state after reload", () => {
  const values = new Map();
  const storage = {
    getItem: (key) => values.get(key) ?? null,
    setItem: (key, value) => values.set(key, value),
  };
  const data = parseAnalysisFile(JSON.stringify({ success: true, result: analysis }));
  const view = {
    data,
    query: "add",
    filters: { kind: "function", role: "all", phase: "all", module: "all" },
    sortMode: "title",
    selectedId: data.semanticCards[0].id,
    activeTab: "Trace",
    designMode: "modern",
  };
  assert.equal(saveView(storage, view), true);
  assert.deepEqual(readSavedView(storage).data, data);
  assert.equal(readSavedView(storage).selectedId, view.selectedId);
  assert.equal(readSavedView(storage).query, "add");
  values.set("semantic-observatory-view-v1", "broken JSON");
  assert.equal(readSavedView(storage), null);
});

test("validates nested card fields using the shared schema", () => {
  const payload = structuredClone(analysis);
  const [card] = payload.ui.semanticCards;
  card.relations = [{ target: 7 }];
  assert.throws(() => parseAnalysisFile(JSON.stringify(payload)), /unsupported card shape/);
  card.relations = [{ target: "function:example.other" }];
  card.dfg = { nodes: [], edges: [{ source: "x", target: "y", operation: "returns" }] };
  assert.equal(parseAnalysisFile(JSON.stringify(payload)).semanticCards.length, 1);
  card.dfg.edges[0].source = false;
  assert.throws(() => parseAnalysisFile(JSON.stringify(payload)), /unsupported card shape/);
});

test("preserves structured documentation and rejects malformed section data", () => {
  const file = structuredClone(analysis);
  const documentation = { parameters: [{ name: "x", type: "int", description: "Units." }] };
  file.ui.semanticCards[0].documentation = documentation;
  assert.deepEqual(parseAnalysisFile(JSON.stringify(file)).semanticCards[0].documentation, documentation);
  documentation.parameters[0].description = {};
  assert.throws(() => parseAnalysisFile(JSON.stringify(file)));
});
