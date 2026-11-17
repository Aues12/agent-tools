const STORAGE_KEY = "semantic-observatory-view-v1";

export function readSavedView(storage) {
  if (!storage) return null;
  try {
    const saved = JSON.parse(storage.getItem(STORAGE_KEY));
    const data = saved?.data;
    if (
      saved?.version !== 1 ||
      !Array.isArray(data?.semanticCards) ||
      !data.semanticCards.every((card) =>
        typeof card?.id === "string" && typeof card.title === "string" &&
        typeof card.role === "string" && typeof card.kind === "string"
      ) ||
      typeof data.sourceName !== "string" ||
      !data.filterOptions || typeof data.filterOptions !== "object" ||
      !data.phaseSymbols || typeof data.phaseSymbols !== "object"
    ) return null;
    return saved;
  } catch {
    return null;
  }
}

export function saveView(storage, view) {
  if (!storage) return false;
  try {
    storage.setItem(STORAGE_KEY, JSON.stringify({ version: 1, ...view }));
    return true;
  } catch {
    return false;
  }
}
