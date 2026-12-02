#!/usr/bin/env python3
"""Three bounded historical/modern installed logical families, not mesh aliases."""
from pathlib import Path
from collections import Counter
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER=w.OUT/'remaining-closure-pass'
FILE=FOLDER/'installed-alternates-evidence.json'
CONFIGS=[('7316','48933',[3,221,239,257,275],'6069pr0008','19'),
         ('7311','90194',[39],'4859','8'),
         ('4950','60169',[180],'30104','6'),('4970','60169',[231],'30104','6')]


def validate_native(native,sid):
    design,numbers=next((d,ns) for s,d,ns,_,_ in CONFIGS if s==sid)
    parts={p['id']:p for p in native['parts']}
    ids={f'part:{n}' for n in numbers}
    if {p['id'] for p in native['parts'] if p['design_id']==design}!=ids:
        raise ValueError('complete installed alternate family changed')
    contexts=[]
    for pid in sorted(ids):
        p=parts[pid];rigids=[g for g in native['rigids'] if pid in g['members']]
        joints=[j for j in native['mechanical_candidates'] if pid in j['members']]
        if sid in {'4950','4970'}:
            expected={'4950':{'joint:70','joint:94'},'4970':{'joint:77','joint:100'}}[sid]
            ends=[j for j in joints if len(j['members'])>1]
            if len(p['bones'])!=24 or {j['id'] for j in ends}!=expected:
                raise ValueError('complete articulated chain or both endpoint hosts changed')
            signatures={'4950':{'joint:70':{'3020':1,'6141':1,'3039':1,'2432':1,'3023':1,'2444':2},'joint:94':{'4095':1}},
                        '4970':{'joint:77':{'4286':1,'3004':1,'43722':1},'joint:100':{'43723':1,'3004':1,'4286':1}}}[sid]
            for j in ends:
                other=Counter(parts[k]['design_id'] for k in j['members'] if k!=pid)
                if other!=Counter(signatures[j['id']]) or math.dist(*j['connection_points_source'])>.00002:
                    raise ValueError('documented chain endpoint connection changed')
        else:
            if len(rigids)!=1:raise ValueError('unique installed wedge rigid required')
            signature=Counter(parts[k]['design_id'] for k in rigids[0]['members'])
            if sid=='7311':
                if signature!=Counter({'30387':2,'3021':1,'90194':1,'3023':1,'2432':1,'4150':1}):
                    raise ValueError('foot construction sequence changed')
            elif pid!='part:3' and signature!=Counter({'3039':1,'4150':1,'48933':1,'3023':1,'3022':1,'30388':2,'2412':1}):
                raise ValueError('repeated printed wedge foot signature changed')
            elif pid=='part:3' and signature!=Counter({'48933':1,'3023':4,'30303':1,'4032':4,'2540':1,'2420':2,'2412':1}):
                raise ValueError('secondary cockpit base signature changed')
        contexts.append({'source_part':sid+':'+pid,'native':p,'rigids':rigids,'joints':joints})
    return contexts


def validate_relationships(rel):
    if ('6069' not in rel['A'].get('48933',set()) or '6069pr0008' not in rel['P'].get('6069',set())
        or '48183' not in rel['M'].get('90194',set()) or '48183' not in rel['A'].get('4859',set())
        or '30104' not in rel['A'].get('60169',set())):
        raise ValueError('pinned historical/modern logical relationship changed')


