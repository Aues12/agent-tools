import { useEffect, useRef } from "react";

export function CardNameListPanel({ cards, selectedCard, totalCount, onSelectCard }) {
  const rowRefs = useRef(new Map());
  const tabStopId = cards.some((card) => card.id === selectedCard?.id)
    ? selectedCard.id
    : cards[0]?.id;

  useEffect(() => {
    if (!selectedCard) {
      return;
    }
    rowRefs.current.get(selectedCard.id)?.scrollIntoView({
      block: "nearest",
    });
  }, [selectedCard]);

  function moveSelection(key) {
    if (cards.length === 0) {
      return;
    }
    const currentIndex = cards.findIndex((card) => card.id === selectedCard?.id);
    let nextIndex;
    if (key === "Home") nextIndex = 0;
    else if (key === "End") nextIndex = cards.length - 1;
    else if (currentIndex === -1) nextIndex = key === "ArrowUp" || key === "ArrowLeft" ? cards.length - 1 : 0;
    else nextIndex = Math.min(cards.length - 1, Math.max(0,
      currentIndex + (key === "ArrowDown" || key === "ArrowRight" ? 1 : -1),
    ));
    const nextId = cards[nextIndex].id;
    onSelectCard(nextId);
    window.requestAnimationFrame(() => {
      rowRefs.current.get(nextId)?.focus();
    });
  }

  function handleKeyDown(event) {
    if (["ArrowDown", "ArrowUp", "ArrowRight", "ArrowLeft", "Home", "End"].includes(event.key)) {
      event.preventDefault();
      moveSelection(event.key);
    }
  }

  return (
    <section
      className="card-name-panel flat-panel"
      aria-label="Atlas index"
      onKeyDown={handleKeyDown}
    >
      <div className="panel-header panel-header--compact">
        <p className="eyebrow">Atlas Index</p>
        <h2>{cards.length} / {totalCount}</h2>
      </div>

      <div className="card-name-list" aria-label="Card name list; use arrow keys, Home, or End to navigate">
        {cards.length === 0 && (
          <p className="empty-state">No cards match the current index.</p>
        )}
        {cards.map((card) => (
          <button
            key={card.id}
            ref={(element) => {
              if (element) {
                rowRefs.current.set(card.id, element);
              } else {
                rowRefs.current.delete(card.id);
              }
            }}
            type="button"
            tabIndex={card.id === tabStopId ? 0 : -1}
            aria-current={card.id === selectedCard?.id ? "true" : undefined}
            className={
              card.id === selectedCard?.id
                ? "card-name-row card-name-row--active"
                : "card-name-row"
            }
            onClick={() => onSelectCard(card.id)}
          >
            <span className="card-name-row__seal" aria-hidden="true">
              {(card.phase || card.role || "?").charAt(0)}
            </span>
            <span className="card-name-row__body">
              <span className="card-name-row__title">{card.title}</span>
              <span className="card-name-row__meta">
                {card.role}{card.phase ? ` · ${card.phase}` : ""}
              </span>
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}
