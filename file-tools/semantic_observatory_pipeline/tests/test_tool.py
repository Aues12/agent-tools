import copy
import ast
import hashlib
import tempfile
import importlib.util
import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator


TOOL_PATH = Path(__file__).resolve().parents[1] / "tool.py"
spec = importlib.util.spec_from_file_location(
    "semantic_observatory_pipeline_tool", TOOL_PATH
)
tool = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(tool)


class SemanticObservatoryPipelineTests(unittest.TestCase):
    def test_optional_documentation_in_ui(self):
        source = (
            'def f(x: int):\n    """Count.\n\n    Args:\n        x: Units.\n    """'
        )
        plain = tool.analyze_source(source)
        self.assertNotIn("documentation", plain["ui"]["semanticCards"][1])
        response = tool.run(
            {
                "operation": "analyze_source",
                "params": {"source": source, "include_documentation": True},
            }
        )
        result = response["result"]
        card = result["ui"]["semanticCards"][1]
        detail = result["artifacts"]["semantic_cards"]["cards"][1]["detail"]
        self.assertEqual(card["documentation"], detail["documentation"])
        self.assertIn("Args:", card["sourceDescription"])
        self.assertEqual(card["summary"], "Count.")
        if importlib.util.find_spec("griffe"):
            self.assertEqual(card["documentation"]["parameters"][0]["type"], "int")
        else:
            self.assertIn("warnings", card["documentation"])

    def test_generated_cards_follow_the_shared_schema(self):
        schema_path = (
            TOOL_PATH.parents[2] / "schemas/observatory/observatory-card.schema.json"
        )
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft7Validator.check_schema(schema)
        validator = Draft7Validator(schema)
        analysis = tool.analyze_source(
            "def add(x):\n    return x + 1\n\ndef main():\n    return add(2)\n"
        )
        cards = analysis["ui"]["semanticCards"]
        function = next(
            card for card in cards if card["id"] == "function:<memory>::add"
        )
        self.assertIn("dfg", function)
        self.assertTrue(any(card["relations"] for card in cards))
        for card in cards:
            validator.validate(card)

    def test_custom_role_rules_change_display_labels(self):
        rules = json.loads(
            (TOOL_PATH.parent / "role-definition-rules.json").read_text()
        )
        rules["keywordRules"].insert(0, {"role": "Builder", "keywords": ["read"]})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "role-definition-rules.json"
            path.write_text(json.dumps(rules), encoding="utf-8")
            result = tool.analyze_source(
                "def read_value():\n    return 1\n", rules_path=path
            )
            card = next(
                c for c in result["ui"]["semanticCards"] if c["kind"] == "function"
            )
            self.assertEqual(card["role"], "Builder")
            self.assertEqual(card["phase"], "Manifestation")
            rules["phaseByRole"].pop("Builder")
            path.write_text(json.dumps(rules), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "every role requires a phase"):
                tool.analyze_source(
                    "def read_value():\n    return 1\n", rules_path=path
                )

    def test_attach_recognition_keeps_observations_and_source_description(self):
        source = '''def mystery(value):
    """Original source explanation.\n\n    Keep this line too.
    """
    return value * 2
'''
        analysis = tool.analyze_source(source, path="sample.py")
        before = copy.deepcopy(analysis)
        result = tool.attach_recognition(
            analysis,
            {
                "sourceHash": analysis["source"]["contentHash"],
                "functions": {
                    "function:sample.py::mystery": {
                        "role": "Transformer",
                        "description": "Doubles the supplied value.",
                        "basis": "The return expression multiplies value by two.",
                    }
                },
            },
        )
        self.assertEqual(analysis, before)
        card = next(c for c in result["ui"]["semanticCards"] if c["kind"] == "function")
        self.assertEqual(card["name"], "mystery")
        self.assertEqual(card["role"], "Transformer")
        self.assertIsNone(card["phase"])
        self.assertEqual(card["inferredDescription"], "Doubles the supplied value.")
        self.assertEqual(
            card["sourceDescription"],
            ast.get_docstring(ast.parse(source).body[0], clean=False),
        )
        self.assertEqual(
            card["recognition"]["basis"],
            "The return expression multiplies value by two.",
        )
        self.assertNotIn(
            "recognition", result["artifacts"]["semantic_cards"]["cards"][0]
        )
        self.assertEqual(
            result["recognition"]["functions"][card["id"]]["role"], "Transformer"
        )

    def test_attach_recognition_rejects_wrong_source_or_card(self):
        analysis = tool.analyze_source("def parse_value(value):\n    return value\n")
        before = copy.deepcopy(analysis)
        with self.assertRaisesRegex(ValueError, "sourceHash"):
            tool.attach_recognition(analysis, {"sourceHash": "wrong", "functions": {}})
        with self.assertRaisesRegex(ValueError, "unknown function card"):
            tool.attach_recognition(
                analysis,
                {
                    "sourceHash": analysis["source"]["contentHash"],
                    "functions": {
                        "missing": {
                            "role": "Parser",
                            "description": "Parses.",
                            "basis": "Code.",
                        }
                    },
                },
            )
        response = tool.run(
            {
                "operation": "attach_recognition",
                "params": {
                    "analysis": analysis,
                    "recognition": {
                        "sourceHash": analysis["source"]["contentHash"],
                        "functions": {
                            "function:<memory>::parse_value": {
                                "role": "Parser",
                                "description": "",
                                "basis": "Code.",
                            }
                        },
                    },
                },
            }
        )
        self.assertFalse(response["success"])
        self.assertEqual(analysis, before)

    def test_analyze_source_returns_artifacts_and_ui_cards(self):
        source = """\
def calculate_total(price, quantity):
    subtotal = price * quantity
    return subtotal
"""

        result = tool.analyze_source(source, path="sample.py")

        self.assertEqual(result["type"], "semantic_observatory_analysis")
        self.assertIn("semantic_ast", result["artifacts"])
        self.assertIn("semantic_cards", result["artifacts"])
        self.assertIn("data_flow_graph", result["artifacts"])
        self.assertIn("semantic_cpg", result["artifacts"])
        self.assertEqual(
            result["artifacts"]["semantic_cpg"]["type"],
            "semantic_code_property_graph",
        )
        self.assertGreater(result["stats"]["cpgNodes"], 0)
        self.assertGreater(result["stats"]["cpgEdges"], 0)
        cards = result["ui"]["semanticCards"]
        function_card = next(
            card
            for card in cards
            if card["id"] == "function:sample.py::calculate_total"
        )
        self.assertEqual(function_card["kind"], "function")
        self.assertEqual(function_card["phase"], "Transformation")
        self.assertIn("dfg", function_card)
        self.assertGreaterEqual(len(function_card["dfg"]["nodes"]), 3)
        self.assertNotIn("statement", {card["kind"] for card in cards})
        self.assertNotIn("block", {card["kind"] for card in cards})

    def test_ambiguous_names_preserve_candidates_and_existing_precedence(self):
        result = tool.analyze_source("def read_and_build():\n    return 1\n")
        card = next(c for c in result["ui"]["semanticCards"] if c["kind"] == "function")
        self.assertEqual(card["role"], "Parser")
        self.assertEqual(card["phase"], "Understanding")
        record = card["classification"]
        self.assertEqual(record["targetId"], card["id"])
        self.assertTrue(record["role"]["ambiguous"])
        self.assertEqual(
            record["role"]["candidates"],
            [
                {"value": "Parser", "keywords": ["read"]},
                {"value": "Builder", "keywords": ["build"]},
            ],
        )
        self.assertEqual(record["phase"]["dependsOn"], "role")
        self.assertEqual(record["phase"]["status"], "derived")

    def test_rename_changes_hint_without_claiming_behavioral_evidence(self):
        records = []
        for name in ("mystery", "parse_value"):
            result = tool.analyze_source(f"def {name}(value):\n    return value\n")
            card = next(
                c for c in result["ui"]["semanticCards"] if c["kind"] == "function"
            )
            records.append(card["classification"]["role"])
        self.assertEqual(records[0]["status"], "fallback")
        self.assertEqual(records[0]["candidates"], [])
        self.assertEqual(records[1]["status"], "heuristic")
        self.assertEqual(records[1]["basis"], "title_substring")
        self.assertEqual(records[1]["evidence"]["title"], "parse_value")

    def test_adaptation_preserves_input_and_explains_structural_labels(self):
        cards = {
            "type": "semantic_cards",
            "cards": [
                {"id": "module:read", "kind": "module", "title": "read"},
                {"id": "statement:import", "kind": "statement", "title": "import"},
                {"id": "statement:return", "kind": "statement", "title": "return"},
            ],
            "relations": [],
        }
        before = copy.deepcopy(cards)
        result = tool.adapt_for_ui(cards)
        self.assertEqual(cards, before)
        self.assertEqual(
            [c["role"] for c in result["semanticCards"]],
            ["Container", "Locator", "Statement"],
        )
        for card in result["semanticCards"]:
            record = card["classification"]
            self.assertEqual(record["role"]["value"], card["role"])
            self.assertEqual(record["phase"]["value"], card["phase"])
            self.assertFalse(record["role"]["ambiguous"])

    def test_source_fingerprint_tracks_content_not_display_path(self):
        source = "# ölçüm\ndef identity(value):\n    return value\n"
        first = tool.analyze_source(source, path="original.py", display_path="shown.py")
        second = tool.analyze_source(source, path="renamed.py")
        changed = tool.analyze_source(source + "# revision\n", path="original.py")
        self.assertEqual(
            first["source"]["contentHash"],
            hashlib.sha256(source.encode("utf-8")).hexdigest(),
        )
        self.assertEqual(first["source"]["hashBasis"], "sha256:utf8-decoded-source")
        self.assertEqual(
            first["source"]["contentHash"], second["source"]["contentHash"]
        )
        self.assertNotEqual(
            first["source"]["contentHash"], changed["source"]["contentHash"]
        )
        self.assertEqual(
            first,
            tool.analyze_source(source, path="original.py", display_path="shown.py"),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.py"
            path.write_text(source, encoding="utf-8")
            from_file = tool.analyze_file(path)
        self.assertEqual(
            first["source"]["contentHash"], from_file["source"]["contentHash"]
        )
        self.assertNotIn(
            "classification", first["artifacts"]["semantic_cards"]["cards"][0]
        )

    def test_file_fingerprint_uses_decoding_and_text_newline_normalization(self):
        source = "# café\ndef identity(value):\n    return value\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.py"
            path.write_bytes(source.replace("\n", "\r\n").encode("latin-1"))
            result = tool.analyze_file(path, encoding="latin-1")
        response = tool.run(
            {"operation": "analyze_source", "params": {"source": source}}
        )
        self.assertTrue(response["success"])
        self.assertEqual(
            result["source"]["contentHash"], response["result"]["source"]["contentHash"]
        )
        self.assertIn("classification", response["result"]["ui"]["semanticCards"][0])

    def test_run_returns_error_envelope_for_invalid_source(self):
        response = tool.run(
            {
                "operation": "analyze_source",
                "params": {"source": "def broken(", "path": "broken.py"},
            }
        )

        self.assertFalse(response["success"])
        self.assertIn(response["error"]["type"], {"SyntaxError", "IndentationError"})

    def test_pipeline_generation_omits_block_cards_by_default(self):
        source = """\
def choose(value):
    if value:
        return value
    return 0
"""

        result = tool.analyze_source(source, path="branching.py")

        kinds = {
            card["kind"] for card in result["artifacts"]["semantic_cards"]["cards"]
        }
        self.assertNotIn("statement", kinds)
        self.assertNotIn("block", kinds)
        self.assertEqual(
            {card["kind"] for card in result["ui"]["semanticCards"]},
            {"module", "function"},
        )

    def test_adapt_for_ui_allows_missing_dfg(self):
        semantic_cards = {
            "type": "semantic_cards",
            "cards": [
                {
                    "id": "module:sample",
                    "kind": "module",
                    "title": "sample",
                    "depth": 0,
                    "level": 1,
                    "qualified_name": "sample",
                    "trace": {"path": "sample.py", "line": 1, "end_line": 1},
                }
            ],
            "relations": [],
        }

        ui = tool.adapt_for_ui(semantic_cards)

        self.assertEqual(ui["semanticCards"][0]["module"], "sample")
        self.assertEqual(ui["filterOptions"]["kind"], ["all", "module"])
        self.assertEqual(ui["semanticCards"][0]["relations"], [])

    def test_adapt_for_ui_matches_dfg_by_name_and_line_when_modules_differ(self):
        semantic_cards = {
            "type": "semantic_cards",
            "cards": [
                {
                    "id": "function:nested.sample.add",
                    "kind": "function",
                    "title": "add",
                    "depth": 1,
                    "level": 1,
                    "qualified_name": "nested.sample.add",
                    "trace": {
                        "path": "/tmp/nested/sample.py",
                        "line": 2,
                        "end_line": 4,
                    },
                }
            ],
            "relations": [],
        }
        dfg = {
            "type": "data_flow_graph",
            "functions": [
                {
                    "id": "function:sample.add",
                    "name": "add",
                    "qualified_name": "sample.add",
                    "line": 2,
                    "nodes": [],
                    "edges": [],
                }
            ],
        }

        ui = tool.adapt_for_ui(semantic_cards, dfg)

        self.assertIn("dfg", ui["semanticCards"][0])
        self.assertEqual(ui["stats"]["dfgFunctions"], 1)


if __name__ == "__main__":
    unittest.main()
