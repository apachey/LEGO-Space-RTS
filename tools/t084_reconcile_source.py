#!/usr/bin/env python3
"""Static, evidence-gated LXF inventory and semantic assembly reconciliation.

Reads the original LXF and a pinned local Rebrickable CSV snapshot. It never
rewrites an LXF, MPD, GLB, game asset, or T083 target.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from lego_prepare import read_lxf

CSV_NAMES = ("inventories", "inventory_parts", "inventory_minifigs", "parts", "part_relationships", "colors")
FIGURE_TORSO = {"3814"}
FIGURE_LEGS = {"3815"}
FIGURE_HEAD = {"3626", "30124", "30529", "55072"}
FIGURE_WEAR = {"2446", "2447", "30038", "23318", "769", "30377", "30530"}


def csv_rows(folder: Path, name: str):
    with gzip.open(folder / (name + ".csv.gz"), "rt", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def distance(a, b):
    return math.dist([a["matrix"][i][3] for i in range(3)], [b["matrix"][i][3] for i in range(3)])


def spatial_components(parts: list[dict], radius: float):
    parent = list(range(len(parts)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, left in enumerate(parts):
        for j in range(i):
            if distance(left, parts[j]) < radius:
                parent[root(i)] = root(j)
    grouped = defaultdict(list)
    for i, part in enumerate(parts):
        grouped[root(i)].append(part)
    return list(grouped.values())


def load_catalog(folder: Path, sets: list[str]):
    set_nums = {s + "-1" for s in sets}
    set_inv = defaultdict(list)
    for row in csv_rows(folder, "inventories"):
        if row["set_num"] in set_nums:
            set_inv[row["set_num"]].append(row)
    chosen = {s: max(set_inv[s + "-1"], key=lambda x: int(x["version"])) for s in sets if set_inv[s + "-1"]}
    primary_ids = {r["id"] for r in chosen.values()}
    figs = defaultdict(list)
    for row in csv_rows(folder, "inventory_minifigs"):
        if row["inventory_id"] in primary_ids:
            figs[row["inventory_id"]].append(row)
    fig_names = {r["fig_num"] for rows in figs.values() for r in rows}
    fig_inv = {}
    for row in csv_rows(folder, "inventories"):
        if row["set_num"] in fig_names and (row["set_num"] not in fig_inv or int(row["version"]) > int(fig_inv[row["set_num"]]["version"])):
            fig_inv[row["set_num"]] = row
    wanted = primary_ids | {r["id"] for r in fig_inv.values()}
    rows = defaultdict(list)
    for row in csv_rows(folder, "inventory_parts"):
        if row["inventory_id"] in wanted and row["is_spare"] == "False":
            rows[row["inventory_id"]].append(row)
    parts = {r["part_num"]: r for r in csv_rows(folder, "parts")}
    colors = {r["id"]: r for r in csv_rows(folder, "colors")}
    relations = defaultdict(lambda: defaultdict(set))
    for row in csv_rows(folder, "part_relationships"):
        if row["rel_type"] in {"P", "M", "A"}:
            relations[row["rel_type"]][row["parent_part_num"]].add(row["child_part_num"])
            relations[row["rel_type"]][row["child_part_num"]].add(row["parent_part_num"])
    return chosen, figs, fig_inv, rows, parts, colors, relations


def ldd_colors(config: Path, colors: dict):
    names = defaultdict(set)
    for row in colors.values():
        names[row["name"].lower().replace("-", " ").replace("_", " ")].add(row["id"])
    # Studio's LDConfig records LDD LEGOID beside each LDraw colour entry.
    result = defaultdict(set)
    legoid = None
    for line in config.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        match = re.search(r"LEGOID\s+(\d+)\s+-", line)
        if match:
            legoid = match.group(1)
        elif line.startswith("0 !COLOUR ") and legoid is not None:
            name = line.split()[2].lower().replace("_", " ").replace("-", " ")
            result[legoid] |= names.get(name, set())
            legoid = None
    return result


def target_index(registry: Path):
    root = json.loads(registry.read_text())
    index = defaultdict(list)
    repository = registry.resolve().parents[3]
    def source_numbers(value):
        if isinstance(value, list):
            return {n for item in value for n in source_numbers(item)}
        return set(re.findall(r"(?<!\d)(\d{4})(?!\d)", str(value or "")))
    for asset in root["assets"]:
        target = asset.get("productionDesignTarget") or {}
        if target.get("state") != "DIRECTOR_ACCEPTED":
            continue
        evidence = asset.get("sourceEvidence") or {}
        nums = source_numbers(evidence.get("sourceSet")) | source_numbers(evidence.get("sourceSets"))
        for field in (evidence.get("reference", ""), target.get("sourceImage", "")):
            nums |= source_numbers(field)
        manifest_ref = evidence.get("manifest")
        if manifest_ref:
            manifest_path = next((p for p in (repository / manifest_ref, registry.parent / manifest_ref)
                                  if p.is_file()), None)
            if manifest_path and manifest_path.suffix.lower() == ".json":
                manifest = json.loads(manifest_path.read_text())
                nums |= source_numbers(manifest.get("sourceSet")) | source_numbers(manifest.get("sourceSets"))
                for item in manifest.get("sources", []):
                    if item.get("authority") == "PRIMARY_OFFICIAL":
                        nums |= set(re.findall(r"/building-instructions/(\d{4})(?:\D|$)", item.get("url", "")))
        for num in nums:
            index[num].append({"stable_id": asset["stableId"], "mode": target.get("mode"), "evidence": evidence,
                               "target": target.get("artifact"), "appearance_summary": target.get("appearanceSummary", ""),
                               "source_evidence_file": str(manifest_path) if manifest_ref and manifest_path else None})
    return index


def inventory_for(set_num, chosen, figs, fig_inv, rows):
    if set_num not in chosen:
        return [], [], None
    inv = chosen[set_num]
    entries = []
    for row in rows[inv["id"]]:
        entries.append({"part_num": row["part_num"], "color_id": row["color_id"], "quantity": int(row["quantity"]), "figure": None})
    figures = []
    for fig in figs[inv["id"]]:
        f = fig_inv.get(fig["fig_num"])
        if not f:
            figures.append({"fig_num": fig["fig_num"], "status": "INVENTORY_MISSING"})
            continue
        figures.append({"fig_num": fig["fig_num"], "quantity": int(fig["quantity"]), "status": "AVAILABLE"})
        for row in rows[f["id"]]:
            entries.append({"part_num": row["part_num"], "color_id": row["color_id"], "quantity": int(row["quantity"]) * int(fig["quantity"]), "figure": fig["fig_num"]})
    return entries, figures, inv


def figure_assemblies(parts: list[dict]):
    by_id = {p["id"]: p for p in parts}
    bricks = defaultdict(list)
    for p in parts:
        bricks[p["brick_id"]].append(p)
    torsos = [b for b in bricks.values() if any(p["design_id"] in FIGURE_TORSO for p in b)]
    legs = [b for b in bricks.values() if any(p["design_id"] in FIGURE_LEGS for p in b)]
    result = []
    claimed = set()
    for torso in torsos:
        members = {p["id"] for p in torso}
        claimed |= members
        anchor = next(p for p in torso if p["design_id"] in FIGURE_TORSO)
        available = [g for g in legs if not any(p["id"] in claimed for p in g)]
        if available:
            leg = min(available, key=lambda g: min(distance(anchor, p) for p in g))
            if min(distance(anchor, p) for p in leg) <= 3.0:
                members |= {p["id"] for p in leg}
                claimed |= members
        result.append({"members": members, "anchor": anchor})
    # Life on Mars Martians use a five-piece torso/head/arm/leg construction
    # with separate LXF Brick IDs, so LXF connectivity cannot identify them.
    martian_legs = [p for p in parts if p["design_id"] == "30530"]
    for leg in martian_legs:
        result.append({"members": {leg["id"]}, "anchor": leg, "martian": True})
        claimed.add(leg["id"])
    for p in parts:
        if p["id"] in claimed or p["design_id"] not in {"30375", "30377", "30529"} or not martian_legs:
            continue
        nearby = [f for f in result if f.get("martian")]
        nearest = min(nearby, key=lambda f: distance(p, f["anchor"]))
        if distance(p, nearest["anchor"]) <= 3.2:
            nearest["members"].add(p["id"])
            claimed.add(p["id"])
    # The two-piece Mars Mission alien has a dedicated head/body pair.
    alien_bodies = [p for p in parts if p["design_id"] == "58845"]
    for body in alien_bodies:
        head = min((p for p in parts if p["design_id"] == "58844" and p["id"] not in claimed),
                   key=lambda p: distance(body, p), default=None)
        if head is not None and distance(body, head) <= 3.2:
            result.append({"members": {body["id"], head["id"]}, "anchor": body, "alien": True})
            claimed.update({body["id"], head["id"]})
    # Figure head and headwear remain independent from a vehicle even when
    # LXF's Rigid/Joint graph attaches the figure to it.
    for p in parts:
        if p["id"] in claimed or p["design_id"] not in FIGURE_HEAD | FIGURE_WEAR or not result:
            continue
        nearest = min(result, key=lambda f: distance(p, f["anchor"]))
        if distance(p, nearest["anchor"]) <= 3.0:
            nearest["members"].add(p["id"])
            claimed.add(p["id"])
    return result


def build_assemblies(set_num, source, target_candidates):
    parts = source["parts"]
    figures = figure_assemblies(parts)
    figure_ids = {pid for f in figures for pid in f["members"]}
    assemblies = []
    explicit_operator_target = [t for t in target_candidates if t["mode"] == "SOURCE_LOCKED" and
                                re.search(r"\bseated\b.{0,50}\boperator\b", t["appearance_summary"], re.IGNORECASE)]
    for i, f in enumerate(figures):
        operator_target = explicit_operator_target[0]["stable_id"] if len(figures) == 1 and len(explicit_operator_target) == 1 else None
        assemblies.append({"id": f"{set_num}:figure:{i}", "kind": "character",
                           "status": "T083_OPERATOR_SCOPE_CANDIDATE" if operator_target else "HEURISTIC",
                           "members": sorted(f["members"]), "production_target": operator_target,
                           "production_reason": "T083 explicitly depicts a seated operator; figure remains a separate assembly and source pose is not authoritative" if operator_target else
                           "separate character; source pilot placement does not merge it with a vehicle"})
    remnants = []
    for i, group in enumerate(source["connected_candidates"]):
        members = sorted(pid for pid in group if pid not in figure_ids)
        if members:
            remnants.append((i, members))
    remnant_ids = {pid for _, group in remnants for pid in group}
    if remnant_ids | figure_ids != {p["id"] for p in parts}:
        raise ValueError(f"{set_num}: semantic coverage failed")
    if remnant_ids & figure_ids:
        raise ValueError(f"{set_num}: duplicate semantic ownership")
    # A directly accepted T083 source target can identify a unique nonfigure
    # build. Multiple builds stay separate candidates until instructions define
    # the actual production boundary.
    direct = [t for t in target_candidates if t["mode"] == "SOURCE_LOCKED"]
    target = direct[0]["stable_id"] if len(direct) == 1 else None
    figure_components = {i for i, group in enumerate(source["connected_candidates"]) if set(group) & figure_ids}
    target_component = remnants[0][0] if target and len(remnants) == 1 else (
        next(iter(figure_components)) if target and len(figure_components) == 1 and
        len(remnants) == 2 and next(iter(figure_components)) in {i for i, _ in remnants} else None)
    largest_component = max(remnants, key=lambda pair: len(pair[1]))[0] if remnants else None
    for i, members in remnants:
        is_target = i == target_component
        kind = "primary_vehicle_or_building" if is_target or len(remnants) == 1 and len(members) >= 10 else (
            "primary_vehicle_or_building_candidate" if i == largest_component and len(members) >= 20 else
            "secondary_official_craft_candidate" if len(members) >= 20 else
            "equipment_or_accessory_candidate" if len(members) >= 3 else "loose_or_staging_candidate")
        assemblies.append({"id": f"{set_num}:source-assembly:{i}", "kind": kind,
                           "status": "T083_SOURCE_SCOPE_CANDIDATE" if is_target else "REVIEW_REQUIRED",
                           "members": members, "production_target": target if is_target else None,
                           "production_reason": None if is_target else "component/spatial evidence cannot establish official machine or T083 production boundary"})
    return assemblies


def reconcile_one(set_num, path, catalog, color_map, targets):
    chosen, figs, fig_inv, rows, part_names, colors, relations = catalog
    source, _ = read_lxf(path)
    entries, figures, inv = inventory_for(set_num, chosen, figs, fig_inv, rows)
    # Rebrickable may list one part/color in main and minifig inventories.
    available = Counter()
    for e in entries:
        available[(e["part_num"], e["color_id"])] += e["quantity"]
    assemblies = build_assemblies(set_num, source, targets.get(set_num, []))
    owner = {pid: a for a in assemblies for pid in a["members"]}
    source_by_id = {p["id"]: p for p in source["parts"]}
    identified = {}
    clusters = []
    for assembly in assemblies:
        if assembly["kind"] != "character":
            continue
        # Composite LXF torso/leg brick groups correspond to one official
        # figure inventory element. We only assert a canonical ID when unique.
        group_by_brick = defaultdict(list)
        for pid in assembly["members"]:
            p = source_by_id[pid]
            group_by_brick[p["brick_id"]].append(p)
        for group in group_by_brick.values():
            ids = {p["design_id"] for p in group}
            family = "torso" if "3814" in ids and len(group) >= 3 else "legs" if "3815" in ids and len(group) >= 2 else None
            if not family:
                continue
            prefix = "973" if family == "torso" else "970"
            candidates = sorted({e["part_num"] for e in entries if e["figure"] and e["part_num"].startswith(prefix)})
            cid = f"{set_num}:proxy:{family}:{group[0]['brick_id']}"
            status = "CANONICAL_ID_CANDIDATE" if len(candidates) != 1 else "INVENTORY_SUPPORTED"
            cluster = {"id": cid, "kind": "composite_multi_part_proxy", "source_parts": sorted(p["id"] for p in group),
                       "canonical_candidates": candidates, "canonical_part": candidates[0] if len(candidates) == 1 else None,
                       "status": status, "reversible": True,
                       "evidence": ["LXF Brick refID groups figure subparts", "expanded Rebrickable official minifigure inventory"],
                       "assembly": assembly["id"]}
            clusters.append(cluster)
            for p in group:
                identified[p["id"]] = ("composite_multi_part_proxy", cluster["canonical_part"], status, cid, candidates)
            if status == "INVENTORY_SUPPORTED":
                keys = [k for k in available if k[0] == candidates[0] and available[k] > 0]
                if len(keys) == 1:
                    available[keys[0]] -= 1
    # Repeated close-spaced LXF elements can be a modeled proxy for one
    # unavailable official element. Inventory count plus spatial clustering
    # yields a reversible candidate, never an automatic physical substitution.
    aero_missing = [e for e in entries if part_names.get(e["part_num"], {}).get("name", "").startswith("Aero Tube ") and available[(e["part_num"], e["color_id"])] > 0]
    source_aero = [p for p in source["parts"] if p["design_id"] == "4185"]
    if aero_missing and len(source_aero) >= 8:
        large_groups = [group for group in spatial_components(source_aero, 0.7) if len(group) >= 8]
        for group in sorted(large_groups, key=lambda g: int(g[0]["id"].split(":")[1])):
            if len(group) < 8:
                continue
            candidates = sorted({e["part_num"] for e in aero_missing})
            cid = f"{set_num}:proxy:aero-tube:{group[0]['id']}"
            cluster = {"id": cid, "kind": "composite_multi_part_proxy", "source_parts": sorted(p["id"] for p in group),
                       "canonical_candidates": candidates, "canonical_part": None,
                       "status": "INVENTORY_SPATIAL_CANDIDATE_REVIEW", "reversible": True,
                       "spatial_bounds_ldd": [[round(min(p["matrix"][axis][3] for p in group), 3), round(max(p["matrix"][axis][3] for p in group), 3)] for axis in range(3)],
                       "cluster_count": len(large_groups), "official_aero_tube_quantity": sum(e["quantity"] for e in aero_missing),
                       "evidence": ["source 4185 placements form one continuous close-spaced chain", "official inventory lists Aero Tube elements", "exact mold, length and tube endpoints not yet verified"],
                       "assembly": owner[group[0]["id"]]["id"]}
            clusters.append(cluster)
            for p in group:
                identified[p["id"]] = ("composite_multi_part_proxy", None, cluster["status"], cid, candidates)
    # Exact inventory entries take precedence over indirect relationships.
    records = []
    consumed = Counter()
    duplicate_keys = defaultdict(list)
    for p in source["parts"]:
        pid, design = p["id"], p["design_id"]
        colour = p["materials_raw"].split(",")[0]
        color_ids = color_map.get(colour, set())
        assem = owner[pid]
        if pid in identified:
            kind, canonical, status, cluster_id, candidates = identified[pid]
            evidence = ["source Brick refID", "official expanded figure inventory"]
        else:
            cluster_id = None
            possibilities = defaultdict(set)
            for e in entries:
                c = e["part_num"]
                if c == design:
                    possibilities["exact_official_part"].add(c)
                elif c in relations["P"].get(design, set()):
                    possibilities["decorated_print_variant"].add(c)
                elif c in relations["M"].get(design, set()):
                    possibilities["modern_mold_same_logical_part"].add(c)
                elif c in relations["A"].get(design, set()):
                    possibilities["single_part_proxy_candidate"].add(c)
                elif c.startswith(design) and re.fullmatch(r"[a-z][a-z0-9]*", c[len(design):]):
                    # LDD designID often omits the lettered mold revision. A
                    # same-number family is a logical candidate only; do not
                    # infer its exact physical mold from the prefix alone.
                    family = "decorated_print_variant" if "pr" in c or "pat" in c else "mold_family_candidate"
                    possibilities[family].add(c)
            categories = ("exact_official_part", "decorated_print_variant", "modern_mold_same_logical_part", "mold_family_candidate", "single_part_proxy_candidate")
            kind, candidates = "unresolved_source_identity", []
            canonical, status = None, "REVIEW_REQUIRED"
            for category in categories:
                options = sorted(possibilities[category])
                if not options:
                    continue
                kind, candidates = category, options
                eligible = [k for k in available if k[0] in options and available[k] > 0 and k[1] in color_ids]
                if len(eligible) == 1:
                    canonical = eligible[0][0]
                    available[eligible[0]] -= 1
                    consumed[canonical] += 1
                    status = "IDENTITY_PASS" if kind in ("exact_official_part", "modern_mold_same_logical_part") else (
                        "LOGICAL_IDENTITY_PASS" if kind == "mold_family_candidate" else "PRINT_OR_PROXY_REVIEW")
                    break
            if canonical is None and candidates:
                # A design hit without colour and quantity agreement cannot
                # be silently promoted to the official physical element.
                status = "COLOR_OR_QUANTITY_REVIEW"
            evidence = ["source LXF designID/material", "official set and expanded figure inventory"]
            if kind in ("decorated_print_variant", "modern_mold_same_logical_part", "single_part_proxy_candidate"):
                evidence.append("Rebrickable part relationship P/M/A or same-number decorated family")
            elif kind == "mold_family_candidate":
                evidence.append("same numeric design family in official inventory; exact mold remains unverified")
        pos = [round(p["matrix"][i][3], 5) for i in range(3)]
        key = (design, p["materials_raw"], tuple(round(p["matrix"][i][j], 5) for i in range(3) for j in range(4)))
        duplicate_keys[key].append(pid)
        records.append({"source_part": f"{set_num}:{pid}", "source_design_id": design, "source_material": p["materials_raw"],
                        "source_decoration": p.get("decoration_raw"), "source_brick_ref": p["brick_id"],
                        "source_position_ldd": pos, "canonical_identity": canonical, "identity_class": kind,
                        "canonical_candidates": candidates, "identity_status": status,
                        "identity_reason": None if canonical else (
                            "reversible multi-part candidate; physical single-part equivalence pending" if cluster_id else
                            "official inventory has no unique colour/quantity-supported match for this source Part"),
                        "proxy_cluster": cluster_id, "semantic_assembly": assem["id"], "semantic_kind": assem["kind"],
                        "production_target": assem["production_target"], "production_reason": assem["production_reason"],
                        "evidence": evidence})
    duplicates = []
    for pids in duplicate_keys.values():
        if len(pids) > 1:
            duplicates.append({"source_parts": [f"{set_num}:{pid}" for pid in pids],
                               "status": "SUSPECTED_SOURCE_ARTIFACT_REVIEW", "reason": "same design, material and complete transform; inventory surplus/intent must be checked before exclusion"})
    delta = [{"part_num": k[0], "color_id": k[1], "unmatched_quantity": q} for k, q in sorted(available.items()) if q > 0]
    extra_groups = defaultdict(list)
    for record in records:
        if record["identity_class"] == "unresolved_source_identity":
            extra_groups[(record["source_design_id"], record["source_material"].split(",")[0])].append(record["source_part"])
    source_extra = [{"design_id": design, "ldd_material": material, "source_parts": members,
                     "spatial_cluster_sizes": sorted((len(group) for group in spatial_components(
                         [source_by_id[pid.split(":", 1)[1]] for pid in members], 0.7)), reverse=True) if len(members) >= 3 else [len(members)],
                     "status": "SOURCE_ONLY_OR_UNMAPPED_REVIEW", "reason": "not found in this set inventory under an evidenced exact, print, mold or alternate relation"}
                    for (design, material), members in sorted(extra_groups.items())]
    return {"set": set_num, "source_file_sha256": digest(path), "official_inventory": {
                "provider": "Rebrickable CSV snapshot", "set_num": set_num + "-1", "inventory_id": inv["id"] if inv else None,
                "version": inv["version"] if inv else None, "url": "https://rebrickable.com/sets/" + set_num + "-1/",
                "part_rows_including_expanded_figures": len(entries), "figures": figures},
            "source_parts": len(source["parts"]), "source_components": [len(x) for x in source["connected_candidates"]],
            "t083_target_candidates": targets.get(set_num, []), "semantic_assemblies": assemblies,
            "proxy_clusters": clusters, "suspected_duplicate_groups": duplicates,
            "unmatched_official_inventory": delta, "source_extra_or_unmapped_groups": source_extra, "parts": records,
            "status": "DIAGNOSTIC_RECONCILIATION_ONLY"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--csv-dir", type=Path, required=True)
    ap.add_argument("--ldconfig", type=Path, required=True)
    ap.add_argument("--t083-registry", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    manifest = json.loads(args.manifest.read_text())
    files = {}
    for row in manifest["models"]:
        path = Path(row["file"])
        files[path.stem] = path
    if len(files) != 41:
        raise ValueError(f"expected 41 distinct source files; found {len(files)}")
    missing_csv = [n for n in CSV_NAMES if not (args.csv_dir / (n + ".csv.gz")).is_file()]
    if missing_csv:
        raise FileNotFoundError("missing pinned Rebrickable CSV: " + ", ".join(missing_csv))
    catalog = load_catalog(args.csv_dir, sorted(files))
    if len(catalog[0]) != len(files):
        raise ValueError("an official set inventory is missing for one or more source models")
    colors = ldd_colors(args.ldconfig, catalog[5])
    targets = target_index(args.t083_registry)
    results = {}
    for s in sorted(files):
        results[s] = reconcile_one(s, files[s], catalog, colors, targets)
    all_parts = [p for r in results.values() for p in r["parts"]]
    counts = Counter(p["identity_class"] for p in all_parts)
    semantic = Counter(a["kind"] for r in results.values() for a in r["semantic_assemblies"])
    case_map = defaultdict(lambda: {"source_parts": [], "sets": set(), "status": None, "identity_class": None, "canonical_candidates": []})
    for set_num, model in results.items():
        for part in model["parts"]:
            if part["identity_status"] in {"IDENTITY_PASS", "LOGICAL_IDENTITY_PASS", "INVENTORY_SUPPORTED"}:
                continue
            key = ("proxy", part["proxy_cluster"]) if part["proxy_cluster"] else (
                part["identity_status"], part["source_design_id"], part["source_material"].split(",")[0], tuple(part["canonical_candidates"]))
            case = case_map[key]
            case["source_parts"].append(part["source_part"])
            case["sets"].add(set_num)
            case["status"] = part["identity_status"]
            case["identity_class"] = part["identity_class"]
            case["canonical_candidates"] = part["canonical_candidates"]
    review_queue = []
    for i, (key, case) in enumerate(sorted(case_map.items(), key=lambda item: (-len(item[1]["source_parts"]), str(item[0])))):
        human_choice = case["status"] in {"PRINT_OR_PROXY_REVIEW", "CANONICAL_ID_CANDIDATE", "INVENTORY_SPATIAL_CANDIDATE_REVIEW"} or (
            case["status"] == "COLOR_OR_QUANTITY_REVIEW" and len(case["canonical_candidates"]) > 1)
        review_queue.append({"id": f"identity:{i:04d}", "signature": list(key), "status": case["status"],
                             "identity_class": case["identity_class"], "canonical_candidates": case["canonical_candidates"],
                             "resolution_route": "HUMAN_VARIANT_OR_PROXY_DECISION" if human_choice else "FURTHER_CATALOG_OR_SOURCE_RESEARCH",
                             "source_part_count": len(case["source_parts"]), "sets": sorted(case["sets"]),
                             "source_parts": case["source_parts"]})
    semantic_boundary_review_models = sum(bool(r["t083_target_candidates"]) and
        sum(a["kind"] != "character" for a in r["semantic_assemblies"]) > 1 for r in results.values())
    human_identity_cases = sum(c["resolution_route"] == "HUMAN_VARIANT_OR_PROXY_DECISION" for c in review_queue)
    summary = {"models": len(results), "source_parts": len(all_parts), "semantic_assemblies": sum(semantic.values()),
               "semantic_kinds": dict(semantic), "identity_classes": dict(counts),
               "semantic_boundary_review_models": semantic_boundary_review_models,
               "identity_pass_parts": sum(p["identity_status"] in {"IDENTITY_PASS", "LOGICAL_IDENTITY_PASS", "INVENTORY_SUPPORTED"} for p in all_parts),
               "identity_review_parts": sum(p["identity_status"] not in {"IDENTITY_PASS", "LOGICAL_IDENTITY_PASS", "INVENTORY_SUPPORTED"} for p in all_parts),
               "automatically_classified_identity_parts": sum(p["identity_class"] != "unresolved_source_identity" for p in all_parts),
               "unresolved_identity_parts": counts["unresolved_source_identity"],
               "deduplicated_identity_review_cases": len(review_queue),
               "human_variant_or_proxy_decisions_now": human_identity_cases,
               "further_catalog_or_source_research_cases": len(review_queue) - human_identity_cases,
               "human_semantic_boundary_decisions_now": semantic_boundary_review_models,
               "proxy_clusters": sum(len(r["proxy_clusters"]) for r in results.values()),
               "supported_composite_clusters": sum(c["status"] == "INVENTORY_SUPPORTED" for r in results.values() for c in r["proxy_clusters"]),
               "spatial_composite_candidates": sum(c["status"] == "INVENTORY_SPATIAL_CANDIDATE_REVIEW" for r in results.values() for c in r["proxy_clusters"]),
               "single_part_proxy_candidates": counts["single_part_proxy_candidate"],
               "source_extra_or_unmapped_groups": sum(len(r["source_extra_or_unmapped_groups"]) for r in results.values()),
               "suspected_duplicate_groups": sum(len(r["suspected_duplicate_groups"]) for r in results.values()),
               "production_target_part_assignments": sum(bool(p["production_target"]) for p in all_parts)}
    result = {"schema": "t084-canonical-reconciliation.v1", "status": "DIAGNOSTIC_ONLY", "inventory_license_note": "Public Rebrickable catalog snapshot; official LEGO set identities with community-maintained part data, not a LEGO factory inventory certificate.",
              "input_sha256": {n: digest(args.csv_dir / (n + ".csv.gz")) for n in CSV_NAMES},
              "ldconfig_sha256": digest(args.ldconfig), "t083_registry_sha256": digest(args.t083_registry),
              "summary": summary, "models": results, "review_queue": review_queue}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    def write_json(path, value):
        temp = path.with_suffix(path.suffix + ".tmp")
        temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
        temp.replace(path)
    write_json(args.output, result)
    write_json(args.output.parent / "summary.json", {"schema": result["schema"], "status": result["status"],
               "summary": summary, "controls": {s: {"source_parts": results[s]["source_parts"],
                   "semantic_assemblies": [{"id": a["id"], "kind": a["kind"], "source_part_count": len(a["members"]),
                                            "production_target": a["production_target"], "status": a["status"]}
                                           for a in results[s]["semantic_assemblies"]],
                   "proxy_clusters": len(results[s]["proxy_clusters"]),
                   "identity_review_parts": sum(p["identity_status"] not in {"IDENTITY_PASS", "LOGICAL_IDENTITY_PASS", "INVENTORY_SUPPORTED"} for p in results[s]["parts"])}
                   for s in ("4910", "7310", "4970", "7646", "7317")}})
    write_json(args.output.parent / "review-queue.json", {"schema": "t084-reconciliation-review-queue.v1",
               "case_count": len(review_queue), "cases": review_queue})
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
