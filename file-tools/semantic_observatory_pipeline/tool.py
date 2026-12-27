"""Orchestrate semantic analysis artifacts for Semantic Observatory UI."""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType
from typing import Any


_TOOL_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _TOOL_DIR.parents[1]
_OPERATIONS = {"analyze_source", "analyze_file", "adapt_for_ui", "attach_recognition"}


def _load_role_rules(path: str | Path | None = None) -> dict[str, Any]:
    """Read and validate the editable role definitions before classification."""
    rules_path = (
        Path(path) if path is not None else _TOOL_DIR / "role-definition-rules.json"
    )
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    if not isinstance(rules, dict) or rules.get("version") != 1:
        raise ValueError("role rules require version 1")
    for field in ("phaseSymbols", "phaseByRole", "kindRoles", "statementRoles"):
        value = rules.get(field)
        if not isinstance(value, dict) or any(
            not isinstance(key, str) or not isinstance(item, str) or not item
            for key, item in value.items()
        ):
            raise ValueError(f"role rules require a string map: {field}")
    for field in ("statementFallback", "functionFallback", "otherFallback"):
        if not isinstance(rules.get(field), str) or not rules[field]:
            raise ValueError(f"role rules require {field}")
    keyword_rules = rules.get("keywordRules")
    if not isinstance(keyword_rules, list) or any(
        not isinstance(rule, dict)
        or not isinstance(rule.get("role"), str)
        or not isinstance(rule.get("keywords"), list)
        or not rule["keywords"]
        or any(not isinstance(word, str) or not word for word in rule["keywords"])
        for rule in keyword_rules
    ):
        raise ValueError("role rules require keywordRules with roles and keywords")
    roles = set(rules["kindRoles"].values()) | set(rules["statementRoles"].values())
    roles.update(
        rules[field]
        for field in ("statementFallback", "functionFallback", "otherFallback")
    )
    roles.update(rule["role"] for rule in keyword_rules)
    if any(
        rules["phaseByRole"].get(role) not in rules["phaseSymbols"] for role in roles
    ):
        raise ValueError("every role requires a phase with a symbol")
    return rules


