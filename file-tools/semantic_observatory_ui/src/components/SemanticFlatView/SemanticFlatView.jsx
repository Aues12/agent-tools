import { useMemo, useState } from "react";
import { parseAnalysisFile } from "../../data/analysisFile.js";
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
const defaultFilters = { kind: "all", role: "all", phase: "all", module: "all" };

function matchesFilter(card, filters) {
  return Object.entries(filters).every(([key, value]) => value === "all" || card[key] === value);
}

function matchesQuery(card, query) {
  const normalized = query.trim().toLowerCase();
  if (!normalized) return true;
  return [
    card.title, card.kind, card.role, card.phase, card.module, card.summary,
    card.sourceDescription, card.inferredDescription, card.userCorrection?.description,
    card.source?.displayPath,
  ].join(" ").toLowerCase().includes(normalized);
}

function sortCards(cards, sortMode) {
  const indexed = cards.map((card, index) => ({ card, index }));
  indexed.sort((left, right) => {
    if (sortMode === "level-desc") return right.card.level - left.card.level || left.index - right.index;
    if (sortMode === "level-asc") return left.card.level - right.card.level || left.index - right.index;
    if (sortMode === "title") return left.card.title.localeCompare(right.card.title) || left.index - right.index;
    return left.index - right.index;
  });
  return indexed.map(({ card }) => card);
}

export function SemanticFlatView() {
  const [data, setData] = useState({
    semanticCards: sampleSemanticCards,
    filterOptions: sampleFilterOptions,
    phaseSymbols: samplePhaseSymbols,
    sourceName: "Sample data",
  });
  const [status, setStatus] = useState({ state: "sample", message: "Open an analysis JSON file" });
  const [query, setQuery] = useState("");
  const [filters, setFilters] = useState(defaultFilters);
  const [sortMode, setSortMode] = useState("source");
  const [selectedId, setSelectedId] = useState(sampleSemanticCards[0]?.id);
  const [activeTab, setActiveTab] = useState("Overview");
  const [designMode, setDesignMode] = useState("ancient");

  const filterOptions = useMemo(() => ({
    ...data.filterOptions,
    role: ["all", ...new Set(data.semanticCards.map((card) => card.role).filter(Boolean))],
    phase: ["all", ...new Set(data.semanticCards.map((card) => card.phase).filter(Boolean))],
  }), [data]);
  const visibleCards = useMemo(() => sortCards(
    data.semanticCards.filter((card) => matchesQuery(card, query) && matchesFilter(card, filters)),
    sortMode,
  ), [data.semanticCards, filters, query, sortMode]);
  const selectedCard = data.semanticCards.find((card) => card.id === selectedId)
    ?? visibleCards[0] ?? data.semanticCards[0];

  async function openAnalysis(file) {
    try {
      const nextData = parseAnalysisFile(await file.text());
      setData(nextData);
      setFilters(defaultFilters);
      setQuery("");
      setSelectedId(nextData.semanticCards[0]?.id);
      setActiveTab("Overview");
      setStatus({ state: "ready", message: `${nextData.semanticCards.length} cards` });
    } catch (error) {
      setStatus({ state: "error", message: error instanceof Error ? error.message : "Could not open analysis." });
    }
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
        onOpenAnalysis={openAnalysis}
        onFilterChange={(key, value) => setFilters((current) => ({ ...current, [key]: value }))}
        onQueryChange={setQuery}
        onSortModeChange={setSortMode}
        sourceName={data.sourceName}
        status={status}
      />
      <CardNameListPanel
        cards={visibleCards}
        selectedCard={selectedCard}
        totalCount={data.semanticCards.length}
        onSelectCard={selectCard}
      />
      <CardViewPanel card={selectedCard} phaseSymbols={data.phaseSymbols} />
      <CardDetailPanel
        activeTab={activeTab}
        card={selectedCard}
        cardIds={new Set(data.semanticCards.map((card) => card.id))}
        tabs={tabs}
        onSelectCard={selectCard}
        onTabChange={setActiveTab}
      />
    </main>
  );
}
