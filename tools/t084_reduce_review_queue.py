#!/usr/bin/env python3
"""Evidence-limited T084 review triage; preserve every unresolved source case."""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import t084_review_workbench as workbench

ROOT = workbench.ROOT
OUT = workbench.OUT
# These three official single-model targets were reviewed against their T083
# evidence records. The generic size/count heuristic must not silently certify
# additional sets when the private library changes.
EVIDENCED_SINGLE_MODEL_TARGETS = {
    "7312": "unit.astronauts.t3_trike",
    "7313": "unit.martians.red_planet_protector",
    "7314": "unit.martians.recon_mech_rp",
}


def evidence_path(value: str) -> Path:
    candidate = Path(value)
    return candidate if candidate.is_absolute() else ROOT / candidate


def effective_part_targets(source, data, overrides, auto, research):
    """Mechanical precedence matching manifest rebuild; no new scope decisions."""
    owners = {pid: part.get('production_target') for pid, part in source.items()}
    assembly_targets = {a['assembly_id']: a['target'] for a in auto
                        if a['assembly_id'] not in overrides['assembly_decisions']}
    for aid, decision in overrides['assembly_decisions'].items():
        if decision['choice'] != 'UNSURE':
            assembly_targets[aid] = (None if decision['choice'] in {'SEPARATE_EQUIPMENT', 'SOURCE_ARTIFACT'}
                                     else decision.get('target'))
    for a in research.get('assembly_resolutions', []):
        if overrides['assembly_decisions'].get(a['assembly_id'], {}).get('choice') in (None, 'UNSURE'):
            assembly_targets[a['assembly_id']] = a['target']
    for pid, part in source.items():
        if part['semantic_assembly'] in assembly_targets:
            owners[pid] = assembly_targets[part['semantic_assembly']]
    rows = {row['id']: row for row in data['part_cases']}
    for cid, decision in overrides['part_decisions'].items():
        if decision['choice'] == 'SOURCE_ARTIFACT':
            for pid in rows[cid]['source_parts']:
                if not decision.get('set_scope') or pid.split(':')[0] == decision['set_scope']:
                    owners[pid] = None
    return owners


def auto_primary_candidates(recon: dict, enriched: dict, inventory: dict) -> list[dict]:
    """Prove only the dominant single craft, never its detached accessories."""
    found = []
    for sid, model in enriched["models"].items():
        if sid not in EVIDENCED_SINGLE_MODEL_TARGETS:
            continue
        targets = [t for t in recon["models"][sid]["t083_target_candidates"]
                   if t["mode"] == "SOURCE_LOCKED"]
        if len(targets) != 1 or len(recon["models"][sid]["t083_target_candidates"]) != 1:
            continue
        target = targets[0]
        if target["stable_id"] != EVIDENCED_SINGLE_MODEL_TARGETS[sid]:
            raise ValueError(f"T083 target changed for evidence-pinned set {sid}")
        source_file = evidence_path(target["source_evidence_file"])
        if not source_file.is_file() or "lego.com" not in source_file.read_text(errors="replace"):
            continue
        pending = [a for a in model["semantic_assemblies"] if a["role"] == "REVIEW_REQUIRED"]
        large = [a for a in pending if a["source_part_count"] >= 10]
        if len(large) != 1 or any(a["source_part_count"] > 2 for a in pending if a != large[0]):
            continue
        nonfigure = sum(a["source_part_count"] for a in pending)
        official = sum(inventory[recon["models"][sid]["official_inventory"]["inventory_id"]].values())
        if not official or not 0.85 <= nonfigure / official <= 1.15:
            continue
        primary = large[0]
        if primary["source_part_count"] / nonfigure < .95:
            continue
        found.append({"assembly_id": primary["id"], "set": sid, "role": "PRODUCTION_UNIT",
                      "target": target["stable_id"], "status": "DIAGNOSTIC_EVIDENCE_CANDIDATE",
                      "source_parts": primary["source_part_count"],
                      "official_inventory_parts": official, "pending_nonfigure_parts": nonfigure,
                      "evidence": ["single SOURCE_LOCKED T083 target with official LEGO source evidence",
                                   f"one substantial source assembly: {primary['source_part_count']}/{nonfigure} nonfigure Parts",
                                   f"pinned official inventory count {official}; source ratio {nonfigure/official:.3f}",
                                   target["source_evidence_file"],
                                   f"https://www.lego.com/en-us/service/building-instructions/{sid}"],
                      "remaining_small_assemblies_not_resolved": [a["id"] for a in pending if a != primary]})
    return found


