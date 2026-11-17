/** Read a saved pipeline result (or its standard tool envelope) for display. */
export function parseAnalysisFile(text) {
  let payload;
  try {
    payload = JSON.parse(text);
  } catch {
    throw new Error("The selected file is not valid JSON.");
  }
  if (payload?.success === false) {
    throw new Error(payload.message || "The tool returned an error.");
  }
  const result = payload?.success === true ? payload.result : payload;
  const isAnalysis = result?.type === "semantic_observatory_analysis";
  const isLegacyScene = result?.type === "semantic_observatory_scene";
  if (!isAnalysis && !isLegacyScene) {
    throw new Error("Select a Semantic Observatory analysis JSON file.");
  }
  const cards = result.ui?.semanticCards;
  if (
    typeof result.source?.displayName !== "string" ||
    !Array.isArray(cards) ||
    !cards.every((card) =>
      typeof card?.id === "string" &&
      typeof card.title === "string" &&
      typeof card.kind === "string" &&
      typeof card.role === "string" &&
      card.source && typeof card.source === "object" &&
      (!card.relations || (Array.isArray(card.relations) && card.relations.every((relation) => typeof relation?.target === "string"))) &&
      (!card.dfg || (Array.isArray(card.dfg.nodes) && Array.isArray(card.dfg.edges)))
    ) ||
    typeof result.ui?.filterOptions !== "object" ||
    !result.ui.filterOptions ||
    !Object.values(result.ui.filterOptions).every((values) => Array.isArray(values))
  ) {
    throw new Error("The analysis JSON has an unsupported card shape.");
  }
  const edits = isLegacyScene ? result.edits || {} : {};
  const displayCards = cards.map((card) => {
    const edit = edits[card.id];
    return edit && typeof edit.role === "string" && typeof edit.description === "string" ? {
      ...card,
      role: edit.role,
      phase: null,
      userCorrection: edit,
    } : card;
  });
  return {
    semanticCards: displayCards,
    filterOptions: result.ui.filterOptions,
    phaseSymbols: result.ui.phaseSymbols || {},
    sourceName: result.source.displayName,
  };
}
