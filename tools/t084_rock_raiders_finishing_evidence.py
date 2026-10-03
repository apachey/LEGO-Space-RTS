#!/usr/bin/env python3
"""Post-construction inventory budgets and explicit instruction-page errata."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog,inventory_for
from t084_family_evidence import local,relative_rotation,material
from t084_rock_raiders_evidence import FOLDER
FILE=FOLDER/'finishing-evidence.json'


def build(source_root,official):
    if FILE.exists():return current()
    research=r.current_evidence();recon=w.read(w.RECON);qa=w.read(w.QA);data=w.read(w.OUT/'review-data.json')
    catalog=load_catalog(w.CSV,list(recon['models']));inventory={s:inventory_for(s,*catalog[:4])[0] for s in recon['models']}
    all_alloc=r.materialized_allocations(research);lookup={a['id']:a for a in all_alloc}
    files={};allocations=[];extensions=[];assignments={}
    native={}
    for sid in ['4970','4940']:
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('source changed')
        files[str(path)]=w.sha(path);native[sid]={int(p['id'].split(':')[1]):p for p in lego_prepare.read_lxf(path)[0]['parts']}
    for sid,ids,step in [('4970',[328,329,330,331,332],'p33 main step25: one complete chrome drill on the forward side module'),
                         ('4940',[185,186,187,188,189],'p22 main step21: complete chrome drill on the front lower bracket')]:
        inv=[p for p in inventory[sid] if p['part_num']=='72040']
        if inv!=[{'part_num':'72040','color_id':'383','quantity':1,'figure':None}]:raise ValueError('one official chrome drill required')
        members=[native[sid][i] for i in ids];anchor=members[0]
        if Counter(p['design_id'] for p in members)!=Counter({'3942':1,'3943':1,'6233':1,'60474':2}) or any(material(p)!='131' for p in members):raise ValueError('drill representation changed')
        ids=[sid+':'+p['id'] for p in members]
        if any(set(ids)&set(a['source_parts']) for a in all_alloc):raise ValueError('drill overlaps prior allocation')
        owners={p['production_target'] for p in recon['models'][sid]['parts'] if p['source_part'] in ids}
        if len(owners)!=1 or None in owners:raise ValueError('drill owner must be existing target')
        allocation={'id':sid+':instruction:chrome-drill','set':sid,'family':'72040','rule':'OFFICIAL_RR_72040_WHOLE_DRILL',
            'source_parts':ids,'source_quantity':5,'canonical_part':'72040','canonical_color_id':'383','canonical_quantity':1,'official_quantity':1,
            'production_target':next(iter(owners)),'scope_status':'OWNED_BY_TARGET','instruction_context':step,
            'connection_context':'Three coaxial stepped cones and two ring plates form one taper attached to the front side/bracket; paired native drill run has same design and relative geometry with an explicitly recorded small pose offset.',
            'verified_native_signature':[{'design':p['design_id'],'source_part':sid+':'+p['id'],'local_position':local(p,anchor),'local_rotation':relative_rotation(p,anchor)} for p in members],
            'required_appearance_correction':'Use actual official threaded 72040 Chrome Silver drill with grey peg hole. Smooth native cone/ring approximation is not production geometry; rear fitting and pose remain open.'}
        allocations.append(allocation)
    for aid,extra in [('4970:instruction:chassis',['4970:part:49','4970:part:100']),('4980:instruction:cockpit',['4980:part:303'])]:
        base=lookup[aid]
        for pid in extra:
            p=next(p for p in recon['models'][pid.split(':')[0]]['parts'] if p['source_part']==pid)
            if p['source_material'].split(',')[0]!='27':raise ValueError('extension material changed')
        if any(set(extra)&set(a['source_parts']) for a in all_alloc):raise ValueError('duplicate contributor')
        extension={'id':aid+':verified-corner-members','base_allocation_id':aid,'original_source_parts':base['source_parts'],
            'source_parts':extra,'canonical_part':base['canonical_part'],'canonical_color_id':base['canonical_color_id'],'official_quantity':1,
            'scope_status':base['scope_status'],'instruction_context':base['instruction_context'],
            'connection_context':('p2 complete chassis front faceted corners beside cockpit mounting arms; counterpart rear corners were already allocated' if 'chassis' in aid else 'p5 molded cockpit side skirt at the left mirrored cage foot; paired right skirt member291 already allocated'),
            'required_appearance_correction':base['required_appearance_correction']}
        extensions.append(extension)
    page_errata=[]
    for aid,correct in [('4940:instruction:cockpit','p16 main steps10–11: cockpit and turquoise console; p22 step22 cage fitted'),
                        ('4950:instruction:cockpit','p16 main step15: cockpit and turquoise console; pp20–21 cage fitted')]:
        page_errata.append({'allocation_id':aid,'original_context':lookup[aid]['instruction_context'],'verified_context':correct,
            'reason':'Contact-sheet page labels were transcribed incorrectly; full-resolution official installation page confirms the corrected locator. Identity, contributors and accepted ownership are unchanged.'})
    expanded=r.materialized_allocations(research|{'composite_allocation_extensions':research.get('composite_allocation_extensions',[])+extensions})+allocations
    used={p for a in expanded for p in a['source_parts']}
    for allocation in allocations:
        for pid in allocation['source_parts']:
            assignments[pid]={k:allocation[k] for k in ['canonical_part','canonical_color_id','instruction_context','connection_context','required_appearance_correction']}
            assignments[pid].update({'allocation_id':allocation['id'],'relationship':'COMPOSITE_DIGITAL_SUBSTITUTE'})
    for extension in extensions:
        for pid in extension['source_parts']:
            assignments[pid]={k:extension[k] for k in ['canonical_part','canonical_color_id','instruction_context','connection_context','required_appearance_correction']}
            assignments[pid].update({'allocation_id':extension['base_allocation_id'],'relationship':'COMPOSITE_DIGITAL_SUBSTITUTE'})
    previous={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in research.get(field,[]) for p in row['source_parts']}
    previous|={p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in research.get(field,[]) for p in row['assignments']}
    wanted={p for row in data['part_cases'] if row['id'] not in w.read(w.OUT/'review-overrides.v1.json')['part_decisions'] for p in row['source_parts']} - previous
    bridge=r.official_colour_bridge(official/'LDConfig.ldr',catalog[5]);normal=[]
    # Family budgets remove all complete proxies first. Pattern selection needs
    # one catalog alternative for the entire remaining physical colour family.
    for sid in ['4920','4940','4950','4970','4980']:
        unconsumed=[p for p in recon['models'][sid]['parts'] if p['source_part'] not in used]
        for design in ['3068','3069','3298','3039','3037','3004','3023','3623','3010']:
            physical=[p for p in unconsumed if p['source_design_id']==design]
            root_ids=set().union(*(r.catalog_ids(qa['placements'][p['source_part']]['chosen_ldraw'],official) for p in physical)) if physical else set()
            options=[p for p in inventory[sid] if p['part_num'] in root_ids or catalog[6]['P'].get(p['part_num'],set()) & root_ids]
            if not options:continue
            groups=defaultdict(list)
            for p in physical:
                colours=bridge.get(p['source_material'].split(',')[0],set())
                candidates=[o for o in options if o['color_id'] in colours]
                if len(candidates)==1:groups[(candidates[0]['part_num'],candidates[0]['color_id'])].append(p)
            for (canonical,colour),members in groups.items():
                expected=sum(p['quantity'] for p in options if (p['part_num'],p['color_id'])==(canonical,colour))
                if len(members)!=expected or any(a['set']==sid and a['canonical_part']==canonical for a in expanded):continue
                ids=[p['source_part'] for p in members]
                proof={'set':sid,'canonical_part':canonical,'canonical_color_id':colour,'official_quantity':expected,'source_parts':ids,
                    'budget_policy':'All source representations outside complete proxies, whole physical colour family; never spend a composite slot twice.'}
                relevant=[p for p in ids if p in wanted]
                if not relevant:continue
                context={'4920':'p2 steps9,11–12: front turquoise engine slope, control tile and cargo scanner tile',
                    '4940':'p16 step10 cockpit console; p19 step16 central black scanner tile',
                    '4950':'p16 step15 cockpit console; source normal family colours counted separately from cockpit/chassis proxies',
                    '4970':'p6 substep5 dynamite tile, p8–9 mirrored front support modules, p11 step8 slope trio; p20–21 raised scanner module; p30 front side scanner; p26 laser support slopes',
                    '4980':'p5 substep3 cockpit control tile, p2 substep7 buggy control tile; p11 step17 scanner tile, p18 step10 rear scanner tile, p23 upper centre scanner tile, p30 cargo dynamite; p28 accessory vehicle turquoise slope'}[sid]
                correction='Apply '+canonical+' in official colour '+colour+'; blank digital decoration is not approved. Actual pattern rendering/orientation and fit remain later appearance gates.'
                for pid in relevant:
                    assignments[pid]={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':proof,
                        'relationship':'DECORATION_PRINT_CORRECTION' if 'pr' in canonical else 'NORMAL_INVENTORY_MATCH',
                        'instruction_context':context,'connection_context':'Full remaining physical colour family, original native attachment positions retained; instruction construction module is separately recorded.',
                        'required_appearance_correction':correction}
                normal.append(proof)
    rows=[]
    for row in data['part_cases']:
        if row['id'] in w.read(w.OUT/'review-overrides.v1.json')['part_decisions']:continue
        matches={p:assignments[p] for p in row['source_parts'] if p in assignments and p not in previous}
        if matches:rows.append({'id':'RR_FINISH:'+row['id'],'case_id':row['id'],'assignments':matches,'rule':'RR_REMAINING_FAMILY_INSTRUCTION_BUDGET'})
    for file in (FOLDER/'references').glob('*.png'):files[str(file)]=w.sha(file)
    for sid in ['4940','4950','4970','4980']:
        path=w.OUT/'cockpit-frame-pass/references'/f'{sid}.pdf';files[str(path)]=w.sha(path)
    for file in (w.ROOT/'Docs/Development/M85UnitDesign/Batch01RockRaiders/References').glob('4920-page*.png'):files[str(file)]=w.sha(file)
    file=official/'parts/72040.dat';files[str(file)]=w.sha(file)
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        files[str(path)]=digest
    result={'production_authorized':False,'schema':'t084-rr-finishing-evidence.v1','composite_allocations':allocations,
        'composite_allocation_extensions':extensions,'instruction_page_errata':page_errata,
        'instruction_correspondence_extensions':rows,'normal_family_budgets':normal,
        'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'family-evidence.json',FOLDER/'expanded-family-evidence.json']},'evidence_files':files}
    w.write(FILE,result);return result


def current():
    if not FILE.exists():return None
    d=w.read(FILE)
    if d['production_authorized'] is not False:raise ValueError('invalid authorization')
    for name,digest in d['input_sha256'].items()|d['evidence_files'].items():
        if w.sha(Path(name))!=digest:raise ValueError('finishing evidence changed '+name)
    d['evidence_files'][str(FILE)]=w.sha(FILE)
    return d

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True);a=ap.parse_args()
    d=build(a.source_root,a.official);print({'drills':len(d['composite_allocations']),'extensions':len(d['composite_allocation_extensions']),'normal_budgets':len(d['normal_family_budgets']),'case_proofs':len(d['instruction_correspondence_extensions'])})
