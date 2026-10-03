#!/usr/bin/env python3
"""Explicit cannon body + trigger decomposition, not a new geometric alias."""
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
from t084_whole_substitution_evidence import FOLDER
FILE = FOLDER/'cannon-family-evidence.json'
GREY_FILE = FOLDER/'cannon-grey-family-evidence.json'
RULE = 'OFFICIAL_FACTORY_CANNON_BODY_TRIGGER_DECOMPOSITION'


def build(source_root, official, grey_only=False):
    cache_path = GREY_FILE if grey_only else FILE
    if cache_path.exists(): return current(cache_path)
    qa=w.read(w.QA);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    research=r.current_evidence();enriched=w.read(w.ENRICH)
    source={p['source_part']:p for m in enriched['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(source,data,human,w.read(w.OUT/'queue-reduction.json')['auto_assembly_resolutions'],research)
    catalog=load_catalog(w.CSV,['7691','7692','7649','7644']);files={};allocations=[]
    correction={'status':'NOT_APPLIED_TO_GEOMETRY','assembly':'Use one complete official 57796 factory cannon; source body and trigger are contributors, not two inventory cannons.',
        'geometry_gate':'OPEN: validate full body/trigger mold, loaded state, pivot axis and actual installed pose. 61280 currently selects long 32075 geometry: correct short trigger if chosen at physical appearance gate.',
        'projectile_policy':'57028 projectile remains a separate official inventory element; never absorb it into the unloaded factory body.'}
    specs = [
        ('7691','part:674','part:675','61280','7691 printed p30 step5, p31 step6; cannon is mounted by transverse axle between parallel Technic 1x16 beams','Source part677 transverse axle and parts678/679 bushes; projectile676 separate'),
        ('7692','part:250','part:251','61280','7692 printed p39 step9, p40 step10; one cannon mounted on axle4 to white 1x2 axle-hole bricks and grey 2x2 pin brick','White axle-hole support and white plate link the detached cannon module to orange cockpit; projectile252 separate'),
        ('7649','part:487','part:494','32075','7649 book2 printed p32 step13; one complete cannon with axle3, axle/pin connector and paired blue axle pins mounts beside the scout cockpit','Source axle and pin mounting bracket carries paired external barrels; projectile489 separate')]
    if grey_only:
        specs = [('7644','part:355','part:356','61280',
            '7644 book2 printed p50 step66, p51 completion: one Dark Bluish Gray factory cannon mounted through paired pin/axle connections to White axle-hole bricks, projectile loaded p52 step67',
            'Source59426 axle passes through factory cannon pivot; White32064 axle-hole support bricks and paired White30359 external barrels; projectile357 separate')]
    for sid,bid,tid,trigger,instruction,context in specs:
        colour,source_material = ('72','199') if sid=='7644' else ('0','26')
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('source changed')
        files[str(path)]=w.sha(path);parts=lego_prepare.read_lxf(path)[0]['parts'];byid={p['id']:p for p in parts}
        body,actuator=byid[bid],byid[tid]
        if body['design_id']!='57029' or actuator['design_id']!=trigger or material(body)!=source_material or material(actuator)!=source_material:
            raise ValueError('factory cannon component identity/colour changed')
        pose=local(actuator,body);rotation=relative_rotation(actuator,body)
        if math.dist(pose,[.15,.794,-.8])>.002 or max(abs(rotation[i][j]-[[0,0,1],[0,1,0],[-1,0,0]][i][j]) for i in range(3) for j in range(3))>.002:
            raise ValueError('trigger no longer installed in unique factory body frame')
        nearby=[p for p in parts if p['design_id'] in {'61280','32075'} and math.dist(local(p,body),pose)<.002]
        if len(nearby)!=1:raise ValueError('ambiguous factory actuator')
        inv=[p for p in inventory_for(sid,*catalog[:4])[0] if p['part_num']=='57796']
        if inv != [{'part_num':'57796','color_id':colour,'quantity':1,'figure':None}]:raise ValueError('unique black factory assembly required')
        ids=[sid+':'+bid,sid+':'+tid]
        if any(set(ids)&set(a['source_parts']) for a in research['composite_allocations']):raise ValueError('previous assembly allocation overlaps')
        targets={owners[p] for p in ids}
        if len(targets)!=1:raise ValueError('factory scope split; cannot infer new ownership')
        allocations.append({'id':sid+':whole:factory-cannon','set':sid,'family':'57796','rule':RULE,
            'source_parts':ids,'canonical_part':'57796','canonical_color_id':colour,'canonical_quantity':1,
            'official_quantity':1,'source_quantity':2,'scope_status':'OWNED_BY_TARGET' if next(iter(targets)) else 'OUTSIDE_CURRENT_TARGET',
            'production_target':next(iter(targets)),'instruction_context':instruction,'connection_context':context,
            'source_trigger':trigger,'body_frame_trigger_position':pose,'body_frame_trigger_rotation':rotation,
            'required_appearance_correction':correction,
            'evidence':[instruction,'verified inventory: exactly one 57796 complete factory assembly in explicit '+colour+' colour, no separate loose body/trigger inventory allocation',
                'official 57796a/b shortcuts explicitly name Rebrickable57796 and expand to body+spring+long32075/short61280 trigger',
                'native body/trigger have identical relative placement/orientation across all three sets; axle installation and surrounding instructions independently identify the complete factory cannon',
                '57796 correspondence is independent of trigger length and physical final mold/pose validation; projectile excluded']})
        checked_allocations([a for a in allocations if a['set']==sid],{('57796',colour):1})
    allids={p for a in allocations for p in a['source_parts']};progress=[]
    existing={p['case_id'] for p in research['part_resolutions']}|set(human['part_decisions'])
    for row in data['part_cases']:
        ids=[p for p in row['source_parts'] if p in allids]
        if not ids or row['id'] in existing:continue
        if any(set(ids)&set(p['source_parts']) for p in research.get('partial_part_correspondences',[]) if p['case_id']==row['id']):raise ValueError('older partial overlaps')
        progress.append({'case_id':row['id'],'source_parts':ids,'remaining_source_parts':[p for p in row['source_parts'] if p not in ids],
            'canonical_part':'57796','choice':'FACTORY_ASSEMBLY_COMPONENT_CORRESPONDENCE','rule':RULE,
            'composite_allocation_ids':[a['id'] for a in allocations if set(ids)&set(a['source_parts'])],
            'required_appearance_correction':correction,'closure_status':'TARGET_SCOPE_ONLY_IF_ALL_CURRENT_CONTRIBUTORS_EVIDENCED'})
    refs=FOLDER/'references'
    references = [w.ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf',refs/'7691-page30.png',
                 w.OUT/'ribbed-hose-pass/references/7692.pdf',refs/'7692-page39.png',refs/'7649-book2.pdf',refs/'7649-book2-page32.png']
    if grey_only: references = [refs/'7644-book2.pdf',refs/'7644-book2-page50.png',refs/'7644-book2-page52.png']
    for path in references:
        files[str(path)]=w.sha(path)
    for name in ['57796ac01.dat','57796bc01.dat','57029ac01.dat','57029bc01.dat','32075.dat','61280.dat','71830-f1.dat']:
        path=official/'parts'/name;files[str(path)]=w.sha(path)
    for name,digest in w.read(w.RECON)['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('pinned inventory changed')
        files[str(path)]=digest
    result={'schema':'t084-whole-substitution-evidence.v1','production_authorized':False,
        'composite_allocations':allocations,'whole_part_correspondences':progress,
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json']},'evidence_files':files}
    if cache_path.exists() and w.read(cache_path)!=result:raise ValueError('preserve cached proof')
    w.write(cache_path,result);return result


def current(path=FILE):
    if not path.exists():return None
    d=w.read(path)
    if d['production_authorized'] is not False:raise ValueError('invalid authorization')
    for name,digest in d['input_sha256'].items()|d['evidence_files'].items():
        if w.sha(Path(name))!=digest:raise ValueError('changed factory cannon evidence')
    return d


def extend(path=FILE):
    cache=current(path);research=r.current_evidence()
    for field,key in [('whole_part_correspondences','case_id'),('composite_allocations','id')]:
        research[field]=merge_records(research.get(field,[]),cache[field],key)
    research['evidence_files'].update(cache['input_sha256']);research['evidence_files'].update(cache['evidence_files']);research['evidence_files'][str(path)]=w.sha(path)
    w.write(r.DECISIONS,research)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    ap.add_argument('--grey-only',action='store_true');a=ap.parse_args();print({k:len(v) for k,v in build(a.source_root,a.official,a.grey_only).items() if k in {'composite_allocations','whole_part_correspondences'}})
