#!/usr/bin/env python3
"""Record 7310 source-to-LDraw choices without certifying their physical shape."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re


def variant_kind(name: str) -> str:
    stem = Path(name).stem.lower()
    if re.search(r"(?:p[a-z0-9]+|d[a-z0-9]+)$", stem):
        return "print_or_decorated"
    if re.fullmatch(r"\d+[a-z]", stem):
        return "lettered_physical_variant_candidate"
    return "plain_or_alias"


def audit(diagnostic: Path, provenance: Path, mapping: Path, ldraw: Path) -> dict:
    prior = json.loads(diagnostic.read_text())
    traced = json.loads(provenance.read_text())
    if prior["source_parts"] != 39 or len(traced) != 39:
        raise ValueError("7310 source/converted count mismatch")
    index: dict[str, set[str]] = defaultdict(set)
    for row in json.loads(mapping.read_text()):
        if row.get("type") == "transformation":
            design = row.get("ldd", {}).get("designId")
            name = row.get("ldraw", {}).get("filename", "").lower()
            if design is not None and name:
                index[str(design)].add(name)
    traced_by_ref = {f"part:{row['ref']}": row for row in traced}
    if len(traced_by_ref) != 39:
        raise ValueError("Lxf2ldr source references are not unique")
    records = []
    evidence_file = Path(__file__).resolve().parents[1] / "lego-variant-evidence.json"
    known_prints = {(row["design_id"], row["ldraw"], row["decoration"])
                    for row in json.loads(evidence_file.read_text())["entries"]
                    if row["kind"] == "printed_variant"}
    for prior_row in prior["ambiguous_parts"]:
        part_id = prior_row["part_id"]
        row = traced_by_ref[part_id]
        candidates = sorted(index[prior_row["design_id"]])
        if len(candidates) != prior_row["choices"]:
            raise ValueError(f"Studio mapping table changed for {part_id}")
        counts = {kind: sum(variant_kind(name) == kind for name in candidates)
                  for kind in ("print_or_decorated", "lettered_physical_variant_candidate", "plain_or_alias")}
        selected = row["rows"][0].split()[-1].lower()
        decoration = str(row["decoration"] or "")
        if decoration in ("", "0", "0,0"):
            decoration_status = "no_source_print"
        elif (prior_row["design_id"], selected, decoration) in known_prints:
            decoration_status = "print_identity_supported_by_prior_control; orientation_unverified"
        elif variant_kind(selected) != "print_or_decorated":
            decoration_status = "SOURCE_PRINT_NOT_EVIDENT_IN_SELECTED_LDRAW"
        else:
            decoration_status = "printed_choice_unverified"
        records.append({
            "source_part": part_id, "design_id": prior_row["design_id"],
            "source_decoration": row["decoration"], "selected_ldraw": selected,
            "decoration_status": decoration_status,
            "studio_candidate_count": len(candidates), "studio_candidate_kinds": counts,
            "selected_in_studio_candidates": selected in candidates,
            "candidate_names": candidates,
            "status": "REVIEW_REQUIRED",
            "reason": "Studio table multiplicity alone cannot certify source physical geometry or print",
        })
    if len(records) != 29:
        raise ValueError("expected 29 ambiguous source parts")
    unknown = traced_by_ref["part:27"]
    if unknown["designID"] != "3942" or unknown["rows"][0].split()[-1].lower() != "3942b.dat":
        raise ValueError("3942 converter choice changed")
    cone_forms = {}
    for name in ("3942a.dat", "3942b.dat", "3942c.dat"):
        text = (ldraw / "parts" / name).read_text(errors="replace")
        cone_forms[name] = text.splitlines()[0].removeprefix("0 ")
    return {
        "set": "7310", "source_parts": 39, "converted_placements": 39,
        "source_group_sizes": prior["connected_component_sizes"],
        "ambiguous_studio_mapping_parts": records,
        "unmapped_studio_part": {
            "source_part": "part:27", "design_id": "3942", "lxf2ldr_choice": "3942b.dat",
            "known_ldraw_physical_forms": cone_forms,
            "status": "REVIEW_REQUIRED",
            "reason": "LXF designID does not identify which physically distinct stud/axle form is present",
        },
        "physical_geometry_approved": False,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--diagnostic", type=Path, required=True)
    ap.add_argument("--provenance", type=Path, required=True)
    ap.add_argument("--mapping", type=Path, default=Path("/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json"))
    ap.add_argument("--ldraw", type=Path, default=Path("/Applications/Studio 2.0/ldraw"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    result = audit(args.diagnostic, args.provenance, args.mapping, args.ldraw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"parts": result["source_parts"], "ambiguous": len(result["ambiguous_studio_mapping_parts"]),
                      "3942_status": result["unmapped_studio_part"]["status"]}))


if __name__ == "__main__":
    main()
