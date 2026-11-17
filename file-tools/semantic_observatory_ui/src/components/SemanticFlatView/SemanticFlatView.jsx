import { useEffect, useMemo, useState } from "react";
import { analyzePythonFile } from "../../api/analyzePythonFile.js";
import { hashSource, listScenes, loadLastScene, loadScene, parseScene, saveScene, sceneKey } from "../../data/sceneStore.js";
import {
  filterOptions as sampleFilterOptions,
  phaseSymbols as samplePhaseSymbols,
  semanticCards as sampleSemanticCards,
} from "../../data/semanticCard.js";
import { CardDetailPanel } from "./panels/CardDetailPanel.jsx";
import { CardNameListPanel } from "./panels/CardNameListPanel.jsx";
import { CardViewPanel } from "./panels/CardViewPanel.jsx";
import { IndexPanel } from "./panels/IndexPanel.jsx";

const tabs = ["Overview", "Relations", "DFG", "Trace"];
const designModes = [
  { id: "modern", label: "Modern" },
  { id: "ancient", label: "Ancient" },
];
const sortOptions = [
  { id: "source", label: "Source order" },
  { id: "level-desc", label: "Level high to low" },
  { id: "level-asc", label: "Level low to high" },
  { id: "title", label: "Title A-Z" },
];
const defaultFilters = {
  kind: "all",
  role: "all",
  phase: "all",
  module: "all",
};

function matchesFilter(card, filters) {
  return Object.entries(filters).every(([key, value]) => {
    return value === "all" || card[key] === value;
  });
}

function matchesQuery(card, query) {
  const normalized = query.trim().toLowerCase();
  if (!normalized) {
    return true;
  }

  return [
    card.title,
    card.kind,
    card.role,
    card.phase,
    card.module,
    card.summary,
    card.sourceDescription,
    card.inferredDescription,
    card.userCorrection?.description,
    card.source?.displayPath,
  ]
    .join(" ")
    .toLowerCase()
    .includes(normalized);
}

function sortCards(cards, sortMode) {
  const indexedCards = cards.map((card, index) => ({ card, index }));
  indexedCards.sort((left, right) => {
    if (sortMode === "level-desc") {
      return right.card.level - left.card.level || left.index - right.index;
    }
    if (sortMode === "level-asc") {
      return left.card.level - right.card.level || left.index - right.index;
    }
    if (sortMode === "title") {
      return left.card.title.localeCompare(right.card.title) || left.index - right.index;
    }
    return left.index - right.index;
  });
  return indexedCards.map(({ card }) => card);
}

