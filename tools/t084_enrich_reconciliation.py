#!/usr/bin/env python3
"""Evidence-gated enrichment of the existing T084 LXF reconciliation.

This is a read-only consumer of the first-pass catalog. It does not regenerate
LDraw geometry, alter source models, or grant production authorization.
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

from t084_reconcile_source import csv_rows, ldd_colors


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def catalog_parts(folder: Path) -> dict:
    with gzip.open(folder / "parts.csv.gz", "rt", encoding="utf-8-sig") as stream:
        return {row["part_num"]: row for row in csv.DictReader(stream)}


def group_by_brick(model: dict) -> dict:
    groups = defaultdict(list)
    for part in model["parts"]:
        groups[part["source_brick_ref"]].append(part)
    return groups


def research_case(case: dict, part_catalog: dict, qa: dict | None) -> dict:
    """Route every case through catalog evidence; never infer physical identity."""
    design = str(case["signature"][1]) if len(case["signature"]) > 1 else ""
    candidates = case["canonical_candidates"]
    source = part_catalog.get(design)
    placed = (qa or {}).get("placements", {}).get(case["source_parts"][0], {}) if case["source_parts"] else {}
    ldraw_name = placed.get("chosen_ldraw")
    known = [{"part_num": c, "name": part_catalog.get(c, {}).get("name")} for c in candidates]
    identity = case["identity_class"]
    if identity == "exact_official_part":
        finding = "EXACT_ID_COLOR_OR_QUANTITY_DELTA"
        next_step = "Reconcile colour and inventory quantity; geometry identity already matches."
    elif identity == "mold_family_candidate":
        finding = "SAME_NUMBER_MOLD_CANDIDATE"
        next_step = "Confirm physical mold from source decoration, connection shape or instructions."
    elif identity == "decorated_print_variant":
        finding = "DECORATION_CANDIDATE"
        next_step = "Compare source decoration with official inventory print."
    elif identity == "single_part_proxy_candidate":
        finding = "ALTERNATE_RELATION_NOT_PHYSICAL_EQUIVALENCE"
        next_step = "Compare actual shape, footprint and instruction placement."
    elif source:
        finding = "CATALOG_PART_WITHOUT_SET_MATCH"
        next_step = "Check source-only quantity, colour and nearby unmatched official elements."
    elif ldraw_name and placed.get("effective_overlay_geometry_status") not in {"BLOCKED", None}:
        finding = "LDRAW_GEOMETRY_WITHOUT_INVENTORY_MATCH"
        next_step = "A renderable LDraw mapping exists; canonical set identity remains unproved."
    else:
        finding = "NO_CATALOG_PART_ID"
        next_step = "Inspect LXF/LDraw mapping and source construction before considering a substitute."
    return {"case_id": case["id"], "signature": case["signature"], "source_part_count": case["source_part_count"],
            "sets": case["sets"], "catalog_source_name": source["name"] if source else None,
            "catalog_candidates": known, "source_ldraw_mapping": ldraw_name,
            "ldraw_mapping_status": placed.get("effective_mapping_status"),
            "finding": finding, "next_step": next_step,
            "evidence": ["pinned Rebrickable parts.csv", "existing set inventory reconciliation",
                         "existing LDraw library audit placement"],
            "decision": "RESEARCH_REQUIRED" if finding in {"NO_CATALOG_PART_ID", "CATALOG_PART_WITHOUT_SET_MATCH",
                                                     "LDRAW_GEOMETRY_WITHOUT_INVENTORY_MATCH"} else "REVIEW_REQUIRED"}


def score_aero(cluster: dict, model: dict) -> dict:
    """Score is a review priority, not permission to replace a physical part."""
    missing = [x for x in model["unmatched_official_inventory"] if x["part_num"] in cluster["canonical_candidates"]]
    missing_qty = sum(x["unmatched_quantity"] for x in missing)
    same_count = len([x for x in model["proxy_clusters"] if x["id"].startswith(model["set"] + ":proxy:aero-tube:")])
    axes = [hi - lo for lo, hi in cluster["spatial_bounds_ldd"]]
    score = 2 + int(len(cluster["source_parts"]) >= 20) + int(same_count == missing_qty)
    return {"score": score, "max_score": 7, "signals": {
        "official_missing_quantity": missing_qty, "source_spatial_clusters": same_count,
        "cluster_segment_count": len(cluster["source_parts"]), "cluster_bounds_ldd": cluster["spatial_bounds_ldd"],
        "cluster_extent_ldd": [round(x, 3) for x in axes],
        "quantity_match": same_count == missing_qty},
        "missing_evidence": ["official instruction placement", "end-to-end length and orientation", "physical mould and colour"],
        "decision": "REVIEW_REQUIRED"}


def mixed_proxy_candidates(model: dict, part_catalog: dict, claimed: set[str]) -> list[dict]:
    """Find nearby mixed source-only parts; rank but never infer substitution.

    The source positions are LDD part origins, not solid bounds. A proximity
    hit is therefore only a search lead for instruction/geometry comparison.
    """
    loose = [p for p in model["parts"] if p["identity_class"] == "unresolved_source_identity"
             and p["source_part"] not in claimed and p["semantic_kind"] != "character"]
    if len(loose) < 2:
        return []
    parent = list(range(len(loose)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, p in enumerate(loose):
        for j in range(i):
            q = loose[j]
            if p["semantic_assembly"] != q["semantic_assembly"]:
                continue
            if p["source_brick_ref"] == q["source_brick_ref"] or math.dist(
                    p["source_position_ldd"], q["source_position_ldd"]) <= 0.7:
                parent[root(i)] = root(j)
    groups = defaultdict(list)
    for i, p in enumerate(loose):
        groups[root(i)].append(p)
    missing = model["unmatched_official_inventory"]
    findings = []
    for group in groups.values():
        if not 2 <= len(group) <= 8 or len({p["source_design_id"] for p in group}) < 2:
            continue
        if len({p["semantic_assembly"] for p in group}) != 1:
            continue
        source_words = set()
        for p in group:
            source_words |= set(re.findall(r"[a-z]{4,}", part_catalog.get(p["source_design_id"], {}).get("name", "").lower()))
        source_words -= {"with", "small", "large", "brick", "plate", "technic",
                         "round", "corner", "base", "top", "bottom", "hole", "pin",
                         "stud", "studs", "special", "tile", "slope", "modified"}
        candidates = []
        for row in missing:
            name = part_catalog.get(row["part_num"], {}).get("name", "")
            words = set(re.findall(r"[a-z]{4,}", name.lower()))
            overlap = sorted(source_words & words)
            same_brick = len({p["source_brick_ref"] for p in group}) == 1
            same_material = len({p["source_material"].split(",")[0] for p in group}) == 1
            score = 1 + int(same_brick) * 2 + int(same_material) + min(len(overlap), 2) + int(" with " in name.lower())
            if score >= 4 and overlap:
                candidates.append({"official_part": row["part_num"], "official_name": name,
                                   "inventory_shortfall": row["unmatched_quantity"], "score": score,
                                   "name_overlap": overlap})
        if candidates:
            candidates.sort(key=lambda c: (-c["score"], c["official_part"]))
            findings.append({"id": f"{model['set']}:mixed-proxy-lead:{len(findings)}",
                             "kind": "MIXED_DESIGN_SPATIAL_LEAD", "source_parts": sorted(p["source_part"] for p in group),
                             "source_designs": sorted({p["source_design_id"] for p in group}),
                             "official_candidates": candidates[:5], "decision": "REVIEW_REQUIRED",
                             "evidence": ["same LXF Brick or nearby source origins", "unmatched official inventory",
                                          "component-name overlap where available"],
                             "missing_evidence": ["official instruction placement", "physical shape and footprint",
                                                  "colour match to catalog and source", "canonical quantity allocation"]})
    return findings


def geometry_trace(cluster: dict, qa: dict | None) -> dict:
    if qa is None:
        return {"status": "NOT_AVAILABLE"}
    items = []
    for pid in cluster["source_parts"]:
        row = qa.get("placements", {}).get(pid, {})
        chosen = row.get("chosen_ldraw")
        filename = ("parts/" + chosen.lower()) if chosen else None
        file_row = qa.get("files", {}).get(filename or "", {})
        revision = file_row.get("official") or file_row.get("installed") or {}
        items.append({"source_part": pid, "ldraw_file": filename,
                      "library_geometry_status": row.get("effective_overlay_geometry_status") or
                          row.get("library_geometry_status"),
                      "dependency_fingerprint": row.get("effective_dependency_fingerprint"),
                      "ldraw_direct_local_bounds": revision.get("direct_bounds"),
                      "bounds_scope": "direct polygons only; not a full transformed solid or connection footprint"})
    return {"status": "TRACE_ONLY", "source_parts": items,
            "comparison_limit": "full transformed closure bounds and connector positions are unavailable in this static catalog"}


def enrich_model(model: dict, parts: dict, instruction_evidence: dict, qa: dict | None,
                 color_map: dict) -> dict:
    set_num = model["set"]
    by_id = {p["source_part"]: p for p in model["parts"]}
    assembly_map = {a["id"]: a for a in model["semantic_assemblies"]}
    decisions = {}
    composites = []
    # 298c01/02 are factory lever assemblies (base 4592 + lever 4593),
    # not a fan-authored recreation of an obsolete mould. Source Brick refID
    # proves the two subparts share a logical LXF brick. Never generalise this
    # mapping to differently coloured levers or a different inventory item.
    lever_missing = Counter({x["part_num"]: x["unmatched_quantity"] for x in model["unmatched_official_inventory"]
                             if x["part_num"] in {"298c01", "298c02"}})
    lever_groups = defaultdict(list)
    for brick, group in group_by_brick(model).items():
        if Counter(p["source_design_id"] for p in group) == Counter({"4592": 1, "4593": 1}):
            lever = next(p for p in group if p["source_design_id"] == "4593")
            canonical = {"24": "298c01", "26": "298c02"}.get(lever["source_material"].split(",")[0])
            if canonical:
                lever_groups[canonical].append((brick, group))
    for canonical, grouped in lever_groups.items():
        if lever_missing[canonical] != len(grouped):
            continue
        for brick, group in grouped:
            ids = sorted(p["source_part"] for p in group)
            cluster_id = f"{set_num}:factory-assembly:{canonical}:{brick}"
            composites.append({"id": cluster_id, "kind": "FACTORY_COMPOSITE_ELEMENT", "source_parts": ids,
                               "canonical_part": canonical, "reversible": True, "decision": "ACCEPTED_LOGICAL_IDENTITY",
                               "evidence": [f"official inventory {canonical} quantity equals matching LXF Brick groups",
                                            "same LXF Brick refID contains exactly 4592 base and 4593 lever",
                                            f"Rebrickable {canonical}: {parts[canonical]['name']}",
                                            "LXF lever material 24 yellow or 26 black matches inventory variant",
                                            "BrickLink describes the equivalent assembled 4592/4593 lever"]})
            for pid in ids:
                decisions[pid] = {"canonical_identity": canonical, "substitution_decision": "FACTORY_COMPOSITE_ELEMENT",
                                  "proxy_cluster": cluster_id, "decision_status": "PASS_LOGICAL_IDENTITY",
                                  "production_geometry_policy": "choose correct assembly geometry after print and mould review"}
    # LDraw's official 73983.dat contains exactly 2429.dat and 2430.dat.
    # Match each inventory colour/quantity to same-colour two-part LXF Brick
    # groups. This is again an assembled catalog element, not a fan proxy.
    hinge_groups = []
    for brick, group in group_by_brick(model).items():
        if Counter(p["source_design_id"] for p in group) != Counter({"2429": 1, "2430": 1}):
            continue
        materials = {p["source_material"].split(",")[0] for p in group}
        if len(materials) == 1:
            hinge_groups.append((brick, group, next(iter(materials))))
    for row in model["unmatched_official_inventory"]:
        if row["part_num"] != "73983":
            continue
        matching = [(brick, group) for brick, group, material in hinge_groups
                    if row["color_id"] in color_map.get(material, set())]
        if len(matching) != row["unmatched_quantity"]:
            continue
        for brick, group in matching:
            ids = sorted(p["source_part"] for p in group)
            cluster_id = f"{set_num}:factory-assembly:73983:{brick}"
            composites.append({"id": cluster_id, "kind": "FACTORY_COMPOSITE_ELEMENT", "source_parts": ids,
                               "canonical_part": "73983", "canonical_color_id": row["color_id"],
                               "reversible": True, "decision": "ACCEPTED_LOGICAL_IDENTITY",
                               "evidence": ["official inventory 73983 colour/quantity equals matching LXF Brick groups",
                                            "both source subparts share one LXF Brick and one mapped colour",
                                            "official LDraw 73983.dat references exactly 2429.dat and 2430.dat",
                                            "BrickLink 2429c01 lists 73983 as alternate complete assembly ID"]})
            for pid in ids:
                decisions[pid] = {"canonical_identity": "73983", "substitution_decision": "FACTORY_COMPOSITE_ELEMENT",
                                  "proxy_cluster": cluster_id, "decision_status": "PASS_LOGICAL_IDENTITY",
                                  "production_geometry_policy": "preserve source hinge rotation; logical assembly identity only"}
    for cluster in model["proxy_clusters"]:
        if not cluster["id"].startswith(set_num + ":proxy:aero-tube:"):
            continue
        scored = score_aero(cluster, model)
        member_ids = [pid if pid.startswith(set_num + ":") else f"{set_num}:{pid}"
                      for pid in cluster["source_parts"]]
        composites.append({"id": cluster["id"], "kind": "POSSIBLE_FAN_COMPOSITE_PROXY",
                           "source_parts": member_ids, "canonical_candidates": cluster["canonical_candidates"],
                           "reversible": True, **scored})
        for pid in member_ids:
            decisions[pid] = {"canonical_identity": None, "substitution_decision": "UNRESOLVED_COMPOSITE_PROXY",
                              "proxy_cluster": cluster["id"], "decision_status": "REVIEW_REQUIRED",
                              "production_geometry_policy": "do not substitute segment chain for physical tube"}
    composites.extend(mixed_proxy_candidates(model, parts, set(decisions)))
    for cluster in composites:
        cluster["ldraw_geometry_trace"] = geometry_trace(cluster, qa)

    nonfig = [a for a in model["semantic_assemblies"] if a["kind"] != "character"]
    figures = [a for a in model["semantic_assemblies"] if a["kind"] == "character"]
    target = [t for t in model["t083_target_candidates"] if t["mode"] == "SOURCE_LOCKED"]
    semantic = []
    resolved_boundary = False
    major_boundary_resolved = False
    for assembly in model["semantic_assemblies"]:
        role, target_id, confidence = "REVIEW_REQUIRED", None, "INSUFFICIENT_EVIDENCE"
        evidence = ["LXF component and figure grouping"]
        if assembly["kind"] == "character":
            role, confidence = "PILOT_OR_CREW", "FIGURE_GROUP_EVIDENCE"
            target_id = assembly.get("production_target")
            evidence.append("figure body/head source grouping; seat pose is not authority")
            if not target_id and len(figures) == 1 and len(target) == 1 and re.search(
                    r"\b(operator|driver|pilot)\b", target[0]["appearance_summary"], re.IGNORECASE):
                target_id, confidence = target[0]["stable_id"], "T083_EXPLICIT_OPERATOR_SCOPE"
                evidence.append("T083 explicitly includes one operator/driver/pilot in the source-locked target")
        elif len(nonfig) == 1 and len(target) == 1:
            role, target_id, confidence = "PRODUCTION_UNIT", target[0]["stable_id"], "T083_UNIQUE_BUILD"
            evidence.append("one non-character build and one T083 SOURCE_LOCKED target")
        elif set_num == "4920":
            # The three-part disconnected cluster is a rock boulder with its
            # crystal. T083 explicitly retains source cargo in the Rapid Rider
            # target, so connectivity alone must not exclude it.
            if assembly["id"].endswith(":source-assembly:1"):
                role, target_id, confidence = "PRODUCTION_UNIT", target[0]["stable_id"], "OFFICIAL_AND_T083"
            elif assembly["id"].endswith(":source-assembly:0") and {
                    by_id[f"{set_num}:{pid}"]["source_design_id"] for pid in assembly["members"]} == {
                    "30293", "30294", "30385"}:
                role, target_id, confidence = "EQUIPMENT_INCLUDED_WITH_UNIT", target[0]["stable_id"], "OFFICIAL_AND_T083"
            evidence.extend(instruction_evidence.get("4920", []))
        elif set_num in {"7646", "7647"} and instruction_evidence.get(set_num):
            # Verified official instruction covers show two different vehicles
            # in each set. The local LXF components have matching distinct
            # black/lime versus white/orange palettes. Small disconnected
            # props stay unresolved, so only the major craft boundary closes.
            main_id = "2"
            secondary_id = "4" if set_num == "7646" else "0"
            if assembly["id"].endswith(":source-assembly:" + main_id):
                role, target_id, confidence = "PRODUCTION_UNIT", target[0]["stable_id"], "OFFICIAL_COVER_AND_T083"
            elif assembly["id"].endswith(":source-assembly:" + secondary_id):
                role, confidence = "SECONDARY_PRODUCTION_UNIT", "OFFICIAL_SEPARATE_CRAFT"
            evidence.extend(instruction_evidence[set_num])
            major_boundary_resolved = True
        elif set_num == "4910":
            # T083 source audit explicitly separates page 1 Hover Scout and
            # page 2 worksite/scanner station. Prior 29+19 source split agrees.
            if assembly["id"].endswith(":source-assembly:0"):
                role, target_id, confidence = "PRODUCTION_UNIT", target[0]["stable_id"], "OFFICIAL_AND_T083"
            elif assembly["id"].endswith(":source-assembly:1"):
                role, confidence = "SEPARATE_EQUIPMENT", "OFFICIAL_AND_T083"
            evidence.extend(instruction_evidence.get("4910", []))
        elif len(target) == 1 and target[0]["mode"] == "SOURCE_LOCKED":
            # Small disconnected elements are still kept as review. The
            # dominant component may be a vehicle candidate, never accepted
            # merely because it is the largest graph component.
            if assembly["kind"] == "primary_vehicle_or_building_candidate":
                evidence.append("T083 target and major source component suggest a candidate only")
        semantic.append({"id": assembly["id"], "source_part_count": len(assembly["members"]),
                         "role": role, "production_target": target_id, "confidence": confidence,
                         "attachment_policy": "T083 seat/attachment target; ignore source LXF pose" if
                             role == "PILOT_OR_CREW" and target_id else None,
                         "evidence": evidence})
    if len(nonfig) == 1:
        resolved_boundary = True
    elif set_num in {"4910", "4920"}:
        resolved_boundary = all(a["role"] != "REVIEW_REQUIRED" for a in semantic if a["id"] in {x["id"] for x in nonfig})
    semantic_by_id = {a["id"]: a for a in semantic}
    enriched_parts = []
    for p in model["parts"]:
        pid = p["source_part"]
        override = decisions.get(pid)
        original = p["canonical_identity"]
        substitution = "NONE"
        decision_status = p["identity_status"]
        if p["identity_class"] == "modern_mold_same_logical_part" and decision_status == "IDENTITY_PASS":
            substitution = "ACCEPTABLE_MODERN_MOLD"
        elif p["identity_class"] == "mold_family_candidate":
            substitution = "UNRESOLVED_MOLD_FAMILY"
        elif p["identity_class"] == "decorated_print_variant":
            substitution = "DECORATION_PROXY"
        elif p["identity_class"] == "single_part_proxy_candidate":
            substitution = "UNRESOLVED_SINGLE_PART_SUBSTITUTE"
        elif p["identity_class"] == "unresolved_source_identity":
            substitution = "UNRESOLVED_SOURCE_IDENTITY"
        if override:
            original = override["canonical_identity"]
            substitution = override["substitution_decision"]
            decision_status = override["decision_status"]
        role = semantic_by_id[p["semantic_assembly"]]
        exclusion_reason = None
        if not role["production_target"]:
            exclusion_reason = {
                "REVIEW_REQUIRED": "assembly ownership or target scope still requires evidence",
                "SECONDARY_PRODUCTION_UNIT": "separate official machine; no accepted T083 target in this manifest",
                "SEPARATE_EQUIPMENT": "separate official equipment outside this vehicle target",
                "PILOT_OR_CREW": "separate crew; canonical target attachment not evidenced here",
            }.get(role["role"], "not in this T083 target")
        enriched_parts.append({"source_part": pid, "source_design_id": p["source_design_id"],
                               "source_material": p["source_material"], "source_decoration": p["source_decoration"],
                               "canonical_identity": original, "identity_candidates": p["canonical_candidates"],
                               "substitution_decision": substitution, "decision_status": decision_status,
                               "proxy_cluster": override["proxy_cluster"] if override else p["proxy_cluster"],
                               "semantic_assembly": role["id"], "semantic_role": role["role"],
                               "production_target": role["production_target"],
                               "exclusion_reason": exclusion_reason,
                               "evidence": p["evidence"] + (override.get("evidence", []) if override else []) + role["evidence"]})
    if len(enriched_parts) != model["source_parts"] or len({p["source_part"] for p in enriched_parts}) != model["source_parts"]:
        raise ValueError(f"{set_num}: source coverage or ownership mismatch")
    return {"set": set_num, "source_file_sha256": model["source_file_sha256"],
            "source_parts": model["source_parts"], "composites": composites, "semantic_assemblies": semantic,
            "assembly_boundary_resolved": resolved_boundary,
            "major_craft_boundary_resolved": major_boundary_resolved or resolved_boundary, "parts": enriched_parts}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reconciliation", type=Path, required=True)
    ap.add_argument("--review-queue", type=Path, required=True)
    ap.add_argument("--csv-dir", type=Path, required=True)
    ap.add_argument("--geometry-catalog", type=Path)
    ap.add_argument("--ldconfig", type=Path, required=True)
    ap.add_argument("--official-7646-pdf", type=Path)
    ap.add_argument("--official-7647-pdf", type=Path)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    original = json.loads(args.reconciliation.read_text())
    queue = json.loads(args.review_queue.read_text())["cases"]
    catalog = catalog_parts(args.csv_dir)
    colors = {row["id"]: row for row in csv_rows(args.csv_dir, "colors")}
    color_map = ldd_colors(args.ldconfig, colors)
    qa = json.loads(args.geometry_catalog.read_text()) if args.geometry_catalog else None
    instruction_evidence = {"4910": [
        "T083 Hover Scout source audit: official 4910 instruction page 1 Scout, page 2 separate station",
        "Docs/Development/M85UnitDesign/Batch01RockRaiders/hover_scout.md lines 90-101",
        "https://www.lego.com/en-us/service/building-instructions/4910"],
        "4920": ["T083 Rapid Rider approved target retains exact source cargo",
                 "Docs/Development/M85UnitDesign/Batch01RockRaiders/rapid_rider.md line 9",
                 "source cluster 30293+30294+30385 is a rock boulder with crystal"]}
    for set_num, pdf, url in (("7646", args.official_7646_pdf,
                                "https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4534848.pdf"),
                               ("7647", args.official_7647_pdf,
                                "https://www.lego.com/en-us/service/building-instructions/7647")):
        if pdf and pdf.is_file():
            instruction_evidence[set_num] = [f"official LEGO instruction cover: {url}",
                f"local PDF SHA-256 {digest(pdf)}",
                "cover shows two separate black/lime and white/orange craft; T083 identifies the target palette"]
    models = {s: enrich_model(m, catalog, instruction_evidence, qa, color_map) for s, m in original["models"].items()}
    research = [research_case(c, catalog, qa) for c in queue if c["resolution_route"] == "FURTHER_CATALOG_OR_SOURCE_RESEARCH"]
    research.sort(key=lambda x: (-x["source_part_count"], x["case_id"]))
    part_outcomes = {p["source_part"]: p for m in models.values() for p in m["parts"]}
    source_cases = {c["id"]: c for c in queue}
    for finding in research:
        members = source_cases[finding["case_id"]]["source_parts"]
        if members and all(part_outcomes[pid]["decision_status"] == "PASS_LOGICAL_IDENTITY" for pid in members):
            finding["decision"] = "RESOLVED_FACTORY_COMPOSITE"
            finding["next_step"] = "None for logical identity; geometry and hinge orientation remain separate gates."
    direct_human = [c for c in queue if c["resolution_route"] == "HUMAN_VARIANT_OR_PROXY_DECISION"]
    direct_human_resolved = [c for c in direct_human if all(
        part_outcomes[pid]["decision_status"] == "PASS_LOGICAL_IDENTITY" for pid in c["source_parts"])]
    resolved_ids = {c["id"] for c in direct_human_resolved}
    human_queue = [{"kind": "IDENTITY_VARIANT_OR_PROXY", "case_id": c["id"],
                    "source_part_count": c["source_part_count"], "sets": c["sets"],
                    "signature": c["signature"], "canonical_candidates": c["canonical_candidates"],
                    "reason": "variant, print or physical proxy not established by inventory and geometry audit"}
                   for c in direct_human if c["id"] not in resolved_ids]
    for s, model in models.items():
        old = original["models"][s]
        if old["t083_target_candidates"] and sum(a["kind"] != "character" for a in old["semantic_assemblies"]) > 1 and not model["assembly_boundary_resolved"]:
            human_queue.append({"kind": "ASSEMBLY_BOUNDARY", "set": s, "source_part_count": model["source_parts"],
                                "major_craft_boundary_resolved": model["major_craft_boundary_resolved"],
                                "unresolved_assemblies": [a["id"] for a in model["semantic_assemblies"] if a["role"] == "REVIEW_REQUIRED"],
                                "reason": "official instruction/source evidence does not yet define complete target scope"})
    human_queue.sort(key=lambda c: (-c["source_part_count"], c.get("case_id", c.get("set", ""))))
    manifests = {}
    for s, model in models.items():
        for target in original["models"][s]["t083_target_candidates"]:
            if target["mode"] == "ORIGINAL_EXTENDED":
                continue
            target_id = target["stable_id"]
            key = f"{s}:{target_id}"
            included = [{k: p[k] for k in ("source_part", "canonical_identity", "substitution_decision",
                                            "decision_status", "proxy_cluster", "semantic_assembly", "semantic_role")}
                        for p in model["parts"] if p["production_target"] == target_id]
            excluded = [{"source_part": p["source_part"], "semantic_assembly": p["semantic_assembly"],
                         "semantic_role": p["semantic_role"], "reason": p["exclusion_reason"]}
                        for p in model["parts"] if p["production_target"] != target_id]
            manifests[key] = {"set": s, "target": target_id, "t083_mode": target["mode"],
                              "status": "CANDIDATE_NOT_AUTHORIZED", "production_authorized": False,
                              "source_file_sha256": model["source_file_sha256"],
                              "included_source_parts": included, "excluded_or_pending_source_parts": excluded,
                              "coverage": len(included) + len(excluded) == model["source_parts"],
                              "included_identity_review_parts": sum(p["decision_status"] not in {
                                  "IDENTITY_PASS", "LOGICAL_IDENTITY_PASS", "INVENTORY_SUPPORTED", "PASS_LOGICAL_IDENTITY"}
                                  for p in included),
                              "unresolved_assembly_boundary": not model["assembly_boundary_resolved"]}
    mixed_leads = [c for m in models.values() for c in m["composites"] if c["kind"] == "MIXED_DESIGN_SPATIAL_LEAD"]
    mixed_signatures = {(
        tuple(c["source_designs"]), tuple(x["official_part"] for x in c["official_candidates"]))
        for c in mixed_leads}
    summary = {"models": len(models), "source_parts": sum(m["source_parts"] for m in models.values()),
               "fan_composite_proxies_confirmed": 0,
               "fan_composite_proxy_candidates": sum(c["kind"] == "POSSIBLE_FAN_COMPOSITE_PROXY" for m in models.values() for c in m["composites"]),
               "mixed_design_proxy_leads": sum(c["kind"] == "MIXED_DESIGN_SPATIAL_LEAD" for m in models.values() for c in m["composites"]),
               "mixed_design_proxy_lead_signatures": len(mixed_signatures),
               "factory_composite_elements_confirmed": sum(c["kind"] == "FACTORY_COMPOSITE_ELEMENT" for m in models.values() for c in m["composites"]),
               "single_part_substitutes_confirmed": 0,
               "wrong_single_part_proxy_confirmed": 0,
               "single_part_substitute_candidates": sum(p["substitution_decision"] == "UNRESOLVED_SINGLE_PART_SUBSTITUTE" for m in models.values() for p in m["parts"]),
               "decoration_proxy_candidates": sum(p["substitution_decision"] == "DECORATION_PROXY" for m in models.values() for p in m["parts"]),
               "harmless_modern_molds_evidenced": sum(p["substitution_decision"] == "ACCEPTABLE_MODERN_MOLD" for m in models.values() for p in m["parts"]),
               "assembly_boundary_models_resolved": sum(m["assembly_boundary_resolved"] for m in models.values() if
                   original["models"][m["set"]]["t083_target_candidates"] and
                   sum(a["kind"] != "character" for a in original["models"][m["set"]]["semantic_assemblies"]) > 1),
               "major_craft_boundary_models_resolved": sum(m["major_craft_boundary_resolved"] for m in models.values() if
                   original["models"][m["set"]]["t083_target_candidates"] and
                   sum(a["kind"] != "character" for a in original["models"][m["set"]]["semantic_assemblies"]) > 1),
               "prior_boundary_review_models": original["summary"]["semantic_boundary_review_models"],
               "research_cases_examined": len(research),
               "research_cases_resolved_factory_composite": sum(x["decision"] == "RESOLVED_FACTORY_COMPOSITE" for x in research),
               "research_cases_remaining": sum(x["decision"] != "RESOLVED_FACTORY_COMPOSITE" for x in research),
               "research_findings": dict(Counter(x["finding"] for x in research)),
               "research_cases_still_without_catalog_match": sum(x["finding"] == "NO_CATALOG_PART_ID" for x in research),
               "prior_direct_human_identity_cases": len(direct_human),
               "direct_human_identity_cases_resolved": len(direct_human_resolved),
               "direct_human_identity_cases_remaining": len(direct_human) - len(direct_human_resolved),
               "boundary_human_decisions_remaining": original["summary"]["semantic_boundary_review_models"] -
                   sum(m["assembly_boundary_resolved"] for m in models.values() if
                       original["models"][m["set"]]["t083_target_candidates"] and
                       sum(a["kind"] != "character" for a in original["models"][m["set"]]["semantic_assemblies"]) > 1),
               "unresolved_direct_decision_queue_cases": len(human_queue),
               "production_manifest_candidates": len(manifests),
               "automatic_semantic_role_parts": sum(p["semantic_role"] != "REVIEW_REQUIRED" for m in models.values() for p in m["parts"]),
               "semantic_role_review_parts": sum(p["semantic_role"] == "REVIEW_REQUIRED" for m in models.values() for p in m["parts"])}
    for s in ("4910", "7310", "4970", "7646", "7317"):
        assert len(models[s]["parts"]) == original["models"][s]["source_parts"]
    args.output.mkdir(parents=True, exist_ok=True)
    result = {"schema": "t084-proxy-assembly-enrichment.v1", "status": "DIAGNOSTIC_ONLY",
              "inputs": {"reconciliation_sha256": digest(args.reconciliation), "review_queue_sha256": digest(args.review_queue),
                         "parts_csv_sha256": digest(args.csv_dir / "parts.csv.gz"),
                         "ldconfig_sha256": digest(args.ldconfig),
                         "geometry_catalog_sha256": digest(args.geometry_catalog) if args.geometry_catalog else None},
              "instruction_pdf_sha256": {k: digest(p) for k, p in (("7646", args.official_7646_pdf),
                  ("7647", args.official_7647_pdf)) if p and p.is_file()},
              "summary": summary, "models": models, "research_queue": research,
              "evidence_sources": ["https://www.lego.com/en-us/service/building-instructions/4910",
                                   "https://www.lego.com/en-gb/service/building-instructions/7317",
                                   "https://www.lego.com/en-gb/service/building-instructions/7646",
                                   "https://www.bricklink.com/v2/catalog/catalogitem.page?id=10929"]}
    (args.output / "enrichment.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    (args.output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (args.output / "decision-review-queue.json").write_text(json.dumps({"schema": "t084-proxy-assembly-decision-review.v1",
        "status": "EVIDENCE_REQUIRED_NOT_ALL_HUMAN_ONLY", "cases": human_queue}, ensure_ascii=False, indent=2) + "\n")
    (args.output / "production-manifest-candidates.json").write_text(json.dumps({"schema": "t084-production-manifest-candidates.v1",
        "status": "NOT_AUTHORIZED", "manifests": manifests}, ensure_ascii=False, indent=2) + "\n")
    manifest_folder = args.output / "production-manifests"
    manifest_folder.mkdir(exist_ok=True)
    for key, manifest in manifests.items():
        filename = key.replace(":", "--") + ".json"
        (manifest_folder / filename).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
