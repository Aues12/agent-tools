"""Build and query a portable symbol index over Semantic Cards v2."""

import json
import sys

KINDS = {"module", "class", "function"}
INDEX_TYPE = "code_symbol_index"


def _text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _location(trace):
    if not isinstance(trace, dict):
        raise ValueError("Expected a source location")
    path = _text(trace.get("path"), "path")
    start, end = trace.get("line"), trace.get("end_line")
    if type(start) is not int or type(end) is not int or not 1 <= start <= end:
        raise ValueError("Expected a 1-based inclusive source range")
    return {"path": path, "line": start, "end_line": end}


def _module_records(artifact):
    """Validate the containment tree and skip non-symbol parents."""
    if (
        not isinstance(artifact, dict)
        or artifact.get("type") != "semantic_cards"
        or artifact.get("id_version") != 2
    ):
        raise ValueError("Expected a Semantic Cards result with id_version 2")
    cards = artifact.get("cards")
    if not isinstance(cards, list) or not cards:
        raise ValueError("Expected a non-empty cards array")
    by_id = {}
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("Each card must be an object")
        key = _text(card.get("id"), "id")
        kind = _text(card.get("kind"), "kind")
        if key in by_id or not key.startswith(kind + ":"):
            raise ValueError(f"Duplicate or inconsistent card ID: {key}")
        by_id[key] = card
    roots = [key for key, card in by_id.items() if card["kind"] == "module"]
    if len(roots) != 1 or by_id[roots[0]].get("parent_id") is not None:
        raise ValueError("Expected one root module per artifact")
    root = roots[0]
    module_key = root.removeprefix("module:")
    if not module_key or module_key == "<memory>":
        raise ValueError("Provide a source path when building Semantic Cards")
    path = _location(by_id[root].get("trace"))["path"]
    for key, card in by_id.items():
        kind = card["kind"]
        if key != root and not key.startswith(f"{kind}:{module_key}::"):
            raise ValueError(f"Card outside module: {key}")
        parent = None
        current = key
        seen = set()
        while current != root:
            seen.add(current)
            current = _text(by_id[current].get("parent_id"), "parent_id")
            if current in seen or current not in by_id:
                raise ValueError(f"Invalid parent chain for {key}")
            if parent is None and by_id[current]["kind"] in KINDS:
                parent = current
        if kind not in KINDS:
            continue
        source = _location(card.get("trace"))
        if source["path"] != path:
            raise ValueError(f"Inconsistent source path for {key}")
        yield {
            "id": key,
            "name": _text(card.get("title"), "title"),
            "qualified_name": _text(card.get("qualified_name"), "qualified_name"),
            "kind": kind,
            "parent_id": parent,
            "source": source,
        }


def build_index(cards):
    """Combine one result or a list of results in deterministic ID order."""
    artifacts = cards if isinstance(cards, list) else [cards]
    if not artifacts:
        raise ValueError("Provide at least one Semantic Cards result")
    symbols = {}
    for artifact in artifacts:
        for record in _module_records(artifact):
            key = record["id"]
            if key in symbols:
                raise ValueError(f"Duplicate symbol ID: {key}")
            symbols[key] = record
    return {
        "type": INDEX_TYPE,
        "version": "0.1.0",
        "symbols": dict(sorted(symbols.items())),
    }


def _symbols(index):
    if (
        not isinstance(index, dict)
        or index.get("type") != INDEX_TYPE
        or index.get("version") != "0.1.0"
        or not isinstance(index.get("symbols"), dict)
    ):
        raise ValueError("Expected a code_symbol_index 0.1.0 result")
    return index["symbols"]


def find_symbol(index, id):
    """Look up one exact ID or raise a lookup error."""
    symbols = _symbols(index)
    key = _text(id, "id")
    if key not in symbols:
        raise LookupError(f"Unknown symbol ID: {key}")
    record = symbols[key]
    if not isinstance(record, dict) or record.get("id") != key:
        raise ValueError(f"Invalid index entry: {key}")
    return record


def search_symbols(index, name=None, kind=None, parent_id=None, scope=None):
    """Intersect exact filters, optionally restricting to strict descendants."""
    symbols = _symbols(index)
    if kind is not None and _text(kind, "kind") not in KINDS:
        raise ValueError("kind must be module, class or function")
    if name is not None:
        _text(name, "name")
    if parent_id is not None:
        find_symbol(index, parent_id)
    if scope is not None:
        find_symbol(index, scope)
    children = {}
    matches = []
    for key in sorted(symbols):
        record = find_symbol(index, key)
        parent = record.get("parent_id")
        if parent is not None:
            _text(parent, "parent_id")
            if parent not in symbols:
                raise ValueError(f"Missing parent: {parent}")
            if scope is not None:
                children.setdefault(parent, []).append(key)
        if all(
            value is None or record[field] == value
            for field, value in (
                ("name", name),
                ("kind", kind),
                ("parent_id", parent_id),
            )
        ):
            matches.append(record)
    if scope is None:
        return matches
    descendants = set()
    pending = list(children.get(scope, []))
    while pending:
        key = pending.pop()
        if key == scope or key in descendants:
            raise ValueError("Cyclic symbol hierarchy")
        descendants.add(key)
        pending.extend(children.get(key, []))
    return [r for r in matches if r["id"] in descendants]


def run(input_data):
    """Dispatch a standard request without retaining state between calls."""
    operations = {
        "build_index": build_index,
        "find_symbol": find_symbol,
        "search_symbols": search_symbols,
    }
    try:
        if not isinstance(input_data, dict) or not isinstance(
            input_data.get("params"), dict
        ):
            raise ValueError("Expected an operation and params object")
        op = _text(input_data.get("operation"), "operation")
        if op not in operations:
            raise ValueError(f"Unknown operation: {op}")
        result = operations[op](**input_data["params"])
        return {
            "success": True,
            "message": f"{op} completed",
            "result": result,
            "meta": {"operation": op},
        }
    except (ValueError, TypeError, LookupError) as exc:
        return _error(exc)


def _error(exc):
    return {
        "success": False,
        "message": str(exc),
        "error": {"type": type(exc).__name__, "message": str(exc)},
    }


def main():
    """Read one request and print one JSON envelope."""
    try:
        response = run(json.load(sys.stdin))
    except json.JSONDecodeError as exc:
        response = _error(exc)
    print(json.dumps(response, ensure_ascii=False))
    return 0 if response["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
