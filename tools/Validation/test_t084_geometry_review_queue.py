#!/usr/bin/env python3
"""Closure-deduplicated review queue and proof-bound capture cache."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from t084_geometry_review_queue import candidates, capture_valid, sha


def row(placements):
    return {"installed": {"revision": "old", "bfc": "CCW", "direct_degenerate": 0,
                           "direct_duplicate": 0, "direct_nonmanifold_edges": 0},
            "official": {"revision": "new"}, "used_by_source_parts": placements,
            "geometry_equivalent_to_official": False,
            "installed_geometry_closure_sha256": "a" * 64,
            "official_geometry_closure_sha256": "b" * 64,
            "revision_delta": {"triangle_count": 51, "direct_bounds_max_delta_ldu": 2},
            "reasons": [], "geometry_status": "REVIEW_REQUIRED"}


class ReviewQueueTests(unittest.TestCase):
    def test_one_geometry_case_across_multiple_models(self):
        a = row(["4910:part:1", "4970:part:2"])
        b = row(["7646:part:3"])
        items = candidates({"files": {"parts/one.dat": a, "parts/two.dat": b}})
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["source_placements"], 3)
        self.assertEqual(items[0]["affected_models"], ["4910", "4970", "7646"])
        self.assertIn("direct_triangle_delta_gt_50", items[0]["risk_signals"])

    def test_cache_rejects_changed_closure_or_capture(self):
        case = candidates({"files": {"parts/one.dat": row(["4910:part:1"])}})[0]
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "reports").mkdir()
            (root / "captures").mkdir()
            files = [root / "reports/one.json"] + [root / "captures" / f"one-{angle}.png"
                    for angle in ("front", "oblique", "back")]
            for path in files:
                path.write_bytes(b"evidence")
            key = "a" * 64 + ":" + "b" * 64
            cache = {key: {"file": "parts/one.dat", "file_hashes": {p.name: sha(p) for p in files}}}
            self.assertTrue(capture_valid(case, root, cache))
            files[1].write_bytes(b"changed")
            self.assertFalse(capture_valid(case, root, cache))
            case["official_geometry_closure_sha256"] = "c" * 64
            self.assertFalse(capture_valid(case, root, cache))

    def test_static_signal_without_revision_difference_still_queued(self):
        source = row(["7310:part:3"])
        source["geometry_equivalent_to_official"] = True
        source["installed"]["direct_nonmanifold_edges"] = 1
        cases = candidates({"files": {"parts/open.dat": source}})
        self.assertEqual(len(cases), 1)
        self.assertFalse(cases[0]["comparison_possible"])
        self.assertIn("nonmanifold_edges_review", cases[0]["risk_signals"])


if __name__ == "__main__":
    unittest.main()