def build():
    data = workbench.read(OUT / "review-data.json")
    recon = workbench.read(workbench.RECON)
    enriched = workbench.read(workbench.ENRICH)
    overrides = workbench.read(OUT / "review-overrides.v1.json")
    if overrides.get("schema") != "t084-human-review-overrides.v1":
        raise ValueError("invalid human override schema")
    inventory = workbench.inventory_counts()
    from t084_resolve_review import current_evidence, whole_target_coverage
    research = current_evidence()
    whole_coverage = whole_target_coverage(research, data, overrides) if research else {}
    researched_assemblies = {a["assembly_id"]: a for a in research["assembly_resolutions"]} if research else {}
    researched_parts = {p["case_id"]: p for p in research["part_resolutions"]} if research else {}
    mold_progress = {p['case_id']: p for p in research.get('logical_mold_progress', [])} if research else {}
    auto = [a for a in auto_primary_candidates(recon, enriched, inventory)
            if a["assembly_id"] not in overrides["assembly_decisions"]]
    auto_by_id = {a["assembly_id"]: a for a in auto}
    if len(auto_by_id) != len(auto):
        raise ValueError("duplicate auto assembly candidate")
    source = {p["source_part"]: p for m in enriched["models"].values() for p in m["parts"]}
    owners = effective_part_targets(source, data, overrides, auto, research or {})
    assembly_rows = []
    for row in data["assembly_cases"]:
        if row["id"] in auto_by_id:
            continue
        reviewed = overrides["assembly_decisions"].get(row["id"], {}).get("choice") not in (None, "UNSURE")
        priority = "REVIEWED_CANDIDATE" if reviewed else "BLOCKING_NOW" if row["source_part_count"] >= 3 else "DEFERRED_SCOPE_DETAIL"
        if row["id"] in researched_assemblies:
            priority = "MACHINE_RESOLVED_OWNERSHIP"
        assembly_rows.append({**row, "priority": priority,
                              "priority_reason": researched_assemblies[row['id']]['rule'] if row['id'] in researched_assemblies else
                              "Human choice saved as a candidate; production still requires authorization."
                              if reviewed else "Substantial independent source assembly; target scope unresolved."
                              if priority == "BLOCKING_NOW" else
                              "Detached one/two-Part element. Keep unresolved until the substantial assembly boundary is decided."})
    part_rows = []
    for row in data["part_cases"]:
        in_target = [pid for pid in row["source_parts"] if owners[pid]]
        if overrides["part_decisions"].get(row["id"], {}).get("choice") not in (None, "UNSURE"):
            priority, reason = "REVIEWED_CANDIDATE", "Human identity candidate saved; production authorization is unchanged."
        elif not in_target:
            priority, reason = "DEFERRED_OUTSIDE_CURRENT_TARGET", "No placement in an evidenced current T083 target assembly. Re-evaluate after assembly decisions."
        elif row["category"] == "PRINT_AMBIGUITY":
            priority, reason = "DEFERRED_PRINT", "Print choice does not settle assembly or physical mold; keep a separate visual/decoration review before asset acceptance."
        elif row["category"] == "INVENTORY_DELTA" and row["research_outcome"] == "LOGICAL_ID_ONLY_QUANTITY_OPEN":
            priority, reason = "DEFERRED_QUANTITY_SCOPE", "Logical numeric Part ID is inventory-supported; excess source quantity belongs to assembly/source-artifact review."
        elif row["category"] == "MODERN_MOLD" and (
                row["source_ldraw"] in row["candidate_ldraw"] or
                any(str(row["source_ldraw"]).startswith(candidate + "pc") or
                    str(row["source_ldraw"]).startswith(candidate + "pr")
                    for candidate in row["canonical_candidates"])):
            priority, reason = "DEFERRED_SAME_LOGICAL_MOLD", "Selected LDraw and inventory candidate are the same file; age/alias alone does not change logical identity."
        elif not isinstance(row["source_ldraw"], str) or "ls01.dat" in row["source_ldraw"]:
            priority, reason = "TECHNICAL_EVIDENCE_BLOCKER", "Flexible source signature still needs installation/end-point inventory allocation. Final replacement mesh, fit and appearance are separate later gates."
        elif not row["candidate_ldraw"]:
            priority, reason = "TECHNICAL_EVIDENCE_BLOCKER", "No complete installation-bound canonical identity/allocation proof for the current target contributors. Missing final replacement mesh alone cannot block correspondence."
        elif row["source_ldraw"] in row["candidate_ldraw"]:
            priority, reason = "DEFERRED_QUANTITY_SCOPE", "Source and candidate use the same LDraw file; remaining discrepancy is inventory quantity or target scope."
        else:
            priority, reason = "BLOCKING_NOW", "Potential physical substitute or unmatched canonical identity in a current T083 target."
        part_rows.append({**row, "priority": priority, "priority_reason": reason,
                          "current_target_source_parts": in_target})
        if row["id"] in researched_parts:
            part_rows[-1].update({"priority": "MACHINE_RESOLVED_CORRESPONDENCE",
                                 "priority_reason": researched_parts[row["id"]]["rule"] + "; separate geometry QA remains open"})
        elif in_target and row['id'] in whole_coverage and set(in_target) <= whole_coverage[row['id']]:
            part_rows[-1].update({'priority':'MACHINE_RESOLVED_TARGET_CORRESPONDENCE',
                'priority_reason':'All current target contributors have instruction-backed whole construction or earlier exact catalog proof; remaining off-target research is preserved.',
                'remaining_research_source_parts':[p for p in row['source_parts'] if p not in whole_coverage[row['id']]]})
        elif research and priority == "BLOCKING_NOW":
            # A renderable substitute is not automatically a human-only choice.
            # The director's session is finished; research these before asking.
            part_rows[-1].update({"priority": "TECHNICAL_RESEARCH_REQUIRED",
                                 "priority_reason": "Automated source/mold/proxy evidence research, not a new human session."})
        elif row['id'] in mold_progress and in_target:
            part_rows[-1].update({'priority': 'TECHNICAL_COLOUR_QUANTITY_REQUIRED',
                                 'accepted_logical_mold': mold_progress[row['id']]['canonical_part'],
                                 'remaining_gates': mold_progress[row['id']]['remaining_gates'],
                                 'priority_reason': 'Modern logical mold accepted. Separate colour/quantity/print evidence remains unresolved.'})
    from t084_dependency_cluster_pass import apply_classification
    # Terminal routing is subordinate to the actual correspondence ledger.
    # Historical/standalone queues with no evidence retain their original routes.
    dependency_states = apply_classification(part_rows, assembly_rows) if research else {}
    groups = defaultdict(list)
    for row in part_rows:
        if row["priority"] != "BLOCKING_NOW":
            continue
        signature = json.dumps([row["category"], row["source_design_id"], row["source_ldraw"],
                                row["canonical_candidates"]], sort_keys=True)
        groups[signature].append(row)
    part_groups = []
    for signature, members in groups.items():
        first = members[0]
        case_ids = [m["id"] for m in members]
        inventory_rows = {(x["set"], x["inventory_version"]): x
                          for member in members for x in member["inventory"]}
        part_groups.append({**first, "id": "reusable:" + hashlib.sha256(signature.encode()).hexdigest()[:16],
                            "case_ids": case_ids,
                            "source_parts": sorted({p for m in members for p in m["source_parts"]}),
                            "current_target_source_parts": sorted({p for m in members for p in m["current_target_source_parts"]}),
                            "source_part_count": sum(m["source_part_count"] for m in members),
                            "sets": sorted({s for m in members for s in m["sets"]}),
                            "inventory": sorted(inventory_rows.values(), key=lambda x: (x["set"], x["inventory_version"])),
                            "member_reasons": sorted({m["reason"] for m in members})})
    part_groups.sort(key=lambda x: (-len(x["current_target_source_parts"]), -x["source_part_count"], x["id"]))
    assembly_rows.sort(key=lambda x: (x["priority"] != "BLOCKING_NOW", x["set"], -x["source_part_count"]))
    active_assemblies = [a for a in assembly_rows if a["priority"] == "BLOCKING_NOW"]
    active_parts = [p for p in part_rows if p["priority"] == "BLOCKING_NOW"]
    closed = {"REVIEWED_CANDIDATE", "MACHINE_RESOLVED_OWNERSHIP", "MACHINE_RESOLVED_CORRESPONDENCE", "MACHINE_RESOLVED_TARGET_CORRESPONDENCE"}
    deferred_assemblies = sum(a["priority"] not in closed and a["priority"] != "BLOCKING_NOW" for a in assembly_rows)
    deferred_parts = sum(p["priority"] not in closed and p["priority"] != "BLOCKING_NOW" for p in part_rows)
    technical = sum(p["priority"] == "TECHNICAL_EVIDENCE_BLOCKER" for p in part_rows)
    deferred_nonblocking = sum(p["priority"].startswith("DEFERRED_") for p in part_rows) + deferred_assemblies
    result = {"schema": "t084-review-queue-reduction.v1", "status": "DIAGNOSTIC_ONLY",
              "input_sha256": {"review_data": workbench.sha(OUT / "review-data.json"),
                               "enrichment": workbench.sha(workbench.ENRICH),
                               "reconciliation": workbench.sha(workbench.RECON),
                               "overrides": workbench.sha(OUT / "review-overrides.v1.json")},
              "summary": {"auto_primary_assembly_candidates": len(auto),
                          "concrete_dependency_evidence_states": dependency_states,
                          "blocking_assembly_decisions": len(active_assemblies),
                          "blocking_assembly_set_groups": len({a["set"] for a in active_assemblies}),
                          "blocking_part_cases": len(active_parts),
                          "blocking_part_reusable_groups": len(part_groups),
                          "blocking_human_grouped_decisions": len({a["set"] for a in active_assemblies}) + len(part_groups),
                          "deferred_assembly_cases": deferred_assemblies,
                          "deferred_part_cases": deferred_parts,
                          "deferred_nonblocking_or_contingent_cases": deferred_nonblocking,
                          "technical_evidence_blocker_cases": technical,
                          "machine_resolved_part_correspondence_cases": len(researched_parts),
                          "machine_resolved_target_correspondence_cases": sum(p["priority"] == "MACHINE_RESOLVED_TARGET_CORRESPONDENCE" for p in part_rows),
                          "machine_resolved_assembly_ownership_cases": len(researched_assemblies),
                          "technical_research_required_cases": sum(p["priority"] == "TECHNICAL_RESEARCH_REQUIRED" for p in part_rows),
                          "unresolved_current_target_part_cases": sum(bool(p["current_target_source_parts"]) and p["priority"] not in closed for p in part_rows),
                          "unresolved_assembly_scope_cases": deferred_assemblies + len(active_assemblies),
                          "reviewed_part_cases": sum(p["priority"] == "REVIEWED_CANDIDATE" for p in part_rows),
                          "reviewed_assembly_cases": sum(a["priority"] == "REVIEWED_CANDIDATE" for a in assembly_rows),
                          "deferred_total_cases": deferred_assemblies + deferred_parts,
                          "all_source_cases_preserved": len(assembly_rows) + len(auto) == len(data["assembly_cases"]) and
                                                        len(part_rows) == len(data["part_cases"])},
              "auto_assembly_resolutions": auto, "assembly_cases": assembly_rows,
              "part_cases": part_rows, "part_groups": part_groups,
              "caveat": "Deferred cases remain unresolved and production authorization stays false; priority is not a proof of correctness."}
    workbench.write(OUT / "queue-reduction.json", result)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    build()
