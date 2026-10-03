#!/usr/bin/env python3
"""Dry-run known LSynth families across 41 raw MPDs without partial exports."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from lego_prepare import read_lxf
from t084_materialize_lsynth import chain_section_rows, hose_section_rows, flex_system_rows


def audit(catalog_path: Path, sources: Path, official: Path) -> dict:
    catalog = json.loads(catalog_path.read_text())
    affected = catalog["missing_selected_ldraw"]["ls01.dat"]["source_parts"]
    models = {x["set"]: x for x in catalog["models"]}
    by_set = {}
    for name in affected:
        by_set.setdefault(name.split(":", 1)[0], []).append(name)
    rows = []
    for set_id, names in sorted(by_set.items()):
        source, _ = read_lxf(sources / models[set_id]["source_file"])
        parts = {p["id"]: p for p in source["parts"]}
        mpd = (catalog_path.parent / "converted" / f"{set_id}.mpd").read_text().splitlines(keepends=True)
        prov = json.loads((catalog_path.parent / "converted" / f"{set_id}-provenance.json").read_text())
        traced = {"part:"+str(p["ref"]): p["rows"] for p in prov}
        flex_blocks = []
        for i, line in enumerate(mpd):
            if line.startswith("0 FILE ") and "_flexible_" in line:
                end = next((j for j in range(i+1,len(mpd)) if mpd[j].startswith("0 FILE ")),len(mpd))
                block = mpd[i:end]
                if any("ls01.dat" in x for x in block):
                    flex_blocks.append(block)
        for name in names:
            part = parts[name.split(":",1)[1]]
            match = [block for block in flex_blocks if [x.strip() for x in block if x.startswith("1 ")] == traced[part["id"]]]
            if len(match) != 1:
                raise ValueError(f"provenance/submodel mismatch {name}")
            block = match[0]
            begin = next(i for i,x in enumerate(block) if x.startswith("0 SYNTH BEGIN "))
            end = next(i for i,x in enumerate(block) if x.startswith("0 SYNTH END"))
            family = block[begin].split()[3]
            if part["design_id"] in ("57539","60169","55668","76270"):
                try:
                    if part["design_id"] == "57539":
                        shortcut = (official / "parts" / "57539.dat").read_text()
                        generated, evidence = hose_section_rows(block[begin+1:end],part,shortcut)
                    elif part["design_id"] == "60169":
                        shortcut = (official / "parts" / "60169.dat").read_text()
                        generated, evidence = chain_section_rows(block[begin+1:end],shortcut)
                    else:
                        generated, evidence = flex_system_rows(block[begin+1:end],part,official,
                                                               block[begin].split()[-1])
                    status, problem = "REVIEW_REQUIRED", None
                except Exception as exc:
                    generated, evidence, status, problem = [], {}, "BLOCKED", str(exc)
            else:
                generated, evidence, status, problem = [], {}, "BLOCKED", "no evidenced section rule for family"
            rows.append({"source_part": name, "design_id": part["design_id"], "family": family,
                         "status": status, "generated_sections": len(generated), "evidence": evidence,
                         "problem": problem})
    counts = {"source_flexible_parts": len(rows),
              "family_counts": dict(Counter(x["family"] for x in rows)),
              "supported_pose_materializations": sum(x["status"] == "REVIEW_REQUIRED" for x in rows),
              "unsupported_or_invalid": sum(x["status"] == "BLOCKED" for x in rows)}
    return {"schema":"t084-flex-family-audit.v1","status":"DIAGNOSTIC_ONLY","counts":counts,
            "parts":rows,"production_geometry_approved":False}


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog",type=Path,required=True)
    ap.add_argument("--sources",type=Path,required=True)
    ap.add_argument("--official",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    report=audit(args.catalog,args.sources,args.official)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report["counts"],ensure_ascii=False))
