#!/usr/bin/env python3
"""Bounded, reversible research additions to T084 candidate manifests.

Never writes human overrides or promotes geometry. A closed correspondence
question is not a mold/print/pose approval. All other questions remain explicit.
"""
from __future__ import annotations

import argparse
from collections import Counter
import math
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

import t084_review_workbench as w
from t084_reconcile_source import load_catalog, inventory_for, ldd_colors

OUTPUT = w.OUT / "automated-resolution"
DECISIONS = OUTPUT / "decisions.json"


def signature(row):
    # Material is intentionally omitted only for an already human-reviewed
    # unprinted physical-part comparison. Candidate sets must match exactly.
    return (row["source_design_id"], row["source_ldraw"], tuple(sorted(row["canonical_candidates"])))


def reusable(row, rows, overrides):
    if row["id"] in overrides["part_decisions"] or row["category"] == "PRINT_AMBIGUITY":
        return None
    if not isinstance(row["source_ldraw"], str):
        return None
    matches = []
    for other in rows:
        decision = overrides["part_decisions"].get(other["id"])
        if not decision or decision.get("set_scope") or decision.get("choice") not in {
                "SOURCE_OFFICIAL", "ACCEPTABLE_MODERN_MOLD", "WRONG_SINGLE_PART_PROXY"}:
            continue
        if signature(other) == signature(row):
            matches.append((other["id"], decision))
    values = {(d["choice"], d.get("canonical_part")) for _, d in matches}
    if len(values) != 1:
        return None  # conflicting evidence never becomes a majority vote
    choice, canonical = next(iter(values))
    return {"case_id": row["id"], "rule": "REUSE_EXACT_HUMAN_COMPARISON",
            "choice": choice, "canonical_part": canonical,
            "source_parts": row["source_parts"], "human_case_ids": [cid for cid, _ in matches],
            "evidence": ["same source design, selected geometry and complete candidate set; no print or set-specific exclusion"]}


def catalog_ids(name, official):
    """Only explicit LDraw catalog labels or a literal identity-frame Alias."""
    if not isinstance(name, str):
        return set()
    file = official / "parts" / name
    if not file.is_file():
        return set()
    text = file.read_text()
    ids = {name.removesuffix('.dat')}
    for line in text.splitlines():
        if line.startswith('0 !KEYWORDS'):
            ids.update(re.findall(r'Rebrickable\s+([A-Za-z0-9]+)', line))
    if '!LDRAW_ORG Part Alias UPDATE' in text:
        body = [line.split() for line in text.splitlines() if line.startswith(('1 ', '2 ', '3 ', '4 ', '5 '))]
        if len(body) == 1 and body[0][:2] == ['1', '16']:
            if [float(x) for x in body[0][2:14]] == [0,0,0,1,0,0,0,1,0,0,0,1]:
                ids.add(body[0][-1].removesuffix('.dat'))
    return ids


def alias_resolution(row, recon, qa, inventories, colors, mapping, official):
    name = row["source_ldraw"]
    if row["category"] != "UNMAPPED_OR_PROXY" or not isinstance(name, str):
        return None
    candidates = catalog_ids(name, official)
    mapping_names = mapping.get(row["source_design_id"], set())
    if name not in mapping_names:
        return None
    file = official / "parts" / name
    if not file.is_file() or not re.search(r'!LDRAW_ORG Part(?: Alias)? UPDATE', file.read_text()):
        return None
    proofs = []
    canonical = None
    for sid in row["sets"]:
        members = [p for p in recon["models"][sid]["parts"]
                   if p["source_design_id"] == row["source_design_id"]
                   and p["source_material"] == row["source_material"]]
        if any(p.get("source_decoration") not in (None, "", "0") for p in members):
            return None
        color_ids = colors.get(row["source_material"].split(",")[0], set())
        if len(color_ids) != 1:
            return None
        color = next(iter(color_ids))
        # The mapping lists historical aliases/molds. Restrict them with the
        # actual pinned set/color inventory rather than arbitrarily taking one.
        inventory_options = {p["part_num"] for p in inventories[sid]
                             if p["color_id"] == color and p["part_num"] in candidates}
        if len(inventory_options) != 1:
            return None
        found = next(iter(inventory_options))
        if canonical and canonical != found:
            return None
        canonical = found
        if canonical == row['source_design_id']:
            return None  # already known numeric IDs have a quantity/scope gate
        official_count = sum(p["quantity"] for p in inventories[sid]
                             if p["part_num"] == canonical and p["color_id"] == color)
        # Account for ALL designs selecting this canonical geometry, including
        # already identified Parts. Never spend the same inventory slots twice.
        mapped = [p for p in recon["models"][sid]["parts"]
                  if canonical in catalog_ids(qa["placements"].get(p["source_part"], {}).get("chosen_ldraw"), official)
                  and colors.get(p["source_material"].split(",")[0], set()) == {color}]
        if not official_count or official_count != len(mapped) or len(mapped) != len(members):
            return None
        if any(qa["placements"][p["source_part"]].get("effective_mapping_status") == "BLOCKED" for p in members):
            return None
        proofs.append({"set": sid, "color_id": color, "official_quantity": official_count,
                       "all_mapped_source_quantity": len(mapped)})
    return {"case_id": row["id"], "rule": "PINNED_CONVERTER_ALIAS_EXACT_INVENTORY",
            "choice": "LOGICAL_ALIAS", "canonical_part": canonical,
            "source_parts": row["source_parts"], "inventory_proof": proofs,
            "geometry_file_sha256": w.sha(file), "geometry_file": str(file),
            "evidence": ["pinned LDD/LDraw mapping intersected with set/color inventory selects a unique official root",
                         "expanded pinned inventory: exact part, unambiguous color and total source quantity",
                         "no decoration or blocked placement; physical geometry QA remains separate"]}


def uniform_inventory_palette(row, recon, qa, inventories, mapping, official):
    """Correct a correspondence's colour only for a unique, full-set palette.

    This never recolours geometry or treats a fan material as catalog authority.
    Every design selecting that catalog root participates in quantity accounting.
    """
    if row['category'] not in {'INVENTORY_DELTA', 'UNMAPPED_OR_PROXY', 'MODERN_MOLD'}:
        return None
    name = row['source_ldraw']
    if not isinstance(name, str) or (name not in mapping.get(row['source_design_id'], set()) and
                                    name != row['source_design_id'] + '.dat'):
        return None
    candidates = catalog_ids(name, official)
    file = official / 'parts' / name
    if not file.is_file() or not re.search(r'!LDRAW_ORG Part(?: Alias)? UPDATE', file.read_text()):
        return None
    proofs, canonical = [], None
    for sid in row['sets']:
        options = {p['part_num'] for p in inventories[sid] if p['part_num'] in candidates}
        if len(options) != 1:
            return None
        selected = next(iter(options))
        if canonical and selected != canonical:
            return None
        canonical = selected
        palette = {p['color_id'] for p in inventories[sid] if p['part_num'] == canonical}
        if len(palette) != 1 or '9999' in palette:
            return None
        mapped = [p for p in recon['models'][sid]['parts'] if canonical in catalog_ids(
            qa['placements'].get(p['source_part'], {}).get('chosen_ldraw'), official)]
        quantity = sum(p['quantity'] for p in inventories[sid] if p['part_num'] == canonical)
        if not mapped or len(mapped) != quantity:
            return None
        if any(set((p.get('source_decoration') or '0').split(',')) != {'0'} or
               qa['placements'][p['source_part']].get('effective_mapping_status') == 'BLOCKED' for p in mapped):
            return None
        members = [pid for pid in row['source_parts'] if pid.startswith(sid + ':')]
        if not set(members) <= {p['source_part'] for p in mapped}:
            return None
        proofs.append({'set': sid, 'canonical_part': canonical, 'canonical_color_id': next(iter(palette)),
                       'official_quantity': quantity, 'all_source_quantity': len(mapped),
                       'source_materials': sorted({p['source_material'] for p in mapped})})
    return {'case_id': row['id'], 'rule': 'UNIQUE_FULL_SET_INVENTORY_PALETTE',
            'choice': 'OFFICIAL_INVENTORY_CORRESPONDENCE', 'canonical_part': canonical,
            'source_parts': row['source_parts'], 'inventory_proof': proofs,
            'canonical_color_by_set': {p['set']: p['canonical_color_id'] for p in proofs},
            'geometry_file': str(file), 'geometry_file_sha256': w.sha(file),
            'evidence': ['official selected catalog root/identity alias and pinned converter mapping',
                         'one catalog identity, exactly one official colour, exact full-set quantity with no double allocation',
                         'retain fan material as provenance; canonical colour is a future correction, not an exported recolour',
                         'no print, alternate relationship, missing geometry or inferred physical equivalence']}


