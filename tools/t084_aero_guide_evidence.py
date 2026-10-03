#!/usr/bin/env python3
"""7691: continuous native guide bones belong to the already allocated tube."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_whole_substitution_evidence import FOLDER
from t084_family_evidence import local, position
from t084_reconcile_source import load_catalog, inventory_for
from t084_cockpit_evidence import merge_records
FILE=FOLDER/'aero-guide-evidence.json'
RULE='OFFICIAL_AERO_TUBE_CONTINUOUS_INTERIOR_GUIDE_MEMBERS'


def segment_distance(p,a,b):
    v=[b[i]-a[i] for i in range(3)]
    t=max(0,min(1,sum((p[i]-a[i])*v[i] for i in range(3))/sum(x*x for x in v)))
    return math.dist(p,[a[i]+t*v[i] for i in range(3)])


def build(source_root):
    old=w.read(FOLDER/'before-decisions.json');base=next(a for a in old['composite_allocations'] if a['id']=='7691:family:aero-run:0')
    model=next(m for m in w.read(w.QA)['models'] if m['set']=='7691');path=source_root/model['source_file']
    if w.sha(path)!=model['source_sha256']:raise ValueError('source changed')
    parts={p['id']:p for p in lego_prepare.read_lxf(path)[0]['parts']}
    guides=[parts['part:137'],parts['part:165']]
    if any(p['design_id']!='76270' or p['materials_raw'].split(',')[0]!='182' or len(p['bones'])!=35 for p in guides):raise ValueError('guide signature changed')
    paths=[[[b['matrix'][i][3] for i in range(3)] for b in p['bones']] for p in guides]
    if math.dist(paths[0][-1],paths[1][0])>.00001:raise ValueError('disconnected guide runs')
    points=paths[0]+paths[1][1:]
    if any(abs(math.dist(a,b)-.4)>.0001 for a,b in zip(points,points[1:])):raise ValueError('changed bone step/path')
    distances=[min(segment_distance(position(parts[p.split(':',1)[1]]),a,b) for a,b in zip(points,points[1:])) for p in base['source_parts']]
    if max(distances)>.005:raise ValueError('corrugated rings leave continuous guide centreline')
    endpoints=[local({'matrix':guides[0]['bones'][0]['matrix']},parts['part:53']),local({'matrix':guides[1]['bones'][-1]['matrix']},parts['part:243'])]
    expected=[[.4,.58,-2.5332],[.4,.58,-2.8]]
    if any(math.dist(a,b)>.002 for a,b in zip(endpoints,expected)):raise ValueError('guide endpoint leaves real joiner port axis')
    inv=inventory_for('7691',*load_catalog(w.CSV,['7691'])[:4])[0]
    if [p for p in inv if p['part_num']=='23221'] != [{'part_num':'23221','color_id':'182','quantity':1,'figure':None}]:raise ValueError('one transparent orange tube required')
    extra=['7691:part:137','7691:part:165']
    extension={'id':'7691:whole:aero-guide-members','base_allocation_id':base['id'],'source_parts':extra,
        'original_source_parts':base['source_parts'],'canonical_part':'23221','canonical_color_id':'182','official_quantity':1,
        'scope_status':'OWNED_BY_TARGET','rule':RULE,
        'instruction_context':'7691 printed p23 step9 separate pump+joiner; p25 step3 one tube enters pump joiner, p26 opposite end joins craft connector',
        'connection_context':'Two 35-bone paths meet within 0.00001 LDD; all 52 corrugation rings lie on their combined centreline. Ends are coaxial inside the two independently evidenced 30585b port bodies.',
        'guide_endpoints_in_port_frames':endpoints,'max_ring_centreline_distance':max(distances),'combined_path_length':sum(math.dist(a,b) for a,b in zip(points,points[1:])),
        'quantity_policy':'Extend existing one-tube allocation by two interior guide source members; never allocate a second 23221 or absorb either detachable joiner.',
        'required_appearance_correction':'Correspondence only: replace all 54 tube contributors with one actual 23221 profile/path; missing ls01 guide geometry is not accepted or synthesized here.'}
    row=next(p for p in w.read(w.OUT/'review-data.json')['part_cases'] if p['id']=='identity:0118')
    if set(row['source_parts'])!=set(extra):raise ValueError('guide case membership changed')
    progress={'case_id':row['id'],'source_parts':extra,'remaining_source_parts':[], 'canonical_part':'23221',
        'choice':'WHOLE_TUBE_INTERIOR_GUIDE_CORRESPONDENCE','rule':RULE,'composite_allocation_ids':[base['id']],
        'required_appearance_correction':extension['required_appearance_correction']}
    files={str(path):w.sha(path),str(FOLDER/'before-decisions.json'):w.sha(FOLDER/'before-decisions.json')}
    for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',
              w.ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf',
              w.OUT/'track-aero-pass/references/7691-page25.png',w.OUT/'track-aero-pass/references/7691-page26.png']:
        files[str(p)]=w.sha(p)
    result={'schema':'t084-whole-substitution-evidence.v1','production_authorized':False,
        'composite_allocations':[],'composite_allocation_extensions':[extension],'whole_part_correspondences':[progress],
        'input_sha256':{},'evidence_files':files}
    if FILE.exists() and w.read(FILE)!=result:raise ValueError('preserve cached proof')
    w.write(FILE,result);return result


def current():
    if not FILE.exists():return None
    d=w.read(FILE)
    if d['production_authorized'] is not False:raise ValueError('invalid authorization')
    for name,digest in d['evidence_files'].items():
        if w.sha(Path(name))!=digest:raise ValueError('guide evidence changed')
    return d


def extend():
    cache=current();research=r.current_evidence()
    for field,key in [('whole_part_correspondences','case_id'),('composite_allocation_extensions','id')]:
        research[field]=merge_records(research.get(field,[]),cache[field],key)
    research['evidence_files'].update(cache['evidence_files']);research['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(r.DECISIONS,research)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True)
    print({'guide_members':len(build(ap.parse_args().source_root)['composite_allocation_extensions'][0]['source_parts'])})
