#!/usr/bin/env python3
"""Rank unique LDraw revision risks; cache visual evidence by geometry closure."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


VIEWS = ("front", "oblique", "back")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def candidates(catalog: dict) -> list[dict]:
    cases: dict[tuple[str, str], dict] = {}
    for name, row in catalog["files"].items():
        if not (name.startswith("parts/") and name.count("/") == 1
                and row.get("installed") and row.get("used_by_source_parts")):
            continue
        comparison_possible = bool(row.get("official") and not row.get("geometry_equivalent_to_official"))
        delta = row.get("revision_delta") or {}
        bounds = delta.get("direct_bounds_max_delta_ldu") or 0
        tris = abs(delta.get("triangle_count") or 0)
        reasons = row.get("reasons") or []
        signals = []
        if row.get("geometry_status") == "BLOCKED":
            signals.append("installed_blocked")
        if bounds > 1:
            signals.append("direct_bounds_delta_gt_1_ldu")
        if tris > 50:
            signals.append("direct_triangle_delta_gt_50")
        if "direct_inconsistent_winding_edges" in reasons:
            signals.append("winding_inconsistency")
        if row["installed"].get("bfc") == "UNCERTIFIED":
            signals.append("bfc_uncertified")
        if row["installed"].get("direct_degenerate"):
            signals.append("degenerate_triangles")
        if row["installed"].get("direct_duplicate"):
            signals.append("duplicate_triangles")
        if row["installed"].get("direct_nonmanifold_edges"):
            signals.append("nonmanifold_edges_review")
        if row.get("overlay_invalidates_prior_result"):
            signals.append("verified_overlay_changed_closure")
        if not comparison_possible and not signals:
            continue
        key = (row["installed_geometry_closure_sha256"],
               row.get("official_geometry_closure_sha256") or "NO_OFFICIAL")
        placements = row["used_by_source_parts"]
        score = (1000 * ("installed_blocked" in signals)
                 + 250 * ("winding_inconsistency" in signals)
                 + 200 * ("bfc_uncertified" in signals)
                 + 150 * ("degenerate_triangles" in signals)
                 + 80 * ("duplicate_triangles" in signals)
                 + 60 * ("nonmanifold_edges_review" in signals)
                 + min(300, bounds * 5) + min(250, tris)
                 + min(200, len(placements)))
        entry = {"file": name, "installed_geometry_closure_sha256": key[0],
                 "official_geometry_closure_sha256": key[1],
                 "source_placements": len(placements),
                 "affected_models": sorted({p.split(":")[0] for p in placements}),
                 "risk_signals": signals, "risk_score": round(score, 2),
                 "direct_bounds_max_delta_ldu": bounds,
                 "direct_triangle_delta": delta.get("triangle_count"),
                 "installed_revision": row["installed"].get("revision"),
                 "official_revision": row["official"].get("revision") if row.get("official") else None,
                 "comparison_possible": comparison_possible,
                 "status": "REVIEW_REQUIRED",
                 "interpretation": "Difference is a review candidate, not a proven defect."}
        if key not in cases:
            cases[key] = entry
        else:
            previous = cases[key]
            winner = entry if score > previous["risk_score"] else previous
            winner["affected_models"] = sorted(set(previous["affected_models"])
                                               | set(entry["affected_models"]))
            winner["source_placements"] = previous["source_placements"] + len(placements)
            cases[key] = winner
    return sorted(cases.values(), key=lambda e: (-e["risk_score"], e["file"]))


def capture_valid(case: dict, viewer: Path, old_cache: dict) -> bool:
    name = case["file"].split("/")[-1].removesuffix(".dat")
    key = case["installed_geometry_closure_sha256"] + ":" + case["official_geometry_closure_sha256"]
    previous = old_cache.get(key)
    if not previous or previous.get("file") != case["file"]:
        return False
    report = viewer / "reports" / (name + ".json")
    files = [report] + [viewer / "captures" / f"{name}-{angle}.png" for angle in VIEWS]
    if not all(p.is_file() for p in files):
        return False
    return all(sha(p) == previous["file_hashes"].get(p.name) for p in files)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--viewer", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--finalize", action="store_true")
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text())
    cases = candidates(catalog)
    cache_path = args.output.with_name("geometry-review-cache.json")
    old_cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    suspicious = [c for c in cases if c["comparison_possible"] and c["risk_signals"]]
    pending = [c for c in suspicious if not capture_valid(c, args.viewer, old_cache)]
    if args.finalize:
        new_cache = dict(old_cache)
        for case in suspicious:
            name = case["file"].split("/")[-1].removesuffix(".dat")
            report = args.viewer / "reports" / (name + ".json")
            files = [report] + [args.viewer / "captures" / f"{name}-{angle}.png" for angle in VIEWS]
            if not all(p.is_file() for p in files):
                continue
            data = json.loads(report.read_text())
            results = data.get("results", [])
            known_missing_installed = ("installed_blocked" in case["risk_signals"]
                                       and len(results) == 2 and results[0].get("error")
                                       and not results[1].get("error"))
            if any(r.get("error") for r in results) and not known_missing_installed:
                continue
            key = case["installed_geometry_closure_sha256"] + ":" + case["official_geometry_closure_sha256"]
            new_cache[key] = {"file": case["file"],
                              "file_hashes": {p.name: sha(p) for p in files}}
        cache_path.write_text(json.dumps(new_cache, indent=2) + "\n")
        pending = [c for c in suspicious if not capture_valid(c, args.viewer, new_cache)]
    queue = {"schema": "t084-geometry-review-queue.v1", "status": "DIAGNOSTIC_ONLY",
             "cache_key": "installed + official SHA-256 geometry/dependency closures",
             "total_unique_review_cases": len(cases),
             "static_only_review_cases": sum(not c["comparison_possible"] for c in cases),
             "suspicious_unique_cases": len(suspicious),
             "captured_suspicious_cases": len(suspicious) - len(pending),
             "pending_visual_capture": len(pending),
             "cases": cases}
    args.output.write_text(json.dumps(queue, indent=2) + "\n")
    args.viewer.joinpath("suspects.json").write_text(json.dumps({
        "parts": [c["file"] for c in pending],
        "note": "Closure-keyed pending high-risk cases; load queue.html to capture three paired views."
    }, indent=2) + "\n")
    print(json.dumps({k: queue[k] for k in ("total_unique_review_cases",
          "suspicious_unique_cases", "captured_suspicious_cases", "pending_visual_capture")}))


if __name__ == "__main__":
    main()