def official_colour_bridge(config, catalog_colors):
    """Use explicit LEGO IDs in the pinned official palette, including aliases.

    Studio's Earth_Orange/LEGO 25 comment maps to orange 366, whereas the
    official palette maps LEGO 25 to Brown 6. Names alone are not LEGO IDs.
    """
    def normalize(name):
        return name.lower().replace('_', ' ').replace('-', ' ').replace('grey', 'gray')
    names = {}
    for cid, row in catalog_colors.items():
        names.setdefault(normalize(row['name']), set()).add(cid)
    ids, bridge = [], {}
    for line in config.read_text().splitlines():
        match = re.search(r'LEGOID\s+([\d /]+)\s+-', line)
        if match:
            ids = re.findall(r'\d+', match.group(1))
        elif line.startswith('0 !COLOUR '):
            targets = names.get(normalize(line.split()[2]), set())
            for key in ids:
                bridge.setdefault(key, set()).update(targets)
            ids = []
    return bridge


def official_colour_correspondence(row, recon, qa, inventories, colors, mapping, official):
    if row['category'] not in {'INVENTORY_DELTA', 'UNMAPPED_OR_PROXY', 'MODERN_MOLD'}:
        return None
    name = row['source_ldraw']
    if not isinstance(name, str) or (name not in mapping.get(row['source_design_id'], set()) and
                                    name != row['source_design_id'] + '.dat'):
        return None
    ids = catalog_ids(name, official)
    file = official / 'parts' / name
    if not file.is_file() or not re.search(r'!LDRAW_ORG Part(?: Alias)? UPDATE', file.read_text()):
        return None
    color = colors.get(row['source_material'].split(',')[0], set())
    if len(color) != 1:
        return None
    color = next(iter(color))
    proofs, canonical = [], None
    for sid in row['sets']:
        options = {p['part_num'] for p in inventories[sid] if p['part_num'] in ids and p['color_id'] == color}
        if len(options) != 1:
            return None
        can = next(iter(options))
        if canonical and can != canonical:
            return None
        canonical = can
        mapped = [p for p in recon['models'][sid]['parts'] if can in catalog_ids(
            qa['placements'].get(p['source_part'], {}).get('chosen_ldraw'), official) and
            colors.get(p['source_material'].split(',')[0], set()) == {color}]
        members = {pid for pid in row['source_parts'] if pid.startswith(sid + ':')}
        quantity = sum(p['quantity'] for p in inventories[sid] if p['part_num'] == can and p['color_id'] == color)
        if not members <= {p['source_part'] for p in mapped} or len(mapped) != quantity:
            return None
        if any(set((p.get('source_decoration') or '0').split(',')) != {'0'} or
               qa['placements'][p['source_part']].get('effective_mapping_status') == 'BLOCKED' for p in mapped):
            return None
        proofs.append({'set': sid, 'canonical_part': can, 'canonical_color_id': color,
                       'official_quantity': quantity, 'all_source_quantity': len(mapped)})
    return {'case_id': row['id'], 'rule': 'PINNED_OFFICIAL_COLOUR_EXACT_INVENTORY',
            'choice': 'OFFICIAL_INVENTORY_CORRESPONDENCE', 'canonical_part': canonical,
            'source_parts': row['source_parts'], 'inventory_proof': proofs,
            'canonical_color_by_set': {p['set']: color for p in proofs},
            'geometry_file': str(file), 'geometry_file_sha256': w.sha(file),
            'evidence': ['pinned official LDConfig LEGO colour ID and normalized Gray/Grey catalog spelling',
                         'official selected catalog identity, exact set/colour/aggregate quantity',
                         'modern logical mold accepted; source geometry and appearance gates remain separate']}


def printed_catalog_correspondence(row, recon, qa, inventories, colors, official):
    """Close catalog naming only when the selected pattern explicitly names it.

    Print placement/orientation remains a separate geometry gate. No blank or
    merely similar control panel can pass this rule.
    """
    if row['category'] != 'PRINT_AMBIGUITY' or not isinstance(row['source_ldraw'], str):
        return None
    file = official / 'parts' / row['source_ldraw']
    if not file.is_file():
        return None
    explicit = set(re.findall(r'Rebrickable\s+([A-Za-z0-9]+)', file.read_text()))
    candidates = explicit & set(row['canonical_candidates'])
    if len(candidates) != 1:
        return None
    canonical = next(iter(candidates))
    proofs = []
    for sid in row['sets']:
        mapped = [p for p in recon['models'][sid]['parts'] if
                  qa['placements'].get(p['source_part'], {}).get('chosen_ldraw') == row['source_ldraw']]
        if not {pid for pid in row['source_parts'] if pid.startswith(sid + ':')} <= {p['source_part'] for p in mapped}:
            return None  # old grouped rows can contain subsequently repaired, different patterns
        # Count every selected pattern, not just the currently reviewed subset.
        count = Counter()
        for p in mapped:
            cs = colors.get(p['source_material'].split(',')[0], set())
            if len(cs) != 1 or not p.get('source_decoration') or set(p['source_decoration'].split(',')) == {'0'} or \
                    qa['placements'][p['source_part']].get('effective_mapping_status') == 'BLOCKED':
                return None
            count[next(iter(cs))] += 1
        official_counts = Counter()
        for p in inventories[sid]:
            if p['part_num'] == canonical:
                official_counts[p['color_id']] += p['quantity']
        if not count or count != official_counts:
            return None
        proofs.append({'set': sid, 'canonical_pattern': canonical, 'colour_quantities': dict(count)})
    return {'case_id': row['id'], 'rule': 'EXPLICIT_PATTERN_CATALOG_EXACT_PALETTE_QUANTITY',
            'choice': 'PRINT_CATALOG_CORRESPONDENCE', 'canonical_part': canonical,
            'source_parts': row['source_parts'], 'inventory_proof': proofs,
            'geometry_file': str(file), 'geometry_file_sha256': w.sha(file),
            'evidence': ['official LDraw pattern explicitly labels the Rebrickable pattern',
                         'selected decorated source mapping, exact full-set pattern/colour quantities',
                         'catalog pattern identity resolved; print orientation and geometry approval remain separate']}