def build(source_root,official):
    if FILE.exists():return current(FILE)
    qa=w.read(w.QA);recon=w.read(w.RECON);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    cat=load_catalog(w.CSV,[s for s,_,_,_,_ in CONFIGS]);validate_relationships(cat[6])
    previous=r.current_evidence();used={p for a in r.materialized_allocations(previous) for p in a['source_parts']}
    used|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in previous.get(f,[]) for p in row['assignments']}
    assignments={};allocations=[];gates=[];files=[]
    steps={'7316':'Official7316 p2/main1 secondary cockpit base; p14/main9/sub4 repeated twice and p25/main12/sub4 repeated twice, printed triple wedges on four foot subassemblies. Five complete48933 source wedges; catalog A48933→6069 then P6069→6069pr0008; sole whole-set five-slot print class, no plain6069 competing slot. No ordering of native Parts used.',
           '7311':'Official7311 p12 foot/sub3 installs the one Gray4859 wedge over a3021 plate, behind Green3023, on paired30387 leg-bricks; sub5 adds Black2432 seat and printed4150. Source rigid3 has precisely these six physical classes and one reinforced90194 mold. Catalog M90194→48183 and A4859→48183 establish historical/modern logical family, not mesh equality.',
           '4950':'Official4950 p4/main4/sub4 installs the Brown30104 chain on the single seat/base subassembly with2444 pinhole plates; p5/main4 routes its free end to the front rod. Source articulated60169 has two explicit terminal joints70/94 to the seat/base rigid and4095 front rod. Catalog lists both chains as21 links; one official slot. Final length/route/fit unapproved.',
           '4970':'Official4970 p15/main11 installs Brown30104 between the two rear sidewall slope anchors before p16/main12 gantry. Source60169 has terminal joints77/100 to mirrored43722/43723+3004+4286 anchor rigids. Both chains are21 links, one whole inventory slot; no competing run. Final length/route/fit unapproved.'}
    for sid,design,numbers,canonical,colour in CONFIGS:
        m=next(m for m in qa['models'] if m['set']==sid);path=source_root/m['source_file']
        if w.sha(path)!=m['source_sha256']:raise ValueError('protected source changed')
        n=lego_prepare.read_lxf(path)[0];ctxs=validate_native(n,sid);ids=[sid+f':part:{x}' for x in numbers]
        if used&set(ids):raise ValueError('logical inventory contributor already allocated')
        inv=inventory_for(sid,*cat[:4])[0]
        roots={'7316':('48933','6069'),'7311':('90194','48183','4859'),'4950':('60169','30104'),'4970':('60169','30104')}[sid]
        options=[p for p in inv if p['part_num'].startswith(roots)]
        if len(options)!=1 or (options[0]['part_num'],options[0]['color_id'],options[0]['quantity'])!=(canonical,colour,len(ids)):
            raise ValueError('unique complete logical family inventory budget changed')
        budget={'set':sid,'canonical_part':canonical,'canonical_color_id':colour,'official_quantity':len(ids),'source_parts':ids,'expanded_inventory_rows':options}
        for ctx in ctxs:
            pid=ctx['source_part'];correction='BLOCKING_LATER: historical mold surface, replacement transform, final fit/pose and official colour/print remain unapproved.'
            a={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':budget,'relationship':'INSTALLED_HISTORICAL_MODERN_LOGICAL_FAMILY',
               'instruction_context':steps[sid],'connection_context':str(ctx),'required_appearance_correction':correction}
            if sid in {'4950','4970'}:
                aid=sid+':installed-chain:30104'
                allocations.append({'id':aid,'set':sid,'family':canonical,'rule':'COMPLETE_INSTALLED_CHAIN_LOGICAL_ALTERNATE','source_parts':[pid],
                    'source_quantity':1,'canonical_part':canonical,'canonical_color_id':colour,'canonical_quantity':1,'official_quantity':1,
                    'scope_status':'OWNED_BY_TARGET','relationship':a['relationship'],'instruction_context':steps[sid],'connection_context':a['connection_context'],'production_authorized':False})
                a['allocation_id']=aid
                mesh=official/'parts/30104.dat';files.append(mesh)
                gates.append({'id':f'PRODUCTION_FLEX_POSE_OPEN_{sid}_30104','set':sid,'canonical_part':canonical,'source_parts':[pid],
                    'kind':'FLEX_POSE','classification':'BLOCKING_LATER','status':'OPEN','canonical_mesh_available':True,
                    'mesh_authority':str(mesh),'fit_pose':'OPEN','appearance':'OPEN','required_evidence':'Exact historical30104 chain length and end seating, complete fitted21-link path, replacement transform and Brown appearance;60169 source pose is not a production fit witness.','production_authorized':False})
            assignments[pid]=a
        files.append(path)
    progress=[]
    for row in data['part_cases']:
        found={p:a for p,a in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:raise ValueError('human decision cannot change')
            progress.append({'id':'INSTALLED_ALTERNATE:'+row['id'],'case_id':row['id'],'rule':'BOUNDED_INSTALLED_LOGICAL_ALTERNATE','assignments':found})
    owner=w.OUT/'ownership-instruction-pass/references/7316'
    files += [owner/f'p-{p:02}.png' for p in [2,14,25]]
    files += [w.OUT/'ribbed-hose-pass/references/7316.pdf',w.OUT/'pins-ownership-pass/references/7311.pdf',FOLDER/'7311-page-12.png',w.OUT/'cockpit-frame-pass/references/4950.pdf',FOLDER/'4950-scan-04.png',FOLDER/'4950-scan-05.png',w.OUT/'ribbed-hose-pass/references/4970.pdf',w.OUT/'ribbed-hose-pass/references/4970-scan-15.png']
    files += [w.CSV/(name+'.csv.gz') for name in recon['input_sha256']]
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':allocations,'instruction_correspondence_extensions':progress,'production_gates':gates,
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
        'evidence_files':{str(p):w.sha(p) for p in files},'reference_provenance':{sid:'https://www.lego.com/en-us/service/building-instructions/'+sid for sid,_,_,_,_ in CONFIGS}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    a=ap.parse_args();build(a.source_root,a.official)
