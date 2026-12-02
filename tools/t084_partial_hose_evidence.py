#!/usr/bin/env python3
"""7316 installed two-hose allocation, independent of final flexible shape."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, position, checked_allocations
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'partial-hose-pass'
FILE = FOLDER / '7316-allocation-evidence.json'
RULE = '7316_TWO_INTEGRAL_13L_HOSE_ALLOCATIONS'
STEP = '7316 printed p50 main16: 2x ribbed hose + Black3L pin, fitted between upper rear arch and lower front axle pin on docking bay; both complete runs shown.'
RUNS = [(464,511,463,510,90,95,77,85,520,536,524),
        (512,513,465,466,91,92,78,79,537,553,541)]
TARGET = 'unit.martians.excavation_searcher'


def near(actual, expected, note):
    if len(actual)!=len(expected) or any(abs(a-b)>.00002 for a,b in zip(actual,expected)):
        raise ValueError(note)


def validate_runs(native):
    rows={int(p['id'].split(':')[1]):p for p in native['parts']}
    joints={j['id']:j for j in native['mechanical_candidates']}
    if {n for n,p in rows.items() if p['design_id']=='72504'} != {464,511,512,513}:
        raise ValueError('complete endpoint family changed')
    measured=[]
    for i,(a,b,ca,cb,ja,jb,ma,mb,lo,hi,core) in enumerate(RUNS):
        expected=[(0,0,.800000429),(0,0,-.800000191)] if i==0 else [(.000000954,0,.799999714),(.009289742,-.001948357,-.800001144)]
        endpoint_records=[]
        for n,c,j,m,off in zip([a,b],[ca,cb],[ja,jb],[ma,mb],expected):
            if rows[n]['design_id']!='72504' or rows[n]['materials_raw']!='179' or rows[c]['design_id'] != ('6562' if c in [463,466] else '6558'):
                raise ValueError('endpoint/connector identity changed')
            near(local(rows[n],rows[c]),off,'documented endpoint frame changed')
            joint=joints['joint:'+str(j)]; mount=joints['joint:'+str(m)]
            if set(joint['members'])!={f'part:{n}',f'part:{c}'} or f'part:{c}' not in mount['members'] or len(mount['members'])!=74:
                raise ValueError('explicit native attachment graph changed')
            axis=[-1 if c in [463,466] else 1]
            for v in joint['axes_source_candidate']+mount['axes_source_candidate']:
                near(v[:2],(0,0),'attachment axis changed')
                near([abs(v[2])],(1,),'attachment axis changed')
            for v in joint['axes_source_candidate']:
                near([v[2]],axis,'endpoint polarity changed')
            residual=math.dist(*joint['connection_points_source'])
            near([residual],[.009491929 if c==466 else 0],'source joint residual changed')
            endpoint_records.append({'source_part':f'7316:part:{n}','connector':f'7316:part:{c}',
                'official_connector':'3749' if c in [463,466] else '6558',
                'native_joint':joint,'bay_mount_joint_id':mount['id'],
                'local_offset':local(rows[n],rows[c]),'joint_residual_ldd':residual})
        body=[rows[n] for n in range(lo,hi+1)]
        if any(p['design_id']!=('55668' if int(p['id'].split(':')[1])==core else '32123') or p['materials_raw']!='179' for p in body):
            raise ValueError('diagnostic body membership changed')
        bones=rows[core]['bones']; path=[position({'matrix':bone['matrix']}) for bone in bones]
        if len(path)!=17: raise ValueError('diagnostic bone chain changed')
        core_length=sum(math.dist(x,y) for x,y in zip(path,path[1:]))/.8
        near([core_length],[8.0000013],'diagnostic core length changed')
        chord=math.dist(position(rows[ca]),position(rows[cb]))/.8
        near([chord],[11.1373265],'connector chord changed')
        if chord>=13: raise ValueError('nominal hose cannot span connector chord')
        measured.append({'endpoints':endpoint_records,'connector_chord_studs':chord,
            'effective_endpoint_distance_mm':chord*8,'nominal_length_studs':13,'nominal_length_mm':104,
            'available_length_above_chord_studs':13-chord,'computed_final_curve_length':None,
            'diagnostic_body_source_parts':[f'7316:'+p['id'] for p in body],
            'diagnostic_core_bone_length_studs':core_length,'core_bone_path':path,
            'complete_run_identity':'Both attached ends occupy one of two p50/main16 installed hose slots; body is diagnostic, not final continuous hose mesh.',
            'fit_note':'Existing ~0.095mm connector residual at part513/466 is retained; final seating/pose OPEN.'})
    return measured


def build(source_root, official):
    if FILE.exists(): return current(FILE)
    old=w.read(FOLDER/'before-decisions.json');qa=w.read(w.QA);recon=w.read(w.RECON)
    model=next(m for m in qa['models'] if m['set']=='7316');source=source_root/model['source_file']
    if w.sha(source)!=model['source_sha256']: raise ValueError('protected source changed')
    signatures=w.read(w.OUT/'ribbed-hose-pass/family-evidence.json')['family_signatures']
    signatures=[a for a in signatures if a['set']=='7316']
    measurements=validate_runs(lego_prepare.read_lxf(source)[0])
    cat=load_catalog(w.CSV,['7316']);inv=inventory_for('7316',*cat[:4])[0]
    if [p for p in inv if p['part_num'].startswith('78c')] != [{'part_num':'78c13','color_id':'135','quantity':2,'figure':None}]:
        raise ValueError('complete two-hose inventory budget changed')
    if any(a['set']=='7316' and a['canonical_part']=='78c13' for a in r.materialized_allocations(old)):
        raise ValueError('inventory already allocated')
    already={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    already|={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    already|={p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p in row['assignments']}
    data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    source_rows={p['source_part']:p for model in w.read(w.ENRICH)['models'].values() for p in model['parts']}
    owners=reduce.effective_part_targets(source_rows,data,human,w.read(FOLDER/'before-queue-reduction.json')['auto_assembly_resolutions'],old)
    correction='PRODUCTION_FLEX_POSE_OPEN_7316_78c13: use two full PearlLightGray135 13L hoses; final continuous route/length/seating and metallic appearance OPEN. Keep source Silver179 and diagnostic 8L cores untouched; do not export.'
    allocations=[];assignments={}
    for i,(sig,measure) in enumerate(zip(signatures,measurements)):
        ends=[e['source_part'] for e in measure['endpoints']];excluded=measure['diagnostic_body_source_parts'];ids=ends+excluded
        if set(ids)!=set(sig['source_parts']) or set(ids)&already: raise ValueError('run reuse or signature mismatch')
        if any(owners[p]!=TARGET for p in ends) or any(owners[p] is not None for p in excluded):
            raise ValueError('accepted endpoint/body ownership changed')
        a={'id':f'7316:installed13L:{i}','set':'7316','family':'ribbed-hose','rule':RULE,
            'source_parts':ids,'source_quantity':19,'canonical_part':'78c13','canonical_color_id':'135',
            'canonical_quantity':1,'official_quantity':1,'scope_status':'SHARED_INTEGRAL_ALLOCATION',
            'production_target':TARGET,'included_endpoint_source_parts':ends,'excluded_diagnostic_source_parts':excluded,
            'scope_resolution':'B: one physical hose spans source groups; two runs total. Accepted bay assembly remains included; SOURCE_ARTIFACT cores/bushes remain excluded diagnostic contributors. No reparenting or duplicate inventory use.',
            'instruction_context':STEP,'connection_context':f"Explicit LXF endpoint joints {measure['endpoints'][0]['native_joint']['id']}/{measure['endpoints'][1]['native_joint']['id']} connect the two recorded bay pins; p50/main16 specifies their full 13L hose. Chord {measure['connector_chord_studs']:.9f}L; final curve unknown.",
            'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','verified_native_signature':measure,
            'required_appearance_correction':correction,'production_authorized':False}
        allocations.append(a)
        for pid in ends: assignments[pid]={'allocation_id':a['id'],'canonical_part':'78c13','canonical_color_id':'135',
            'relationship':a['relationship'],'instruction_context':STEP,'connection_context':a['connection_context'],
            'required_appearance_correction':correction}
    checked_allocations(allocations,{('78c13','135'):2})
    length_text=(official/'parts/71945.dat').read_text()
    if not all(x in length_text for x in ['Hose 13L','104 mm','78c13']): raise ValueError('13L nominal identity changed')
    if '3749.dat' not in (official/'parts/6562.dat').read_text(): raise ValueError('axle pin alias changed')
    case=next(p for p in data['part_cases'] if p['id']=='identity:0046')
    if len(case['source_parts'])!=16 or not set(assignments)<=set(case['source_parts']): raise ValueError('case membership changed')
    files=[source,w.OUT/'ribbed-hose-pass/family-evidence.json',w.OUT/'ribbed-hose-pass/references/7316.pdf',
        w.OUT/'ribbed-hose-pass/references/7316-step50.png']+[official/'parts'/n for n in ['71945.dat','6562.dat','6558.dat','3749.dat','72504.dat']]
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest: raise ValueError('pinned inventory changed')
        files.append(p)
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,
        'composite_allocations':allocations,'instruction_correspondence_extensions':[{'id':'7316_INSTALLED13L:identity:0046',
            'case_id':'identity:0046','rule':RULE,'assignments':assignments}],
        'production_gates':[{'id':'PRODUCTION_FLEX_POSE_OPEN_7316_78c13','kind':'FLEX_POSE','classification':'BLOCKING_LATER',
            'status':'OPEN','set':'7316','canonical_part':'78c13','source_parts':sorted(p for a in allocations for p in a['source_parts']),
            'identity_correspondence':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','canonical_mesh_available':True,
            'mesh_authority':'Pinned71945 is nominal13L, not a certified installed flexible replacement.',
            'fit_pose':'OPEN','appearance':'OPEN','production_authorized':False,
            'required_evidence':'Exact fitted continuous 13L paths between evidenced endpoints, residual/seat correction, connection and PearlLightGray appearance verification.'}],
        'references':[{'source':'official LEGO instructions','url':'https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4130811.pdf',
            'path':str(w.OUT/'ribbed-hose-pass/references/7316.pdf'),'sha256':w.sha(w.OUT/'ribbed-hose-pass/references/7316.pdf'),'printed_page':50,'main_step':16}],
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-queue-reduction.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    r.validate_shared_integral_allocations(result)
    w.write(FILE,result);return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();build(args.source_root,args.official)
