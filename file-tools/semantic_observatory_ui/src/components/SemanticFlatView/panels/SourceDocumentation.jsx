const sections = [
  ["parameters", "Parameters"],
  ["attributes", "Attributes"],
  ["returns", "Returns"],
  ["raises", "Raises"],
];

export function SourceDocumentation({ card }) {
  const documentation = card.documentation;
  const originalDocstring = card.sourceDescription;

  if (!documentation && !originalDocstring) {
    return null;
  }

  const visibleSections = sections.filter(([key]) => {
    return documentation?.[key]?.length > 0;
  });

  const hasStructuredDocumentation = Boolean(
    documentation?.summary ||
    documentation?.description ||
    visibleSections.length > 0
  );

  return (
    <div className="source-documentation">
      <h3>Source description</h3>

      {documentation?.summary && <p>{documentation.summary}</p>}
      {documentation?.description && <p>{documentation.description}</p>}

      {visibleSections.map(([key, title]) => (
        <DocumentationSection
          key={key}
          title={title}
          items={documentation[key]}
          returnType={key === "returns" ? documentation.return_type : null}
        />
      ))}

      {documentation?.warnings?.map((warning, index) => (
        <p key={index}>
          <small>{warning}</small>
        </p>
      ))}

      <OriginalDocstring
        text={originalDocstring}
        collapsible={hasStructuredDocumentation}
      />
    </div>
  );
}

function DocumentationSection({ title, items, returnType }) {
  return (
    <section>
      <h4>
        {title} {returnType && <code>{returnType}</code>}
      </h4>

      {items.map((item, index) => (
        <DocumentationItem key={index} item={item} />
      ))}
    </section>
  );
}

function DocumentationItem({ item }) {
  const documentedType = item.documented_type;
  const hasDifferentType = documentedType && documentedType !== item.type;

  return (
    <div>
      {item.name && <strong>{item.name} </strong>}
      {item.type && <code>{item.type}</code>}
      {hasDifferentType && (
        <small> Documented as <code>{documentedType}</code></small>
      )}
      <p>{item.description}</p>
    </div>
  );
}

function OriginalDocstring({ text, collapsible }) {
  if (!text) {
    return null;
  }

  if (!collapsible) {
    return <p>{text}</p>;
  }

  return (
    <details>
      <summary>Original docstring</summary>
      <p>{text}</p>
    </details>
  );
}
