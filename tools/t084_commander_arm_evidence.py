#!/usr/bin/env python3
"""Bounded source arm+hand composites -> Alien Commander62724 arm slots.

These are not53989 or48729 inventory instances. Two remaining62724 slots
per figure are reserved for legs; their source allocation is not certified.
"""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, relative_rotation
from t084_partial_installation_evidence import near
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'joiner-allocation-pass'
FILE=FOLDER/'commander-arm-evidence.json'
CONFIGS={'7645':(4,[(5,7,2,5),(6,8,3,6)]),'7646':(340,[(342,346,285,288),(343,347,286,289)])}


def validate_arms(native,sid):
    torso,pairs=CONFIGS[sid];parts={int(p['id'].split(':')[1]):p for p in native['parts']}
    if {n for n,p in parts.items() if p['design_id']=='54275'}!={torso}:
        raise ValueError('unique articulated Commander torso proxy changed')
    if {n for n,p in parts.items() if p['design_id']=='98313'}!={a for a,h,js,jh in pairs}:
        raise ValueError('complete Commander arm family changed')
    joints={j['id']:j for j in native['mechanical_candidates']};result=[]
    for slot,(arm,hand,shoulder,wrist) in enumerate(pairs):
        for n,design,colour in [(torso,'54275','26'),(arm,'98313','48'),(hand,'48729','48')]:
            if (parts[n]['design_id'],parts[n]['materials_raw'])!=(design,colour):raise ValueError('Commander source construction changed')
        near(local(parts[hand],parts[arm]),(0,-.6392,.806),'source wrist frame changed')
        near(sum(relative_rotation(parts[hand],parts[arm]),[]),[0,0,1,1,0,0,0,1,0],'source wrist orientation changed')
        records=[]
        for j,members in [(shoulder,{torso,arm}),(wrist,{arm,hand})]:
            q=joints[f'joint:{j}']
            if set(q['members'])!={f'part:{n}' for n in members}:raise ValueError('Commander shoulder/wrist graph changed')
            if math.dist(*q['connection_points_source'])>.00002:raise ValueError('Commander joint residual changed')
            near(q['axes_source_candidate'][0],q['axes_source_candidate'][1],'Commander paired connection axis changed')
            records.append(q)
        result.append({'slot':f'{sid}:fig-006973:62724:arm:{slot}','source_arm':f'{sid}:part:{arm}',
            'source_hand':f'{sid}:part:{hand}','torso_proxy':f'{sid}:part:{torso}','explicit_joints':records,
            'shoulder_in_torso_local':local(parts[arm],parts[torso]),'wrist_in_arm_local':local(parts[hand],parts[arm])})
    # Opposed shoulder stations, separated by exactly3studs, match a pair
    # of independent upper limbs. The lower combined leg proxy is untouched.
    near([math.dist(*[s['shoulder_in_torso_local'] for s in result])],[2.4],'paired shoulder separation changed')
    return result


