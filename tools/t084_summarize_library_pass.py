#!/usr/bin/env python3
"""Join source, browser and isolated Godot gates without granting production use."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


def summarize(catalog, manifest, flex, browser_dir, godot, review):
    by_set = defaultdict(list)
    for source_part, row in catalog["placements"].items():
        by_set[source_part.split(":", 1)[0]].append((source_part, row))
    flex_by_set = defaultdict(list)
    for row in flex["parts"]:
        flex_by_set[row["source_part"].split(":", 1)[0]].append(row)
    models = {}
    for sid, stage in manifest["sets"].items():
        entries = by_set[sid]
        uncertainty = {
            "mold_not_certified": [p for p, r in entries if not r["physical_mold_certified"]],
            "source_print_lost": [p for p, r in entries if "source_print_lost" in r["reasons"]],
            "flex_pose_or_family_review": [p["source_part"] for p in flex_by_set[sid]],
            "mapping_review": [p for p, r in entries if r["effective_mapping_status"] != "PASS"],
        }
        row = {"status": stage["status"], "source_parts": stage["source_parts"],
               "source_components": stage["source_components"], "uncertainties": uncertainty,
               "production_geometry_approved": False}
        if stage["status"] == "BLOCKED":
            row["blocker"] = stage["reason"]
        else:
            report = json.loads((browser_dir / (sid + "-report.json")).read_text())
            godot_row = godot["sets"][sid]
            errors = []
            if report["sourceParts"] != stage["source_parts"] or report["partParents"] != stage["source_parts"]:
                errors.append("browser source Part coverage")
            if report["missingResources"] or "__DEFAULT" in report["palette"]:
                errors.append("browser missing resource or palette")
            if godot_row["status"] != "PASS" or godot_row["parts"] != stage["source_parts"]:
                errors.append("isolated Godot import")
            if report["triangles"] != godot_row["triangles"]:
                errors.append("triangle disagreement")
            captures = [browser_dir / (sid + "-" + angle + ".png") for angle in
                        ("front", "three-quarter", "side")]
            if not all(c.is_file() for c in captures):
                errors.append("missing diagnostic capture")
            row.update({"status": "BLOCKED" if errors else "DIAGNOSTIC_ONLY_COMPLETE",
                        "errors": errors, "triangles": report["triangles"],
                        "named_part_parents": report["partParents"],
                        "missing_resources": len(report["missingResources"]),
                        "palette": sorted(report["palette"]),
                        "browser_load_ms": report["loadMs"],
                        "browser_capture_ms": report["captureMs"],
                        "browser_export_ms": report["exportMs"],
                        "captures": [str(c) for c in captures]})
        models[sid] = row
    statuses = Counter(row["status"] for row in models.values())
    return {"schema": "t084-diagnostic-library-summary.v1", "production_geometry_approved": False,
            "models": models, "counts": {"sources": len(models),
                "diagnostic_only_complete": statuses["DIAGNOSTIC_ONLY_COMPLETE"],
                "blocked": len(models) - statuses["DIAGNOSTIC_ONLY_COMPLETE"],
                "source_parts_in_complete_models": sum(r["source_parts"] for r in models.values()
                                                        if r["status"] == "DIAGNOSTIC_ONLY_COMPLETE"),
                "flex_supported": sum(p["status"] != "BLOCKED" for p in flex["parts"]),
                "flex_blocked": sum(p["status"] == "BLOCKED" for p in flex["parts"]),
                "unique_geometry_review_cases": review["total_unique_review_cases"],
                "high_risk_rendered_cases": review["captured_suspicious_cases"]},
            "status_semantics": "Transport/diagnostic PASS does not certify LXF mold, print, flex pose or game asset."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--qa", type=Path, default=Path("Artifacts/T084-Library-QA"))
    args = p.parse_args()
    root = args.qa
    data = summarize(*[json.loads((root / name).read_text()) for name in
                        ("catalog.json", "library-pass.json", "flex-family-audit.json")],
                     root / "library-viewer/output",
                     json.loads((root / "godot-library-audit.json").read_text()),
                     json.loads((root / "geometry-review-queue.json").read_text()))
    (root / "diagnostic-library-summary.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data["counts"]))