def _load_module(module_name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not load module from {path}")
    shadowed_names = ("builder", "schema", "summarizer")
    shadowed_modules = {
        name: sys.modules.pop(name) for name in shadowed_names if name in sys.modules
    }
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        try:
            sys.path.remove(str(path.parent))
        except ValueError:
            pass
        for name in shadowed_names:
            sys.modules.pop(name, None)
        sys.modules.update(shadowed_modules)
    return module


_semantic_ast = _load_module(
    "semantic_observatory_pipeline_semantic_ast",
    _TOOL_DIR.parent / "semantic_ast" / "tool.py",
)
_semantic_cards = _load_module(
    "semantic_observatory_pipeline_semantic_cards",
    _TOOL_DIR.parent / "semantic_cards" / "tool.py",
)
_semantic_dfg = _load_module(
    "semantic_observatory_pipeline_semantic_dfg",
    _TOOL_DIR.parent / "semantic_dfg" / "tool.py",
)
_semantic_cpg = _load_module(
    "semantic_observatory_pipeline_semantic_cpg",
    _TOOL_DIR.parent / "semantic_cpg" / "tool.py",
)


def analyze_source(
    source: str,
    path: str | None = None,
    display_path: str | None = None,
    include_statements: bool = False,
    include_blocks: bool = False,
    rules_path: str | Path | None = None,
    include_documentation: bool = False,
) -> dict[str, Any]:
    """Analyze Python source and return artifacts plus Flat View UI data."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source must be a non-empty string")

    tree = _semantic_ast.parse_source(
        source=source,
        path=path,
        include_source=False,
    )
    cards = _semantic_cards.build_cards(
        tree,
        include_statements=include_statements,
        include_blocks=include_blocks,
        include_documentation=include_documentation,
    )
    dfg = _semantic_dfg.build_dfg(tree)
    cpg = _semantic_cpg.build_cpg(tree=tree, dfg=dfg)
    return _analysis_payload(
        source_text=source,
        source_name=path,
        display_path=display_path,
        tree=tree,
        cards=cards,
        dfg=dfg,
        cpg=cpg,
        rules=_load_role_rules(rules_path),
    )


def analyze_file(
    path: str | Path,
    encoding: str = "utf-8",
    include_statements: bool = False,
    include_blocks: bool = False,
    rules_path: str | Path | None = None,
    include_documentation: bool = False,
) -> dict[str, Any]:
    """Analyze a Python file and return artifacts plus Flat View UI data."""
    source_path = Path(path)
    source = source_path.read_text(encoding=encoding)
    return analyze_source(
        source=source,
        path=str(source_path),
        include_statements=include_statements,
        include_blocks=include_blocks,
        include_documentation=include_documentation,
        rules_path=rules_path,
    )


def adapt_for_ui(
    semantic_cards: Mapping[str, Any],
    data_flow_graph: Mapping[str, Any] | None = None,
    display_path: str | None = None,
    rules_path: str | Path | None = None,
    rules: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Adapt semantic cards and optional DFG output to Flat View UI data."""
    if not isinstance(semantic_cards, Mapping):
        raise TypeError("semantic_cards must be a dictionary")
    if semantic_cards.get("type") != "semantic_cards":
        raise ValueError("semantic_cards must be a semantic_cards artifact")
    dfg = data_flow_graph if isinstance(data_flow_graph, Mapping) else {}
    rules = rules if rules is not None else _load_role_rules(rules_path)

    relation_index = _relations_by_source(semantic_cards.get("relations", []))
    dfg_index = _dfg_by_function(dfg)
    source_cards = [
        card for card in _list(semantic_cards.get("cards")) if isinstance(card, Mapping)
    ]
    visible_card_ids = {
        card.get("id") for card in source_cards if isinstance(card.get("id"), str)
    }
    cards = [
        _adapt_card(
            card,
            _visible_relations(
                relation_index.get(card.get("id"), []), visible_card_ids
            ),
            dfg_index,
            display_path=display_path,
            rules=rules,
        )
        for card in source_cards
    ]

    return {
        "type": "semantic_observatory_ui_data",
        "phaseSymbols": rules["phaseSymbols"],
        "semanticCards": cards,
        "filterOptions": _filter_options(cards),
        "stats": {
            "cards": len(cards),
            "relations": sum(len(card.get("relations", [])) for card in cards),
            "dfgFunctions": len(_list(dfg.get("functions"))),
        },
    }


def attach_recognition(
    analysis: Mapping[str, Any], recognition: Mapping[str, Any]
) -> dict[str, Any]:
    """Attach agent-authored function interpretations without changing observations."""
    if (
        not isinstance(analysis, Mapping)
        or analysis.get("type") != "semantic_observatory_analysis"
    ):
        raise ValueError("analysis must be a semantic_observatory_analysis result")
    source = analysis.get("source")
    ui = analysis.get("ui")
    if (
        not isinstance(source, Mapping)
        or not isinstance(ui, Mapping)
        or not isinstance(analysis.get("artifacts"), Mapping)
        or not isinstance(ui.get("filterOptions"), Mapping)
    ):
        raise ValueError("analysis must contain source, artifacts, and ui records")
    content_hash = source.get("contentHash")
    if (
        not isinstance(content_hash, str)
        or len(content_hash) != 64
        or any(character not in "0123456789abcdef" for character in content_hash)
    ):
        raise ValueError("analysis.source.contentHash must be a SHA-256 hex digest")
    cards = ui.get("semanticCards")
    if not isinstance(cards, list) or any(
        not isinstance(card, Mapping) or not isinstance(card.get("id"), str)
        for card in cards
    ):
        raise ValueError("analysis.ui.semanticCards must contain identified cards")
    if "recognition" in analysis or any(
        card.get("recognition")
        and (
            not isinstance(card["recognition"], Mapping)
            or card["recognition"].get("method") != "name_heuristic"
        )
        for card in cards
    ):
        raise ValueError("attach_recognition requires an unannotated analysis")
    if not isinstance(recognition, Mapping):
        raise TypeError("recognition must be an object")
    if recognition.get("sourceHash") != source.get("contentHash"):
        raise ValueError(
            "recognition.sourceHash must match analysis.source.contentHash"
        )
    functions = recognition.get("functions")
    if not isinstance(functions, Mapping):
        raise ValueError("recognition.functions must be an object")
    function_ids = {
        card.get("id")
        for card in cards
        if isinstance(card, Mapping) and card.get("kind") == "function"
    }
    for card_id, record in functions.items():
        if card_id not in function_ids:
            raise ValueError(f"unknown function card: {card_id}")
        if not isinstance(record, Mapping):
            raise ValueError(f"recognition for {card_id} must be an object")
        for field in ("role", "description", "basis"):
            value = record.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"recognition for {card_id} requires {field}")

    result = copy.deepcopy(analysis)
    result["recognition"] = {
        "sourceHash": source["contentHash"],
        "functions": {
            card_id: {
                field: functions[card_id][field].strip()
                for field in ("role", "description", "basis")
            }
            for card_id in functions
        },
    }
    for card in result["ui"]["semanticCards"]:
        record = result["recognition"]["functions"].get(card["id"])
        if record is None:
            continue
        card["role"] = record["role"]
        card["phase"] = None
        card["inferredDescription"] = record["description"]
        card["summary"] = record["description"]
        card["recognition"] = {
            "method": "agent",
            "role": record["role"],
            "basis": record["basis"],
        }
    result["ui"]["filterOptions"] = _filter_options(result["ui"]["semanticCards"])
    return result


