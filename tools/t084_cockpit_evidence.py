#!/usr/bin/env python3
"""Bounded correspondence evidence for four verified Rock Raiders cab snapshots.

A complete 41-part substitute represents ONE 30298, not 41 mold aliases.
Source geometry, pose and appearance are never promoted by this rule.
"""
from collections import Counter
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
from t084_reconcile_source import load_catalog, inventory_for
from t084_family_evidence import local, material, undecorated, relative_rotation, checked_allocations

FOLDER = w.OUT / 'cockpit-frame-pass'
FILE = FOLDER / 'family-evidence.json'
RULE = 'OFFICIAL_30298_COMPLETE_CAB_FRAME_PROXY'
SETS = ('4940', '4950', '4970', '4980')
COUNTS = {'48729': 16, '59443': 6, '30374': 6, '32126': 4, '32062': 2,
          '30553': 2, '3673': 2, '63965': 2, '75535': 1}
STEPS = {'4940': 'p22 step22: cage fitted over cockpit',
         '4950': 'pp20–21 steps19–20: open cab followed by fitted cage and top grille',
         '4970': 'pp23–24 steps19–20: open cab followed by fitted cage',
         '4980': 'p14 steps22–23: cage fitted over pilot and cockpit'}
CORRECTION = 'Replace whole 41-part lattice with official 30298 Brown cage; preserve source membership. Fit hinge/contact pose and check silhouette against instructions; source approximation is not approved production geometry.'


def frame_members(parts):
    members = [p for p in parts if p['design_id'] in COUNTS and material(p) == '25']
    if Counter(p['design_id'] for p in members) != Counter(COUNTS) or not all(undecorated(p) for p in members):
        raise ValueError('unsupported complete cab representation')
    anchor = next(p for p in members if p['design_id'] == '75535')
    # Stable rear bridge/hinge structure shared by all four separately verified
    # poses. Outer clip/bar hinges differ; a whole-file QA fingerprint bounds
    # this rule to those known poses rather than extrapolating by proximity.
    for design, locations in {'3673': [[0, 0, -.8], [0, 0, .8]],
                              '32062': [[-.4, 0, -2], [-.4, 0, .4]]}.items():
        group = [p for p in members if p['design_id'] == design]
        if any(sum(math.dist(local(p, anchor), v) < .005 for p in group) != 1 for v in locations):
            raise ValueError('cab rear connection signature changed')
    return members, anchor


def merge_records(old, added, key):
    result = {r[key]: r for r in old}
    for record in added:
        if record[key] in result and result[record[key]] != record:
            raise ValueError('attempt to replace prior evidence: ' + record[key])
        result[record[key]] = record
    return list(result.values())


