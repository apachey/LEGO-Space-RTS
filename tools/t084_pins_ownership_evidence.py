#!/usr/bin/env python3
"""Bounded installation proofs; no inference from pin colour or nearby origins.

Partial pin proofs deliberately leave other contributors open. Attachment proofs
inherit existing scope, never assign a new owner to an accepted human assembly.
"""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog, inventory_for
from t084_family_evidence import local, material, relative_rotation
from t084_cockpit_evidence import merge_records
FOLDER=w.OUT/'pins-ownership-pass'
FILE=FOLDER/'family-evidence.json'


def current():
    if not FILE.exists():return None
    result=w.read(FILE)
    if result['production_authorized'] is not False:raise ValueError('authorization must remain false')
    for name,digest in result['input_sha256'].items()|result['evidence_files'].items():
        if w.sha(Path(name))!=digest:raise ValueError('changed pin/attachment evidence '+name)
    return result


def build(source_root,official):
    if FILE.exists():return current()
    qa=w.read(w.QA);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    enriched=w.read(w.ENRICH);recon=w.read(w.RECON);old=r.current_evidence()
    cat=load_catalog(w.CSV,list(recon['models']))
    inv={s:inventory_for(s,*cat[:4])[0] for s in ['7644','7649','7697','7691','4950']}
    native={};files={}
    def pin(path):files[str(path)]=w.sha(path)
    for sid in inv:
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('source changed')
        pin(path);native[sid]={int(p['id'].split(':')[1]):p for p in lego_prepare.read_lxf(path)[0]['parts']}
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        pin(path)
    for name in ['32556b.dat','32556a.dat','6558.dat','30151a.dat','4345.dat','30325.dat']:
        pin(official/'parts'/name)
    source_text=(official/'parts/32556b.dat').read_text()
    if 'without Friction' not in source_text or 'with Friction' not in (official/'parts/6558.dat').read_text():raise ValueError('functional pin identities changed')
    configs=[('7644',[419,421,422,426],[380,384,393,397,419,421,422,426],'6558','1',8,
       'book2 p38 main59 substeps2–5: four blue long friction pins join black beam and angled connector arms',
       [432,429,430,425,427,438,439], 'INSTRUCTION_FRICTION_PIN_BRACKET_SUBSTITUTE'),
      ('7649',[484,490],[484,490],'6558','1',2,
       'book2 p32 main13 substep3: two blue long friction pins secure the gray double connector to the factory launcher',
       [485,487,489,494], 'INSTRUCTION_FRICTION_PIN_BRACKET_SUBSTITUTE'),
      ('7697',[1,74],[1,74],'32556a','71',2,
       'pp6,8 substep6 and p9 step8: mirrored gray long non-friction hinge pins and separate short blue axle pins fit the two alien wings',
       [0,73], 'INSTRUCTION_NONFRICTION_WING_PIN_LOGICAL_MOLD')]
    assignments={};rules=[]
    for sid,ids,budget,canonical,colour,quantity,step,context,rule in configs:
        rows=[p for p in inv[sid] if p['part_num']==canonical and p['color_id']==colour]
        if sum(p['quantity'] for p in rows)!=quantity or len(set(budget))!=quantity:raise ValueError('pin inventory budget changed')
        members=[native[sid][i] for i in ids]
        if any(p['design_id']!='32556' or material(p)!=('194' if canonical=='32556a' else '23') for p in members):raise ValueError('unsupported native pin representation')
        proof={'set':sid,'canonical_part':canonical,'canonical_color_id':colour,'official_quantity':quantity,
               'source_parts':[sid+':part:'+str(i) for i in budget],
               'budget_policy':'Complete candidate colour quantity; only separately instruction-proved assignments are closed. Unproved budget members stay open.'}
        relation='MODERN_MOLD_SAME_FUNCTIONAL_LOGICAL_PART' if canonical=='32556a' else 'SINGLE_PART_DIGITAL_SUBSTITUTE_FUNCTIONAL_CORRECTION'
        correction=('Use the official non-friction pin; slot mold alone is not a geometry blocker. Retain later fit gate.' if canonical=='32556a' else 'Replace the non-friction digital pin with official Blue 6558 friction pin at the later geometry gate; this is a functional substitute, not a mold alias.')
        for p in members:
            assignments[sid+':'+p['id']]={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':proof,
                'instruction_context':step,'connection_context':'Explicit '+str(context)+' attachment module; original native transforms retained. Wing pivot and launcher/beam locking functions kept distinct.',
                'relationship':relation,'required_appearance_correction':correction}
        anchor=members[0]
        rules.append({'rule':rule,'set':sid,'source_parts':[sid+':'+p['id'] for p in members],
            'source_context_parts':[sid+':part:'+str(i) for i in context],'canonical_part':canonical,'canonical_color_id':colour,
            'instruction_context':step,'inventory_proof':proof,
            'verified_native_signature':[{'source_part':sid+':'+p['id'],'design':p['design_id'],'material':material(p),
                'local_position':local(p,anchor),'local_rotation':relative_rotation(p,anchor)} for p in members+ [native[sid][i] for i in context]]})
    progress=[]
    for row in data['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']:raise ValueError('cannot replace human answer')
            progress.append({'id':'pins-installation:'+row['id'],'case_id':row['id'],'assignments':selected,'rule':'EXPLICIT_FUNCTIONAL_PIN_INSTALLATION'})
    owners=[]
    # Cargo is inside a known physical receptacle, not merely near its origin.
    for sid,gems,containers,parent,step in [
        ('7644',[0,808],[294,735],'7644:source-assembly:4','book1 p65 main32 substeps1–4, p66 main33: two crystals loaded in the cargo box on the vehicle'),
        ('7691',[406,407],[97,92],'7691:source-assembly:3','p5 main4 substeps1–2 (2x): two crystals inside dome capsules, pinned to the chassis beam')]:
        accepted=human['assembly_decisions'][parent]
        if accepted['choice'] not in {'PRODUCTION_UNIT','SECONDARY_UNIT','INCLUDED_EQUIPMENT'} or not accepted['target']:raise ValueError('attachment requires definite existing human owner')
        for gid in gems:
            p=native[sid][gid]
            if p['design_id']!='30153' or material(p)!='49':raise ValueError('cargo crystal changed')
            ep=next(x for x in enriched['models'][sid]['parts'] if x['source_part']==sid+':'+p['id']);aid=ep['semantic_assembly']
            if human['assembly_decisions'].get(aid,{}).get('choice') not in (None,'UNSURE'):raise ValueError('attachment cannot replace human answer')
            members=[x['source_part'] for x in enriched['models'][sid]['parts'] if x['semantic_assembly']==aid]
            if members!=[sid+':'+p['id']]:raise ValueError('detached cargo membership changed')
            container=native[sid][containers[gems.index(gid)] if sid=='7691' else containers[0]]
            # Freeze the exact relative placement and known receptacle, rather than
            # broadening a distance test into a reusable nearest-owner heuristic.
            owners.append({'assembly_id':aid,'source_parts':members,'role':'EQUIPMENT_INCLUDED_WITH_UNIT',
                'target':accepted['target'],'attachment_owner':parent,'rule':'INSTRUCTION_CONTAINED_CARGO_INHERITS_ACCEPTED_OWNER',
                'instruction_context':step,'connection_context':{'receptacle':sid+':'+container['id'],
                    'receptacle_design':container['design_id'],'local_position':local(p,container),'local_rotation':relative_rotation(p,container)},
                'evidence':[sid+' '+step,'pinned inventory 30153 Trans Neon Green; native crystal lies inside specified cargo receptacle',
                    'inherit existing human target; source material/position preserved; container colour and final pose not certified']})
    # Inherit the existing T083 operator scope; do not decide crew inclusion again.
    sid='4950';aid='4950:source-assembly:1';parts=['4950:part:13','4950:part:14']
    actual=[p['source_part'] for p in enriched['models'][sid]['parts'] if p['semantic_assembly']==aid]
    if set(actual)!=set(parts):raise ValueError('figure accessory group changed')
    parent=next(a for a in enriched['models'][sid]['semantic_assemblies'] if a['id']=='4950:figure:0')
    if parent['role']!='PILOT_OR_CREW' or human['assembly_decisions'].get(aid,{}).get('choice') not in (None,'UNSURE'):raise ValueError('cannot change crew scope')
    owners.append({'assembly_id':aid,'source_parts':parts,'role':'PILOT_OR_CREW','target':parent['production_target'],
        'attachment_owner':parent['id'],'rule':'INSTRUCTION_FIGURE_WEAR_AND_HELD_EQUIPMENT',
        'instruction_context':'4950 p2 figure sub-build: helmet and visor fitted to minifigure before chassis step1',
        'connection_context':{'helmet_to_head':local(native[sid][13],native[sid][12]),'held_tile_to_hand':local(native[sid][14],native[sid][8])},
        'exclusion_reason':'Helmet and source-held dynamite tile inherit the existing T083 operator scope; no new crew inclusion decision is made.',
        'evidence':['official 4950 p2 distinct figure sub-build, Brown30325 figure inventory and LightGray3069bpr0021 set inventory',
            'native helmet on figure head and tile in figure hand; inherit existing T083 operator scope, not nearest vehicle']})
    for pdf in [w.OUT/'whole-substitution-pass/references/7644-book1.pdf',w.OUT/'whole-substitution-pass/references/7644-book2.pdf',
        w.OUT/'whole-substitution-pass/references/7649-book2.pdf',w.OUT/'track-aero-pass/references/7697.pdf',
        w.OUT/'cockpit-frame-pass/references/4950.pdf',w.ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf']:pin(pdf)
    for image in (FOLDER/'references').glob('*.png'):pin(image)
    result={'schema':'t084-pin-attachment-evidence.v1','production_authorized':False,'composite_allocations':[],
        'assembly_resolutions':owners,'instruction_correspondence_extensions':progress,'pin_installation_rules':rules,
        'unresolved_pin_source_parts':['7644:part:'+str(i) for i in [380,384,393,397]]+['7692:part:'+str(i) for i in [141,196,217]],
        'unresolved_reason':'7644 cylinder joiners not explicitly installed in p73/p74; 7692 gray pin placement does not follow from quantity alone.',
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    w.write(FILE,result);return result


def extend():
    cache=current();evidence=r.current_evidence()
    evidence['assembly_resolutions']=merge_records(evidence['assembly_resolutions'],cache['assembly_resolutions'],'assembly_id')
    evidence['instruction_correspondence_extensions']=r.merge_instruction_extensions(evidence.get('instruction_correspondence_extensions',[]),cache['instruction_correspondence_extensions'])
    evidence['evidence_files'].update(cache['input_sha256']);evidence['evidence_files'].update(cache['evidence_files']);evidence['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(r.DECISIONS,evidence)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();result=build(args.source_root,args.official);extend()
    print({'proved_pin_placements':sum(len(p['assignments']) for p in result['instruction_correspondence_extensions']), 'ownership_cases':len(result['assembly_resolutions'])})