def run(input_data: dict[str, Any]) -> dict[str, Any]:
    """Execute a semantic_observatory_pipeline operation."""
    try:
        operation, params = _parse_request(input_data)
        if operation == "analyze_source":
            result = analyze_source(
                source=params["source"],
                path=params.get("path"),
                display_path=params.get("display_path"),
                include_statements=bool(params.get("include_statements", False)),
                include_blocks=bool(params.get("include_blocks", False)),
                include_documentation=params.get("include_documentation", False),
                rules_path=params.get("rules_path"),
            )
            message = "Analyzed Python source for Semantic Observatory"
        elif operation == "analyze_file":
            result = analyze_file(
                path=params["path"],
                encoding=params.get("encoding", "utf-8"),
                include_statements=bool(params.get("include_statements", False)),
                include_blocks=bool(params.get("include_blocks", False)),
                include_documentation=params.get("include_documentation", False),
                rules_path=params.get("rules_path"),
            )
            message = "Analyzed Python file for Semantic Observatory"
        elif operation == "adapt_for_ui":
            result = adapt_for_ui(
                semantic_cards=params["semantic_cards"],
                data_flow_graph=params.get("data_flow_graph"),
                display_path=params.get("display_path"),
                rules_path=params.get("rules_path"),
            )
            message = "Adapted semantic artifacts for Semantic Observatory UI"
        elif operation == "attach_recognition":
            result = attach_recognition(params["analysis"], params["recognition"])
            message = "Attached function recognition to Semantic Observatory analysis"
        else:
            raise ValueError(f"unknown operation: {operation}")

        return {
            "success": True,
            "message": message,
            "result": result,
            "meta": {"operation": operation},
        }
    except Exception as exc:
        return _error_envelope(exc)


def main() -> None:
    """Read stdin JSON, execute the tool, and print stdout JSON."""
    raw = sys.stdin.read().strip()
    if not raw:
        response = _error_envelope(ValueError("No input received"))
        print(json.dumps(response, ensure_ascii=False, indent=2))
        sys.exit(2)

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        response = _error_envelope(ValueError(f"Invalid JSON: {exc.msg}"))
        print(json.dumps(response, ensure_ascii=False, indent=2))
        sys.exit(2)

    response = run(payload)
    print(json.dumps(response, ensure_ascii=False, indent=2))
    sys.exit(_exit_code(response))