export function SemanticFlatView() {
  const [scene, setScene] = useState(() => loadLastScene());
  const [savedScenes, setSavedScenes] = useState(() => listScenes());
  const [currentFile, setCurrentFile] = useState(null);
  const [storageNotice, setStorageNotice] = useState("");
  const uiData = scene ? {
    ...scene.ui,
    sourceName: scene.source.displayName,
  } : {
    semanticCards: sampleSemanticCards,
    filterOptions: sampleFilterOptions,
    phaseSymbols: samplePhaseSymbols,
    sourceName: "Sample data",
  };
  const [analysisStatus, setAnalysisStatus] = useState({
    state: scene ? "saved" : "sample",
    message: scene ? "Restored saved scene" : "Sample data",
  });
  const [query, setQuery] = useState(scene?.view?.query || "");
  const [filters, setFilters] = useState(scene?.view?.filters || defaultFilters);
  const [sortMode, setSortMode] = useState(scene?.view?.sortMode || "source");
  const [selectedId, setSelectedId] = useState(scene?.view?.selectedId || scene?.ui.semanticCards[0]?.id || sampleSemanticCards[0]?.id);
  const [activeTab, setActiveTab] = useState(scene?.view?.activeTab || "Overview");
  const [designMode, setDesignMode] = useState(scene?.view?.designMode || "ancient");
  const [cardEdits, setCardEdits] = useState(scene?.edits || {});
  const semanticCards = useMemo(() => uiData.semanticCards.map((card) => {
    const edit = cardEdits[card.id];
    return edit ? {
      ...card,
      role: edit.role,
      phase: null,
      userCorrection: edit,
    } : card;
  }), [cardEdits, uiData.semanticCards]);
  const filterOptions = useMemo(() => ({
    ...uiData.filterOptions,
    role: ["all", ...new Set(semanticCards.map((card) => card.role).filter(Boolean))].sort((a, b) => a === "all" ? -1 : b === "all" ? 1 : a.localeCompare(b)),
    phase: ["all", ...new Set(semanticCards.map((card) => card.phase).filter(Boolean))],
  }), [semanticCards, uiData.filterOptions]);

  const visibleCards = useMemo(() => {
    const filteredCards = semanticCards.filter((card) => {
      return matchesQuery(card, query) && matchesFilter(card, filters);
    });
    return sortCards(filteredCards, sortMode);
  }, [filters, query, semanticCards, sortMode]);

  const selectedCard = useMemo(() => {
    return (
      semanticCards.find((card) => card.id === selectedId) ??
      visibleCards[0] ??
      semanticCards[0]
    );
  }, [selectedId, semanticCards, visibleCards]);

  useEffect(() => {
    if (!scene) return;
    const updated = {
      ...scene,
      edits: cardEdits,
      view: { query, filters, sortMode, selectedId, activeTab, designMode },
      savedAt: new Date().toISOString(),
    };
    try {
      saveScene(updated);
      setStorageNotice("");
      setSavedScenes(listScenes());
    } catch {
      setStorageNotice("Browser storage is unavailable or full. Export the scene as JSON to keep it.");
    }
  }, [scene, cardEdits, query, filters, sortMode, selectedId, activeTab, designMode]);

  function openScene(nextScene, message) {
    setScene(nextScene);
    setCardEdits(nextScene.edits || {});
    setQuery(nextScene.view?.query || "");
    setFilters(nextScene.view?.filters || defaultFilters);
    setSortMode(nextScene.view?.sortMode || "source");
    setSelectedId(nextScene.view?.selectedId || nextScene.ui.semanticCards[0]?.id);
    setActiveTab(nextScene.view?.activeTab || "Overview");
    setDesignMode(nextScene.view?.designMode || "ancient");
    setAnalysisStatus({ state: "saved", message });
  }

  async function analyzeFile(file, force = false) {
    setAnalysisStatus({
      state: "loading",
      message: `Analyzing ${file.name}`,
    });

    try {
      const source = await file.text();
      const contentHash = await hashSource(source);
      const cached = force ? null : loadScene(sceneKey({ contentHash, displayName: file.name }));
      setCurrentFile(file);
      if (cached) {
        openScene(cached, `${file.name} · saved analysis`);
        return;
      }
      const analysis = await analyzePythonFile(file, source);
      if (analysis.source.contentHash !== contentHash) {
        throw new Error("Source changed during analysis. Please try again.");
      }
      const nextScene = {
        type: "semantic_observatory_scene",
        version: 1,
        source: analysis.source,
        ui: analysis.ui,
        edits: {},
        view: { selectedId: analysis.ui.semanticCards[0]?.id },
        savedAt: new Date().toISOString(),
      };
      openScene(nextScene, `${analysis.source.displayName} · ${analysis.ui.stats.cards} cards`);
      setAnalysisStatus({
        state: "ready",
        message: `${analysis.source.displayName} · ${analysis.ui.stats.cards} cards`,
      });
    } catch (error) {
      setAnalysisStatus({
        state: "error",
        message: error instanceof Error ? error.message : "Semantic analysis failed.",
      });
    }
  }

  function openSavedScene(key) {
    const saved = loadScene(key);
    if (!saved) {
      setAnalysisStatus({ state: "error", message: "Saved scene could not be opened." });
      return;
    }
    setCurrentFile(null);
    openScene(saved, `${saved.source.displayName} · saved analysis`);
  }

  async function importScene(file) {
    try {
      if (file.size > 10_000_000) throw new Error("Scene file is too large.");
      const imported = parseScene(await file.text());
      setCurrentFile(null);
      openScene(imported, `${imported.source.displayName} · imported scene`);
    } catch (error) {
      setAnalysisStatus({ state: "error", message: error.message || "Could not import scene." });
    }
  }

  function exportScene() {
    if (!scene) return;
    const snapshot = {
      ...scene,
      edits: cardEdits,
      view: { query, filters, sortMode, selectedId, activeTab, designMode },
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(snapshot, null, 2)], { type: "application/json" }));
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${scene.source.displayName.replace(/[^\w.-]+/g, "_")}.observatory.json`;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 0);
  }

  function updateFilter(key, value) {
    setFilters((current) => ({
      ...current,
      [key]: value,
    }));
  }

  function selectCard(cardId) {
    setSelectedId(cardId);
    setActiveTab("Overview");
  }

  return (
    <main className={`observatory-shell theme-${designMode}`}>
      <IndexPanel
        designMode={designMode}
        designModes={designModes}
        filterOptions={filterOptions}
        filters={filters}
        query={query}
        sortMode={sortMode}
        sortOptions={sortOptions}
        onDesignModeChange={setDesignMode}
        onFileAnalyze={analyzeFile}
        onReanalyze={() => currentFile && analyzeFile(currentFile, true)}
        canReanalyze={Boolean(currentFile)}
        savedScenes={savedScenes}
        onOpenSavedScene={openSavedScene}
        onImportScene={importScene}
        onExportScene={exportScene}
        canExport={Boolean(scene)}
        storageNotice={storageNotice}
        onFilterChange={updateFilter}
        onQueryChange={setQuery}
        onSortModeChange={setSortMode}
        sourceName={uiData.sourceName}
        status={analysisStatus}
      />
      <CardNameListPanel
        cards={visibleCards}
        selectedCard={selectedCard}
        totalCount={semanticCards.length}
        onSelectCard={selectCard}
      />
      <CardViewPanel card={selectedCard} phaseSymbols={uiData.phaseSymbols} />
      <CardDetailPanel
        activeTab={activeTab}
        card={selectedCard}
        cardIds={new Set(semanticCards.map((card) => card.id))}
        tabs={tabs}
        onSelectCard={selectCard}
        onTabChange={setActiveTab}
        isEdited={Boolean(cardEdits[selectedCard?.id])}
        onSaveCorrection={(id, edit) => setCardEdits((current) => ({ ...current, [id]: edit }))}
        onResetCorrection={(id) => setCardEdits((current) => {
          const next = { ...current };
          delete next[id];
          return next;
        })}
      />
    </main>
  );
}
