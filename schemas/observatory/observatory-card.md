# Observatory Card

## Observatory UI card

[observatory-card.schema.json](observatory-card.schema.json) defines the display
cards under `ui.semanticCards`. The UI validates imported cards against this
schema, and the pipeline tests validate generated cards against the same file.
The schema allows additional fields and keeps newer presentation metadata
optional so earlier scenes can still be read.
