import { useMemo, useState } from "react";
import { analyzePythonFile } from "../../api/analyzePythonFile.js";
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
  const [uiData, setUiData] = useState({
    semanticCards: sampleSemanticCards,
    filterOptions: sampleFilterOptions,
    phaseSymbols: samplePhaseSymbols,
    sourceName: "Sample data",
  });
  const [analysisStatus, setAnalysisStatus] = useState({
    state: "sample",
    message: "Sample data",
  });
  const [query, setQuery] = useState("");
  const [filters, setFilters] = useState(defaultFilters);
  const [sortMode, setSortMode] = useState("source");
  const [selectedId, setSelectedId] = useState(sampleSemanticCards[0]?.id);
  const [activeTab, setActiveTab] = useState("Overview");
  const [designMode, setDesignMode] = useState("ancient");
  const [cardEdits, setCardEdits] = useState({});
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

  async function analyzeFile(file) {
    setAnalysisStatus({
      state: "loading",
      message: `Analyzing ${file.name}`,
    });

    try {
      const analysis = await analyzePythonFile(file);
      const nextCards = analysis.ui.semanticCards;
      setUiData({
        semanticCards: nextCards,
        filterOptions: analysis.ui.filterOptions,
        phaseSymbols: analysis.ui.phaseSymbols || {},
        sourceName: analysis.source.displayName,
      });
      setCardEdits({});
      setFilters(defaultFilters);
      setQuery("");
      setSelectedId(nextCards[0]?.id);
      setActiveTab("Overview");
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
