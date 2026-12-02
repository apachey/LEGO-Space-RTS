#!/usr/bin/env python3
"""Bounded factory creature and three complete installed physical families."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'remaining-closure-pass';FILE=FOLDER/'installed-families-evidence.json'


def validate_creature(native):
    parts={p['id']:p for p in native['parts']};joints={j['id']:j for j in native['mechanical_candidates']}
    for n,design in [(0,'89670'),(1,'92284'),(2,'85059'),(3,'89669')]:
        p=parts[f'part:{n}']
        if (p['design_id'],p['materials_raw'])!=(design,'25'):raise ValueError('complete rock creature changed')
        rigid=next(g for g in native['rigids'] if p['id'] in g['members'])
        if rigid['members']!=[p['id']]:raise ValueError('creature physical boundary changed')
    for j,members in [('joint:0',{'part:0','part:1'}),('joint:1',{'part:1','part:2'}),('joint:2',{'part:1','part:3'})]:
        if set(joints[j]['members'])!=members or math.dist(*joints[j]['connection_points_source'])>.00002:
            raise ValueError('creature head or opposed arms joint changed')
    return {'parts':[parts[f'part:{n}'] for n in range(4)],'joints':[joints[f'joint:{n}'] for n in range(3)]}


def build(source_root):
    if FILE.exists():return current(FILE)
    old=r.current_evidence();qa=w.read(w.QA);recon=w.read(w.RECON);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    raw={p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(raw,data,human,w.read(w.OUT/'queue-reduction.json')['auto_assembly_resolutions'],old)
    cat=load_catalog(w.CSV,['4950','5617','7315','7649']);allocations=[];assignments={};files=[];gates=[]
    used={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    used|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(f,[]) for p in row['assignments']}
    used|={p for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(f,[]) for p in row['source_parts']}
    configs=[('4950',[0,1,2,3],'30305c01','6','4950 official p24 physical tableau: one complete Brown Rock Monster with one head and two arms; expanded sealed-set inventory lists one factory30305c01, not four modern Orange stone-creature pieces.',FOLDER/'4950-24.png'),
             ('5617',[22],'58844pat0001','34','5617 official leaflet p1/main5: torso/head4501925 joins leg4501926 and is installed on the central jet hinge. One alien figure, one complete torso/head; marble appearance is a later requirement.',FOLDER/'5617-p1.png'),
             ('7315',[214,221],'71966','61','7315 official p2 figure inset: MAC and BB each wear the same71966 space helmet; DOC uses a different helmet. Two complete source figure rigids with distinct native heads/torso decorations preserve these individual slots.',w.OUT/'ownership-instruction-pass/references/7315/p-02.png'),
             ('7649',[100,122],'61406pat0002','27','7649 official booklet1 p12/main7 and p17/main7: one Lime co-molded61406 blade mounted on a Gray3020 plate for each mirrored50955/50956 wing; each source member is in its own corresponding rigid with3020 and50955/50956.',FOLDER/'7649-b1-12.png')]
    for sid,numbers,canonical,colour,step,ref in configs:
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('protected source changed')
        native=lego_prepare.read_lxf(path)[0];lookup={int(p['id'].split(':')[1]):p for p in native['parts']};ids=[f'{sid}:part:{n}' for n in numbers]
        if used&set(ids):raise ValueError('prior physical allocation cannot be spent again')
        inv=inventory_for(sid,*cat[:4])[0];options=[p for p in inv if p['part_num']==canonical]
        quantity=1 if sid=='4950' else len(ids)
        if sum(p['quantity'] for p in options)!=quantity or {p['color_id'] for p in options}!={colour}:raise ValueError('exact installed family budget changed')
        correction='BLOCKING_LATER: '+canonical+' canonical connector frames, replacement transform, final fit/pose and official colour/co-mold/print appearance remain unapproved; source Parts preserved.'
        if sid=='4950':
            signature=validate_creature(native)
            if len({owners[p] for p in ids})!=1 or not owners[ids[0]]:raise ValueError('accepted complete creature owner required')
            a={'id':'4950:factory:30305c01','set':sid,'family':'30305c01','rule':'OFFICIAL_COMPLETE_ROCK_MONSTER_PROXY','source_parts':ids,
               'source_quantity':4,'canonical_part':canonical,'canonical_color_id':colour,'canonical_quantity':1,'official_quantity':1,
               'scope_status':'OWNED_BY_TARGET','production_target':owners[ids[0]],'verified_native_signature':signature,
               'instruction_context':step,'connection_context':str(signature),'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY',
               'required_appearance_correction':correction,'production_authorized':False}
            allocations.append(a)
            gates.append({'id':'PRODUCTION_GEOMETRY_MISSING_30305C01','set':sid,'canonical_part':canonical,'source_parts':ids,
                'classification':'BLOCKING_LATER','status':'OPEN','canonical_mesh_available':False,'fit_pose':'OPEN','appearance':'OPEN',
                'required_evidence':'Complete Brown30305c01 factory mesh, body/head/arm connector frames and replacement transform; fit and appearance. Modern Orange creature is correspondence evidence only.','production_authorized':False})
            for p in ids:assignments[p]={'allocation_id':a['id'],'canonical_part':canonical,'canonical_color_id':colour,'relationship':a['relationship'],'instruction_context':step,'connection_context':a['connection_context'],'required_appearance_correction':correction}
        else:
            design={'5617':'58844','7315':'71966','7649':'61406'}[sid]
            if {p['id'] for p in native['parts'] if p['design_id']==design}!={f'part:{n}' for n in numbers}:raise ValueError('complete installed physical family changed')
            contexts=[]
            for n in numbers:
                p=lookup[n];rigid=next(g for g in native['rigids'] if p['id'] in g['members'])
                joints=[j for j in native['mechanical_candidates'] if p['id'] in j['members']]
                if sid=='5617' and not any('part:21' in j['members'] for j in joints):raise ValueError('alien torso-to-leg installation changed')
                if sid=='7315' and not {'3626','3814','3815'}<={lookup[int(k.split(':')[1])]['design_id'] for k in rigid['members']}:raise ValueError('helmet figure construction changed')
                if sid=='7649' and not ({'3020','50956' if n==100 else '50955'}<={lookup[int(k.split(':')[1])]['design_id'] for k in rigid['members']}):raise ValueError('mirrored blade mounting changed')
                contexts.append({'source_part':f'{sid}:part:{n}','native':p,'rigid':rigid,'joints':joints})
            budget={'set':sid,'canonical_part':canonical,'canonical_color_id':colour,'official_quantity':quantity,'source_parts':ids,'expanded_inventory_rows':options}
            for ctx in contexts:assignments[ctx['source_part']]={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':budget,'relationship':'UNIQUE_INSTALLED_LOGICAL_FAMILY','instruction_context':step,'connection_context':str(ctx),'required_appearance_correction':correction}
        files.extend([path,ref])
    files += [FOLDER/'5617.pdf',w.OUT/'cockpit-frame-pass/references/4950.pdf',w.OUT/'pins-ownership-pass/references/7315.pdf',w.OUT/'blocker-resolution/references/7649-book1.pdf',FOLDER/'7649-b1-17.png']
    files += [w.CSV/(name+'.csv.gz') for name in recon['input_sha256']]
    progress=[]
    for row in data['part_cases']:
        found={p:a for p,a in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:raise ValueError('human decision cannot change')
            progress.append({'id':'REMAINING_INSTALLED:'+row['id'],'case_id':row['id'],'rule':'BOUNDED_COMPLETE_INSTALLED_PHYSICAL_FAMILY','assignments':found})
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':allocations,'instruction_correspondence_extensions':progress,'production_gates':gates,
            'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
            'evidence_files':{str(p):w.sha(p) for p in files},'reference_provenance':{'5617':'https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4525566.pdf','4950':'https://www.lego.com/en-us/service/building-instructions/4950','7315':'https://www.lego.com/en-us/service/building-instructions/7315','7649':'https://www.lego.com/en-us/service/building-instructions/7649'}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True)
    build(ap.parse_args().source_root)
