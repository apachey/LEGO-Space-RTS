#!/usr/bin/env python3
"""Audit the isolated official 30324 wheel revision without approving 7310.

Compares accessor bytes under every named GLB part, not just triangle counts.
The changed LDraw files live in ignored local evidence; this script never edits
the Studio library, source LXF/MPD, Godot project, or a production asset.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct


EXPECTED_OFFICIAL = {
    "30324.dat": "d1333710c2b90aa34b8e4134a02a61f6efb1dae897b6bd028b676e9891d25ce0",
    "30324s01.dat": "b6b91ada3498417093f8bad5292d3da683a358d2b0cea0dee4f36e516b529945",
    "4-4con34.dat": "8aefb8077e949dc0bd32fe216dfcdae6bcf3a9671dd8e007b1753ce4d7c06d46",
}
COMPONENT_BYTES = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
ARITY = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_glb(path: Path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or version != 2 or total != len(data):
        raise ValueError(f"invalid GLB: {path}")
    json_length, json_type = struct.unpack_from("<I4s", data, 12)
    if json_type != b"JSON":
        raise ValueError(f"GLB JSON chunk missing: {path}")
    document = json.loads(data[20:20 + json_length])
    binary_header = 20 + json_length
    binary_length, binary_type = struct.unpack_from("<I4s", data, binary_header)
    if binary_type != b"BIN\0":
        raise ValueError(f"GLB BIN chunk missing: {path}")
    binary = data[binary_header + 8:binary_header + 8 + binary_length]
    return document, binary


def accessor_signature(document, binary, index):
    accessor = document["accessors"][index]
    view = document["bufferViews"][accessor["bufferView"]]
    element_bytes = COMPONENT_BYTES[accessor["componentType"]] * ARITY[accessor["type"]]
    stride = view.get("byteStride", element_bytes)
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    if stride == element_bytes:
        payload = binary[offset:offset + accessor["count"] * element_bytes]
    else:
        payload = b"".join(binary[offset + i * stride:offset + i * stride + element_bytes]
                           for i in range(accessor["count"]))
    if len(payload) != accessor["count"] * element_bytes:
        raise ValueError("truncated GLB accessor")
    return {"count": accessor["count"], "type": accessor["type"],
            "component": accessor["componentType"], "sha256": hashlib.sha256(payload).hexdigest()}


def accessor_values(document, binary, index):
    accessor = document["accessors"][index]
    view = document["bufferViews"][accessor["bufferView"]]
    arity = ARITY[accessor["type"]]
    fmt = {5126: "f", 5123: "H", 5125: "I"}[accessor["componentType"]]
    spec = "<" + fmt * arity
    size = struct.calcsize(spec)
    stride = view.get("byteStride", size)
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return [struct.unpack_from(spec, binary, offset + i * stride)
            for i in range(accessor["count"])]


def wheel_triangle_analysis(document, binary):
    parent = next(n for n in document["nodes"] if n.get("name") == "Part_27_30324")
    if len(parent.get("children", [])) != 1:
        raise ValueError("wheel mesh node count changed")
    child = document["nodes"][parent["children"][0]]
    primitives = document["meshes"][child["mesh"]]["primitives"]
    if len(primitives) != 1:
        raise ValueError("wheel mesh primitive count changed")
    primitive = primitives[0]
    positions = accessor_values(document, binary, primitive["attributes"]["POSITION"])
    indices = ([row[0] for row in accessor_values(document, binary, primitive["indices"])]
               if "indices" in primitive else range(len(positions)))
    stats = {"total": 0, "degenerate": 0, "all_origin": 0,
             "outer_triangles": 0, "outer_outward": 0, "outer_inward": 0, "outer_tangent": 0}
    for i in range(0, len(indices), 3):
        a, b, c = (positions[k] for k in indices[i:i + 3])
        stats["total"] += 1
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
             u[0] * v[1] - u[1] * v[0]]
        norm = math.sqrt(sum(x * x for x in n))
        if norm < 1e-6:
            stats["degenerate"] += 1
            if a == b == c == (0., 0., 0.):
                stats["all_origin"] += 1
            continue
        center = [(a[k] + b[k] + c[k]) / 3 for k in range(3)]
        radius = math.hypot(center[0], center[1])
        if radius > 40:
            stats["outer_triangles"] += 1
            radial_dot = (n[0] * center[0] + n[1] * center[1]) / (norm * radius)
            key = "outer_outward" if radial_dot > .2 else "outer_inward" if radial_dot < -.2 else "outer_tangent"
            stats[key] += 1
    return stats


def collect_parts(document, binary):
    parts = {}

    def walk(index, owner=None):
        node = document["nodes"][index]
        name = node.get("name", "")
        if name.startswith("Part_"):
            if name in parts:
                raise ValueError(f"duplicate part parent: {name}")
            owner = name
            parts[name] = {"node": {key: node.get(key) for key in ("translation", "rotation", "scale", "matrix", "extras")},
                           "primitives": [], "triangles": 0}
        if "mesh" in node:
            if owner is None:
                raise ValueError(f"orphan GLB mesh in node {index}")
            for primitive in document["meshes"][node["mesh"]]["primitives"]:
                faces = (document["accessors"][primitive["indices"]]["count"] if "indices" in primitive else
                         document["accessors"][primitive["attributes"]["POSITION"]]["count"]) // 3
                parts[owner]["triangles"] += faces
                parts[owner]["primitives"].append({
                    "material": primitive.get("material"),
                    "attributes": {key: accessor_signature(document, binary, value)
                                   for key, value in sorted(primitive["attributes"].items())},
                    "indices": accessor_signature(document, binary, primitive["indices"])
                    if "indices" in primitive else None,
                })
        for child in node.get("children", []):
            walk(child, owner)

    for index in document["scenes"][document.get("scene", 0)]["nodes"]:
        walk(index)
    return parts


def tagged_json(path: Path, prefix: str):
    rows = [json.loads(line.split(prefix, 1)[1]) for line in path.read_text().splitlines() if prefix in line]
    if len(rows) != 1:
        raise ValueError(f"expected one {prefix} in {path}, got {len(rows)}")
    return rows[0]


def run(old_glb, new_glb, official, studio, prior_4910, replay_4910, godot_import, godot_visual):
    official_hashes = {name: sha(official / name) for name in EXPECTED_OFFICIAL}
    if official_hashes != EXPECTED_OFFICIAL:
        raise ValueError(f"official wheel evidence SHA mismatch: {official_hashes}")
    main = (official / "30324.dat").read_text(errors="replace")
    tread = (official / "30324s01.dat").read_text(errors="replace")
    old_main = (studio / "parts/30324.dat").read_text(errors="replace")
    old_tread = (studio / "parts/s/30324s01.dat").read_text(errors="replace")
    if "UPDATE 2024-02" not in main or "UPDATE 2022-01" not in tread or "BFC CERTIFY CCW" not in main or "BFC CERTIFY CCW" not in tread:
        raise ValueError("official revision/BFC evidence missing")
    if "UPDATE 2002-01" not in old_main or "UPDATE 2001-03" not in old_tread or "BFC CERTIFY" in old_main or "BFC CERTIFY" in old_tread:
        raise ValueError("installed old wheel revision evidence changed")
    if sha(prior_4910) != sha(replay_4910):
        raise ValueError("4910 visual regression")

    old_doc, old_bin = load_glb(old_glb)
    new_doc, new_bin = load_glb(new_glb)
    before, after = collect_parts(old_doc, old_bin), collect_parts(new_doc, new_bin)
    if len(before) != 39 or set(before) != set(after):
        raise ValueError("7310 named part coverage changed")
    wheel = "Part_27_30324"
    changed_geometry = [name for name in before if before[name]["primitives"] != after[name]["primitives"]]
    if changed_geometry != [wheel]:
        raise ValueError(f"unexpected changed GLB geometry: {changed_geometry}")
    if any(before[name]["node"] != after[name]["node"] for name in before):
        raise ValueError("a named LEGO part transform or identity changed")
    if old_doc["materials"] != new_doc["materials"]:
        raise ValueError("GLB material/palette changed")
    old_triangles = sum(item["triangles"] for item in before.values())
    new_triangles = sum(item["triangles"] for item in after.values())
    if (before[wheel]["triangles"], after[wheel]["triangles"], old_triangles, new_triangles) != (3076, 1902, 25669, 24495):
        raise ValueError("wheel/total triangle regression")
    for doc in (old_doc, new_doc):
        material_index = before[wheel]["primitives"][0]["material"]
        if doc["materials"][material_index].get("doubleSided", False):
            raise ValueError("wheel material became double-sided")
    old_surface = wheel_triangle_analysis(old_doc, old_bin)
    new_surface = wheel_triangle_analysis(new_doc, new_bin)
    if (old_surface["degenerate"], old_surface["all_origin"], new_surface["degenerate"]) != (1300, 1300, 0):
        raise ValueError(f"wheel degeneracy regression: {old_surface}, {new_surface}")

    imported = tagged_json(godot_import, "T084_7310_AUDIT:")
    visual = tagged_json(godot_visual, "T084_WHEEL_GODOT:")
    if imported["status"] != "PASS" or imported["parts"] != 39 or imported["triangles"] != 24495:
        raise ValueError("Godot independent import failed")
    if visual != {"status": "PASS", "old": {"triangles": 3076, "mesh_nodes": 1, "cull_modes": [0]},
                  "new": {"triangles": 1902, "mesh_nodes": 1, "cull_modes": [0]}}:
        raise ValueError(f"Godot visual/culling control changed: {visual}")
    return {"schema": "t084-30324-wheel-revision.v1", "status": "DIAGNOSTIC_FIX_VERIFIED",
            "source_part": "7310 part:35", "ldraw_part": wheel,
            "official_hashes": official_hashes,
            "installed_hashes": {"30324.dat": sha(studio / "parts/30324.dat"),
                                 "30324s01.dat": sha(studio / "parts/s/30324s01.dat")},
            "glb": {"before": sha(old_glb), "after": sha(new_glb),
                    "named_parts": 39, "changed_geometry_only": changed_geometry,
                    "wheel_triangles_before_after": [3076, 1902],
                    "wheel_surface_before_after": [old_surface, new_surface],
                    "all_triangles_before_after": [25669, 24495],
                    "other_parts_byte_identical": 38,
                    "materials_identical": True, "wheel_double_sided": False},
            "godot": {"import": imported, "wheel": visual},
            "control_4910_png_byte_identical": True,
            "production_geometry_approved": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old-glb", "new-glb", "official", "studio", "prior-4910", "replay-4910",
                 "godot-import", "godot-visual", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    report = run(args.old_glb, args.new_glb, args.official, args.studio,
                 args.prior_4910, args.replay_4910, args.godot_import, args.godot_visual)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "only_changed_part": report["glb"]["changed_geometry_only"],
                      "named_parts": report["glb"]["named_parts"]}))


if __name__ == "__main__":
    main()