def unique_inventory_pattern(row, recon, qa, inventories, relations, pattern_files):
    """A required pattern correction, never approval of the current wrong print.

    The entire decorated family has one official print and colour, its quantity
    matches exactly, and all its source placements are in this case. A matching
    real official pattern must exist; no blank/similar pattern is substituted.
    """
    if row['category'] != 'PRINT_AMBIGUITY' or len(row['canonical_candidates']) != 1:
        return None
    can = row['canonical_candidates'][0]
    files = pattern_files.get(can, [])
    if len(files) != 1:
        return None
    parents = relations['P'].get(can, set())
    family = set().union(*(relations['P'].get(p, set()) for p in parents)) if parents else set()
    if not family:
        return None
    proofs = []
    for sid in row['sets']:
        inv = [p for p in inventories[sid] if p['part_num'] in family]
        palette = {p['color_id'] for p in inv}
        if {p['part_num'] for p in inv} != {can} or len(palette) != 1 or '9999' in palette:
            return None
        members = {pid for pid in row['source_parts'] if pid.startswith(sid + ':')}
        ps = [p for p in recon['models'][sid]['parts'] if p['source_part'] in members]
        if not ps or any(not any(
                (qa['placements'].get(p['source_part'], {}).get('chosen_ldraw') or '') == parent + '.dat' or
                (qa['placements'].get(p['source_part'], {}).get('chosen_ldraw') or '').startswith(parent + 'p')
                for parent in parents) for p in ps):
            return None  # a unique inventory print cannot identify an unrelated physical shape
        designs = {p['source_design_id'] for p in ps}
        decorated = [p for p in recon['models'][sid]['parts'] if p['source_design_id'] in designs and
                     p.get('source_decoration') and set(p['source_decoration'].split(',')) != {'0'}]
        if {p['source_part'] for p in decorated} != members or len(decorated) != sum(p['quantity'] for p in inv):
            return None
        if any(qa['placements'][p['source_part']].get('effective_mapping_status') == 'BLOCKED' for p in ps):
            return None
        proofs.append({'set': sid, 'canonical_pattern': can, 'canonical_color_id': next(iter(palette)),
                       'official_quantity': len(decorated), 'all_decorated_source_quantity': len(decorated)})
    file = files[0]
    return {'case_id': row['id'], 'rule': 'UNIQUE_INVENTORY_PATTERN_REQUIRED_CORRECTION',
            'choice': 'OFFICIAL_PATTERN_CORRECTION_REQUIRED', 'canonical_part': can, 'source_parts': row['source_parts'],
            'inventory_proof': proofs, 'canonical_color_by_set': {p['set']:p['canonical_color_id'] for p in proofs},
            'geometry_file': str(file), 'geometry_file_sha256': w.sha(file),
            'required_appearance_correction': {'ldraw_file':file.name, 'status':'NOT_APPLIED_TO_GEOMETRY',
                                               'orientation_gate':'OPEN'},
            'evidence': ['pinned printed-part relationship, one official print/colour for the entire family in each set',
                         'all decorated source placements exactly equal inventory quantity; no ambiguous assignment',
                         'explicitly catalog-labelled real official pattern; current wrong print is not accepted']}


