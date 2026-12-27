from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL_DIR))

from tool import build_cards, cards_from_file, cards_from_source, run  # noqa: E402


SOURCE = """
import json


def helper():
    return 1


class Worker(BaseWorker):
    def run(self):
        if helper():
            return helper()
        return 0
"""


class SemanticCardsToolTests(unittest.TestCase):
    def test_cards_from_source_builds_path_ids_and_trace(self) -> None:
        result = cards_from_source(SOURCE, path="file-tools/sample.py")
        ids = {card["id"] for card in result["cards"]}

        self.assertIn("module:file-tools/sample.py", ids)
        self.assertIn("function:file-tools/sample.py::helper", ids)
        self.assertIn("class:file-tools/sample.py::Worker", ids)
        self.assertIn("function:file-tools/sample.py::Worker.run", ids)
        self.assertTrue(all(":file-tools/sample.py" in key for key in ids))

        helper = self._card(result, "function:file-tools/sample.py::helper")
        self.assertEqual(helper["qualified_name"], "sample.helper")
        self.assertTrue(helper["trace"]["path"].endswith("file-tools/sample.py"))
        self.assertEqual(helper["trace"]["line"], 5)
        self.assertEqual(helper["depth"], 1)
        self.assertEqual(helper["level"], 1)

    def test_build_cards_preserves_containment_and_relations(self) -> None:
        result = cards_from_source(SOURCE, path="file-tools/sample.py")
        module = self._card(result, "module:file-tools/sample.py")
        worker = self._card(result, "class:file-tools/sample.py::Worker")
        run_card = self._card(result, "function:file-tools/sample.py::Worker.run")

        self.assertIn("class:file-tools/sample.py::Worker", module["children"])
        self.assertIn("function:file-tools/sample.py::Worker.run", worker["children"])
        self.assertEqual(run_card["parent_id"], "class:file-tools/sample.py::Worker")
        self.assertEqual(module["depth"], 0)
        self.assertEqual(module["level"], 2)
        self.assertEqual(worker["depth"], 1)
        self.assertEqual(worker["level"], 2)
        self.assertEqual(run_card["depth"], 2)
        self.assertEqual(run_card["level"], 2)

        relations = result["relations"]
        self.assertTrue(
            any(
                relation["kind"] == "imports" and relation["target"] == "json"
                for relation in relations
            )
        )
        self.assertTrue(
            any(
                relation["kind"] == "inherits" and relation["target"] == "BaseWorker"
                for relation in relations
            )
        )
        self.assertTrue(
            any(
                relation["kind"] == "calls"
                and relation["source_id"] == "function:file-tools/sample.py::Worker.run"
                and relation["target_id"] == "function:file-tools/sample.py::helper"
                for relation in relations
            )
        )

    def test_statement_cards_can_be_disabled(self) -> None:
        result = cards_from_source(
            SOURCE,
            path="file-tools/sample.py",
            include_statements=False,
        )

        self.assertFalse(any(card["kind"] == "statement" for card in result["cards"]))
        self.assertTrue(any(card["kind"] == "block" for card in result["cards"]))

    def test_block_cards_can_be_disabled(self) -> None:
        result = cards_from_source(
            SOURCE,
            path="file-tools/sample.py",
            include_statements=False,
            include_blocks=False,
        )

        kinds = {card["kind"] for card in result["cards"]}
        self.assertNotIn("statement", kinds)
        self.assertNotIn("block", kinds)
        self.assertIn(
            "function:file-tools/sample.py::Worker.run",
            {card["id"] for card in result["cards"]},
        )

    def test_cards_from_file_reads_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.py"
            path.write_text("def main():\n    return 1\n", encoding="utf-8")

            result = cards_from_file(path)

            self.assertIn(
                f"function:{path.resolve().as_uri().removeprefix('file://')}::main",
                {card["id"] for card in result["cards"]},
            )

    def test_build_cards_rejects_non_module_tree(self) -> None:
        response = run(
            {
                "operation": "build_cards",
                "params": {"tree": {"type": "function"}},
            }
        )

        self.assertFalse(response["success"])
        self.assertEqual(response["error"]["type"], "ValueError")

    def test_entrypoint_reads_stdin_json(self) -> None:
        payload = {
            "operation": "cards_from_source",
            "params": {
                "source": "def main():\n    return 1\n",
                "path": "file-tools/sample.py",
            },
        }

        completed = subprocess.run(
            [sys.executable, str(TOOL_DIR / "semantic_cards.py")],
            input=json.dumps(payload).encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr.decode("utf-8"))
        response = json.loads(completed.stdout.decode("utf-8"))
        self.assertTrue(response["success"])
        self.assertIn(
            "function:file-tools/sample.py::main",
            {card["id"] for card in response["result"]["cards"]},
        )

    def test_build_cards_from_minimal_tree(self) -> None:
        result = build_cards(
            {
                "type": "module",
                "language": "python",
                "path": "example.py",
                "line": 1,
                "end_line": 1,
                "body": [],
            }
        )

        self.assertEqual(result["root_ids"], ["module:example.py"])
        self.assertEqual(result["stats"]["cards"], 1)
        module = self._card(result, "module:example.py")
        self.assertEqual(module["depth"], 0)
        self.assertEqual(module["level"], 1)

    def test_function_levels_come_from_call_graph(self) -> None:
        result = cards_from_source(
            """
def main():
    return build()


def build():
    return parse()


def parse():
    return 1
""",
            path="pipeline.py",
        )

        self.assertEqual(self._card(result, "function:pipeline.py::parse")["level"], 1)
        self.assertEqual(self._card(result, "function:pipeline.py::build")["level"], 2)
        self.assertEqual(self._card(result, "function:pipeline.py::main")["level"], 3)

    def test_run_summary_view_operation(self) -> None:
        cards = cards_from_source(
            "def main():\n    return 1\n",
            path="sample.py",
        )

        response = run(
            {
                "operation": "summary_view",
                "params": {"cards": cards},
            }
        )

        self.assertTrue(response["success"])
        self.assertEqual(response["meta"]["operation"], "summary_view")
        self.assertEqual(response["result"]["type"], "semantic_summary_view")

    def test_path_identity_across_modules(self):
        paths = [
            "pkg-a/tool.py",
            "pkg_a/tool.py",
            "pkg/a.py",
            "pkg.a.py",
            "pkg.py",
            "pkg/__init__.py",
            "file-tools/pkg.py",
            "a::b.py",
            "a%3A%3Ab.py",
        ]
        ids = set()
        for path in paths:
            cards = cards_from_source(SOURCE, path=path)
            self.assertEqual(cards["id_version"], 2)
            current = {c["id"] for c in cards["cards"]}
            self.assertTrue(ids.isdisjoint(current))
            ids.update(current)
            for relation in cards["relations"]:
                self.assertIn(relation["source_id"], current)
                if "target_id" in relation:
                    self.assertIn(relation["target_id"], current)
        self.assertIn("function:pkg-a/tool.py::Worker.run", ids)
        self.assertIn("function:pkg_a/tool.py::Worker.run", ids)

    def test_external_files_and_line_shifts(self):
        with tempfile.TemporaryDirectory() as folder:
            roots = []
            for name in ("a", "b"):
                path = Path(folder) / name / "tool.py"
                path.parent.mkdir()
                path.write_text(SOURCE, encoding="utf-8")
                cards = cards_from_file(
                    path, include_statements=False, include_blocks=False
                )
                shifted = cards_from_source(
                    "\n" + SOURCE,
                    path=str(path),
                    include_statements=False,
                    include_blocks=False,
                )
                self.assertEqual(
                    [c["id"] for c in cards["cards"]],
                    [c["id"] for c in shifted["cards"]],
                )
                roots.append(cards["root_ids"])
            self.assertNotEqual(*roots)

    def test_duplicate_view_id_is_rejected(self):
        cards = cards_from_source(SOURCE)
        cards["cards"].append(cards["cards"][0])
        response = run({"operation": "tree_view", "params": {"cards": cards}})
        self.assertFalse(response["success"])
        self.assertIn("duplicate card id", str(response))

    def _card(self, result: dict[str, object], card_id: str) -> dict[str, object]:
        cards = result["cards"]
        assert isinstance(cards, list)
        for card in cards:
            if isinstance(card, dict) and card.get("id") == card_id:
                return card
        self.fail(f"card not found: {card_id}")


if __name__ == "__main__":
    unittest.main()
