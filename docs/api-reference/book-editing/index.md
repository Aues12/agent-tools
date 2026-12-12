# Book Editing API Reference

This reference exposes selected Python functions and classes used by the Book Editing tool family. Signatures and docstrings are rendered from source code during the documentation build.

These implementation-level interfaces are distinct from the tool request contracts. For supported tool operations and JSON usage, see [Book Editing](../../tools/book-editing/index.md). The project is experimental; inclusion here does not imply a stable installed Python package API.

## Modules

- [Manuscript Sources](manuscript-sources.md) — Source reading and normalization utilities.
- [Inventory Core](inventory-core.md) — Article inventory extraction and pagination.
- [Audit Core](audit-core.md) — Read-only manuscript inspection and comparison functions.
- [Book Model](book-model.md) — Data models for article identities and caller-authored plans.
- [Chapter Plan Core](chapter-plan-core.md) — Resolution and validation of explicit article arrangements.
- [DOCX Assemble Core](docx-assemble-core.md) — Preview-bound assembly of new DOCX documents.
- [Manuscript Find and Replace](manuscript-find-replace.md) — Literal search and guarded text replacement.
- [Shared Dispatcher](shared-dispatcher.md) — Shared request dispatch and CLI helpers for read-only tools.

Private helpers and repeated tool-specific dispatch wrappers are omitted. The shared dispatcher is included for developers working on tool integration.