def build(mapping_path, official):
    mapping_path, official = mapping_path.resolve(), official.resolve()
    data, recon, qa = w.read(w.OUT / "review-data.json"), w.read(w.RECON), w.read(w.QA)
    overrides = w.read(w.OUT / "review-overrides.v1.json")
    reduction = w.read(w.OUT / "queue-reduction.json")
    for name, expected in recon["input_sha256"].items():
        if w.sha(w.CSV / (name + ".csv.gz")) != expected:
            raise ValueError("changed pinned catalog: " + name)
    xml = ET.parse(mapping_path).getroot()
    mapping = {}
    for element in xml.findall("Brick"):
        mapping.setdefault(element.get("lego"), set()).add(element.get("ldraw"))
    catalog = load_catalog(w.CSV, list(recon["models"]))
    inventories = {sid: inventory_for(sid, *catalog[:4])[0] for sid in recon["models"]}
    colors = ldd_colors(Path("/Applications/Studio 2.0/ldraw/LDConfig.ldr"), catalog[5])
    official_colors = official_colour_bridge(official / 'LDConfig.ldr', catalog[5])
    wanted_patterns = {can for row in data['part_cases'] if row['category'] == 'PRINT_AMBIGUITY' for can in row['canonical_candidates']}
    pattern_files = {}
    for file in (official / 'parts').glob('*.dat'):
        text = file.read_text(errors='replace')
        if not re.search(r'!LDRAW_ORG Part UPDATE', text):
            continue
        for can in set(re.findall(r'Rebrickable\s+([A-Za-z0-9]+)', text)) & wanted_patterns:
            pattern_files.setdefault(can, []).append(file)
    parts = []
    for row in data["part_cases"]:
        if row["id"] in overrides["part_decisions"]:
            continue
        resolution = reusable(row, data["part_cases"], overrides) or alias_resolution(
            row, recon, qa, inventories, colors, mapping, official) or official_colour_correspondence(
            row, recon, qa, inventories, official_colors, mapping, official) or uniform_inventory_palette(
            row, recon, qa, inventories, mapping, official) or printed_catalog_correspondence(
            row, recon, qa, inventories, official_colors, official) or unique_inventory_pattern(
            row, recon, qa, inventories, catalog[6], pattern_files)
        if resolution:
            parts.append(resolution)
    # Do not keep a modern revision as an identity blocker when the selected
    # official geometry already names the same catalog part. Keep all other
    # gates on the original case; this is partial progress, not case closure.
    resolved_ids = {p['case_id'] for p in parts}
    mold_progress = []
    for row in data['part_cases']:
        if row['category'] != 'MODERN_MOLD' or row['id'] in resolved_ids or row['id'] in overrides['part_decisions'] or len(row['canonical_candidates']) != 1:
            continue
        can = row['canonical_candidates'][0]
        name = row['source_ldraw']
        if not isinstance(name, str) or not (name == can + '.dat' or name.startswith((can + 'pc', can + 'pr'))):
            continue
        file = official / 'parts' / name
        if not file.is_file() or not all(any(p['part_num'] == can for p in inventories[s]) for s in row['sets']):
            continue
        mold_progress.append({'case_id': row['id'], 'canonical_part': can, 'source_parts': row['source_parts'],
                              'rule': 'SAME_SELECTED_CATALOG_MOLD_IDENTITY', 'geometry_file': str(file),
                              'geometry_file_sha256': w.sha(file), 'case_closed': False,
                              'remaining_gates': ['colour', 'quantity'] + (['print'] if name != can + '.dat' else []),
                              'evidence': ['same selected official catalog geometry and inventory identity; modern mold is acceptable',
                                           'colour/quantity and any pattern are independent unresolved gates']})
    assemblies = []
    # Individually researched official instruction decisions, NOT a generic
    # size/palette heuristic. Fingerprints pin the exact source and references.
    manifest = w.ROOT / "ArtSource/M85/T083/MT101ArmoredDrillingUnitV1/source_manifest.json"
    references = w.read(manifest)
    color_config = Path("/Applications/Studio 2.0/ldraw/LDConfig.ldr")
    evidence_files = {str(manifest): w.sha(manifest), str(color_config): w.sha(color_config)}
    evidence_files[str(official / 'LDConfig.ldr')] = w.sha(official / 'LDConfig.ldr')
    for name, digest in recon["input_sha256"].items():
        evidence_files[str(w.CSV / (name + ".csv.gz"))] = digest
    for resolution in parts + mold_progress:
        if "geometry_file_sha256" in resolution:
            file = Path(resolution["geometry_file"])
            evidence_files[str(file)] = resolution["geometry_file_sha256"]
    for ref in references["pageRasters"]:
        file = w.ROOT / ref["file"]
        if w.sha(file) != ref["sha256"]:
            raise ValueError("changed official MT-101 reference")
        evidence_files[str(file)] = ref["sha256"]
    book = OUTPUT / "7699-book1.pdf"
    if not book.is_file():
        raise ValueError("official 7699 book 1 research evidence missing")
    evidence_files[str(book)] = w.sha(book)
    specs = {
        "0": (102, "EQUIPMENT_INCLUDED_WITH_UNIT", "rear spacecraft; book 1 p29 and book 2 pp42–43", {"45705": 1, "41747": 1, "41748": 1}),
        "3": (52, "SECONDARY_PRODUCTION_UNIT", "separate alien craft excluded from MT-101; book 1 p14", {"58846": 2, "41769": 1, "41770": 1}),
        "6": (437, "PRODUCTION_UNIT", "six-wheel drilling chassis; book 2 cover and p35", {"2573": 6, "40340": 1, "54271": 1}),
        "8": (32, "EQUIPMENT_INCLUDED_WITH_UNIT", "nested mini-bike; book 1 p8 and book 2 pp42–43", {"6118": 2, "32002": 4}),
    }
    for suffix, (count, role, evidence, markers) in specs.items():
        aid = "7699:source-assembly:" + suffix
        # A human's definite choice ALWAYS wins; UNSURE stays in the file and
        # can be complemented by independently documented official evidence.
        decision = overrides["assembly_decisions"].get(aid)
        if decision and decision["choice"] != "UNSURE":
            continue
        members = [p for p in recon["models"]["7699"]["parts"] if p["semantic_assembly"] == aid]
        designs = Counter(p["source_design_id"] for p in members)
        if len(members) != count or any(designs[d] != n for d, n in markers.items()):
            raise ValueError("changed MT-101 researched component")
        assemblies.append({"assembly_id": aid, "role": role,
                           "target": None if suffix == "3" else "unit.astronauts.mt101_armored_drilling_unit",
                           "source_parts": [p["source_part"] for p in members],
                           "evidence": [evidence, "unique component construction markers and official completed configuration"],
                           "rule": "OFFICIAL_INSTRUCTION_COMPONENT_OWNERSHIP"})
    # 7648 p28 shows the detached rear-wheel members and paired round signs
    # on the one vehicle that the director already selected. This resolves
    # ownership, not their pose or the adapted target's final component fit.
    aid = '7648:source-assembly:0'
    owner = overrides['assembly_decisions'].get(aid, {})
    scope_manifest = w.ROOT / 'Docs/Development/M85UnitDesign/Batch02Astronauts/mobile_mining_platform_source_manifest_20260925_v1.json'
    scope = w.read(scope_manifest)
    ref = next(x for x in scope['officialReferences'] if x['setId'] == '7648')
    page = w.ROOT / ref['localAuditedPage']
    if w.sha(page) != ref['sha256FromT082Manifest']:
        raise ValueError('changed official 7648 completion page')
    evidence_files.update({str(page):w.sha(page), str(scope_manifest):w.sha(scope_manifest)})
    if owner.get('choice') == 'PRODUCTION_UNIT':
        for suffix, design in {'1':'6118','2':'30261','3':'30261','4':'6118'}.items():
            assembly_id = '7648:source-assembly:' + suffix
            if overrides['assembly_decisions'].get(assembly_id, {}).get('choice') not in (None,'UNSURE'):
                continue
            members = [p for p in recon['models']['7648']['parts'] if p['semantic_assembly'] == assembly_id]
            if len(members) != 1 or members[0]['source_design_id'] != design or members[0]['canonical_identity'] != design:
                raise ValueError('changed evidenced 7648 detached member')
            assemblies.append({'assembly_id':assembly_id, 'role':'EQUIPMENT_INCLUDED_WITH_UNIT',
                               'target':owner['target'], 'source_parts':[members[0]['source_part']],
                               'evidence':['official 7648 printed p28: completed vehicle with paired rear wheels and round signs',
                                           'exact pinned inventory identity; inherit only the director-selected vehicle owner'],
                               'rule':'OFFICIAL_COMPLETION_DETACHED_VEHICLE_MEMBER', 'human_owner':aid})
    # Instruction-confirmed factory neckwear: the source graph accidentally
    # splits the backpack off each figure. This does not attach an unassigned
    # crew member to a vehicle or reinterpret any human choice.
    figure_book = w.OUT / 'blocker-resolution/references/7649-book1.pdf'
    figure_page = w.OUT / 'blocker-resolution/references/7649-page03.png'
    if figure_book.exists() and figure_page.exists():
        for file in (figure_book, figure_page):
            evidence_files[str(file)] = w.sha(file)
        model = recon['models']['7649']
        backpacks = [p for p in model['parts'] if p['source_design_id'] == '2524']
        official_packs = [p for p in inventories['7649'] if p['part_num'] == '2524']
        if len(backpacks) == 2 and sum(p['quantity'] for p in official_packs) == 2 and all(
                p['figure'] and p['color_id'] == '15' for p in official_packs):
            for part in backpacks:
                aid = part['semantic_assembly']
                if overrides['assembly_decisions'].get(aid, {}).get('choice') not in (None, 'UNSURE'):
                    continue
                heads = [p for p in model['parts'] if p['source_design_id'] == '3626' and
                         p['semantic_assembly'].startswith('7649:figure:') and
                         abs(math.dist(part['source_position_ldd'], p['source_position_ldd']) - .15) < .0001]
                if len(heads) != 1 or part['source_material'].split(',')[0] != '1':
                    continue
                members = [p for p in model['parts'] if p['semantic_assembly'] == aid]
                if len(members) != 1:
                    continue
                parent = next(a for a in w.read(w.ENRICH)['models']['7649']['semantic_assemblies'] if a['id'] == heads[0]['semantic_assembly'])
                human = overrides['assembly_decisions'].get(parent['id'])
                target = (human.get('target') if human['choice'] in {'CREW', 'INCLUDED_EQUIPMENT', 'PRODUCTION_UNIT', 'SECONDARY_UNIT'}
                          else None) if human and human['choice'] != 'UNSURE' else parent['production_target']
                assemblies.append({'assembly_id': aid, 'role': 'PILOT_OR_CREW', 'target': target,
                                   'attachment_owner': parent['id'], 'source_parts': [part['source_part']],
                                   'exclusion_reason': 'official figure backpack; inherits existing separate crew scope, vehicle attachment is not inferred',
                                   'rule': 'OFFICIAL_FACTORY_FIGURE_NECKWEAR',
                                   'evidence': ['official 7649 book 1 printed p3: two astronaut backpacks fitted before their heads',
                                                'two matching white figure-inventory backpacks and unique source neck/head offsets']})
    # All three factory magnets serve the one director-selected carrier/load
    # package. Their fan placement is loose; ownership is not a pose correction.
    magnet_manifest = w.ROOT / 'Docs/Development/M85UnitDesign/Batch01RockRaiders/tunnel_transport_source_evidence.json'
    magref = w.read(magnet_manifest)
    for ref in magref['references']:
        file = w.ROOT / ref['file']
        if w.sha(file) != ref['sha256']:
            raise ValueError('changed official Tunnel Transport instruction page')
        evidence_files[str(file)] = ref['sha256']
    evidence_files[str(magnet_manifest)] = w.sha(magnet_manifest)
    targets = {d.get('target') for aid, d in overrides['assembly_decisions'].items() if aid.startswith('4980:') and
               d['choice'] in {'PRODUCTION_UNIT', 'INCLUDED_EQUIPMENT', 'SECONDARY_UNIT'} and d.get('target')}
    magnets = [p for p in recon['models']['4980']['parts'] if p['source_design_id'] == '73092']
    invmag = [p for p in inventories['4980'] if p['part_num'] == '73092']
    if len(targets) == 1 and len(magnets) == 3 and sum(p['quantity'] for p in invmag) == 3 and all(p['color_id'] == '0' for p in invmag):
        for p in magnets:
            aid = p['semantic_assembly']
            if overrides['assembly_decisions'].get(aid, {}).get('choice') not in (None, 'UNSURE'):
                continue
            members = [x for x in recon['models']['4980']['parts'] if x['semantic_assembly'] == aid]
            if len(members) != 1 or p['source_material'].split(',')[0] != '26':
                continue
            assemblies.append({'assembly_id': aid, 'role': 'EQUIPMENT_INCLUDED_WITH_UNIT', 'target': next(iter(targets)),
                               'source_parts': [p['source_part']], 'rule': 'OFFICIAL_CARRIER_FACTORY_MAGNETS',
                               'evidence': ['official 4980 pp29–31: carrier magnetic attachment and loaded magnetised basket',
                                            'pinned inventory three black 73092; sole director-selected carrier/load owner; loose fan pose remains unapproved']})
    # Official factory ammunition remains with its evidenced launcher owner;
    # loaded and loose spares are not separate vehicles. This assigns scope
    # only, never firing behaviour or an invented loaded pose.
    ammo_specs = [
        ('7691', '58842', 4, '7691:source-assembly:3',
         w.ROOT / 'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf',
         w.OUT / 'blocker-resolution/references/7691-ammo-page21.png',
         'official 7691 printed p21: blue foam projectiles in the white secondary craft launchers'),
        ('7699', '54821', 3, '7699:source-assembly:6',
         OUTPUT / '7699-book2.pdf',
         w.OUT / 'blocker-resolution/references/7699-ammo-page43.png',
         'official 7699 book 2 printed p43: blue sphere loaded and fired from the MT-101 chassis launcher'),
    ]
    for sid, design, count, owner_id, book, page, proof in ammo_specs:
        if not book.exists() or not page.exists():
            continue
        human = overrides['assembly_decisions'].get(owner_id, {})
        owner = (human if human.get('choice') in {'PRODUCTION_UNIT', 'SECONDARY_UNIT', 'INCLUDED_EQUIPMENT'}
                 else next((a for a in assemblies if a['assembly_id'] == owner_id), {}))
        if not owner.get('target'):
            continue
        projectiles = [p for p in recon['models'][sid]['parts'] if p['source_design_id'] == design]
        expected = Counter()
        for p in inventories[sid]:
            if p['part_num'] == design:
                expected[p['color_id']] += p['quantity']
        actual = Counter()
        for p in projectiles:
            cs = official_colors.get(p['source_material'].split(',')[0], set())
            if len(cs) == 1:
                actual[next(iter(cs))] += 1
        if len(projectiles) != count or sum(expected.values()) != count or actual != expected:
            continue
        for file in (book, page):
            evidence_files[str(file)] = w.sha(file)
        for p in projectiles:
            aid = p['semantic_assembly']
            if overrides['assembly_decisions'].get(aid, {}).get('choice') not in (None, 'UNSURE'):
                continue
            members = [x for x in recon['models'][sid]['parts'] if x['semantic_assembly'] == aid]
            if len(members) != 1 or p['canonical_identity'] != design:
                continue
            assemblies.append({'assembly_id': aid, 'role': 'EQUIPMENT_INCLUDED_WITH_UNIT',
                               'target': owner['target'], 'attachment_owner': owner_id,
                               'source_parts': [p['source_part']], 'rule': 'OFFICIAL_FACTORY_LAUNCHER_AMMUNITION',
                               'evidence': [proof, 'exact full-set projectile identity, colour and quantity; inherit existing launcher scope',
                                            'loose spare positions are preserved; this does not approve their production pose']})
    result = {"schema": "t084-automated-review-evidence.v1", "production_authorized": False,
              "input_sha256": {"review_data": w.sha(w.OUT / "review-data.json"), "overrides": w.sha(w.OUT / "review-overrides.v1.json"),
                               "reconciliation": w.sha(w.RECON), "enrichment": w.sha(w.ENRICH), "qa": w.sha(w.QA),
                               "mapping": w.sha(mapping_path)},
              "evidence_files": evidence_files | {str(mapping_path): w.sha(mapping_path)},
              "part_resolutions": parts, "assembly_resolutions": assemblies,
              "logical_mold_progress": mold_progress,
              "closure_scope": "source-to-inventory correspondence / ownership only; mold, print, pose and geometry QA are not certified",
              "remaining_cases": [{"id": row["id"], "priority": row["priority"], "reason": row["priority_reason"],
                                    "next_step": row["reason"]} for row in reduction["part_cases"]
                                   if row["id"] not in {x["case_id"] for x in parts}
                                   and row["id"] not in overrides["part_decisions"]]}
    # Optional bounded family research complements the existing rules. Each
    # cached source/reference is fingerprinted; whole-case membership remains
    # enforced by apply(). Do not turn composite identity into geometry approval.
    from t084_family_evidence import current as family_evidence, FILE as family_file
    from t084_cockpit_evidence import current as cab_evidence, FILE as cab_file, merge_records
    from t084_ribbed_hose_evidence import current as hose_evidence, FILE as hose_file
    from t084_catalog_closure_evidence import current as catalog_evidence, FILE as catalog_file, PATTERN_FILE as pattern_file
    from t084_whole_substitution_evidence import current as whole_evidence, FILE as whole_file
    from t084_factory_cannon_evidence import current as cannon_evidence, FILE as cannon_file, GREY_FILE as cannon_grey_file
    from t084_aero_guide_evidence import current as guide_evidence, FILE as guide_file
    from t084_rock_raiders_evidence import current as rr_evidence, FILE as rr_file
    from t084_pins_ownership_evidence import current as pins_evidence, FILE as pins_file
    from t084_pin_followup_evidence import current as followup_evidence, FILE as followup_file, PRINT_FILE as round_print_file, TILE_FILE as tile_file
    from t084_ownership_instruction_evidence import current as ownership_evidence, FILE as ownership_file, PAYLOAD_FILE as payload_file
    from t084_part_identity_evidence import current as identity_evidence, FILE as identity_file, PRINT_FILE as identity_print_file, JOINER_FILE as identity_joiner_file, PIN_FILE as identity_pin_file, SPLIT_FILE as identity_split_file, TILE_FILE as identity_tile_file
    for family_file, family in [(family_file, family_evidence()), (cab_file, cab_evidence()),
                               (hose_file, hose_evidence()), (catalog_file, catalog_evidence()),
                               (pattern_file, catalog_evidence(pattern_file)), (whole_file, whole_evidence()), (cannon_file, cannon_evidence()), (cannon_grey_file, cannon_evidence(cannon_grey_file)), (guide_file, guide_evidence()), (rr_file, rr_evidence()), (pins_file, pins_evidence()), (followup_file, followup_evidence()), (round_print_file, followup_evidence(round_print_file)), (tile_file, followup_evidence(tile_file)), (ownership_file, ownership_evidence()), (payload_file, ownership_evidence(payload_file))]:
        if not family:
            continue
        result['assembly_resolutions'] = merge_records(result['assembly_resolutions'], family.get('assembly_resolutions', []), 'assembly_id')
        result['part_resolutions'] = merge_records(result['part_resolutions'], family.get('part_resolutions', []), 'case_id')
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), family['composite_allocations'], 'id')
        result['partial_part_correspondences'] = merge_records(result.get('partial_part_correspondences', []), family.get('partial_part_correspondences', []), 'case_id')
        result['composite_allocation_extensions'] = merge_records(result.get('composite_allocation_extensions', []), family.get('composite_allocation_extensions', []), 'id')
        result['whole_part_correspondences'] = merge_records(result.get('whole_part_correspondences', []), family.get('whole_part_correspondences', []), 'case_id')
        result['instruction_part_correspondences'] = merge_records(result.get('instruction_part_correspondences', []), family.get('instruction_part_correspondences', []), 'case_id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), family.get('instruction_correspondence_extensions', []))
        result['instruction_page_errata'] = merge_records(result.get('instruction_page_errata', []), family.get('instruction_page_errata', []), 'allocation_id')
        result['evidence_files'].update(family['input_sha256'])
        result['evidence_files'].update(family['evidence_files'])
        result['evidence_files'][str(family_file)] = w.sha(family_file)
    from t084_installation_identity_evidence import FILE as installation_file, SOCKET_FILE as socket_file
    from t084_joiner_slot_evidence import FILE as joiner_slot_file
    from t084_socket_family_evidence import FILE as socket_family_file
    from t084_pin_station_evidence import FILE as pin_station_file
    for family_file in [identity_file, identity_print_file, identity_joiner_file, identity_pin_file, identity_split_file, identity_tile_file, installation_file, socket_file, joiner_slot_file, socket_family_file, pin_station_file]:
        family = identity_evidence(family_file)
        if family:
            result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), family['instruction_correspondence_extensions'])
            result['evidence_files'].update(family['input_sha256'])
            result['evidence_files'].update(family['evidence_files'])
            result['evidence_files'][str(family_file)] = w.sha(family_file)
    from t084_visor_correspondence_evidence import FILE as visor_file
    visor = identity_evidence(visor_file)
    if visor:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), visor['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), visor['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), visor['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(visor['input_sha256'])
        result['evidence_files'].update(visor['evidence_files'])
        result['evidence_files'][str(visor_file)] = w.sha(visor_file)
    from t084_partial_hose_evidence import FILE as installed_hose_file
    installed_hose = identity_evidence(installed_hose_file)
    if installed_hose:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), installed_hose['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), installed_hose['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), installed_hose['production_gates'], 'id')
        validate_shared_integral_allocations(result)
        validated_production_gates(result)
        result['evidence_files'].update(installed_hose['input_sha256'])
        result['evidence_files'].update(installed_hose['evidence_files'])
        result['evidence_files'][str(installed_hose_file)] = w.sha(installed_hose_file)
    from t084_partial_installation_evidence import FILE as partial_installation_file
    partial_installation = identity_evidence(partial_installation_file)
    if partial_installation:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), partial_installation['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), partial_installation['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), partial_installation['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(partial_installation['input_sha256'])
        result['evidence_files'].update(partial_installation['evidence_files'])
        result['evidence_files'][str(partial_installation_file)] = w.sha(partial_installation_file)
    from t084_commander_arm_evidence import FILE as commander_arm_file
    commander_arms = identity_evidence(commander_arm_file)
    if commander_arms:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), commander_arms['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), commander_arms['instruction_correspondence_extensions'])
        result['evidence_files'].update(commander_arms['input_sha256'])
        result['evidence_files'].update(commander_arms['evidence_files'])
        result['evidence_files'][str(commander_arm_file)] = w.sha(commander_arm_file)
    from t084_grabber_pair_evidence import FILE as grabber_file, validate_allocations as validate_grabber_pairs
    grabbers = identity_evidence(grabber_file)
    if grabbers:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), grabbers['composite_allocations'], 'id')
        validate_grabber_pairs(result)
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), grabbers['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), grabbers['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(grabbers['input_sha256'])
        result['evidence_files'].update(grabbers['evidence_files'])
        result['evidence_files'][str(grabber_file)] = w.sha(grabber_file)
    from t084_remaining_identity_evidence import FILE as remaining_identity_file
    installed_families = identity_evidence(remaining_identity_file)
    if installed_families:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), installed_families['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), installed_families['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), installed_families['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(installed_families['input_sha256'])
        result['evidence_files'].update(installed_families['evidence_files'])
        result['evidence_files'][str(remaining_identity_file)] = w.sha(remaining_identity_file)
    from t084_installed_alternate_evidence import FILE as alternate_file
    installed_alternates = identity_evidence(alternate_file)
    if installed_alternates:
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), installed_alternates['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), installed_alternates['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), installed_alternates['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(installed_alternates['input_sha256'])
        result['evidence_files'].update(installed_alternates['evidence_files'])
        result['evidence_files'][str(alternate_file)] = w.sha(alternate_file)
    from t084_grabber_band_evidence import FILE as band_file
    claw_band = identity_evidence(band_file)
    if claw_band:
        result['assembly_resolutions'] = merge_records(result['assembly_resolutions'], claw_band['assembly_resolutions'], 'assembly_id')
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), claw_band['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), claw_band['instruction_correspondence_extensions'])
        result['production_gates'] = merge_records(result.get('production_gates', []), claw_band['production_gates'], 'id')
        validated_production_gates(result)
        result['evidence_files'].update(claw_band['input_sha256'])
        result['evidence_files'].update(claw_band['evidence_files'])
        result['evidence_files'][str(band_file)] = w.sha(band_file)
    from t084_surplus_template_evidence import FILE as template_file
    templates = identity_evidence(template_file)
    if templates:
        result['assembly_resolutions'] = merge_records(result['assembly_resolutions'], templates['assembly_resolutions'], 'assembly_id')
        result['evidence_files'].update(templates['input_sha256'])
        result['evidence_files'].update(templates['evidence_files'])
        result['evidence_files'][str(template_file)] = w.sha(template_file)
    from t084_dependency_cluster_evidence import FILE as cluster_file, validate_allocations as validate_cluster_allocations
    cluster = identity_evidence(cluster_file)
    if cluster:
        validate_cluster_allocations(cluster)
        result['composite_allocations'] = merge_records(result.get('composite_allocations', []), cluster['composite_allocations'], 'id')
        result['instruction_correspondence_extensions'] = merge_instruction_extensions(result.get('instruction_correspondence_extensions', []), cluster['instruction_correspondence_extensions'])
        result['evidence_files'].update(cluster['input_sha256'])
        result['evidence_files'].update(cluster['evidence_files'])
        result['evidence_files'][str(cluster_file)] = w.sha(cluster_file)
    w.write(DECISIONS, result)
    print(json.dumps({"part_correspondence_resolutions": len(result['part_resolutions']), "assembly_resolutions": len(assemblies),
                      "rules": dict(Counter(p["rule"] for p in result['part_resolutions']))}))
    return result


def current_evidence():
    path = w.OUT / "automated-resolution/decisions.json"
    if not path.exists():
        return None
    evidence = w.read(path)
    if evidence.get("schema") != "t084-automated-review-evidence.v1" or evidence.get("production_authorized") is not False:
        raise ValueError("invalid automatic evidence schema/authorization")
    paths = {"review_data": w.OUT / "review-data.json", "overrides": w.OUT / "review-overrides.v1.json",
             "reconciliation": w.RECON, "enrichment": w.ENRICH, "qa": w.QA}
    for key, path in paths.items():
        if evidence["input_sha256"][key] != w.sha(path):
            raise ValueError("automatic research is stale; regenerate before rebuilding: " + key)
    for path, digest in evidence["evidence_files"].items():
        if w.sha(Path(path)) != digest:
            raise ValueError("automatic research reference changed: " + path)
    return evidence


def canonical_for(record, pid):
    by_set = record.get('canonical_part_by_set')
    if by_set is not None:
        if set(by_set) != {p.split(':')[0] for p in record['source_parts']} or not all(isinstance(v, str) and v for v in by_set.values()):
            raise ValueError('canonical identities must cover exactly the evidenced sets')
        return by_set[pid.split(':')[0]]
    return record['canonical_part']


def merge_instruction_extensions(old, added):
    """Versioned supplemental proofs may share a case but never replace a proof."""
    result = {row.get('id',row['case_id']):row for row in old}
    for row in added:
        key = row.get('id',row['case_id'])
        if key in result and result[key] != row:
            raise ValueError('attempt to replace instruction contributor proof')
        result[key] = row
    return list(result.values())


def materialized_allocations(evidence):
    """Append new contributor proofs while retaining original allocation history."""
    allocations = {a['id']:dict(a) for a in evidence.get('composite_allocations', [])}
    contributors = [p for a in allocations.values() for p in a['source_parts']]
    if len(allocations) != len(evidence.get('composite_allocations', [])) or len(contributors) != len(set(contributors)):
        raise ValueError('composite allocations must have unique identities and disjoint contributors')
    seen = set(contributors)
    for extension in evidence.get('composite_allocation_extensions', []):
        base = allocations[extension['base_allocation_id']]
        members = set(extension['source_parts'])
        if (not members or len(members) != len(extension['source_parts']) or members & seen
            or set(base['source_parts']) != set(extension['original_source_parts'])
            or base['canonical_part'] != extension['canonical_part']
            or base['canonical_color_id'] != extension['canonical_color_id']
            or base['canonical_quantity'] != extension['official_quantity']
            or not extension.get('instruction_context') or not extension.get('connection_context')):
            raise ValueError('allocation extension must preserve one existing inventory allocation and exact original contributors')
        seen.update(members)
        base.update({'source_parts':base['source_parts'] + extension['source_parts'],
                     'source_quantity':len(base['source_parts']) + len(members),
                     'official_quantity':extension['official_quantity'],
                     'scope_status':extension['scope_status'],
                     'instruction_context':extension['instruction_context'],
                     'connection_context':extension['connection_context'],
                     'contributor_extension_ids':[extension['id']],
                     'required_appearance_correction':extension['required_appearance_correction']})
    for correction in evidence.get('instruction_page_errata', []):
        a = allocations[correction['allocation_id']]
        if a['instruction_context'] != correction['original_context']:
            raise ValueError('instruction page correction changed original research context')
        a['original_instruction_context'] = a['instruction_context']
        a['instruction_context'] = correction['verified_context']
    return list(allocations.values())


def validate_shared_integral_allocations(evidence):
    """Only the two evidenced 7316 hoses may span preserved artifact groups."""
    shared = [a for a in evidence.get('composite_allocations', [])
              if a.get('scope_status') == 'SHARED_INTEGRAL_ALLOCATION']
    if not shared:
        return
    from t084_partial_hose_evidence import RUNS, TARGET, RULE
    import t084_reduce_review_queue as reduce
    data, human = w.read(w.OUT/'review-data.json'), w.read(w.OUT/'review-overrides.v1.json')
    raw = {p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners = reduce.effective_part_targets(raw, data, human, [], evidence)
    expected = {frozenset(f'7316:part:{n}' for n in run[:2]):
                {f'7316:part:{n}' for n in range(run[8],run[9]+1)} for run in RUNS}
    seen = set()
    for a in shared:
        included = a['included_endpoint_source_parts']; excluded = a['excluded_diagnostic_source_parts']
        ends = frozenset(included); members = set(a['source_parts'])
        if (ends not in expected or ends in seen or set(excluded)!=expected[ends]
            or len(included)!=2 or len(excluded)!=17 or len(a['source_parts'])!=19
            or members != ends | set(excluded) or a['set']!='7316'
            or a['canonical_part']!='78c13' or a['canonical_color_id']!='135'
            or a['rule']!=RULE or a['production_target']!=TARGET
            or a['production_authorized'] is not False
            or any(owners[p]!=TARGET for p in included)
            or any(owners[p] is not None for p in excluded)
            or human['assembly_decisions']['7316:source-assembly:1']['choice']!='SECONDARY_UNIT'
            or any(human['assembly_decisions']['7316:source-assembly:'+n]['choice']!='SOURCE_ARTIFACT' for n in ['9','14'])
            or not a.get('scope_resolution') or not a.get('verified_native_signature')):
            raise ValueError('integral hose allocation must retain evidenced endpoints, artifacts and accepted ownership')
        seen.add(ends)
    if seen != set(expected):
        raise ValueError('integral hose allocation must cover both exact inventory slots')


def manifest_allocation_scope(allocation, included_ids):
    if set(allocation['source_parts']) <= included_ids:
        return 'OWNED_BY_TARGET'
    if (allocation.get('scope_status')=='SHARED_INTEGRAL_ALLOCATION'
        and set(allocation['included_endpoint_source_parts']) <= included_ids
        and not set(allocation['excluded_diagnostic_source_parts']) & included_ids):
        return 'SHARED_INTEGRAL_ALLOCATION'
    return 'UNRESOLVED_SPLIT_SCOPE'


def validated_production_gates(evidence):
    """Later gates preserve source contributors and never confer production use."""
    allocations = materialized_allocations(evidence)
    gates = evidence.get('production_gates', [])
    if len({g['id'] for g in gates}) != len(gates):
        raise ValueError('duplicate production gate')
    for gate in gates:
        flex_slots = {('7316','78c13'):None, ('4950','30104'):{'4950:part:180'},
                      ('4970','30104'):{'4970:part:231'}}
        flex_key = (gate['set'],gate['canonical_part'])
        members = {p for a in allocations if a['set']==gate['set'] and
                   a['canonical_part']==gate['canonical_part'] for p in a['source_parts']}
        if (gate['classification']!='BLOCKING_LATER' or gate['status']!='OPEN'
            or gate['production_authorized'] is not False or not members
            or set(gate['source_parts'])!=members or len(gate['source_parts'])!=len(members)
            or (gate.get('kind','GEOMETRY')=='GEOMETRY' and gate['canonical_mesh_available'] is not False)
            or gate.get('kind','GEOMETRY') not in {'GEOMETRY','FLEX_POSE'}
            or (gate.get('kind')=='FLEX_POSE' and (gate['canonical_mesh_available'] is not True
                or not gate.get('mesh_authority') or flex_key not in flex_slots
                or gate['id']!='PRODUCTION_FLEX_POSE_OPEN_'+gate['set']+'_'+gate['canonical_part']
                or (flex_slots.get(flex_key) is not None and set(gate['source_parts'])!=flex_slots[flex_key])))
            or gate['fit_pose']!='OPEN'
            or gate['appearance']!='OPEN' or not gate['required_evidence']):
            raise ValueError('production geometry gate must retain exact correspondence and open acceptance requirements')
    return gates


def validated_whole_progress(evidence, part_rows, overrides):
    """Whole allocations complement immutable older partial proofs, not answers."""
    allocations = {a['id']:a for a in materialized_allocations(evidence)}
    full = {p['case_id'] for p in evidence['part_resolutions']}
    partial = {p['case_id']:set(p['source_parts']) for p in evidence.get('partial_part_correspondences', [])}
    seen = set()
    for record in evidence.get('whole_part_correspondences', []):
        cid = record['case_id']; members = set(record['source_parts'])
        original = set(part_rows[cid]['source_parts'])
        if cid in seen or cid in overrides['part_decisions'] or cid in full or not members or not members <= original:
            raise ValueError('whole correspondence must preserve human/full decisions and exact source membership')
        seen.add(cid)
        if members & partial.get(cid,set()) or set(record['remaining_source_parts']) != original - members:
            raise ValueError('whole correspondence overlaps prior proof or changes remaining source membership')
        used = [allocations[aid] for aid in record['composite_allocation_ids']]
        covered = set()
        for allocation in used:
            ids = allocation['source_parts']
            if (allocation['canonical_part'] != record['canonical_part'] or allocation['canonical_quantity'] != 1
                or allocation.get('official_quantity') != 1 or len(ids) != len(set(ids))
                or allocation.get('source_quantity') != len(ids)
                or allocation.get('scope_status') not in {'OWNED_BY_TARGET','OUTSIDE_CURRENT_TARGET'}
                or not allocation.get('instruction_context') or not allocation.get('connection_context')):
                raise ValueError('whole correspondence requires one documented factory assembly, explicit scope and connections')
            if covered.intersection(ids): raise ValueError('overlapping whole factory allocations')
            covered.update(ids)
        if not members <= covered:
            raise ValueError('whole correspondence outside the evidenced factory construction')
        yield record


def whole_target_coverage(evidence, data, overrides):
    """Coverage only; unresolved off-target contributors remain in research."""
    rows = {p['id']:p for p in data['part_cases']}
    partial = {p['case_id']:set(p['source_parts']) for p in validated_partial_progress(evidence, rows, overrides)}
    result = {cid:set(members) for cid,members in partial.items()}
    for record in validated_whole_progress(evidence, rows, overrides):
        result[record['case_id']] = set(record['source_parts']) | partial.get(record['case_id'],set())
    for record in validated_instruction_progress(evidence, rows, overrides):
        result.setdefault(record['case_id'], set()).update(record['assignments'])
        result[record['case_id']].update(partial.get(record['case_id'], set()))
    return result


def validated_partial_progress(evidence, rows, overrides):
    """Use the same partial-proof requirements for application and coverage."""
    full_ids = {record['case_id'] for record in evidence['part_resolutions']}
    allocations = {a['id']:a for a in materialized_allocations(evidence)}
    for record in evidence.get('partial_part_correspondences', []):
        cid = record['case_id'];members = set(record['source_parts']);original = set(rows[cid]['source_parts'])
        if cid in overrides['part_decisions'] or cid in full_ids or not members or not members < original:
            raise ValueError('partial correspondence must leave a case open and preserve human decisions')
        if set(record['remaining_source_parts']) != original - members:
            raise ValueError('partial correspondence changed remaining membership')
        if record.get('evidence_kind') == 'EXACT_CATALOG_INVENTORY_SUBSET':
            proofs = record.get('inventory_proof', [])
            if {p['set'] for p in proofs} != {p.split(':')[0] for p in members} or any(
                    not p.get('official_quantity') or p['official_quantity'] != p['all_source_quantity'] for p in proofs):
                raise ValueError('partial catalog correspondence requires exact full-set inventory budgets')
        else:
            covered = {p for aid in record['composite_allocation_ids'] for p in allocations[aid]['source_parts']}
            if not members <= covered or any(allocations[aid]['scope_status'] != 'OWNED_BY_TARGET' for aid in record['composite_allocation_ids']):
                raise ValueError('partial correspondence requires complete owned run allocations')
        yield record


def validated_instruction_progress(evidence, rows, overrides):
    """Add instruction-bound contributors without replacing earlier case proofs."""
    validate_shared_integral_allocations(evidence)
    from t084_grabber_pair_evidence import validate_allocations as validate_grabber_pairs
    paired_ids = validate_grabber_pairs(evidence)
    allocations = {a['id']:a for a in materialized_allocations(evidence)}
    composite_members = {p for a in allocations.values() for p in a['source_parts']}
    previous = {p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences']
                for row in evidence.get(field,[]) for p in row['source_parts']}
    seen = set()
    for record in evidence.get('instruction_part_correspondences', []) + evidence.get('instruction_correspondence_extensions', []):
        cid = record['case_id']; members = set(record['assignments'])
        if members & seen or cid in overrides['part_decisions'] or not members or not members <= set(rows[cid]['source_parts']) or members & previous:
            raise ValueError('instruction proof must preserve prior answers and contributor proofs')
        seen.update(members)
        for pid, assignment in record['assignments'].items():
            if not assignment.get('instruction_context') or not assignment.get('connection_context'):
                raise ValueError('instruction correspondence requires installation context')
            aid = assignment.get('allocation_id')
            if aid:
                a = allocations[aid]
                if a.get('scope_status')=='SHARED_INTEGRAL_ALLOCATION' and pid not in a['included_endpoint_source_parts']:
                    raise ValueError('excluded diagnostic hose body cannot become target identity assignment')
                expected_quantity = 2 if aid in paired_ids else 1
                if pid not in a['source_parts'] or a.get('scope_status') not in {'OWNED_BY_TARGET','OUTSIDE_CURRENT_TARGET','SHARED_INTEGRAL_ALLOCATION'} or a['canonical_quantity'] != expected_quantity or a['official_quantity'] != expected_quantity or a['source_quantity'] != len(set(a['source_parts'])) or (a['canonical_part'],a['canonical_color_id']) != (assignment['canonical_part'],assignment['canonical_color_id']):
                    raise ValueError('instruction proxy must retain one exact inventory allocation')
            else:
                proof = assignment['inventory_proof']
                if (not proof['official_quantity'] or proof['official_quantity'] != len(set(proof['source_parts'])) or len(proof['source_parts']) != len(set(proof['source_parts'])) or set(proof['source_parts']) & composite_members or pid not in proof['source_parts']
                    or proof['canonical_part'] != assignment['canonical_part'] or proof['canonical_color_id'] != assignment['canonical_color_id']):
                    raise ValueError('ordinary instruction proof requires exact unconsumed inventory budget')
        yield record


def apply(enriched, data, overrides):
    evidence = current_evidence()
    if not evidence:
        return []
    part_rows = {r["id"]: r for r in data["part_cases"]}
    source = {p["source_part"]: p for m in enriched["models"].values() for p in m["parts"]}
    applied = []
    for record in evidence.get('logical_mold_progress', []):
        if record['case_id'] in overrides['part_decisions'] or set(record['source_parts']) != set(part_rows[record['case_id']]['source_parts']):
            raise ValueError('logical mold progress cannot override a human answer or change membership')
        for pid in record['source_parts']:
            source[pid].update({'canonical_identity': record['canonical_part'],
                                'decision_status': 'LOGICAL_MOLD_ACCEPTED_OTHER_GATES_OPEN'})
    for record in evidence["assembly_resolutions"]:
        aid = record["assembly_id"]
        if overrides["assembly_decisions"].get(aid, {}).get("choice") not in (None, "UNSURE"):
            raise ValueError("research attempted to override a definite human assembly choice")
        sid = aid.split(":")[0]
        assembly = next(a for a in enriched["models"][sid]["semantic_assemblies"] if a["id"] == aid)
        members = {p["source_part"] for p in enriched["models"][sid]["parts"] if p["semantic_assembly"] == aid}
        if members != set(record["source_parts"]):
            raise ValueError("automatic assembly membership changed")
        assembly.update({"role": record["role"], "production_target": record["target"], "confidence": "OFFICIAL_INSTRUCTION_CANDIDATE"})
        for pid in members:
            if source[pid].get('substitution_decision') == 'SOURCE_ARTIFACT':
                continue  # a definite human part exclusion wins within an included assembly
            source[pid].update({"semantic_role": record["role"], "production_target": record["target"],
                                "exclusion_reason": None if record["target"] else record.get('exclusion_reason', "official instruction book 1 p14: separate alien craft, outside MT-101 target")})
            if record.get('attachment_owner'):
                source[pid]['attachment_owner'] = record['attachment_owner']
        applied.append("research:" + aid)
    for record in evidence["part_resolutions"]:
        cid = record["case_id"]
        if cid in overrides["part_decisions"]:
            raise ValueError("research attempted to replace a human part answer")
        if set(record["source_parts"]) != set(part_rows[cid]["source_parts"]):
            raise ValueError("automatic part membership changed")
        for pid in record["source_parts"]:
            source[pid].update({"canonical_identity": canonical_for(record, pid), "substitution_decision": record["choice"],
                                "decision_status": "RESEARCH_CORRESPONDENCE_CANDIDATE_NOT_GEOMETRY_APPROVAL"})
            if record.get('canonical_color_by_set'):
                source[pid]['canonical_color_id'] = record['canonical_color_by_set'][pid.split(':')[0]]
            if record.get('required_appearance_correction'):
                source[pid]['required_appearance_correction'] = record['required_appearance_correction']
        applied.append("research:" + cid)
    allocations = {a['id']:a for a in materialized_allocations(evidence)}
    for record in validated_partial_progress(evidence, part_rows, overrides):
        cid = record['case_id']
        members = set(record['source_parts'])
        for pid in members:
            source[pid].update({'canonical_identity': canonical_for(record, pid),
                                'substitution_decision': record['choice'],
                                'decision_status': 'RESEARCH_PARTIAL_CORRESPONDENCE_CASE_STILL_OPEN',
                                'required_appearance_correction': record['required_appearance_correction']})
            if record.get('canonical_color_by_set'):
                source[pid]['canonical_color_id'] = record['canonical_color_by_set'][pid.split(':')[0]]
        applied.append('research-progress:' + cid)
    for record in validated_whole_progress(evidence, part_rows, overrides):
        for pid in record['source_parts']:
            source[pid].update({'canonical_identity':record['canonical_part'],
                'substitution_decision':record['choice'],
                'decision_status':'WHOLE_FACTORY_CORRESPONDENCE_NOT_GEOMETRY_APPROVAL',
                'whole_composite_allocation_ids':[aid for aid in record['composite_allocation_ids'] if pid in allocations[aid]['source_parts']],
                'required_appearance_correction':record['required_appearance_correction']})
        applied.append('research-whole:' + record['case_id'])
    for record in validated_instruction_progress(evidence, part_rows, overrides):
        for pid, assignment in record['assignments'].items():
            source[pid].update({'canonical_identity':assignment['canonical_part'],
                'canonical_color_id':assignment['canonical_color_id'],
                'substitution_decision':assignment['relationship'],
                'decision_status':'INSTRUCTION_CORRESPONDENCE_NOT_GEOMETRY_APPROVAL',
                'required_appearance_correction':assignment['required_appearance_correction']})
            if assignment.get('allocation_id'):
                source[pid]['whole_composite_allocation_ids'] = [assignment['allocation_id']]
        applied.append('research-instruction:' + record['case_id'])
    return applied


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--official", type=Path, required=True)
    args = parser.parse_args()
    build(args.mapping, args.official)
