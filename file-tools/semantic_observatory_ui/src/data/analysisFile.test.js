import assert from "node:assert/strict";
import test from "node:test";
import { parseAnalysisFile } from "./analysisFile.js";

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
