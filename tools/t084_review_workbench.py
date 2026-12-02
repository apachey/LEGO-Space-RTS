#!/usr/bin/env python3
"""Build an evidence-limited T084 review queue and exact assembly isolation map.

Consumes existing reconciliation/diagnostic artifacts; never grants production use.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
import csv
import gzip
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
RECON = ROOT / "Artifacts/T084-Reconciliation/reconciliation.json"
ENRICH = ROOT / "Artifacts/T084-Reconciliation/enrichment/enrichment.json"
QA = ROOT / "Artifacts/T084-Library-QA/catalog.json"
CONVERTED = ROOT / "Artifacts/T084-Library-QA/converted"
GLBS = ROOT / "Artifacts/T084-Library-QA/library-viewer/output"
OUT = ROOT / "Artifacts/T084-Reconciliation/workbench"
CSV = ROOT / "Artifacts/T084-Reconciliation/source-data"
UI = ROOT / "tools/t084_review_ui"


def install_ui():
    """Refresh presentation/server only; never touch review data or overrides."""
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "review.css", "review.js", "viewer.js", "session.mjs", "server.mjs"):
        shutil.copyfile(UI / name, OUT / name)
    print("Workbench UI installed; review data and overrides preserved.")


def read(path: Path):
    return json.loads(path.read_text())


def write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory_counts():
    totals = defaultdict(Counter)
    with gzip.open(CSV / "inventory_parts.csv.gz", "rt", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if row["is_spare"].lower() in {"false", "f", "0"}:
                totals[row["inventory_id"]][row["part_num"]] += int(row["quantity"])
    return totals


def case_category(finding: str, identity_class: str):
    if finding == "EXACT_ID_COLOR_OR_QUANTITY_DELTA":
        return "INVENTORY_DELTA"
    if finding == "SAME_NUMBER_MOLD_CANDIDATE" or identity_class == "mold_family_candidate":
        return "MODERN_MOLD"
    if finding == "DECORATION_CANDIDATE" or identity_class == "decorated_print_variant":
        return "PRINT_AMBIGUITY"
    if finding == "ALTERNATE_RELATION_NOT_PHYSICAL_EQUIVALENCE" or identity_class == "single_part_proxy_candidate":
        return "SINGLE_PART_SUBSTITUTE"
    return "UNMAPPED_OR_PROXY"


def source_row_key(row: str):
    words = row.split()
    if len(words) == 15 and words[0] == "1" and words[-1].startswith("parts/"):
        words[-1] = words[-1][6:]
        return " ".join(words)
    return row


def isolation_map(set_id: str, model: dict, enriched: dict):
    """Map each source line in the packed MPD to an LXF source ref.

    The converter provenance uses LXF Part ref, including parts nested in its
    technical submodels. Flex materialization replaces LSynth rows with a
    named submodel; that root line is mapped by its own report.
    """
    original = CONVERTED / f"{set_id}-library-diagnostic.mpd"
    packed = Path(str(original) + "_Packed.mpd")
    provenance_path = CONVERTED / f"{set_id}-provenance.json"
    if not all(p.exists() for p in (original, packed, provenance_path)):
        return {"status": "NO_COMPLETE_PACKED_MPD"}
    provenance = read(provenance_path)
    source_parts = {p["source_part"]: p for p in model["parts"]}
    refs = {v["ref"] for v in provenance}
    if refs != {pid.rsplit(":", 1)[-1] for pid in source_parts}:
        return {"status": "PROVENANCE_REF_MISMATCH"}
    source_lines = original.read_text(errors="replace").splitlines()
    present = Counter(source_lines)
    expected = [(row, f"{set_id}:part:{v['ref']}") for v in provenance for row in v["rows"] if present[row]]
    actual = [line for line in source_lines if line in present and line in {x[0] for x in expected}]
    if actual != [x[0] for x in expected]:
        return {"status": "PROVENANCE_ORDER_MISMATCH"}
    ref_queue = defaultdict(deque)
    for row, pid in expected:
        ref_queue[row].append(pid)
    flex_report = CONVERTED / f"{set_id}-library-diagnostic.json"
    flex = {v["submodel"]: f"{set_id}:{v['source_part']}" for v in read(flex_report).get("flexible_parts", [])} if flex_report.exists() else {}
    mappings = {}
    current_section = "ROOT"
    for index, line in enumerate(packed.read_text(errors="replace").splitlines()):
        if line.startswith("0 FILE "):
            current_section = line[7:].strip()
            continue
        if not (current_section == "ROOT" or current_section.startswith(set_id + ".lxf")):
            continue
        key = source_row_key(line)
        if ref_queue.get(key):
            mappings[str(index)] = ref_queue[key].popleft()
        elif line.startswith("1 ") and line.split()[-1] in flex:
            mappings[str(index)] = flex[line.split()[-1]]
    if any(ref_queue.values()):
        return {"status": "PACKED_ROW_MISMATCH", "remaining": sum(map(len, ref_queue.values()))}
    if set(mappings.values()) != set(source_parts):
        return {"status": "SOURCE_COVERAGE_MISMATCH", "mapped": len(set(mappings.values())), "expected": len(source_parts)}
    assembly_of = {p["source_part"]: p["semantic_assembly"] for p in enriched["parts"]}
    return {"status": "PASS", "packed_sha256": sha(packed), "packed_rel": str(packed.relative_to(ROOT)),
            "line_to_assembly": {line: assembly_of[pid] for line, pid in mappings.items()},
            "line_to_source_part": mappings, "source_parts": len(source_parts)}


def build():
    original, enriched, qa = read(RECON), read(ENRICH), read(QA)
    official = inventory_counts()
    original_cases = {c["id"]: c for c in original["review_queue"]}
    researched = {c["case_id"]: c for c in enriched["research_queue"]}
    target_sets = {sid for sid, model in original["models"].items() if any(
        target["mode"] != "ORIGINAL_EXTENDED" for target in model["t083_target_candidates"])}
    direct = {c["case_id"] for c in read(ROOT / "Artifacts/T084-Reconciliation/enrichment/decision-review-queue.json")["cases"]
              if c["kind"] == "IDENTITY_VARIANT_OR_PROXY"}
    resolved_parts = {p["source_part"] for model in enriched["models"].values() for p in model["parts"]
                      if p["decision_status"] == "PASS_LOGICAL_IDENTITY"}
    rows = []
    research_outcomes = []
    for case in original["review_queue"]:
        rid = case["id"]
        research = researched.get(rid)
        if research and research["decision"] == "RESOLVED_FACTORY_COMPOSITE":
            continue
        if rid not in researched and rid not in direct:
            continue
        all_sets = case["sets"]
        design = str(case["signature"][1])
        all_inv = []
        for sid in all_sets:
            m = original["models"][sid]
            n = sum(p["source_design_id"] == design for p in m["parts"])
            all_inv.append({"set": sid, "inventory_version": m["official_inventory"]["version"],
                        "source_design_count": n, "official_design_count": official[m["official_inventory"]["inventory_id"]][design],
                        "inventory_url": m["official_inventory"]["url"],
                        "instruction_url": f"https://www.lego.com/en-us/service/building-instructions/{sid}"})
        members = [pid for pid in case["source_parts"]
                   if pid.split(":", 1)[0] in target_sets and pid not in resolved_parts]
        sets = sorted({pid.split(":", 1)[0] for pid in members})
        inv = [x for x in all_inv if x["set"] in sets]
        first = members[0] if members else case["source_parts"][0]
        placement = qa["placements"].get(first, {})
        mapping = placement.get("chosen_ldraw")
        candidates = case["canonical_candidates"]
        category = case_category(research["finding"] if research else "", case["identity_class"])
        # A matching numerical ID proves logical part identity, not source
        # quantity, color, decoration, or production inclusion.
        identity_only = category == "INVENTORY_DELTA" and all(i["official_design_count"] > 0 for i in all_inv)
        outcome = "LOGICAL_ID_ONLY_QUANTITY_OPEN" if identity_only else "UNRESOLVED"
        if research:
            research_outcomes.append({"case_id": rid, "finding": research["finding"], "outcome": outcome,
                                      "fully_closed": False, "evidence": research["evidence"] +
                                      ["pinned inventory_parts.csv exact design count by set"],
                                      "inventory": all_inv,
                                      "reason": "Exact design ID is catalog-supported; source quantity differs." if identity_only else research["next_step"]})
        if not members:
            continue  # No T083 source-derived production manifest needs this decision.
        rows.append({"id": rid, "category": category, "source_design_id": design,
                     "source_material": case["signature"][2] if len(case["signature"]) > 2 else None, "sets": sets,
                     "source_part_count": len(members), "source_parts": members,
                     "source_ldraw": mapping, "source_geometry_status": placement.get("effective_overlay_geometry_status"),
                     "canonical_candidates": candidates, "candidate_ldraw": [x + ".dat" for x in candidates],
                     "catalog_source_name": research["catalog_source_name"] if research else None,
                     "finding": research["finding"] if research else case["identity_class"],
                     "reason": research["next_step"] if research else "Physical mold, print, or proxy identity lacks conclusive source evidence.",
                     "inventory": inv, "research_outcome": outcome,
                     "production_authorized": False})
    assemblies = []
    isolates = {}
    for sid, model in original["models"].items():
        if sid not in target_sets:
            continue
        e = enriched["models"][sid]
        unresolved = [a for a in e["semantic_assemblies"] if a["role"] == "REVIEW_REQUIRED"]
        if not unresolved:
            continue
        isolates[sid] = isolation_map(sid, model, e)
        targets = [{"id": x["stable_id"], "mode": x["mode"], "target": x["target"],
                    "appearance_summary": x["appearance_summary"], "source_evidence_file": x["source_evidence_file"]}
                   for x in model["t083_target_candidates"] if x["mode"] != "ORIGINAL_EXTENDED"]
        for a in unresolved:
            assemblies.append({"id": a["id"], "set": sid, "source_part_count": a["source_part_count"],
                               "confidence": a["confidence"], "evidence": a["evidence"],
                               "targets": targets, "preview_ready": isolates[sid]["status"] == "PASS",
                               "full_model_image": f"/library/output/{sid}-three-quarter.png" if (GLBS / f"{sid}-three-quarter.png").exists() else None,
                               "reason": "Semantic role and target scope require instruction/T083 review."})
    assemblies.sort(key=lambda x: (-x["source_part_count"], x["set"], x["id"]))
    rows.sort(key=lambda x: (-x["source_part_count"], x["id"]))
    all_cases = {x["id"] for x in rows}
    if len(all_cases) != len(rows):
        raise ValueError("duplicate part case")
    data = {"schema": "t084-review-workbench-data.v1", "status": "DIAGNOSTIC_ONLY",
            "inputs": {"reconciliation_sha256": sha(RECON), "enrichment_sha256": sha(ENRICH), "geometry_catalog_sha256": sha(QA)},
            "summary": {"prior_research_open": sum(c["decision"] != "RESOLVED_FACTORY_COMPOSITE" for c in researched.values()),
                        "research_fully_closed_new": 0,
                        "research_logical_id_only_quantity_open": sum(x["outcome"] == "LOGICAL_ID_ONLY_QUANTITY_OPEN" for x in research_outcomes),
                        "part_decisions": len(rows), "assembly_decisions": len(assemblies),
                        "assembly_models": len({x["set"] for x in assemblies}),
                        "isolatable_models": sum(x["status"] == "PASS" for x in isolates.values()),
                        "preview_blocked_models": {k: v["status"] for k, v in isolates.items() if v["status"] != "PASS"}},
            "part_cases": rows, "assembly_cases": assemblies}
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "review-data.json", data)
    write(OUT / "research-outcomes.json", {"schema": "t084-research-outcomes.v1", "cases": research_outcomes,
                                           "note": "Partial logical-ID findings do not close inventory/production decisions."})
    write(OUT / "isolation-map.json", {"schema": "t084-exact-assembly-isolation.v1", "models": isolates})
    overrides = OUT / "review-overrides.v1.json"
    if not overrides.exists():
        write(overrides, {"schema": "t084-human-review-overrides.v1", "version": 1,
                          "production_authorized": False, "assembly_decisions": {}, "part_decisions": {}})
    install_ui()
    print(json.dumps(data["summary"], ensure_ascii=False, indent=2))


def rebuild():
    data = read(OUT / "review-data.json")
    overrides = read(OUT / "review-overrides.v1.json")
    if overrides.get("schema") != "t084-human-review-overrides.v1" or overrides.get("production_authorized") is not False:
        raise ValueError("invalid override schema or authorization flag")
    enriched = read(ENRICH)
    original = read(RECON)
    reduction_path = OUT / "queue-reduction.json"
    reduction = read(reduction_path) if reduction_path.exists() else None
    if reduction and (reduction.get("schema") != "t084-review-queue-reduction.v1" or
                      reduction["input_sha256"]["review_data"] != sha(OUT / "review-data.json") or
                      reduction["input_sha256"].get("overrides", sha(OUT / "review-overrides.v1.json")) != sha(OUT / "review-overrides.v1.json")):
        raise ValueError("review reduction is stale; run tools/t084_reduce_review_queue.py")
    allowed_assembly = {c["id"]: c for c in data["assembly_cases"]}
    allowed_part = {c["id"]: c for c in data["part_cases"]}
    role_map = {"PRODUCTION_UNIT": "PRODUCTION_UNIT", "CREW": "PILOT_OR_CREW",
                "SECONDARY_UNIT": "SECONDARY_PRODUCTION_UNIT", "INCLUDED_EQUIPMENT": "EQUIPMENT_INCLUDED_WITH_UNIT",
                "SEPARATE_EQUIPMENT": "SEPARATE_EQUIPMENT", "SOURCE_ARTIFACT": "SOURCE_ARTIFACT"}
    applied = []
    for auto in reduction["auto_assembly_resolutions"] if reduction else []:
        aid = auto["assembly_id"]
        if aid in overrides.get("assembly_decisions", {}):
            continue
        sid = auto["set"]
        model = enriched["models"][sid]
        assembly = next(x for x in model["semantic_assemblies"] if x["id"] == aid)
        assembly.update({"role": auto["role"], "production_target": auto["target"],
                         "confidence": "EVIDENCED_DIAGNOSTIC_CANDIDATE",
                         "evidence": assembly["evidence"] + auto["evidence"]})
        for part in model["parts"]:
            if part["semantic_assembly"] == aid:
                part.update({"semantic_role": auto["role"], "production_target": auto["target"],
                             "exclusion_reason": None})
        applied.append("evidence:" + aid)
    for aid, decision in overrides.get("assembly_decisions", {}).items():
        if aid not in allowed_assembly:
            raise ValueError(f"unknown assembly override {aid}")
        choice = decision.get("choice")
        if choice == "UNSURE":
            continue
        if choice not in role_map:
            raise ValueError(f"invalid assembly choice {aid}")
        if not str(decision.get("note") or "").strip():
            raise ValueError(f"evidence note required for {aid}")
        sid = allowed_assembly[aid]["set"]
        target = decision.get("target") or None
        if choice in {"SEPARATE_EQUIPMENT", "SOURCE_ARTIFACT"}:
            target = None
        valid_targets = {t["id"] for t in allowed_assembly[aid]["targets"]}
        if target and target not in valid_targets:
            raise ValueError(f"invalid target for {aid}")
        if choice in {"PRODUCTION_UNIT", "SECONDARY_UNIT", "INCLUDED_EQUIPMENT", "CREW"} and not target:
            raise ValueError(f"target required for {aid}")
        model = enriched["models"][sid]
        a = next(x for x in model["semantic_assemblies"] if x["id"] == aid)
        a.update({"role": role_map[choice], "production_target": target, "confidence": "HUMAN_REVIEW_OVERRIDE_CANDIDATE"})
        for part in model["parts"]:
            if part["semantic_assembly"] == aid:
                part.update({"semantic_role": role_map[choice], "production_target": target,
                             "exclusion_reason": None if target else "human review excluded from this target"})
        applied.append(aid)
    for cid, decision in overrides.get("part_decisions", {}).items():
        if cid not in allowed_part:
            raise ValueError(f"unknown part override {cid}")
        choice = decision.get("choice")
        if choice == "UNSURE":
            continue
        if choice not in {"SOURCE_OFFICIAL", "ACCEPTABLE_MODERN_MOLD", "WRONG_SINGLE_PART_PROXY",
                          "DECORATION_PROXY", "COMPOSITE_PROXY", "SOURCE_ARTIFACT"}:
            raise ValueError(f"invalid part choice {cid}")
        if not str(decision.get("note") or "").strip():
            raise ValueError(f"evidence note required for {cid}")
        candidate = decision.get("canonical_part") or None
        if choice in {"ACCEPTABLE_MODERN_MOLD", "WRONG_SINGLE_PART_PROXY", "DECORATION_PROXY", "COMPOSITE_PROXY"} and not candidate:
            raise ValueError(f"canonical part required for {cid}")
        set_scope = decision.get("set_scope") or None
        if set_scope and set_scope not in allowed_part[cid]["sets"]:
            raise ValueError(f"invalid set scope for {cid}")
        if choice in {"SOURCE_ARTIFACT", "COMPOSITE_PROXY"} and len(allowed_part[cid]["sets"]) > 1 and not set_scope:
            raise ValueError(f"set scope required for {cid}")
        selected_parts = [pid for pid in allowed_part[cid]["source_parts"]
                          if not set_scope or pid.split(":", 1)[0] == set_scope]
        if choice == "COMPOSITE_PROXY":
            if allowed_part[cid]["finding"] != "composite_multi_part_proxy":
                raise ValueError(f"no evidenced composite cluster for {cid}")
            clusters = {next(x for x in enriched["models"][pid.split(":", 1)[0]]["parts"]
                             if x["source_part"] == pid)["proxy_cluster"] for pid in selected_parts}
            if len(clusters) != 1 or None in clusters or len(selected_parts) < 2:
                raise ValueError(f"composite source cluster is not unique for {cid}")
        for pid in selected_parts:
            sid = pid.split(":", 1)[0]
            part = next(x for x in enriched["models"][sid]["parts"] if x["source_part"] == pid)
            part.update({"canonical_identity": candidate or part["source_design_id"],
                         "substitution_decision": choice, "decision_status": "HUMAN_REVIEW_CANDIDATE_NOT_PRODUCTION_APPROVED"})
            if choice == "SOURCE_ARTIFACT":
                part.update({"production_target": None, "exclusion_reason": "human review candidate: source artifact"})
            if choice == "COMPOSITE_PROXY":
                part["proxy_cluster"] = next(iter(clusters))
        applied.append(cid)
    # Optional, separately recorded research complements human answers. It
    # cannot replace a definite choice, and stale evidence fails closed.
    from t084_resolve_review import apply as apply_research
    applied.extend(apply_research(enriched, data, overrides))
    from t084_resolve_review import current_evidence
    research = current_evidence() or {}
    import t084_resolve_review as resolver
    manifests = {}
    for sid, model in enriched["models"].items():
        for target in original["models"][sid]["t083_target_candidates"]:
            if target["mode"] == "ORIGINAL_EXTENDED":
                continue
            tid = target["stable_id"]
            included = [p for p in model["parts"] if p["production_target"] == tid]
            excluded = [p for p in model["parts"] if p["production_target"] != tid]
            included_ids = {p['source_part'] for p in included}
            proxy_groups = defaultdict(list)
            for part in included:
                if part["proxy_cluster"] and part["substitution_decision"] == "COMPOSITE_PROXY":
                    proxy_groups[part["proxy_cluster"]].append(part["source_part"])
            manifests[f"{sid}:{tid}"] = {"set": sid, "target": tid, "status": "CANDIDATE_NOT_AUTHORIZED",
                "production_authorized": False, "source_file_sha256": model["source_file_sha256"],
                "production_gates": [gate for gate in resolver.validated_production_gates(research)
                    if gate['set'] == sid and set(gate['source_parts']).intersection(included_ids)],
                "research_composite_allocations": [allocation | {
                    "target_source_parts": [pid for pid in allocation['source_parts'] if pid in included_ids],
                    "scope_status": resolver.manifest_allocation_scope(allocation, included_ids),
                    "production_authorized": False}
                    for allocation in resolver.materialized_allocations(research)
                    if allocation['set'] == sid and set(allocation['source_parts']).intersection(included_ids)],
                "human_review_proxy_clusters": [{"id": key, "source_parts": members,
                    "geometry_policy": "replace entire reversible source cluster with one canonical candidate; not authorized"}
                    for key, members in sorted(proxy_groups.items())],
                "included_source_parts": [{k: p[k] for k in ("source_part", "canonical_identity", "substitution_decision",
                    "decision_status", "proxy_cluster", "semantic_assembly", "semantic_role")} |
                    {k: p[k] for k in ("canonical_color_id", "attachment_owner", "required_appearance_correction", "whole_composite_allocation_ids") if k in p} for p in included],
                "excluded_or_pending_source_parts": [{"source_part": p["source_part"], "semantic_assembly": p["semantic_assembly"],
                    "semantic_role": p["semantic_role"], "reason": p["exclusion_reason"] or
                    ("owned by another target: " + p["production_target"] if p["production_target"] else
                     "crew or assembly attachment to this target remains unresolved")} |
                    {k: p[k] for k in ("attachment_owner",) if k in p} for p in excluded],
                "coverage": len(included) + len(excluded) == model["source_parts"]}
    result = {"schema": "t084-reviewed-production-manifest-candidates.v1", "status": "NOT_AUTHORIZED",
              "production_authorized": False, "review_overrides_sha256": sha(OUT / "review-overrides.v1.json"),
              "applied_decisions": applied, "manifests": manifests}
    write(OUT / "reviewed-production-manifest-candidates.json", result)
    print(json.dumps({"manifests": len(manifests), "applied_decisions": len(applied), "authorized": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--install-ui", action="store_true", help="refresh UI without rebuilding data or decisions")
    args = parser.parse_args()
    install_ui() if args.install_ui else rebuild() if args.rebuild else build()
