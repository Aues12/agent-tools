import "./SemanticCard.css";

function titleCase(value) {
  return value.charAt(0).toUpperCase() + value.slice(1);
}

function lineRange(source) {
  return `${source.line}-${source.endLine}`;
}

export function SemanticCard({ card, phaseSymbols = {} }) {
  const phaseSymbol = card.phase ? phaseSymbols[card.phase] : null;

  return (
    <article className="semantic-card" aria-labelledby={`${card.id}-title`}>
      <header className="semantic-card__meta">
        <span>{titleCase(card.kind)}</span>
        <span>Lines {lineRange(card.source)}</span>
      </header>

      <div className="semantic-card__body">
        <div>
          <h1 id={`${card.id}-title`} className="semantic-card__title">
            {card.title}
          </h1>
          <p className="semantic-card__subtle">
            Depth {card.depth} / Level {card.level}
          </p>
        </div>

        {phaseSymbol && <span
          className="semantic-card__action"
          aria-label={`${card.phase} phase symbol`}
          title={`${card.phase} · ${phaseSymbol}`}
        >
          <span className="semantic-card__action-symbol" aria-hidden="true">
            {phaseSymbol}
          </span>
        </span>}
      </div>

      <p className="semantic-card__summary">{card.userCorrection?.description || card.inferredDescription || card.summary || "No description available."}</p>

      <div className="semantic-card__chips" aria-label="Semantic tags">
        <span className="semantic-card__chip">{card.userCorrection ? "Saved role" : card.recognition?.method === "agent" ? "Agent role" : card.recognition?.method === "model" ? "Earlier model role" : "Rule-based role"} / {card.role}</span>
        {card.phase && <span className="semantic-card__chip">Phase / {card.phase}</span>}
      </div>

      <footer className="semantic-card__trace">{card.source.displayPath}</footer>
    </article>
  );
}
