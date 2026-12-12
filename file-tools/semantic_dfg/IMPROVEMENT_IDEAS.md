# semantic_dfg improvement ideas

## Show intermediate results for nested calls

A compact dependency can show `a → x` for `x = f(g(a))`. Explore making the
intermediate result explicit as `a → g_result → x` when it helps explain the
chain. Preserve existing consumers' ability to follow the value flow.

## Project data flow into semantic cards

Explore turning selected DFG nodes into navigable value cards, edges into
relationships, and chains into higher-level value-flow paths. Use the DFG as
the source of dependencies so card generation can focus on presentation.
Candidate relations include `produces`, `depends_on`, `returns`, and `feeds`.

## Explore declared phase metadata and validation

Once the plain graph is stable, explore a separate layer for optional,
caller-declared phases on graph values. For example, a caller could label
`path` as Earth and `text` as Air. Keep the labels traceable to the caller.

A later validator could check a declared phase arc against the visible order
Earth → Fire → Air → Water → Earth, with optional ring closure. Keep validation
deterministic and based on the declared arc. Confidence scores, probabilistic
classification, and automatic symbolic inference are outside this proposal.