def build(source_root, official):
    data, recon, qa = w.read(w.OUT/'review-data.json'), w.read(w.RECON), w.read(w.QA)
    old = w.read(FOLDER/'before-decisions.json')
    human = w.read(w.OUT/'review-overrides.v1.json')
    catalog = load_catalog(w.CSV, list(SETS))
    evidence_files = {}
    for name, digest in recon['input_sha256'].items():
        path = w.CSV/(name+'.csv.gz')
        if w.sha(path) != digest:
            raise ValueError('pinned catalog changed')
        evidence_files[str(path)] = digest
    from t084_resolve_review import official_colour_bridge
    if official_colour_bridge(official/'LDConfig.ldr', catalog[5]).get('25') != {'6'}:
        raise ValueError('Brown colour bridge changed')
    for relative in ['LDConfig.ldr', 'parts/30298.dat', 'parts/s/30298s01.dat']:
        path = official/relative
        evidence_files[str(path)] = w.sha(path)
    if '!LDRAW_ORG Part' not in (official/'parts/30298.dat').read_text():
        raise ValueError('canonical cage is not official LDraw geometry')
    manifest = w.ROOT/'Docs/Development/M85UnitDesign/Batch01RockRaiders/References/source_manifest.json'
    evidence_files[str(manifest)] = w.sha(manifest)
    references = w.read(manifest)['references']
    allocations = []
    for sid in SETS:
        inventory = Counter()
        for p in inventory_for(sid, *catalog[:4])[0]:
            inventory[(p['part_num'], p['color_id'])] += p['quantity']
        if inventory[('30298', '6')] != 1:
            raise ValueError('official cage quantity/colour changed: '+sid)
        model = next(m for m in qa['models'] if m['set'] == sid)
        path = source_root/model['source_file']
        if w.sha(path) != model['source_sha256']:
            raise ValueError('unverified native source pose: '+sid)
        evidence_files[str(path)] = w.sha(path)
        parts, anchor = frame_members(lego_prepare.read_lxf(path)[0]['parts'])
        book = FOLDER/'references'/(sid+'.pdf')
        reference = next(r for r in references if r['setId'] == sid)
        if w.sha(book) != reference['sourceSha256']:
            raise ValueError('official instruction book changed: '+sid)
        allocation = {'id': sid+':family:30298-cab', 'set': sid, 'family': 'rock-raiders-cab-frame',
                      'rule': RULE, 'source_parts': [sid+':'+p['id'] for p in parts],
                      'canonical_part': '30298', 'canonical_color_id': '6', 'canonical_quantity': 1,
                      'source_anchor': sid+':'+anchor['id'], 'source_file_sha256': w.sha(path),
                      'verified_native_pose': [{'source_part': sid+':'+p['id'], 'design': p['design_id'],
                                               'local_position': local(p,anchor), 'local_rotation': relative_rotation(p,anchor)} for p in parts],
                      'instruction_url': reference['sourceUrl'], 'instruction_context': STEPS[sid],
                      'mold_relationship': 'COMPOSITE_PROXY_NOT_INDIVIDUAL_MOLD_EQUIVALENCE',
                      'required_appearance_correction': CORRECTION,
                      'evidence': ['official '+sid+' '+STEPS[sid], 'pinned inventory: one Brown 30298; native source: one complete 41-part Brown lattice',
                                   'official 30298 geometry includes mirrored cage sides and rear stud bridge; shared bridge/hinge signature and separately verified native poses',
                                   'all 41 source members retained; accepted human target ownership inherited, including 4980 detached clips']}
        checked_allocations([allocation], inventory)
        allocations.append(allocation)
    for path in (FOLDER/'references').iterdir():
        if path.suffix in {'.pdf', '.png'}:
            evidence_files[str(path)] = w.sha(path)
    allocated = {p: a for a in allocations for p in a['source_parts']}
    previous = {r['case_id'] for r in old['part_resolutions']} | set(human['part_decisions'])
    records = []
    for row in data['part_cases']:
        if not row['source_parts'] or not all(p in allocated for p in row['source_parts']):
            continue
        if row['id'] in previous:
            raise ValueError('cab rule overlaps an existing decision')
        aa = [allocated[p] for p in row['source_parts']]
        records.append({'case_id': row['id'], 'source_parts': row['source_parts'], 'canonical_part': '30298',
                        'choice': 'RESEARCH_COMPOSITE_PROXY', 'rule': RULE,
                        'evidence': sorted({e for a in aa for e in a['evidence']}),
                        'canonical_color_by_set': {a['set']: '6' for a in aa},
                        'required_appearance_correction': CORRECTION,
                        'composite_allocation_ids': sorted({a['id'] for a in aa})})
    if {p for r in records for p in r['source_parts']} != set(allocated):
        raise ValueError('partial case coverage would strand cage members')
    result = {'schema': 't084-family-evidence.v1', 'production_authorized': False,
              'input_sha256': {str(p):w.sha(p) for p in [w.RECON,w.QA,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
              'evidence_files': evidence_files, 'part_resolutions': records, 'composite_allocations': allocations,
              'rules': [RULE], 'external_evidence': ['https://www.bricklink.com/catalogItemIn.asp?P=30298&in=S'],
              'catalog_mold_relationships': {t:sorted(catalog[6][t].get('30298',set())) for t in ('P','M','A')},
              'scope': 'Only four hash-verified native cab snapshots; no generic count/proximity extrapolation. Geometry and fitting remain separate production gates.'}
    w.write(FILE,result)
    print({'rules':1,'cases':len(records),'source_parts':len(allocated),'sets':list(SETS)})
    return result


def current():
    if not FILE.exists():
        return None
    data = w.read(FILE)
    if data.get('schema') != 't084-family-evidence.v1' or data.get('production_authorized') is not False:
        raise ValueError('invalid cab evidence')
    for path,digest in data['input_sha256'].items() | data['evidence_files'].items():
        if w.sha(Path(path)) != digest:
            raise ValueError('stale cab evidence: '+path)
    return data


def extend_research():
    from t084_resolve_review import current_evidence, DECISIONS
    family, research = current(), current_evidence()
    if not family or not research:
        raise ValueError('missing current evidence')
    research['part_resolutions'] = merge_records(research['part_resolutions'],family['part_resolutions'],'case_id')
    research['composite_allocations'] = merge_records(research.get('composite_allocations',[]),family['composite_allocations'],'id')
    research['evidence_files'].update(family['input_sha256'])
    research['evidence_files'].update(family['evidence_files'])
    research['evidence_files'][str(FILE)] = w.sha(FILE)
    w.write(DECISIONS,research)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path,required=True)
    parser.add_argument('--official',type=Path,required=True)
    args = parser.parse_args()
    build(args.source_root,args.official)
