#!/usr/bin/env python3
"""Reproducible, non-approving LXF/LDraw provenance and variant audit for T084 controls.

Uses the existing converter provenance and official LDraw files. MPD transforms
are expanded through technical submodels before comparing with the 4910 control.
No geometry is changed by this audit.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lego_prepare import read_lxf  # noqa: E402
from lego_geometry_diagnostic import mpd_root_rows  # noqa: E402


IDENTITY = ((1., 0., 0., 0.), (0., 1., 0., 0.), (0., 0., 1., 0.), (0., 0., 0., 1.))


def row_matrix(words):
    v = list(map(float, words[2:14]))
    return ((v[3], v[4], v[5], v[0]), (v[6], v[7], v[8], v[1]),
            (v[9], v[10], v[11], v[2]), (0., 0., 0., 1.))


def product(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)) for i in range(4))


def flattened(path):
    _, files = mpd_root_rows(path)
    main = next(iter(files))
    out = defaultdict(list)

    def visit(name, parent, stack):
        if name in stack:
            raise ValueError(f"MPD cycle: {name}")
        for line in files[name]:
            words = line.split(maxsplit=14)
            if len(words) != 15 or words[0] != "1":
                continue
            matrix = product(parent, row_matrix(words))
            child = words[-1].replace("\\", "/").lower()
            if child in files:
                visit(child, matrix, stack + (name,))
            else:
                out[" ".join(words)].append(matrix)

    visit(main, IDENTITY, ())
    return out


def matrix_delta(a, b):
    translation = math.dist([a[i][3] for i in range(3)], [b[i][3] for i in range(3)])
    # acos(trace(Ra * Rb^T)) for proper rotations. Some LDraw data has tiny
    # floating-point shear; clamp the argument, retain matrix residual too.
    trace = sum(a[i][k] * b[i][k] for i in range(3) for k in range(3))
    angle = math.degrees(math.acos(max(-1., min(1., (trace - 1.) / 2.))))
    residual = max(abs(a[i][j] - b[i][j]) for i in range(3) for j in range(3))
    return {"origin_delta_ldu": round(translation, 5), "rotation_delta_degrees": round(angle, 4),
            "rotation_max_matrix_delta": round(residual, 6)}


def matrix_record(m):
    return {"position_ldu": [round(m[i][3], 6) for i in range(3)],
            "rotation": [[round(m[i][j], 7) for j in range(3)] for i in range(3)]}


def ldraw_header(ldraw, filename):
    for root in (ldraw / "parts", ldraw / "UnOfficial" / "parts", ldraw / "Official" / "parts"):
        path = root / filename
        if path.is_file():
            lines = path.read_text(errors="replace").splitlines()
            description = lines[0][2:] if lines and lines[0].startswith("0 ") else ""
            targets = [w[-1].lower() for raw in lines if (w := raw.split(maxsplit=14)) and
                       len(w) == 15 and w[0] == "1"]
            return {"description": description, "alias_target": targets[0] if len(targets) == 1 and
                    ("alias" in " ".join(lines[:12]).lower() or description.startswith(("~Moved", "="))) else None,
                    "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return {"description": None, "alias_target": None, "file_sha256": None}


def classify_candidates(selected, candidates, ldraw, decoration):
    data = {name: ldraw_header(ldraw, name) for name in candidates}
    # The LDraw part headers distinguish documented aliases, decorated files,
    # and lettered physical forms. Candidate multiplicity alone proves nothing.
    physical = []
    decorated = []
    aliases = []
    for name, info in data.items():
        if info["alias_target"]:
            aliases.append(name)
        elif "p" in Path(name).stem or "Pattern" in (info["description"] or "") or "Sticker" in (info["description"] or ""):
            decorated.append(name)
        else:
            physical.append(name)
    shapes = sorted({name for name in physical if name not in aliases})
    if len(shapes) > 1:
        category = "PHYSICAL_VARIANTS_PRESENT"
    elif decorated:
        category = "PRINT_OR_DECORATION_OPTIONS"
    else:
        category = "ALIAS_OR_SINGLE_BASE"
    print_present = bool(decoration and decoration.split(",")[0] not in ("", "0"))
    print_lost = print_present and "p" not in Path(selected).stem
    return {"category": category, "physical_candidate_files": shapes, "alias_files": sorted(aliases),
            "decorated_candidate_count": len(decorated), "selected_header": data.get(selected),
            "source_print_present": print_present, "source_print_missing_in_choice": print_lost}


def run(lxf4910, lxf7310, ref4910, rec, mapping, ldraw):
    source = {}
    for number, source_path in (("4910", lxf4910), ("7310", lxf7310)):
        obj, _ = read_lxf(source_path)
        parts = {p["id"]: p for p in obj["parts"]}
        provenance = json.loads((rec / number / "provenance.json").read_text())
        leaves = flattened(rec / number / f"{number}-lxf2ldr.mpd")
        if len(parts) != len(provenance) or len(provenance) != len({p["ref"] for p in provenance}):
            raise ValueError(f"{number}: source/provenance count or uniqueness failed")
        if Counter("part:" + p["ref"] for p in provenance) != Counter(parts.keys()):
            raise ValueError(f"{number}: source/provenance coverage failed")
        source[number] = (source_path, obj, parts, provenance, leaves)

    map_index = defaultdict(set)
    for item in json.loads(mapping.read_text()):
        if item.get("type") == "transformation":
            design = item.get("ldd", {}).get("designId")
            name = item.get("ldraw", {}).get("filename")
            if design is not None and name:
                map_index[str(design)].add(name.lower())

    ref_rows, _ = mpd_root_rows(ref4910)
    pairs = {str(p["source_ref"]): p for p in json.loads((rec / "4910" / "equivalence.json").read_text())["pairs"]}
    results = {}
    for number in ("4910", "7310"):
        source_path, obj, parts, provenance, leaves = source[number]
        records = []
        for traced in provenance:
            source_ref = traced["ref"]
            part = parts["part:" + source_ref]
            raw = " ".join(traced["rows"][0].split(maxsplit=14))
            available = leaves.get(raw, [])
            if len(available) != 1:
                raise ValueError(f"{number} part:{source_ref}: MPD world placement not unique ({len(available)})")
            world = available[0]
            selected = traced["rows"][0].split()[-1].lower()
            candidates = sorted(map_index[part["design_id"]])
            candidate_audit = classify_candidates(selected, candidates, ldraw, part["decoration_raw"])
            record = {"source_part": part["id"], "source_design_id": part["design_id"],
                      "source_materials": part["materials_raw"], "source_decoration": part["decoration_raw"],
                      "source_lxf_bone_transform": part["bones"][0]["raw_transform"],
                      "converter_ldraw_file": selected, "converter_ldraw_color": traced["rows"][0].split()[1],
                      "converter_world_transform": matrix_record(world),
                      "mapping": candidate_audit, "candidate_count": len(candidates),
                      "status": "REVIEW_REQUIRED" if len(candidates) != 1 else "TECHNICAL_MAPPING_ONLY"}
            if number == "4910":
                ref = row_matrix(ref_rows[int(source_ref)])
                pair = pairs[source_ref]
                record["reference_ldraw_file"] = ref_rows[int(source_ref)][-1].lower()
                record["reference_ldraw_color"] = ref_rows[int(source_ref)][1]
                record["reference_world_transform"] = matrix_record(ref)
                record["reference_delta"] = matrix_delta(world, ref)
                record["rendered_world_center_delta_ldu"] = pair["world_center_delta_ldu"]
                record["rendered_world_bbox_max_delta_ldu"] = pair["world_bbox_max_delta_ldu"]
                if "surface_distance" in pair:
                    record["surface_distance"] = pair["surface_distance"]
                if record["reference_ldraw_file"] == selected and record["reference_delta"]["origin_delta_ldu"] < .01 and record["reference_delta"]["rotation_max_matrix_delta"] < .001:
                    record["status"] = "REFERENCE_TRANSFORM_AND_FILE_MATCH"
                if source_ref == "0":
                    record["status"] = "SOURCE_PRINT_ID_PRESENT_CONVERTER_PRINT_REFERENCE_BLANK_REVIEW"
                if source_ref in ("5", "10"):
                    record["status"] = "PHYSICAL_LIBRARY_REVISION_REVIEW"
                if source_ref == "32":
                    record["status"] = "PRINT_ROTATION_180_REVIEW"
                if source_ref in ("1", "3", "4", "32"):
                    record["diagnostic_correction"] = "WORLD_TRANSFORM_TO_TRUSTED_4910_REFERENCE"
            else:
                if candidate_audit["category"] == "PRINT_OR_DECORATION_OPTIONS":
                    record["status"] = "MAPPING_CANDIDATES_DIFFER_BY_DECORATION_BASE_SELECTED"
                elif candidate_audit["category"] == "ALIAS_OR_SINGLE_BASE":
                    record["status"] = "MAPPING_ALIASES_OR_SINGLE_BASE"
                elif candidate_audit["category"] == "PHYSICAL_VARIANTS_PRESENT":
                    record["status"] = "PHYSICAL_VARIANT_REVIEW_REQUIRED"
                if source_ref == "0":
                    record["status"] = "SOURCE_TORSO_PRINT_ABSENT_VS_SET_INVENTORY"
                    record["inventory_evidence"] = "BrickLink 7310 lists printed torso assembly 973px57c01; LXF part:0 says no decoration"
                elif source_ref == "15":
                    record["status"] = "INVENTORY_CORRECTED_ANTENNA_ROUNDED_TOP"
                    record["diagnostic_correction"] = "3957a.dat"
                    record["inventory_evidence"] = "BrickLink 7310 sealed-set inventory: 3957 rounded top; installed LDraw: 3957a rounded, 3957b flat"
                elif source_ref == "27":
                    record["status"] = "INVENTORY_CORRECTED_3942C_SOURCE_MOLD_UNVERIFIED"
                    record["diagnostic_correction"] = "3942c.dat"
                    record["mapping"]["candidate_inventory"] = "3942c.dat"
                    record["inventory_evidence"] = "BrickLink 7310 sealed-set inventory: black 3942c open stud; installed LDraw 3942b has axlehole teeth"
                elif source_ref == "37":
                    record["status"] = "SOURCE_HEAD_PRINT_55072_LOST"
                elif source_ref in ("29", "31", "32"):
                    record["status"] = "SOURCE_TILE_PRINT_MULTIPLICITY_CONFLICT_AND_ORIENTATION_REVIEW"
                    record["inventory_evidence"] = "BrickLink 7310: two 3069pa2 and one 3069pc1; LXF has three decoration 60382 mapped to 3069bpc1"
                elif source_ref in ("19", "21"):
                    record["status"] = "SET_INVENTORY_SUPPORTS_32064A_SOURCE_MOLD_UNVERIFIED"
                    record["inventory_evidence"] = "BrickLink 7310 sealed-set inventory: three 32064a; LXF has designID 32064"
                elif source_ref == "35":
                    if part["design_id"] != "30324" or selected != "30324.dat":
                        raise ValueError("7310 part:35 wheel identity changed")
                    record["status"] = "REVIEW_REQUIRED_OLD_30324_LIBRARY_GEOMETRY_HAS_VISIBLE_GAPS"
                    record["library_geometry_evidence"] = {
                        "installed_part_sha256": candidate_audit["selected_header"]["file_sha256"],
                        "installed_subpart_sha256": ldraw_header(ldraw, "s/30324s01.dat")["file_sha256"],
                        "official_revised_part_sha256": "d1333710c2b90aa34b8e4134a02a61f6efb1dae897b6bd028b676e9891d25ce0",
                        "official_revised_subpart_sha256": "b6b91ada3498417093f8bad5292d3da683a358d2b0cea0dee4f36e516b529945",
                        "official_detail": "https://library.ldraw.org/parts/4314",
                        "diagnostic_fix": "Updated official 30324.dat plus s/30324s01.dat and missing 48/4-4con34.dat in isolated packed MPD; no source placement or global library edit",
                        "production_approval": False,
                    }
            records.append(record)
        records.sort(key=lambda r: int(r["source_part"].split(":")[1]))
        results[number] = {"source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
                           "source_count": len(parts), "converted_count": len(records),
                           "unique_source_coverage": True,
                           "connected_candidate_sizes": [len(g) for g in obj["connected_candidates"]],
                           "ambiguous_mapping_count": sum(r["candidate_count"] > 1 for r in records),
                           "mapping_candidate_categories": dict(Counter(r["mapping"]["category"] for r in records if r["candidate_count"] > 1)),
                           "parts": records}
    if len(results["4910"]["parts"]) != 48 or len(results["7310"]["parts"]) != 39:
        raise ValueError("control part count regression")
    return {"schema": "t084-source-geometry-audit.v1", "production_geometry_approved": False,
            "references": {"4910_studio_mpd_sha256": hashlib.sha256(ref4910.read_bytes()).hexdigest(),
                           "7310_set_inventory": "https://www.bricklink.com/catalogItemInv.asp?S=7310-1&bt=2&sortAsc=A&sortBy=0&viewCodes=Y",
                           "ldraw_part_number_spec": "https://www.ldraw.org/part-number-spec.html"},
            "controls": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("lxf4910", "lxf7310", "ref4910", "recovery", "mapping", "ldraw", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = run(args.lxf4910, args.lxf7310, args.ref4910, args.recovery, args.mapping, args.ldraw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({number: {"parts": row["source_count"], "ambiguous": row["ambiguous_mapping_count"]}
                      for number, row in result["controls"].items()}))


if __name__ == "__main__":
    main()