def _analysis_payload(
    *,
    source_text: str,
    source_name: str | None,
    display_path: str | None,
    tree: Mapping[str, Any],
    cards: Mapping[str, Any],
    dfg: Mapping[str, Any],
    cpg: Mapping[str, Any],
    rules: Mapping[str, Any],
) -> dict[str, Any]:
    ui = adapt_for_ui(cards, dfg, display_path=display_path, rules=rules)
    raw_docstrings = _raw_docstrings(source_text)
    for card in ui["semanticCards"]:
        raw_description = raw_docstrings.get((card["kind"], card["source"]["line"]))
        if raw_description is not None:
            card["sourceDescription"] = raw_description
    display_name = (
        display_path or Path(str(tree.get("path") or source_name or "uploaded.py")).name
    )
    return {
        "type": "semantic_observatory_analysis",
        "language": tree.get("language", "python"),
        "source": {
            "path": display_path or tree.get("path") or source_name,
            "displayName": display_name,
            "contentHash": hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
            "hashBasis": "sha256:utf8-decoded-source",
        },
        "artifacts": {
            "semantic_ast": tree,
            "semantic_cards": cards,
            "data_flow_graph": dfg,
            "semantic_cpg": cpg,
        },
        "ui": ui,
        "stats": {
            "semanticAstNodes": _int(tree.get("stats", {}).get("nodes"), 0)
            if isinstance(tree.get("stats"), Mapping)
            else 0,
            "cards": ui["stats"]["cards"],
            "relations": ui["stats"]["relations"],
            "dfgFunctions": ui["stats"]["dfgFunctions"],
            "cpgNodes": _int(cpg.get("stats", {}).get("nodes"), 0)
            if isinstance(cpg.get("stats"), Mapping)
            else 0,
            "cpgEdges": _int(cpg.get("stats", {}).get("edges"), 0)
            if isinstance(cpg.get("stats"), Mapping)
            else 0,
        },
    }


