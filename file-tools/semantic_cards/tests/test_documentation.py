"""Check optional Google docstring enrichment across all card builders."""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL_DIR))
import tool  # noqa: E402

SOURCE = '''"""Inventory module."""
raise RuntimeError("never execute this")

class Stock:
    """Stock record.

    Attributes:
        count (int): Current quantity.
    """

    def total(self, items: list[int]) -> int | None:
        """Count items.

        Ignore empty batches.

        Args:
            items (str): Batch sizes.

        Returns:
            Total quantity.

        Raises:
            ValueError: Invalid size.
        """

def empty(): pass
'''


class DocumentationTests(unittest.TestCase):
    def test_optional_dependency(self):
        with patch.dict(sys.modules, {"griffe": None}):
            plain = tool.cards_from_source(SOURCE)
            result = tool.cards_from_source(SOURCE, include_documentation=True)
        self.assertEqual(plain["relations"], result["relations"])
        for card in result["cards"]:
            if card.get("detail", {}).get("docstring"):
                self.assertIn(
                    "Griffe unavailable",
                    card["detail"].pop("documentation")["warnings"][0],
                )
        self.assertEqual(result, plain)

    def test_reject_non_boolean(self):
        response = tool.run(
            {
                "operation": "cards_from_source",
                "params": {"source": SOURCE, "include_documentation": "false"},
            }
        )
        self.assertFalse(response["success"])

    @unittest.skipUnless(importlib.util.find_spec("griffe"), "requires analysis extra")
    def test_all_inputs_and_types(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.py"
            path.write_text(SOURCE, encoding="utf-8")
            tree = tool._semantic_ast.parse_source(SOURCE, path=str(path))
            outputs = []
            for op, params in [
                ("cards_from_file", {"path": str(path)}),
                ("cards_from_source", {"path": str(path), "source": SOURCE}),
                ("build_cards", {"tree": tree}),
            ]:
                response = tool.run(
                    {
                        "operation": op,
                        "params": dict(params, include_documentation=True),
                    }
                )
                self.assertTrue(response["success"], response)
                outputs.append(json.loads(json.dumps(response["result"])))
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[1], outputs[2])
        cards = {c["title"]: c for c in outputs[0]["cards"]}
        self.assertEqual(
            outputs[0]["cards"][0]["surface"]["summary"], "Inventory module."
        )
        self.assertNotIn("documentation", cards["empty"].get("detail", {}))
        self.assertEqual(
            cards["Stock"]["detail"]["documentation"]["attributes"][0]["name"], "count"
        )
        card = cards["total"]
        self.assertEqual(card["surface"]["summary"], "Count items.")
        self.assertIn("Args:", card["detail"]["docstring"])
        doc = card["detail"]["documentation"]
        view = tool.card_view(outputs[0], card["id"])
        self.assertEqual(view["summary"], "Count items.")
        self.assertEqual(view["documentation"], doc)
        self.assertEqual(doc["description"], "Ignore empty batches.")
        self.assertEqual(
            doc["parameters"],
            [
                {
                    "name": "items",
                    "type": "list[int]",
                    "documented_type": "str",
                    "description": "Batch sizes.",
                }
            ],
        )
        self.assertEqual(doc["return_type"], "int | None")
        self.assertEqual(doc["returns"][0]["description"], "Total quantity.")
        self.assertEqual(doc["raises"][0]["documented_type"], "ValueError")

    @unittest.skipUnless(importlib.util.find_spec("griffe"), "requires analysis extra")
    def test_malformed_and_parser_error(self):
        source = 'def f(x):\n    """Bad.\n\n    Args:\n        missing colon\n    """'
        card = tool.cards_from_source(source, include_documentation=True)["cards"][1]
        self.assertIn("missing colon", card["detail"]["docstring"])
        with patch("griffe.parse_google", side_effect=ValueError):
            card = tool.cards_from_source(source, include_documentation=True)["cards"][
                1
            ]
        self.assertEqual(card["detail"]["args"], ["x"])
        self.assertIn("ValueError", card["detail"]["documentation"]["warnings"][0])