def build(source_root):
    if FILE.exists():return current(FILE)
    old=w.read(FOLDER/'after-joiner-decisions.json');data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    queue=w.read(FOLDER/'after-joiner-queue.json');qa=w.read(w.QA);recon=w.read(w.RECON);cat=load_catalog(w.CSV,list(CONFIGS))
    raw={p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(raw,data,human,queue['auto_assembly_resolutions'],old)
    allocations=[];assignments={};files=[];reserved=[]
    consumed={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    consumed|={p for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for x in old.get(f,[]) for p in x['source_parts']}
    consumed|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for x in old.get(f,[]) for p in x['assignments']}
    for sid in CONFIGS:
        model=next(m for m in qa['models'] if m['set']==sid);source=source_root/model['source_file']
        if w.sha(source)!=model['source_sha256']:raise ValueError('protected native source changed')
        native=lego_prepare.read_lxf(source)[0];slots=validate_arms(native,sid);files.append(source)
        inv=inventory_for(sid,*cat[:4])[0]
        expected={'part_num':'62724','color_id':'34','quantity':4,'figure':'fig-006973'}
        if [p for p in inv if p['part_num']=='62724'] != [expected]:raise ValueError('four Commander limb inventory slots changed')
        if [p for p in inv if p['part_num']=='62723pat0001'] != [{'part_num':'62723pat0001','color_id':'34','quantity':1,'figure':'fig-006973'}]:
            raise ValueError('unique Commander figure inventory changed')
        if any(a['set']==sid and a['canonical_part']=='62724' for a in r.materialized_allocations(old)):
            raise ValueError('Commander inventory already allocated')
        if any(p.startswith(sid+':') and r.canonical_for(row,p)=='62724' for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(f,[]) for p in row['source_parts']):
            raise ValueError('Commander limb inventory already consumed')
        if any(p.startswith(sid+':') and a['canonical_part']=='62724' for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for x in old.get(f,[]) for p,a in x['assignments'].items()):
            raise ValueError('Commander limb instruction slot already consumed')
        step=f'{sid} official printed p4 Alien Commander figure inset: two independent62724 upper limbs attached to62723pat0001 shoulder stations; two separate lower62724 limbs. Each62724 is one complete molded limb including terminal claw, not a53989 plus48729 assembly.'
        correction='BLOCKING_LATER: digital shoulder/wrist hinges do not certify official62724 pin/clip frame, molded claw, final seating/pose or marbled TransGreen34 appearance. Preserve source arm+hand; no production mesh/fit approval.'
        for slot in slots:
            ids=[slot['source_arm'],slot['source_hand']]
            if set(ids)&consumed or len({owners[p] for p in ids})!=1 or not owners[ids[0]]:raise ValueError('unconsumed owned Commander arm required')
            a={'id':slot['slot'],'set':sid,'family':'alien-commander-arm','rule':'OFFICIAL_COMMANDER_UPPER_LIMB_COMPOSITE',
                'source_parts':ids,'source_quantity':2,'canonical_part':'62724','canonical_color_id':'34','canonical_quantity':1,'official_quantity':1,
                'scope_status':'OWNED_BY_TARGET','production_target':owners[ids[0]],'instruction_context':step,
                'connection_context':str(slot),'verified_native_signature':slot,'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY',
                'inventory_slot':slot['slot'],'whole_inventory_budget':expected,'reserved_other_slots':['left-leg','right-leg'],
                'required_appearance_correction':correction,'production_authorized':False}
            allocations.append(a)
            for p in ids:assignments[p]={'allocation_id':a['id'],'canonical_part':'62724','canonical_color_id':'34','relationship':a['relationship'],
                'instruction_context':step,'connection_context':a['connection_context'],'required_appearance_correction':correction}
        reserved.append({'set':sid,'figure':'fig-006973','canonical_part':'62724','whole_quantity':4,'allocated_upper_limbs':2,'reserved_lower_limbs':2,'lower_source_allocation':'UNPROVEN'})
        files += ([w.OUT/'ownership-instruction-pass/references/7645-book1.pdf',FOLDER/'7645-b1-p4.png'] if sid=='7645' else [w.ROOT/'Artifacts/T084-Reconciliation/source-data/7646-official-instructions.pdf',FOLDER/'7646-p4.png'])
    progress=[]
    for row in data['part_cases']:
        found={p:a for p,a in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:raise ValueError('human decision cannot change')
            progress.append({'id':'COMMANDER_ARM:'+row['id'],'case_id':row['id'],'rule':'OFFICIAL_COMMANDER_UPPER_LIMB_COMPOSITE','assignments':found})
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest:raise ValueError('protected inventory changed')
        files.append(p)
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':allocations,
        'instruction_correspondence_extensions':progress,'figure_inventory_reservations':reserved,
        'reference_provenance':{'7645':'https://www.lego.com/en-us/service/building-instructions/7645','7646':'https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4534848.pdf','authority':'existing official PDF bytes and frozen expanded inventory; digital Parts only identify proxy allocation, not official geometry'},
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'after-joiner-decisions.json',FOLDER/'after-joiner-queue.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True)
    args=ap.parse_args();build(args.source_root)