def _adapt_card(
    card: Mapping[str, Any],
    relations: list[Mapping[str, Any]],
    dfg_index: dict[str, Mapping[str, Any]],
    display_path: str | None = None,
    rules: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    classification = _classify_card(card, rules)
    role = classification["role"]["value"]
    phase = classification["phase"]["value"]
    trace = card.get("trace") if isinstance(card.get("trace"), Mapping) else {}
    detail = card.get("detail") if isinstance(card.get("detail"), Mapping) else {}
    source_description = (
        detail.get("docstring") if isinstance(detail.get("docstring"), str) else None
    )
    path = _string(trace.get("path"), "")
    qualified_name = _string(
        card.get("qualified_name"), _string(card.get("id"), "card")
    )
    dfg = _adapt_dfg(
        dfg_index.get(_string(card.get("id"), ""))
        or dfg_index.get(qualified_name)
        or dfg_index.get(_line_function_key(card))
    )

    adapted = {
        "id": _string(card.get("id"), qualified_name),
        "kind": _string(card.get("kind"), "card"),
        "title": _string(card.get("title"), qualified_name.rsplit(".", 1)[-1]),
        "name": _string(card.get("title"), qualified_name.rsplit(".", 1)[-1]),
        "depth": _int(card.get("depth"), _int(card.get("level"), 0)),
        "level": _int(card.get("level"), 0),
        "summary": _summary(card),
        "sourceDescription": source_description,
        "inferredDescription": None,
        "role": role,
        "phase": phase,
        "classification": classification,
        "recognition": {
            "method": "name_heuristic",
            "role": role,
            "basis": _role_basis(classification),
        },
        "module": _module_name(card, path),
        "source": {
            "path": display_path or path,
            "displayPath": display_path or _display_path(path),
            "line": _int(trace.get("line"), 1),
            "endLine": _int(trace.get("end_line"), _int(trace.get("line"), 1)),
        },
        "relations": [_adapt_relation(relation) for relation in relations],
    }
    if isinstance(detail.get("documentation"), Mapping):
        adapted["documentation"] = detail["documentation"]
    if dfg is not None:
        adapted["dfg"] = dfg
    return adapted


def _adapt_dfg(graph: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if not graph:
        return None
    nodes = _list(graph.get("nodes"))
    name_by_id = {
        _string(node.get("id"), ""): _string(
            node.get("name"), _string(node.get("id"), "value")
        )
        for node in nodes
        if isinstance(node, Mapping)
    }
    return {
        "nodes": [
            {
                "id": _string(node.get("id"), ""),
                "name": _string(node.get("name"), "value"),
                "kind": _string(node.get("kind"), "unknown"),
                "flowLevel": _int(
                    node.get("flow_level"), _int(node.get("flowLevel"), 0)
                ),
                "depth": _int(node.get("depth"), 0),
            }
            for node in nodes
            if isinstance(node, Mapping)
        ],
        "edges": [
            {
                "source": name_by_id.get(
                    _string(edge.get("source"), ""), _string(edge.get("source"), "")
                ),
                "target": name_by_id.get(
                    _string(edge.get("target"), ""), _string(edge.get("target"), "")
                ),
                "operation": _string(
                    edge.get("operation"), _string(edge.get("kind"), "depends_on")
                ),
            }
            for edge in _list(graph.get("edges"))
            if isinstance(edge, Mapping)
        ],
    }


def _adapt_relation(relation: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "kind": _string(relation.get("kind"), "related"),
        "target": _string(
            relation.get("target_id"),
            _string(relation.get("target"), "unknown"),
        ),
        "label": _string(relation.get("label"), ""),
    }


def _dfg_by_function(dfg: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    result: dict[str, Mapping[str, Any]] = {}
    for graph in _list(dfg.get("functions")):
        if not isinstance(graph, Mapping):
            continue
        graph_id = _string(graph.get("id"), "")
        qualified_name = _string(graph.get("qualified_name"), "")
        if graph_id:
            result[graph_id] = graph
        if qualified_name:
            result[qualified_name] = graph
            result[f"function:{qualified_name}"] = graph
        line_key = _line_function_key(graph)
        if line_key:
            result[line_key] = graph
    return result


def _line_function_key(item: Mapping[str, Any]) -> str:
    name = _string(item.get("name"), _string(item.get("title"), ""))
    line = item.get("line")
    if not isinstance(line, int):
        trace = item.get("trace")
        line = trace.get("line") if isinstance(trace, Mapping) else None
    if not name or not isinstance(line, int):
        return ""
    return f"{name}@L{line}"


def _relations_by_source(relations: Any) -> dict[str, list[Mapping[str, Any]]]:
    result: dict[str, list[Mapping[str, Any]]] = {}
    for relation in _list(relations):
        if not isinstance(relation, Mapping):
            continue
        source_id = relation.get("source_id")
        if isinstance(source_id, str):
            result.setdefault(source_id, []).append(relation)
    return result


def _visible_relations(
    relations: list[Mapping[str, Any]],
    visible_card_ids: set[Any],
) -> list[Mapping[str, Any]]:
    visible: list[Mapping[str, Any]] = []
    for relation in relations:
        target_id = relation.get("target_id")
        if isinstance(target_id, str) and target_id not in visible_card_ids:
            continue
        visible.append(relation)
    return visible


def _summary(card: Mapping[str, Any]) -> str:
    surface = card.get("surface")
    if isinstance(surface, Mapping) and isinstance(surface.get("summary"), str):
        return surface["summary"]
    detail = card.get("detail") if isinstance(card.get("detail"), Mapping) else {}
    for key in ("summary", "docstring", "test"):
        value = detail.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().splitlines()[0]
    return ""


def _role_basis(classification: Mapping[str, Any]) -> str:
    """Turn the legacy classifier's hints into a readable, bounded basis."""
    role = classification["role"]
    title = role["evidence"]["title"]
    if role["basis"] == "title_substring":
        keywords = role["candidates"][0]["keywords"]
        return f"Name '{title}' contains {', '.join(keywords)}."
    if role["basis"] == "fallback":
        return "No role keyword matched the name; this is a default label."
    return f"Derived from card kind '{role['evidence']['kind']}'."


def _raw_docstrings(source: str) -> dict[tuple[str, int], str]:
    """Keep original docstring values separate from normalized AST descriptions."""
    tree = ast.parse(source)
    result = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kind = "function"
        elif isinstance(node, ast.ClassDef):
            kind = "class"
        elif isinstance(node, ast.Module):
            kind = "module"
        else:
            continue
        description = ast.get_docstring(node, clean=False)
        if description is not None:
            result[(kind, getattr(node, "lineno", 1))] = description
    return result


def _classify_card(card: Mapping[str, Any], rules: Mapping[str, Any]) -> dict[str, Any]:
    """Explain display labels without treating name hints as behavioral evidence."""
    kind = _string(card.get("kind"), "card")
    title = _string(card.get("title"), "").lower()
    candidates = []
    if kind in rules["kindRoles"]:
        role, basis = rules["kindRoles"][kind], "card_kind"
    elif kind == "statement":
        role = rules["statementRoles"].get(title, rules["statementFallback"])
        basis = "statement_title"
    else:
        candidates = [
            {
                "value": rule["role"],
                "keywords": [word for word in rule["keywords"] if word in title],
            }
            for rule in rules["keywordRules"]
            if any(word in title for word in rule["keywords"])
        ]
        role = (
            candidates[0]["value"]
            if candidates
            else (
                rules["functionFallback"]
                if kind == "function"
                else rules["otherFallback"]
            )
        )
        basis = "title_substring" if candidates else "fallback"
    return {
        "method": "flat_view_role_phase_v1",
        "scope": "card_display",
        "targetId": _string(card.get("id"), "card"),
        "role": {
            "value": role,
            "status": "fallback" if basis == "fallback" else "heuristic",
            "basis": basis,
            "evidence": {"kind": kind, "title": _string(card.get("title"), "")},
            "candidates": candidates,
            "ambiguous": len(candidates) > 1,
        },
        "phase": {
            "value": rules["phaseByRole"][role],
            "status": "derived",
            "basis": "role_mapping",
            "dependsOn": "role",
        },
        "limitations": [
            "Display classification does not establish behavior, intent, or symbolic identity.",
            "Title matching uses ordered substrings; a rename may change the label.",
            "Phase inherits the limitations of the role classification.",
        ],
    }


def _module_name(card: Mapping[str, Any], path: str) -> str:
    qualified_name = _string(card.get("qualified_name"), "")
    if "." in qualified_name:
        return qualified_name.rsplit(".", 1)[0]
    if path:
        return Path(path).stem
    return "module"


def _display_path(path: str) -> str:
    if not path:
        return "uploaded.py"
    try:
        return str(Path(path).resolve().relative_to(_REPO_ROOT))
    except Exception:
        return path


def _filter_options(cards: list[dict[str, Any]]) -> dict[str, list[str]]:
    return {
        "kind": ["all", *_unique(card.get("kind") for card in cards)],
        "role": ["all", *_unique(card.get("role") for card in cards)],
        "phase": ["all", *_unique(card.get("phase") for card in cards)],
        "module": ["all", *_unique(card.get("module") for card in cards)],
    }


def _parse_request(input_data: Any) -> tuple[str, dict[str, Any]]:
    if not isinstance(input_data, dict):
        raise TypeError("input_data must be a dictionary")
    operation = input_data.get("operation")
    if not isinstance(operation, str) or not operation:
        raise ValueError("operation must be a non-empty string")
    if operation not in _OPERATIONS:
        raise ValueError(f"unknown operation: {operation}")
    params = input_data.get("params")
    if params is None:
        params = {
            key: value
            for key, value in input_data.items()
            if key not in {"operation", "params", "meta"}
        }
    if not isinstance(params, dict):
        raise TypeError("params must be a dictionary")
    if operation == "analyze_source" and "source" not in params:
        raise ValueError("analyze_source requires source")
    if operation == "analyze_file" and "path" not in params:
        raise ValueError("analyze_file requires path")
    if operation == "adapt_for_ui" and "semantic_cards" not in params:
        raise ValueError("adapt_for_ui requires semantic_cards")
    if operation == "attach_recognition" and (
        "analysis" not in params or "recognition" not in params
    ):
        raise ValueError("attach_recognition requires analysis and recognition")
    return operation, params


def _error_envelope(exc: Exception) -> dict[str, Any]:
    message = str(exc)
    return {
        "success": False,
        "message": message,
        "error": {
            "type": exc.__class__.__name__,
            "message": message,
        },
    }


def _exit_code(response: dict[str, Any]) -> int:
    if response.get("success") is True:
        return 0
    error = response.get("error") or {}
    if error.get("type") in {
        "TypeError",
        "ValueError",
        "FileNotFoundError",
        "SyntaxError",
        "IndentationError",
        "JSONDecodeError",
    }:
        return 2
    return 3


def _list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _string(value: Any, default: str) -> str:
    return value if isinstance(value, str) and value else default


def _int(value: Any, default: int) -> int:
    return value if isinstance(value, int) else default


def _unique(values: Any) -> list[str]:
    return sorted({value for value in values if isinstance(value, str) and value})


if __name__ == "__main__":
    main()
