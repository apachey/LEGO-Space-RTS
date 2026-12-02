#!/usr/bin/env python3
"""7644 step62: two round joiners on the unique hinged cockpit cover.

Only correspondence/allocation. Mold surface, final seating and appearance
remain BLOCKING_LATER. No source transform or ownership mutation.
"""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_family_evidence import local, relative_rotation
from t084_partial_installation_evidence import near
from t084_part_identity_evidence import current, unique_budget, JOINER_FILE
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'joiner-allocation-pass'
FILE = FOLDER / '7644-joiner-slots-evidence.json'
ALL_JOINERS = [382, 385, 391, 396, 409, 417]


def validate_slots(native):
    parts = {int(p['id'].split(':')[1]): p for p in native['parts']}
    if {n for n,p in parts.items() if p['design_id'] in {'75535','62462'}} != set(ALL_JOINERS):
        raise ValueError('complete joiner family changed')
    if {n for n,p in parts.items() if p['design_id']=='47973'} != {408} or parts[408]['materials_raw']!='199':
        raise ValueError('unique DarkBluishGray cover hinge changed')
    joints = {j['id']:j for j in native['mechanical_candidates']}
    cover = joints['joint:231']
    if set(cover['members']) != {f'part:{n}' for n in [408,410,411,412,413,414,415]}:
        raise ValueError('explicit cover hinge attachment changed')
    for n,design,colour in [(410,'3022','106'),(411,'43712','1'),(412,'3021','1'),
                            (413,'40902','194'),(414,'3002','1'),(415,'45705','1')]:
        if (parts[n]['design_id'],parts[n]['materials_raw']) != (design,colour):
            raise ValueError('step62 cover construction marker changed')
    result=[]
    for n,pin,beam,x,jh,jp,jb in [(409,416,407,1.6,230,232,223),(417,418,440,0,229,233,234)]:
        if (parts[n]['design_id'],parts[n]['materials_raw']) != ('75535','1'):
            raise ValueError('White round joiner changed')
        if (parts[pin]['design_id'],parts[pin]['materials_raw']) != ('2780','26') or (parts[beam]['design_id'],parts[beam]['materials_raw']) != ('32278','26'):
            raise ValueError('Black pin/15L beam recipient changed')
        near(local(parts[n],parts[408]),(x,.8,0),'joiner hinge-local frame changed')
        near(sum(relative_rotation(parts[n],parts[408]),[]),[-1,0,0,0,0,1,0,1,0],'joiner orientation changed')
        records=[]
        for j,members,axis in [(jh,{n,408},(-1,0,0)),(jp,{n,pin},(1,0,0)),(jb,{pin,beam},(1,0,0))]:
            q=joints[f'joint:{j}']
            if set(q['members'])!={f'part:{k}' for k in members}:raise ValueError('explicit pin connection graph changed')
            for a in q['axes_source_candidate']:near(a,axis,'pin connection axis changed')
            if math.dist(*q['connection_points_source'])>.00002:raise ValueError('pin joint seating residual changed')
            records.append(q)
        # The third explicit joint locates the pin at hole13 (0-based) of
        # each15L beam. Distinguish slots by hinge-local pin station, not proximity.
        near(local(parts[pin],parts[beam]),(10.4,0,0),'beam hole station changed')
        result.append({'source_part':f'7644:part:{n}', 'official_slot':f'7644:b2:p42:step62:sub6:47973-pin-x{x/.8:g}stud',
            'hinge_local_station_studs':x/.8, 'joiner_axis_source':[-1,0,0],
            'source_pin':f'7644:part:{pin}', 'source_beam':f'7644:part:{beam}',
            'beam_hole_index_zero_based':13, 'connection_type':'47973 round pin -> 2L pin-hole joiner ->2780 friction pin ->32278 round pin hole',
            'joint_chain':records, 'cover_attachment':cover,
            'production_geometry':'BLOCKING_LATER', 'fit_pose':'OPEN', 'appearance':'OPEN'})
    return result


def build(source_root,official):
    if FILE.exists():return current(FILE)
    old=w.read(FOLDER/'before-decisions.json');qa=w.read(w.QA);recon=w.read(w.RECON)
    model=next(m for m in qa['models'] if m['set']=='7644');source=source_root/model['source_file']
    if w.sha(source)!=model['source_sha256']:raise ValueError('protected native source changed')
    native=lego_prepare.read_lxf(source)[0];slots=validate_slots(native)
    cat=load_catalog(w.CSV,['7644']);inv=inventory_for('7644',*cat[:4])[0]
    ids=[f'7644:part:{n}' for n in ALL_JOINERS]
    budget=unique_budget('7644','75535','62462','15',ids,recon,inv,'62462')
    prior={p:a for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(f,[]) for p,a in row['assignments'].items() if p in ids}
    expected={f'7644:part:{n}' for n in ALL_JOINERS[:4]}
    if set(prior)!=expected or any(a['inventory_proof']!=budget for a in prior.values()):
        raise ValueError('four prior engine slots and shared six-part budget changed')
    if any(set(a['source_parts'])&set(ids) or (a['set']=='7644' and a['canonical_part'] in {'62462','75535'}) for a in r.materialized_allocations(old)):
        raise ValueError('joiner inventory consumed by competing composite')
    human=w.read(w.OUT/'review-overrides.v1.json')
    if 'identity:0177' in human['part_decisions']:raise ValueError('human answer cannot change')
    files=[source,w.OUT/'whole-substitution-pass/references/7644-book2.pdf',FOLDER/'7644-b2-p42.png',FOLDER/'7644-b2-p43.png',JOINER_FILE]
    for name in ['75535.dat','62462.dat','47973.dat','2780.dat','32278.dat']:
        files.append(official/'parts'/name)
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest:raise ValueError('protected inventory changed')
        files.append(p)
    step='7644 booklet2 printed p42 main62 substep6: two White62462 on the two round pins of DarkBluishGray47973; two Black2780 inserted in outer joiner ends. p43 mounts both pins in rear15L vertical beams. Cover built sub1-4; locking hinge connected sub5.'
    assignments={s['source_part']:{'canonical_part':'62462','canonical_color_id':'15','inventory_proof':budget,
        'relationship':'HISTORICAL_MODERN_LOGICAL_PIN_JOINER','instruction_context':step,
        'connection_context':str(s),
        'required_appearance_correction':'BLOCKING_LATER: retain source Parts. Official62462 slot/groove shell, final keyed surface orientation, fit/seating and cover sticker/appearance remain OPEN; source75535 does not certify production mesh.'} for s in slots}
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,
        'instruction_correspondence_extensions':[{'id':'JOINER_SLOTS:identity:0177','case_id':'identity:0177','rule':'7644_STEP62_HINGED_COVER_JOINERS','assignments':assignments}],
        'slot_evidence':slots,'inventory_budget':budget,'prior_engine_slots':sorted(prior),
        'reference_provenance':{'url':'https://www.lego.com/en-us/service/building-instructions/7644','authority':'previously downloaded official LEGO PDF, unchanged bytes; rendered pages diagnostic'},
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-queue-reduction.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();build(args.source_root,args.official)
