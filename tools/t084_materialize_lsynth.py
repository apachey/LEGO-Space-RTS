#!/usr/bin/env python3
"""Materialize evidenced Lxf2ldr LSynth families for diagnostic MPDs.

ls01.dat is a control point, never a drawable part. The official 60169 and
57539 straight shortcuts supply section identities, counts and spacing.
This file changes a derived MPD only; physical pose/mold remains unapproved.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from lego_prepare import read_lxf
from lego_flex_geometry import profile_for, sweep


def vec(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(a, n):
    return tuple(x * n for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    if n < 1e-8:
        raise ValueError("degenerate flexible tangent/frame")
    return scale(a, 1/n)


def row(line):
    bits = line.split()
    if len(bits) != 15 or bits[0] != "1":
        raise ValueError(f"invalid type-1: {line}")
    nums = [float(x) for x in bits[2:14]]
    return bits[1], tuple(nums[:3]), [tuple(nums[3+i*3:6+i*3]) for i in range(3)], bits[14]


def emit(color, p, rot, name):
    nums = list(p) + [v for axis in rot for v in axis]
    if not all(math.isfinite(n) for n in nums):
        raise ValueError("nonfinite materialized transform")
    return "1 " + color + " " + " ".join(f"{n:.8f}" for n in nums) + " " + name + "\n"


def bone_points(part):
    raw = [tuple(b["matrix"][i][3] * (25 if i == 0 else -25) for i in range(3)) for b in part["bones"]]
    return [vec(p, raw[0]) for p in raw]


def curve(points):
    distances = [0.0]
    for a, b in zip(points, points[1:]):
        distances.append(distances[-1] + math.dist(a, b))
    return distances


def at_length(points, distances, s):
    if s < distances[0] or s > distances[-1]:
        raise ValueError("section outside source Bone curve")
    for i in range(len(distances)-1):
        if s <= distances[i+1]:
            t = (s-distances[i])/(distances[i+1]-distances[i])
            return add(points[i], scale(vec(points[i+1], points[i]), t)), unit(vec(points[i+1], points[i]))
    return points[-1], unit(vec(points[-1], points[-2]))


def hose_section_rows(lines, part, official_shortcut):
    constraints = [row(line) for line in lines if line.strip().endswith("ls01.dat")]
    if len(constraints) != 57 or len(part["bones"]) != 58:
        raise ValueError("57539 expected 57 LSynth constraints / 58 source Bones")
    section_rows = [row(line) for line in official_shortcut.splitlines() if line.startswith("1 ")]
    if len(section_rows) != 57 or [r[3] for r in section_rows].count("57539k02.dat") != 55:
        raise ValueError("official 57539 shortcut section inventory changed")
    pts = bone_points(part)
    ds = curve(pts)
    if abs(ds[-1]-380) > .1:
        raise ValueError(f"57539 source path length {ds[-1]:.3f} LDU; expected 380")
    # In the straight official shortcut, end origins span 340 LDU. The source
    # Bones span 380 LDU, with virtual 20-LDU handles at both ends. Bend the
    # official section layout along that measured source path.
    generated = []
    for index, (_, canonical, _, name) in enumerate(section_rows):
        s = 20 + canonical[0]
        p, tangent = at_length(pts, ds, s)
        nearest = min(range(len(constraints)), key=lambda i: abs(ds[min(i, len(ds)-1)]-s))
        raw_x = (constraints[nearest][2][0][0], constraints[nearest][2][1][0], constraints[nearest][2][2][0])
        y = scale(tangent, 1 if index == 0 else -1)
        x = unit(vec(raw_x, scale(y, dot(raw_x, y))))
        z = unit(cross(x, y))
        matrix = [tuple(axis[i] for axis in (x, y, z)) for i in range(3)]
        generated.append(emit("16", p, matrix, name))
    return generated, {"source_bones": len(pts), "source_curve_ldu": round(ds[-1], 4),
                       "official_section_count": len(generated), "body_sections": 55,
                       "geometry_status": "REVIEW_REQUIRED", "mapping_status": "REVIEW_REQUIRED",
                       "reason": "official sections bent onto LXF Bone curve; flexible shape/end orientation needs visual review"}


def chain_section_rows(lines, official_shortcut):
    constraints = [row(line) for line in lines if line.strip().endswith("ls01.dat")]
    sections = [row(line) for line in official_shortcut.splitlines() if line.startswith("1 ")]
    if len(constraints) != 21 or len(sections) != 23 or [r[3] for r in sections].count("60169k02.dat") != 21:
        raise ValueError("60169 constraints/official shortcut count mismatch")
    generated = []
    for index, (color, p, m, _) in enumerate(constraints):
        # The constraint -Y axis follows the next Bone. The section's local
        # -Y spans its link. Alternating quarter turns follow the official
        # straight shortcut's alternating link planes.
        if index % 2:
            m = [(r[2], r[1], -r[0]) for r in m]
        generated.append(emit(color, p, m, "60169k02.dat"))
    return generated, {"official_section_count": 23, "generated_body_sections": len(generated),
                       "retained_end_sections": 2, "geometry_status": "REVIEW_REQUIRED",
                       "mapping_status": "REVIEW_REQUIRED",
                       "reason": "official link geometry positioned by LSynth constraints; link intersections/roll need visual review"}


def flex_system_rows(lines, part, official_root, color):
    """Serialize the already verified Bone sweep using the official 77/u9053 profile.

    LDraw 77 is a straight 1-LDU annular section; a chain of rotated straight
    references opens wedge gaps at bends. The existing sweep joins adjacent
    Bone rings instead. This is diagnostic geometry, not a mold approval.
    """
    constraints = [row(line) for line in lines if line.strip().endswith("ls01.dat")]
    profile_name = {"55668": "76260.dat", "76270": "76270.dat"}[part["design_id"]]
    profile = profile_for(part, profile_name, official_root)
    if len(constraints) != len(part["bones"]):
        raise ValueError("Flex-System constraint/Bone count mismatch")
    source_points = bone_points(part)
    if max(math.dist(item[1], point) for item, point in zip(constraints, source_points)) > .001:
        raise ValueError("Flex-System LSynth constraints disagree with source Bones")
    mesh = sweep(part, profile)
    if len(mesh["vertices"]) != 32 * len(constraints):
        raise ValueError("Flex-System ring coverage mismatch")
    if len(mesh["faces"]) != 32 * (len(constraints)-1) + 32:
        raise ValueError("Flex-System surface coverage mismatch")
    def ldraw(v):
        return (v[0]*25, -v[1]*25, -v[2]*25)
    positions = [ldraw(v) for v in mesh["vertices"]]
    if math.dist(ldraw(mesh["endpoints_ldd"][0]), ldraw(mesh["endpoints_ldd"][1])) > profile["length_ldu"] + .01:
        raise ValueError("Flex-System source path exceeds official length")
    rows = ["0 BFC CERTIFY CCW\n"]
    for face in mesh["faces"]:
        vertices = [positions[i] for i in face]
        if len(set(vertices)) != 4:
            raise ValueError("degenerate Flex-System quad")
        rows.append("4 " + color + " " + " ".join(f"{v:.8f}" for p in vertices for v in p) + "\n")
    return rows, {"source_bones": len(constraints), "source_curve_ldu": round(mesh["length_ldu"], 4),
                  "surface_quads": len(mesh["faces"]), "profile": profile_name,
                  "official_section": "77.dat", "official_end": "u9053.dat",
                  "geometry_status": "REVIEW_REQUIRED", "mapping_status": "REVIEW_REQUIRED",
                  "reason": "continuous source-Bone sweep with official hollow profile; physical hose pose/roll remains unapproved"}


def materialize(raw_mpd, lxf_path, official_root, output):
    source, _ = read_lxf(lxf_path)
    supported = {"57539", "60169", "55668", "76270"}
    flex_parts = [p for p in source["parts"] if p["design_id"] in supported]
    provenance_path = raw_mpd.with_name(raw_mpd.stem + "-provenance.json")
    if not provenance_path.is_file():
        raise ValueError("converter source-to-row provenance is required")
    provenance = {str(p["ref"]): p for p in json.loads(provenance_path.read_text())}
    lines = raw_mpd.read_text().splitlines(keepends=True)
    blocks = []
    for i, line in enumerate(lines):
        if line.startswith("0 FILE ") and "_flexible_" in line:
            end = next((j for j in range(i+1, len(lines)) if lines[j].startswith("0 FILE ")), len(lines))
            if any("ls01.dat" in x for x in lines[i:end]):
                blocks.append((i, end))
    if len(blocks) != len(flex_parts):
        raise ValueError("flexible source parts do not match MPD submodels")
    replacement = {}
    report = []
    for (start, end), part in zip(blocks, flex_parts):
        original = lines[start:end]
        traced = provenance.get(part["id"].removeprefix("part:"))
        actual_rows = [line.strip() for line in original if line.startswith("1 ")]
        if not traced or actual_rows != traced["rows"]:
            raise ValueError(f"flex submodel/source provenance mismatch: {part['id']}")
        synth = next((line for line in original if line.startswith("0 SYNTH BEGIN ")), None)
        expected = {"57539": "HOSE_FLEXIBLE_19L", "60169": "MINIFIG_CHAIN_16L",
                    "55668": "TECHNIC_FLEX-SYSTEM_HOSE", "76270": "TECHNIC_FLEX-SYSTEM_HOSE"}[part["design_id"]]
        if not synth or expected not in synth:
            raise ValueError("source flexible design/LSynth block disagreement")
        body_start = next(i for i, x in enumerate(original) if x.startswith("0 SYNTH BEGIN "))
        body_end = next(i for i, x in enumerate(original) if x.startswith("0 SYNTH END"))
        shortcut = ((official_root / "parts" / (part["design_id"] + ".dat")).read_text()
                    if part["design_id"] in ("57539", "60169") else None)
        if part["design_id"] == "57539":
            rows, evidence = hose_section_rows(original[body_start+1:body_end], part, shortcut)
            color = synth.split()[-1]
            rows = ["1 " + color + " " + r.split(" ", 2)[2] for r in rows]
        elif part["design_id"] == "60169":
            rows, evidence = chain_section_rows(original[body_start+1:body_end], shortcut)
        else:
            rows, evidence = flex_system_rows(original[body_start+1:body_end], part,
                                             official_root, synth.split()[-1])
        rebuilt = original[:body_start] + [f"0 T084 DIAGNOSTIC_ONLY source={part['id']} {expected}\n"] + rows + original[body_end+1:]
        replacement[start] = (end, rebuilt)
        report.append({"source_part": part["id"], "design_id": part["design_id"],
                       "submodel": original[0].strip().removeprefix("0 FILE "), **evidence})
    result = []
    index = 0
    while index < len(lines):
        if index in replacement:
            index, block = replacement[index]
            result.extend(block)
        else:
            result.append(lines[index]); index += 1
    if any("ls01.dat" in x for x in result):
        raise ValueError("unmaterialized LSynth constraint remains")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("".join(result))
    result_report = {"schema": "t084-lsynth-materialization.v1", "status": "DIAGNOSTIC_ONLY",
                     "input": str(raw_mpd), "output": str(output), "flexible_parts": report,
                     "production_geometry_approved": False}
    output.with_suffix(".json").write_text(json.dumps(result_report, indent=2)+"\n")
    return result_report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--lxf", type=Path, required=True)
    ap.add_argument("--official", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(materialize(args.input, args.lxf, args.official, args.output), indent=2))
