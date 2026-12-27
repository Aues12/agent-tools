"""Exercise the index with actual Semantic Cards results and the CLI."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL.parent))
from code_symbol_index.tool import build_index, find_symbol, search_symbols, run  # noqa: E402
from semantic_cards.tool import cards_from_file, cards_from_source  # noqa: E402

SOURCE = """class Worker:
    def run(self):
        '''Details stay on the card.'''
        def nested(): pass
        return nested()

if True:
    def run(): pass
"""


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.cards = [
            cards_from_source(SOURCE, path=p)
            for p in ["pkg-a/tool.py", "pkg_a/tool.py"]
        ]
        self.index = build_index(self.cards)
        self.module = "module:pkg-a/tool.py"
        self.worker = "class:pkg-a/tool.py::Worker"
        self.method = "function:pkg-a/tool.py::Worker.run"

    def test_order_and_projection(self):
        before = copy.deepcopy(self.cards)
        self.assertEqual(
            json.dumps(self.index), json.dumps(build_index(self.cards[::-1]))
        )
        self.assertEqual(before, self.cards)
        record = find_symbol(self.index, self.method)
        self.assertEqual(
            set(record), {"id", "name", "kind", "qualified_name", "parent_id", "source"}
        )
        self.assertEqual(record["parent_id"], self.worker)
        self.assertEqual(record["source"]["line"], 2)
        self.assertEqual(record["source"]["end_line"], 5)
        self.assertEqual(len(search_symbols(self.index)), 10)
        self.assertEqual(len(search_symbols(self.index, kind="module")), 2)

    def test_scopes(self):
        self.assertEqual(
            len(search_symbols(self.index, name="run", kind="function")), 4
        )
        self.assertEqual(search_symbols(self.index, name="Run"), [])
        self.assertEqual(len(search_symbols(self.index, parent_id=self.module)), 2)
        self.assertEqual(len(search_symbols(self.index, scope=self.module)), 4)
        self.assertEqual(len(search_symbols(self.index, scope=self.worker)), 2)
        self.assertEqual(
            [
                r["name"]
                for r in search_symbols(
                    self.index, scope=self.module, parent_id=self.method
                )
            ],
            ["nested"],
        )
        self.assertEqual(search_symbols(self.index, scope=self.method, name="run"), [])

    def test_reject_invalid_artifacts(self):
        for invalid in [
            [],
            {},
            self.cards * 2,
            cards_from_source(SOURCE),
            dict(self.cards[0], id_version=1),
        ]:
            with self.assertRaises(ValueError):
                build_index(invalid)
        for change in [
            {"parent_id": "missing"},
            {"parent_id": self.method},
            {"trace": {"path": "x", "line": 0, "end_line": 1}},
        ]:
            artifact = copy.deepcopy(self.cards[0])
            artifact["cards"][1].update(change)
            with self.assertRaises(ValueError):
                build_index(artifact)

    def test_query_errors(self):
        for params in [
            {"scope": "missing"},
            {"kind": "statement"},
            {"name": 1},
            {"parent_id": "unknown"},
            {"typo": "run"},
            {"index": {}},
        ]:
            self.assertFalse(
                run(
                    {
                        "operation": "search_symbols",
                        "params": {"index": self.index, **params},
                    }
                )["success"]
            )
        with self.assertRaises(LookupError):
            find_symbol(self.index, "unknown")

    def test_real_tools(self):
        paths = [
            TOOL.parent / name / "tool.py"
            for name in ("semantic_cards", "semantic_observatory_pipeline")
        ]
        index = build_index(
            [cards_from_file(path, include_statements=False) for path in paths]
        )
        hits = search_symbols(index, name="run", kind="function")
        self.assertEqual({r["source"]["path"] for r in hits}, set(map(str, paths)))

    def test_cli_round_trip(self):
        def request(op, **params):
            result = subprocess.run(
                [sys.executable, str(TOOL / "tool.py")],
                input=json.dumps({"operation": op, "params": params}),
                text=True,
                capture_output=True,
                check=True,
            )
            return json.loads(result.stdout)["result"]

        index = request("build_index", cards=self.cards[0])
        (match,) = request("search_symbols", index=index, parent_id=self.worker)
        self.assertEqual(request("find_symbol", index=index, id=self.method), match)

    def test_examples(self):
        for path in (TOOL / "examples").glob("*.json"):
            self.assertTrue(run(json.loads(path.read_text()))["success"], path)
