#!/usr/bin/env python3
"""Targeted regression checks for the non-approving T084 library audit."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
SPEC = importlib.util.spec_from_file_location("qa", ROOT / "tools/t084_ldraw_library_qa.py")
assert SPEC and SPEC.loader
qa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(qa)


class LibraryQA(unittest.TestCase):
    def test_triangle_signals_and_bfc(self):
        data = b"""0 Test
0 BFC CERTIFY CCW
3 16 0 0 0 10 0 0 0 10 0
3 16 0 0 0 10 0 0 0 10 0
3 16 0 0 0 0 10 0 10 0 0
3 16 0 0 0 0 0 0 0 0 0
"""
        row = qa.parse_file(data)
        self.assertEqual(row["bfc"], "CCW")
        self.assertEqual(row["direct_triangles"], 4)
        self.assertEqual(row["direct_degenerate"], 1)
        self.assertEqual(row["direct_duplicate"], 2)
        self.assertEqual(row["direct_opposite_winding_overlap"], 1)

    def test_shared_edge_winding_but_not_open_edge(self):
        consistent = qa.parse_file(b"0 face\n3 16 0 0 0 1 0 0 0 1 0\n3 16 1 0 0 1 1 0 0 1 0\n")
        self.assertEqual(consistent["direct_inconsistent_winding_edges"], 0)
        self.assertEqual(consistent["direct_nonmanifold_edges"], 0)
        reversed_face = qa.parse_file(b"0 face\n3 16 0 0 0 1 0 0 0 1 0\n3 16 0 1 0 1 1 0 1 0 0\n")
        self.assertEqual(reversed_face["direct_inconsistent_winding_edges"], 1)

    def test_recursive_dependency_and_hash_invalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for file, data in {
                "parts/a.dat": "0 Root\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 s\\b.dat\n",
                "parts/s/b.dat": "0 Child\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 48\\c.dat\n",
                "p/48/c.dat": "0 Primitive\n0 BFC CERTIFY CCW\n3 16 0 0 0 1 0 0 0 1 0\n",
            }.items():
                path = root / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(data)
            lib = qa.Library(root, studio=False)
            graph, lost = qa.closure(lib, {"parts/a.dat"}, {})
            self.assertEqual(set(graph), {"parts/a.dat", "parts/s/b.dat", "p/48/c.dat"})
            self.assertFalse(lost)
            before, cycles = qa.graph_fingerprints(graph, lost)
            self.assertFalse(cycles)
            (root / "p/48/c.dat").write_text("0 Primitive revised\n3 16 0 0 0 2 0 0 0 2 0\n")
            lib2 = qa.Library(root, studio=False)
            after_graph, after_lost = qa.closure(lib2, {"parts/a.dat"}, {})
            after, _ = qa.graph_fingerprints(after_graph, after_lost)
            self.assertNotEqual(before["p/48/c.dat"], after["p/48/c.dat"])
            self.assertNotEqual(before["parts/s/b.dat"], after["parts/s/b.dat"])
            self.assertNotEqual(before["parts/a.dat"], after["parts/a.dat"])

    def test_missing_dependency_blocks_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "parts").mkdir()
            (root / "p").mkdir()
            (root / "parts/a.dat").write_text("0 Root\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 missing.dat\n")
            lib = qa.Library(root, studio=False)
            graph, missing = qa.closure(lib, {"parts/a.dat"}, {})
            self.assertEqual(missing, {"missing.dat": ["parts/a.dat"]})
            self.assertEqual(qa.status_for_file("parts/a.dat", graph["parts/a.dat"], None, missing, set())[0], "BLOCKED")

    def test_transitive_block_and_review_reach_root(self):
        graph = {"parts/a.dat": {"dependencies": ["parts/s/b.dat"]},
                 "parts/s/b.dat": {"dependencies": ["p/c.dat"]},
                 "p/c.dat": {"dependencies": []}}
        direct = {"parts/a.dat": "PASS", "parts/s/b.dat": "PASS", "p/c.dat": "BLOCKED"}
        self.assertEqual(qa.propagate_statuses(graph, direct)["parts/a.dat"], "BLOCKED")
        direct["p/c.dat"] = "REVIEW_REQUIRED"
        self.assertEqual(qa.propagate_statuses(graph, direct)["parts/a.dat"], "REVIEW_REQUIRED")

    def test_removed_pin_restores_installed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed, official = root / "installed", root / "official"
            for directory, content in ((installed, "0 old\n"), (official, "0 new\n")):
                (directory / "parts").mkdir(parents=True)
                (directory / "p").mkdir()
                (directory / "parts/a.dat").write_text(content)
                (directory / "LDConfig.ldr").write_text("0 config\n")
            old_lib, new_lib = qa.Library(installed, studio=False), qa.Library(official, studio=False)
            lock = {"official_source": "test", "verified_overrides": [{"file": "parts/a.dat",
                     "sha256": qa.sha_file(official / "parts/a.dat"), "revision": "test",
                     "reason": "fixture", "evidence": "fixture"}]}
            qa.overlay(old_lib, new_lib, lock, root / "output")
            target = root / "output/overlay/parts/a.dat"
            self.assertEqual(target.read_text(), "0 new\n")
            self.assertFalse(target.is_symlink())
            qa.overlay(old_lib, new_lib, {"official_source": "test", "verified_overrides": []}, root / "output")
            self.assertTrue(target.is_symlink())
            self.assertEqual(target.read_text(), "0 old\n")

    def test_diagnostic_root_stages_only_missing_files_and_preserves_independent_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed, official = root / "installed", root / "official"
            for directory in (installed, official):
                (directory / "parts").mkdir(parents=True)
                (directory / "p").mkdir()
                (directory / "LDConfig.ldr").write_text("0 config\n")
                (directory / "parts/independent.dat").write_text("0 Independent\n3 16 0 0 0 1 0 0 0 1 0\n")
            (installed / "p/shared.dat").write_text("0 Installed primitive\n3 16 0 0 0 1 0 0 0 1 0\n")
            (official / "p/shared.dat").write_text("0 New official primitive\n3 16 0 0 0 2 0 0 0 2 0\n")
            (official / "parts/missing.dat").write_text("0 Missing root\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 shared.dat\n")
            old_lib, new_lib = qa.Library(installed, False), qa.Library(official, False)
            lock = {"official_source": "fixture", "verified_overrides": [],
                    "diagnostic_official_roots": [{"file": "parts/missing.dat",
                        "sha256": qa.sha_file(official / "parts/missing.dat")} ]}
            pin = qa.overlay(old_lib, new_lib, lock, root / "output")
            self.assertEqual(len(pin["diagnostic_applied"]), 1)
            self.assertEqual(pin["official_vs_installed_dependency_revisions"], ["p/shared.dat"])
            effective = qa.Library(Path(pin["path"]), False)
            graph, absent = qa.closure(effective, {"parts/missing.dat", "parts/independent.dat"}, {})
            self.assertFalse(absent)
            self.assertEqual(effective.files["p/shared.dat"].read_bytes(), (installed / "p/shared.dat").read_bytes())
            before, _ = qa.graph_fingerprints(qa.closure(old_lib, {"parts/independent.dat"}, {})[0], {})
            after, _ = qa.graph_fingerprints(graph, {})
            self.assertEqual(before["parts/independent.dat"], after["parts/independent.dat"])
            self.assertFalse((Path(pin["path"]) / "parts/independent.dat").is_file() and
                             not (Path(pin["path"]) / "parts/independent.dat").is_symlink())

    def test_missing_colour_adds_only_pinned_official_definition(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed, official = root / "installed", root / "official"
            for directory in (installed, official):
                (directory / "parts").mkdir(parents=True)
                (directory / "p").mkdir()
            old = "0 !COLOUR Black CODE 0 VALUE #000000 EDGE #333333\n"
            new = "0 !COLOUR Reddish_Gold CODE 189 VALUE #AC8247 EDGE #333333\n"
            (installed / "LDConfig.ldr").write_text(old)
            (official / "LDConfig.ldr").write_text(old + new)
            lock = {"official_source": "fixture", "verified_overrides": [],
                    "diagnostic_missing_colours": [{"code": "189", "name": "Reddish_Gold",
                        "official_config_sha256": qa.sha_file(official / "LDConfig.ldr"),
                        "reason": "fixture"}]}
            pin = qa.overlay(qa.Library(installed, False), qa.Library(official, False),
                             lock, root / "output")
            self.assertEqual((root / "output/overlay/LDConfig.ldr").read_text(), old + "\n" + new)
            self.assertEqual(pin["diagnostic_colours"][0]["code"], "189")
            self.assertEqual((installed / "LDConfig.ldr").read_text(), old)


if __name__ == "__main__":
    unittest.main()
