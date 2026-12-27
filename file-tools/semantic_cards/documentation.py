"""Enrich cards from normalized AST data without importing analyzed modules."""

from collections.abc import Mapping
from typing import Any


def _annotation(node):
    """Render supported annotation forms without evaluating expressions."""
    if not isinstance(node, Mapping):
        return None
    kind = node.get("type")
    if kind == "name":
        return node["id"]
    if kind == "constant":
        return repr(node["value"])
    if kind == "attribute":
        base = _annotation(node["value"])
        return f"{base}.{node['attr']}" if base else None
    if kind == "subscript":
        base, arg = _annotation(node["value"]), _annotation(node["slice"])
        return f"{base}[{arg}]" if base and arg else None
    if kind == "tuple":
        parts = [_annotation(part) for part in node["elements"]]
        return ", ".join(parts) if parts and all(parts) else None
    if kind == "binop" and node["operator"] == "BitOr":
        left, right = _annotation(node["left"]), _annotation(node["right"])
        return f"{left} | {right}" if left and right else None
    return None


def _parameter_types(args):
    """Index annotations across positional, keyword and variadic parameters."""
    params = []
    for key in ("positional_only", "positional_or_keyword", "keyword_only"):
        params.extend(args.get(key, []))
    params.extend([args.get("vararg"), args.get("kwarg")])
    return {p["name"]: _annotation(p.get("annotation")) for p in params if p}


def _sections(sections, node):
    """Keep documented types separate from annotations in the source."""
    types = _parameter_types(node.get("args") or {})
    doc = {}
    for section in sections:
        kind = section.kind.value
        if kind == "text":
            first, _, rest = section.value.strip().partition("\n")
            if first and "summary" not in doc:
                doc["summary"] = first
            else:
                rest = section.value
            if rest.strip():
                doc["description"] = (
                    doc.get("description", "") + "\n\n" + rest
                ).strip()
        elif kind in ("parameters", "attributes", "raises", "returns"):
            for item in section.value:
                entry = {"description": item.description}
                if name := getattr(item, "name", None):
                    entry["name"] = name
                if item.annotation is not None:
                    entry["documented_type"] = str(item.annotation)
                if kind == "parameters":
                    if source_type := types.get(item.name.lstrip("*")):
                        entry["type"] = source_type
                    elif (
                        node.get("type") == "function"
                        and item.name.lstrip("*") not in types
                    ):
                        doc.setdefault("warnings", []).append(
                            f"Unknown parameter: {item.name}"
                        )
                doc.setdefault(kind, []).append(entry)
        else:
            doc.setdefault("unparsed_sections", []).append(kind)
    if "returns" in doc and (annotation := _annotation(node.get("returns"))):
        doc["return_type"] = annotation
    return doc


def enrich(card: dict[str, Any], node: Mapping[str, Any]) -> None:
    """Keep the raw docstring and structural fields even on parser failure."""
    detail = card["detail"]
    try:
        from griffe import Docstring, parse_google
    except ImportError:
        detail["documentation"] = {
            "warnings": ["Griffe unavailable. Install the analysis extra."]
        }
        return
    try:
        sections = parse_google(
            Docstring(detail["docstring"]), warn_missing_types=False
        )
        doc = _sections(sections, node)
    except Exception as exc:
        # Optional parsing failures must stay local to the affected card.
        doc = {"warnings": [f"Documentation parsing failed: {type(exc).__name__}"]}
    detail["documentation"] = doc
    if doc.get("summary"):
        card["surface"]["summary"] = doc["summary"]
