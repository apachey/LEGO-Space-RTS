#!/usr/bin/env python3
"""Instruction-bound whole factory pump substitutions; correspondence, not fit."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, relative_rotation, material, checked_allocations
from t084_reconcile_source import load_catalog, inventory_for
from t084_cockpit_evidence import merge_records

FOLDER = w.OUT / 'whole-substitution-pass'
FILE = FOLDER / 'pump-family-evidence.json'
RULE = 'OFFICIAL_FACTORY_AIR_PUMP_WHOLE_DIGITAL_CONSTRUCTION'


def match_template(parts, template, anchor_id, omitted=()):
    anchor = next(p for p in parts if p['id'] == anchor_id)
    matched = []
    for entry in template:
        if entry['template_id'] in omitted:
            continue
        hits = [p for p in parts if p['design_id'] == entry['design']
                and math.dist(local(p, anchor), entry['position']) < .03
                and max(abs(relative_rotation(p, anchor)[i][j] - entry['rotation'][i][j])
                        for i in range(3) for j in range(3)) < .005]
        if len(hits) != 1:
            raise ValueError('whole pump rigid signature changed: ' + entry['template_id'])
        matched.append(hits[0])
    if len({p['id'] for p in matched}) != len(matched):
        raise ValueError('overlapping pump template members')
    return matched


def build(source_root, official):
    qa = w.read(w.QA)
    old = w.read(FOLDER / 'before-decisions.json')
    data = w.read(w.OUT / 'review-data.json')
    human = w.read(w.OUT / 'review-overrides.v1.json')
    snapshots = w.read(FOLDER / 'before-reviewed-production-manifest-candidates.json')['manifests']
    enriched = w.read(w.ENRICH)
    source = {p['source_part']:p for m in enriched['models'].values() for p in m['parts']}
    owners_by_part = reduce.effective_part_targets(source, data, human,
        w.read(FOLDER/'before-queue-reduction.json')['auto_assembly_resolutions'], old)
    native, files = {}, {}
    for sid in ['7691', '7690', '7317']:
        model = next(m for m in qa['models'] if m['set'] == sid)
        path = source_root / model['source_file']
        if w.sha(path) != model['source_sha256']:
            raise ValueError('source changed')
        files[str(path)] = w.sha(path)
        native[sid] = lego_prepare.read_lxf(path)[0]['parts']
    joiner = next(a for a in old['composite_allocations'] if a['id'] == '7691:family:joiner:part:243')
    pump = [p for p in native['7691'] if 198 <= int(p['id'].split(':')[1]) <= 403
            and '7691:' + p['id'] not in joiner['source_parts']]
    if len(pump) != 182:
        raise ValueError('pump must exclude the independently evidenced joiner')
    anchor = next(p for p in pump if p['id'] == 'part:257')
    template = [{'template_id':p['id'], 'design':p['design_id'], 'position':local(p, anchor),
                 'rotation':relative_rotation(p, anchor), 'material':material(p)} for p in pump]
    catalog = load_catalog(w.CSV, ['7691', '7690', '7317'])
    allocations = []
    for sid, anchor_id, omitted, colour, base_material, instruction in [
            ('7691', 'part:257', (), '15', '1', '7691 printed p23 step9: one factory pump + separate joiner; pp24–26 hose and human vehicle connections'),
            ('7690', 'part:685', (), '15', '1', '7690 book1 printed pp48–49: separate factory pump connected through joiner to the four-branch station'),
            ('7317', 'part:236', ('part:223',), '373', '136', '7317 printed p68 configuration1, p69 configuration3: separate Sand Purple factory pump with triple black bellows and side hose socket')]:
        members = match_template(native[sid], template, anchor_id, omitted)
        lookup = {p['id']:p for p in members}
        # Explicit palette variant; never match only by shape or silently change colour.
        for entry in template:
            if entry['template_id'] in omitted: continue
            found = next(p for p in members if p['design_id'] == entry['design']
                         and math.dist(local(p, lookup[anchor_id]), entry['position']) < .03)
            expected = base_material if entry['material'] == '1' else entry['material']
            if sid == '7690' and entry['template_id'] == 'part:223':
                expected = '106'  # explicitly recorded orange internal mounting plate variant
            if material(found) != expected:
                raise ValueError('pump colour variant changed: ' + sid + ':' + found['id'])
        inventory = inventory_for(sid, *catalog[:4])[0]
        inv = [p for p in inventory if p['part_num'] == '30584c01']
        if inv != [{'part_num':'30584c01', 'color_id':colour, 'quantity':1, 'figure':None}]:
            raise ValueError('one explicit official factory pump required')
        ids = [sid + ':' + p['id'] for p in members]
        if any(set(ids).intersection(a['source_parts']) for a in old['composite_allocations']):
            raise ValueError('pump overlaps earlier reversible allocations')
        owners = {owners_by_part[p] for p in ids}
        if len(owners) != 1:
            raise ValueError('pump ownership split; do not reinterpret human scope')
        allocations.append({'id':sid + ':whole:factory-pump', 'set':sid, 'family':'30584c01', 'rule':RULE,
            'source_parts':ids, 'canonical_part':'30584c01', 'canonical_color_id':colour, 'canonical_quantity':1,
            'scope_status':'OWNED_BY_TARGET' if next(iter(owners)) else 'OUTSIDE_CURRENT_TARGET',
            'production_target':next(iter(owners)), 'instruction_context':instruction,
            'signature_anchor':anchor_id, 'internal_omissions':list(omitted),
            'internal_material_variant':{'part:223':'106'} if sid == '7690' else {},
            'connection_context':'Grooved/faceted pump base, raised triple stacked black bellows, top button; lateral port mates to independently allocated 30585 joiner. Tube and joiner are excluded from this body.',
            'official_quantity':1, 'source_quantity':len(ids),
            'required_appearance_correction':{'status':'NOT_APPLIED_TO_GEOMETRY',
                'factory_body':'Replace complete digital pump with actual factory assembly; preserve White/Sand Purple base and fixed Black bellows.',
                'geometry_gate':'OPEN: pinned LDraw has 30584a/b base geometry, not complete 30584c01. Source brick approximation is not accepted final geometry.',
                'decoration_gate':'OPEN: Mars Mission pump station stickers; do not approve blank source as final appearance.'},
            'evidence':[instruction, 'verified inventory: one 30584c01 in explicit aggregate base colour',
                        '182-member rigid design/rotation/local position signature; 7317 explicit 181-member variant omits one internal 3020 mount only',
                        'distinct detachable hose joiner excluded; six 58846 alien hull corners in 7691 are different real parts, not pump bellows',
                        'official assembly identity does not change accepted project equipment ownership or approve fit/appearance']})
        checked_allocations([a for a in allocations if a['set'] == sid], {('30584c01',colour):1})
    allocated = {p:a for a in allocations for p in a['source_parts']}
    oldfull = {x['case_id'] for x in old['part_resolutions']}
    oldpartial = {x['case_id']:set(x['source_parts']) for x in old.get('partial_part_correspondences',[])}
    progress = []
    for row in data['part_cases']:
        if row['id'] in human['part_decisions'] or row['id'] in oldfull: continue
        ids = [p for p in row['source_parts'] if p in allocated and p not in oldpartial.get(row['id'],set())]
        if not ids: continue
        progress.append({'case_id':row['id'], 'source_parts':ids,
            'composite_allocation_ids':sorted({allocated[p]['id'] for p in ids}),
            'canonical_part':'30584c01', 'choice':'WHOLE_FACTORY_ASSEMBLY_PROXY_CORRESPONDENCE', 'rule':RULE,
            'required_appearance_correction':allocations[0]['required_appearance_correction'],
            'remaining_source_parts':[p for p in row['source_parts'] if p not in ids],
            'closure_status':'TARGET_SCOPE_ONLY_IF_ALL_CURRENT_CONTRIBUTORS_EVIDENCED'})
    refs = FOLDER/'references'
    for path in [w.ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf',
                 refs/'7691-page23.png', refs/'7691-page38.png', refs/'7691-page71.png', refs/'7691-page72.png',
                 w.OUT/'track-aero-pass/references/7690-book1.pdf', w.OUT/'track-aero-pass/references/7690-book1-p48.png',
                 w.OUT/'track-aero-pass/references/7690-book1-p49.png', w.OUT/'track-aero-pass/references/7317.pdf',
                 w.OUT/'track-aero-pass/references/7317-p68.png', w.OUT/'track-aero-pass/references/7317-p69.png',
                 official/'parts/30584a.dat', official/'parts/30584b.dat', official/'parts/30585b.dat', official/'parts/58846.dat']:
        files[str(path)] = w.sha(path)
    recon = w.read(w.RECON)
    for name, digest in recon['input_sha256'].items():
        path = w.CSV/(name+'.csv.gz')
        if w.sha(path) != digest: raise ValueError('inventory snapshot changed')
        files[str(path)] = digest
    result = {'schema':'t084-whole-substitution-evidence.v1', 'production_authorized':False,
              'template':template, 'composite_allocations':allocations, 'whole_part_correspondences':progress,
              'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',
                  w.OUT/'review-overrides.v1.json', FOLDER/'before-decisions.json',FOLDER/'before-reviewed-production-manifest-candidates.json']},
              'evidence_files':files}
    if FILE.exists() and w.read(FILE) != result: raise ValueError('preserve cached proof')
    w.write(FILE,result)
    return result


def current():
    if not FILE.exists(): return None
    result = w.read(FILE)
    if result['production_authorized'] is not False: raise ValueError('invalid authorization')
    for name,digest in result['input_sha256'].items() | result['evidence_files'].items():
        if w.sha(Path(name)) != digest: raise ValueError('changed whole substitution evidence: ' + name)
    return result


def extend():
    evidence = current(); research = r.current_evidence()
    for field,key in [('whole_part_correspondences','case_id'),('composite_allocations','id')]:
        research[field] = merge_records(research.get(field,[]),evidence[field],key)
    research['evidence_files'].update(evidence['input_sha256']);research['evidence_files'].update(evidence['evidence_files'])
    research['evidence_files'][str(FILE)] = w.sha(FILE)
    w.write(r.DECISIONS,research)


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    a=ap.parse_args();print({k:len(v) for k,v in build(a.source_root,a.official).items() if k in {'composite_allocations','whole_part_correspondences'}})
