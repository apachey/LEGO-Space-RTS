#!/usr/bin/env python3
"""Inventory local LXF/LXFML files and compare source with an LDraw MPD.

Uses only Python's standard library. Source models remain untouched. The
inventory describes LXFML structure; it does not validate geometry or licensing.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys
import zipfile
import xml.etree.ElementTree as ET


def lname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse_lxf(path: pathlib.Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        xml_name = next((n for n in archive.namelist() if n.upper().endswith(".LXFML")), None)
        if not xml_name:
            raise ValueError("no LXFML entry")
        root = ET.fromstring(archive.read(xml_name))
    parts = []
    bricks = []
    for node in root.iter():
        if lname(node.tag) != "Brick":
            continue
        brick = {"design_id": node.get("designID"), "ref_id": node.get("refID"), "parts": []}
        for part in node:
            if lname(part.tag) != "Part":
                continue
            # LDD material strings look like "23:0,0,0"; the leading integer
            # is the LEGO colour. Suffixes identify material slots, not colours.
            mats = [c.split(":", 1)[0].strip() for c in (part.get("materials") or "").split(",") if c.strip()]
            entry = {"design_id": part.get("designID"), "materials": mats,
                     "decoration": part.get("decoration"), "ref_id": part.get("refID")}
            bones = []
            for bone in part:
                if lname(bone.tag) == "Bone":
                    bones.append({"ref_id": bone.get("refID"),
                                  "transformation": bone.get("transformation", "")})
            entry["bones"] = bones
            brick["parts"].append(entry)
            parts.append(entry)
        bricks.append(brick)
    part_counts = collections.Counter(p["design_id"] for p in parts)
    color_counts = collections.Counter(c for p in parts for c in p["materials"])
    pair_counts = collections.Counter((p["design_id"], c) for p in parts for c in (p["materials"] or [""]))
    structure = collections.Counter(lname(n.tag) for n in root.iter())
    return {
        "file": str(path), "lxfml_name": root.get("name"),
        "lxfml_version": f"{root.get('versionMajor', '?')}.{root.get('versionMinor', '?')}",
        "brick_count": len(bricks), "element_count": len(parts),
        "brick_design_counts": dict(sorted(collections.Counter(b["design_id"] for b in bricks).items())),
        "part_design_counts": dict(sorted(part_counts.items())),
        "color_element_counts": dict(sorted(color_counts.items(), key=lambda x: str(x[0]))),
        "part_color_counts": [{"design_id": d, "material": c, "count": n}
                              for (d, c), n in sorted(pair_counts.items(), key=lambda x: (str(x[0][0]), str(x[0][1])))],
        "decorated_element_count": sum(bool(p["decoration"]) for p in parts),
        "structure_counts": dict(sorted(structure.items())),
        "group_system_count": structure.get("GroupSystem", 0),
        "rigid_system_count": structure.get("RigidSystem", 0),
        "rigid_count": structure.get("Rigid", 0),
        "joint_count": structure.get("Joint", 0),
        "bones_count": structure.get("Bone", 0),
        "bricks": bricks,
    }


def parse_mpd(path: pathlib.Path) -> dict:
    """Read type-1 part placements from MPD/LDRAW text, retaining subfiles."""
    current = "(implicit)"
    models: collections.Counter = collections.Counter()
    pairs: collections.Counter = collections.Counter()
    for raw in path.read_text(errors="replace").splitlines():
        line = raw.strip()
        if line.upper().startswith("0 FILE "):
            current = line[7:].strip()
            models[current] += 0
            continue
        if line.startswith("1 "):
            cols = line.split(maxsplit=14)
            if len(cols) == 15:
                color, part = cols[1], cols[14].replace("\\", "/").rsplit("/", 1)[-1]
                models[current] += 1
                pairs[(part.lower(), color)] += 1
    return {"submodels": dict(models), "element_count": sum(models.values()),
            "part_color_counts": [{"part": p, "color": c, "count": n}
                                  for (p, c), n in sorted(pairs.items())]}


def compare(source: dict, converted: dict, mapping_path: pathlib.Path | None,
            ldconfig_path: pathlib.Path | None) -> dict:
    mapping: dict[tuple[str, str], set[tuple[str, str]]] = collections.defaultdict(set)
    if mapping_path and mapping_path.exists():
        records = json.loads(mapping_path.read_text())
        for rec in records:
            ldd, ldraw = rec.get("ldd", {}), rec.get("ldraw", {})
            design = str(ldd.get("designId", ""))
            mats = str(ldd.get("materials", ""))
            filename = str(ldraw.get("filename", "")).lower()
            colors = ldraw.get("colors", [])
            if design and filename:
                if mats:
                    mapping[(design, mats)].add((filename, str(colors[0]) if colors else ""))
                mapping[(design, "")].add((filename, str(colors[0]) if colors else ""))
    converted_pairs = collections.Counter((x["part"], x["color"]) for x in converted["part_color_counts"] for _ in range(x["count"]))
    lego_to_ldraw: dict[str, str] = {}
    if ldconfig_path and ldconfig_path.exists():
        pending = None
        for line in ldconfig_path.read_text(errors="replace").splitlines():
            m = __import__("re").search(r"LEGOID\s+(\d+)", line)
            if m:
                pending = m.group(1)
            m = __import__("re").search(r"!COLOUR\s+.+?\s+CODE\s+(\d+)", line)
            if m and pending is not None:
                lego_to_ldraw[pending] = m.group(1)
                pending = None
    translated = collections.Counter()
    unresolved = []
    for row in source["part_color_counts"]:
        design, material, count = str(row["design_id"]), str(row["material"]), row["count"]
        candidates = mapping.get((design, f":0"), set()) or mapping.get((design, ""), set())
        if not candidates:
            unresolved.append({"design_id": design, "material": material, "count": count})
            continue
        # Keep ambiguous mappings explicit; do not guess the converted color.
        if len(candidates) != 1:
            unresolved.append({"design_id": design, "material": material, "count": count,
                               "mapping_candidates": sorted(candidates)})
            continue
        filename, mapped_color = next(iter(candidates))
        color = mapped_color or lego_to_ldraw.get(material, "")
        if not color:
            unresolved.append({"design_id": design, "material": material, "count": count,
                               "reason": "no LDraw color mapping"})
            continue
        translated[(filename, color)] += count
    all_keys = sorted(set(translated) | set(converted_pairs))
    rows = []
    for key in all_keys:
        a, b = translated[key], converted_pairs[key]
        if a != b:
            rows.append({"ldraw_part": key[0], "ldraw_color": key[1], "source_expected": a, "converted": b, "delta": b-a})
    color_source = collections.Counter()
    color_converted = collections.Counter()
    for row in source["part_color_counts"]:
        code = lego_to_ldraw.get(str(row["material"]))
        if code:
            color_source[code] += row["count"]
    for row in converted["part_color_counts"]:
        color_converted[row["color"]] += row["count"]
    color_differences = [{"ldraw_color": code, "source_expected": color_source[code],
                          "converted": color_converted[code], "delta": color_converted[code]-color_source[code]}
                         for code in sorted(set(color_source) | set(color_converted))
                         if color_source[code] != color_converted[code]]
    return {"comparison_basis": "LXFML LEGO colour IDs mapped through installed Studio LDConfig; design-to-part candidates through installed Studio mapping; converted MPD type-1 records",
            "mapped_source_element_count": sum(translated.values()),
            "converted_element_count": sum(converted_pairs.values()),
            "source_element_count": source["element_count"],
            "piece_count_match": source["element_count"] == sum(converted_pairs.values()),
            "source_color_counts_ldraw": dict(sorted(color_source.items())),
            "converted_color_counts_ldraw": dict(sorted(color_converted.items())),
            "color_differences": color_differences,
            "unmapped_or_ambiguous_source_groups": unresolved,
            "differences": rows,
            "match": not unresolved and not rows and not color_differences and sum(translated.values()) == sum(converted_pairs.values())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source_root", type=pathlib.Path, help="directory containing the 41 LXF files and manifest")
    ap.add_argument("--output", type=pathlib.Path, required=True, help="JSON inventory/report output path")
    ap.add_argument("--compare", type=pathlib.Path, help="converted Hover Scout .mpd file to compare")
    ap.add_argument("--studio-mapping", type=pathlib.Path,
                    default=pathlib.Path("/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json"))
    ap.add_argument("--ldconfig", type=pathlib.Path,
                    default=pathlib.Path("/Applications/Studio 2.0/ldraw/LDConfig.ldr"))
    args = ap.parse_args()
    manifest_path = next(iter(args.source_root.glob("*Manifest*results*.json")), None)
    if not manifest_path:
        ap.error("could not find *Manifest*results*.json in source_root")
    manifest = json.loads(manifest_path.read_text())
    records = [r for r in manifest.get("set_registry", []) if r.get("local_file")]
    models, failures = [], []
    for record in records:
        path = args.source_root / record["local_file"]
        try:
            data = parse_lxf(path)
            data.update({"set": record.get("set"), "name": record.get("name"),
                         "theme": record.get("theme"), "source_author": record.get("author"),
                         "source_sha256": record.get("source_verification", {}).get("sha256"),
                         "known_part_notes": record.get("source_verification", {}).get("known_part_substitutions")})
            models.append(data)
        except Exception as exc:
            failures.append({"set": record.get("set"), "file": record.get("local_file"), "error": str(exc)})
    hover = next((m for m in models if m.get("set") == "4910"), None)
    out = {"schema": "lego-space-rts.lxfml-inventory.v1", "manifest": str(manifest_path),
           "expected_models": len(records), "processed_models": len(models), "failures": failures,
           "models": models, "comparison_4910": None}
    if args.compare and hover:
        out["comparison_4910"] = compare(hover, parse_mpd(args.compare), args.studio_mapping, args.ldconfig)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"LXFML inventory: {len(models)}/{len(records)} models; failures={len(failures)}; output={args.output}")
    if out["comparison_4910"] is not None:
        print("4910 comparison: " + ("PASS" if out["comparison_4910"]["match"] else "REVIEW_REQUIRED"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
