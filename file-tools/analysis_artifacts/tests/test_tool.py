"""Exercise the storage contract in isolated temporary projects."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIR.parent))
from analysis_artifacts import tool, resolve_artifact  # noqa: E402
from semantic_cards.tool import cards_from_file  # noqa: E402
from code_symbol_index.tool import build_index, search_symbols  # noqa: E402


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "pkg-a" / "tool.py"
        self.source.parent.mkdir()
        self.source.write_text("def run(): pass\n")
        self.data = cards_from_file(self.source)
        self.id = "semantic_cards:pkg-a/tool.py"
        self.manifest = self.root / ".analysis/manifest.json"

    def save(self, **kwargs):
        return tool.save_artifact(
            self.root, self.data, source="pkg-a/tool.py", **kwargs
        )

    def check(self):
        return tool.check_artifact(self.root, self.id)

    def test_roundtrip_and_filters(self):
        result = self.save(
            parameters={"include_blocks": True}, producer="semantic_cards"
        )
        self.assertEqual(result["artifact_id"], self.id)
        self.assertEqual(
            result["path"], ".analysis/modules/pkg-a/tool.py/semantic_cards.json"
        )
        self.assertEqual(
            json.loads((self.root / result["path"]).read_text()), self.data
        )
        self.assertEqual(tool.load_artifact(self.root, self.id), self.data)
        self.assertEqual(
            self.check(),
            dict(exists=True, integrity="valid", freshness="fresh", reasons=[]),
        )
        tool.save_artifact(self.root, {"type": "call_graph"})
        rows = tool.list_artifacts(
            self.root, scope="module", type="semantic_cards", source="pkg-a/tool.py"
        )
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["parameters"]["include_blocks"])
        self.assertEqual(
            tool.list_artifacts(self.root, type="call_graph", scope="module"), []
        )
        self.assertEqual(
            tool.list_artifacts(self.root, scope="project")[0]["path"],
            ".analysis/graphs/call_graph.json",
        )

    def test_inline_and_reference(self):
        index = build_index(self.data)
        result = tool.save_artifact(self.root, index)
        self.assertEqual(result["path"], ".analysis/indexes/code_symbol_index.json")
        self.assertEqual(
            tool.check_artifact(self.root, result["artifact_id"])["freshness"],
            "unknown",
        )
        for value in [index, {"$ref": result["path"]}]:
            actual = resolve_artifact(
                value, project_root=self.root, expected_type="code_symbol_index"
            )
            self.assertEqual(search_symbols(actual, name="run")[0]["name"], "run")
        for value in [
            index,
            {"$ref": result["path"]},
            {"$ref": result["path"], "extra": 1},
            {"$ref": "pkg-a/tool.py"},
            {"$ref": "../x"},
            {"$ref": "https://example.com"},
        ]:
            with self.assertRaises(ValueError):
                resolve_artifact(
                    value, project_root=self.root, expected_type="semantic_cards"
                )

    def test_missing_and_read_only(self):
        self.assertFalse(self.check()["exists"])
        self.assertEqual(tool.list_artifacts(self.root), [])
        with self.assertRaises(LookupError):
            tool.load_artifact(self.root, self.id)
        self.assertFalse(self.manifest.parent.exists())

    def test_stale_and_corrupt(self):
        path = self.root / self.save()["path"]
        self.source.write_text("# changed")
        self.assertEqual(self.check()["freshness"], "stale")
        self.assertEqual(tool.load_artifact(self.root, self.id), self.data)
        path.write_text("{}")
        self.assertEqual(self.check()["integrity"], "invalid")
        self.assertEqual(len(tool.list_artifacts(self.root)), 1)
        with self.assertRaises(ValueError):
            tool.load_artifact(self.root, self.id)
        with self.assertRaises(ValueError):
            resolve_artifact(
                {"$ref": path.relative_to(self.root).as_posix()},
                project_root=self.root,
                expected_type="semantic_cards",
            )
        path.unlink()
        self.source.unlink()
        self.assertEqual(
            self.check()["reasons"], ["artifact_missing", "source_missing"]
        )

    def test_overwrite_and_source_guard(self):
        with self.assertRaises(ValueError):
            self.save(source_hash="bad")
        self.assertFalse(self.manifest.exists())
        self.save(source_hash=hashlib.sha256(self.source.read_bytes()).hexdigest())
        before = self.manifest.read_bytes()
        self.data["custom"] = "Türkçe"
        with self.assertRaises(FileExistsError):
            self.save()
        self.assertEqual(self.manifest.read_bytes(), before)
        self.assertEqual(self.save(overwrite=True)["status"], "updated")
        self.assertEqual(tool.load_artifact(self.root, self.id), self.data)

    def test_path_safety(self):
        for source in ["../tool.py", "/tmp/x", "a/./b", "a//b", "a\\b", ".analysis/x"]:
            with self.assertRaises(ValueError):
                tool.save_artifact(self.root, self.data, source)
        (self.root / ".analysis").symlink_to(
            self.source.parent, target_is_directory=True
        )
        with self.assertRaises(ValueError):
            self.save()
        self.assertFalse((self.source.parent / "manifest.json").exists())

    def test_manifest_tampering(self):
        self.save()
        doc = json.loads(self.manifest.read_text())
        doc["artifacts"][self.id]["path"] = "pkg-a/tool.py"
        self.manifest.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):
            self.save(overwrite=True)
        self.assertEqual(self.source.read_text(), "def run(): pass\n")

    def test_rollback(self):
        self.save()
        original = tool._replace

        def fail(path, data):
            if path == self.manifest:
                raise OSError("publication failed")
            original(path, data)

        with patch.object(tool, "_replace", fail), self.assertRaises(OSError):
            tool.save_artifact(
                self.root, {"type": "semantic_cards"}, "pkg-a/tool.py", overwrite=True
            )
        self.assertEqual(tool.load_artifact(self.root, self.id), self.data)

    def test_reserved_paths_and_writer_lock(self):
        self.manifest.parent.mkdir()
        lock = self.manifest.parent / ".write-lock"
        lock.mkdir()
        with self.assertRaises(FileExistsError):
            self.save()
        self.assertTrue(lock.exists())
        self.assertFalse(self.manifest.exists())
        lock.rmdir()
        target = self.root / ".analysis/modules/pkg-a/tool.py/semantic_cards.json"
        target.parent.mkdir(parents=True)
        target.write_text("unmanaged")
        with self.assertRaises(FileExistsError):
            self.save(overwrite=True)
        self.assertEqual(target.read_text(), "unmanaged")

    def test_ast_and_project_index_have_separate_slots(self):
        from semantic_ast.ast_parsing.ast_parser import parse_file

        tree = parse_file(self.source)
        saved = tool.save_artifact(self.root, tree, source="pkg-a/tool.py")
        self.assertEqual(
            saved["path"], ".analysis/cache/semantic_ast/pkg-a/tool.py/module.json"
        )
        self.assertEqual(tool.load_artifact(self.root, saved["artifact_id"]), tree)
        tool.save_artifact(self.root, build_index(self.data))
        self.assertEqual(len(tool.list_artifacts(self.root)), 2)

    def test_cli_examples(self):
        for op in [
            "save_artifact",
            "load_artifact",
            "check_artifact",
            "list_artifacts",
        ]:
            response = subprocess.run(
                [sys.executable, str(DIR / "tool.py")],
                input=(DIR / "examples" / (op + ".json")).read_text(),
                cwd=self.root,
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertTrue(json.loads(response.stdout)["success"])
        self.assertFalse(tool.run({"operation": "delete", "params": {}})["success"])
