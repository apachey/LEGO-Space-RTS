#!/usr/bin/env python3
"""Factory assemblies and inventory duplicates found during ownership cascade."""
from pathlib import Path
from collections import Counter
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog,inventory_for
from t084_family_evidence import local,relative_rotation,material
from t084_cockpit_evidence import merge_records
from t084_pins_ownership_evidence import FOLDER
FILE=FOLDER/'followup-evidence.json'
PRINT_FILE=FOLDER/'round-print-evidence.json'


def current(path=FILE):
    if not path.exists():return None
    e=w.read(path)
    if e['production_authorized'] is not False:raise ValueError('invalid authorization')
    for name,digest in e['input_sha256'].items()|e['evidence_files'].items():
        if w.sha(Path(name))!=digest:raise ValueError('followup evidence changed '+name)
    return e


def build(source_root,official):
    if FILE.exists():return current()
    old=r.current_evidence();qa=w.read(w.QA);recon=w.read(w.RECON);enriched=w.read(w.ENRICH)
    human=w.read(w.OUT/'review-overrides.v1.json');data=w.read(w.OUT/'review-data.json')
    cat=load_catalog(w.CSV,list(recon['models']));files={};native={};inventories={}
    def pin(path):files[str(path)]=w.sha(path)
    for sid in ['4950','4970','7301','7644','7316','7697']:
        inventories[sid]=inventory_for(sid,*cat[:4])[0]
        m=next(m for m in qa['models'] if m['set']==sid);path=source_root/m['source_file']
        if w.sha(path)!=m['source_sha256']:raise ValueError('source changed')
        pin(path);native[sid]={int(p['id'].split(':')[1]):p for p in lego_prepare.read_lxf(path)[0]['parts']}
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        pin(path)
    for name in ['3829c01.dat','3829a.dat','3828.dat','3403c01.dat','3403.dat','3404.dat']:
        pin(official/'parts'/name)
    if not all(x in (official/'parts/3829c01.dat').read_text() for x in ['3829a.dat','3828.dat']) or not all(x in (official/'parts/3403c01.dat').read_text() for x in ['3403.dat','3404.dat']):raise ValueError('factory composition changed')
    configs=[('4970',[(0,1),(70,69)],'3829c01','14','p6 cockpit substep4: two complete yellow steering stands with black wheels'),
             ('7301',[(5,4)],'3829c01','15','official leaflet PDFp1 mainstep5: complete white steering stand and black wheel on the rover'),
             ('7644',[(108,109)],'3829c01','15','book1 pp8–9 mainsteps4–7: complete white steering stand and black wheel in the small drill rover'),
             ('4970',[(144,143)],'3403c01','0','p26 mainstep22: complete black 4x4 turntable on upper laser turret'),
             ('7316',[(83,82)],'3403c01','7','p54 torso sub-build mainstep5: complete light-gray 4x4 turntable at the centre of the upper body platform')]
    allocations=[];assignments={};previous={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    previous|={p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p in row['assignments']}
    for sid,pairs,canonical,colour,step in configs:
        rows=[p for p in inventories[sid] if (p['part_num'],p['color_id'])==(canonical,colour)]
        if sum(p['quantity'] for p in rows)!=len(pairs):raise ValueError('complete factory inventory budget changed')
        for i,(a,b) in enumerate(pairs):
            members=[native[sid][a],native[sid][b]];ids=[sid+':'+p['id'] for p in members]
            if Counter(p['design_id'] for p in members)!=Counter(['3828','3829'] if canonical=='3829c01' else ['3403','3404']):raise ValueError('factory component identity changed')
            if any(set(ids)&set(x['source_parts']) for x in r.materialized_allocations(old)+allocations):raise ValueError('factory allocation overlaps earlier construction')
            parents={p['semantic_assembly'] for p in enriched['models'][sid]['parts'] if p['source_part'] in ids}
            if len(parents)!=1:raise ValueError('factory members have different source owners')
            parent=next(a for a in enriched['models'][sid]['semantic_assemblies'] if a['id']==next(iter(parents)))
            # Effective target comes from the already applied manifest, not raw enrichment defaults.
            manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')['manifests']
            targets={m['target'] for m in manifests.values() if m['set']==sid and set(ids)<={p['source_part'] for p in m['included_source_parts']}}
            if len(targets)!=1:raise ValueError('factory scope not already established')
            allocation={'id':sid+':factory:'+canonical+':'+str(i),'set':sid,'family':canonical,'rule':'OFFICIAL_FACTORY_'+canonical.upper(),
                'source_parts':ids,'source_quantity':2,'canonical_part':canonical,'canonical_color_id':colour,
                'canonical_quantity':1,'official_quantity':1,'scope_status':'OWNED_BY_TARGET','production_target':next(iter(targets)),
                'relationship':'FACTORY_LEGO_SUBASSEMBLY','instruction_context':step,
                'connection_context':'Exact pair of factory components in the same accepted source assembly; repeat native mating transform, official LDraw shortcut composition, inventory counted as complete factory assembly.',
                'verified_native_signature':[{'source_part':sid+':'+p['id'],'design':p['design_id'],'material':material(p),
                    'local_position':local(p,members[1]),'local_rotation':relative_rotation(p,members[1])} for p in members],
                'required_appearance_correction':'Preserve both physical factory components as one canonical assembly; official colour recorded, native transforms untouched. Final pose/fit remains a later gate.'}
            allocations.append(allocation)
            for pid in ids:
                if pid not in previous:assignments[pid]={k:allocation[k] for k in ['canonical_part','canonical_color_id','relationship','instruction_context','connection_context','required_appearance_correction']}|{'allocation_id':allocation['id']}
    # The earlier two fitted tread-run allocations consume the entire physical
    # inventory; two remote, unconnected canonical samples cannot be added again.
    tread=[a for a in old['composite_allocations'] if a['set']=='7697' and a['canonical_part']=='53992']
    if len(tread)!=2 or sum(p['quantity'] for p in inventories['7697'] if (p['part_num'],p['color_id'])==('53992','25'))!=2:raise ValueError('tread inventory not completely evidenced')
    owners=[]
    for gid in [479,480]:
        p=native['7697'][gid];ep=next(x for x in enriched['models']['7697']['parts'] if x['source_part']=='7697:'+p['id']);aid=ep['semantic_assembly']
        if p['design_id']!='53992' or material(p)!='106' or human['assembly_decisions'].get(aid,{}).get('choice') not in (None,'UNSURE'):raise ValueError('cannot exclude accepted source material')
        owners.append({'assembly_id':aid,'source_parts':[ep['source_part']],'role':'SOURCE_ARTIFACT','target':None,
            'rule':'ALREADY_ALLOCATED_OFFICIAL_RUN_REMOTE_DUPLICATE_REFERENCE',
            'exclusion_reason':'Unconnected digital reference copy of an already allocated physical tread. Two official orange belts are fully represented by the two accepted fitted track-run allocations; retain this source Part in excluded research history, do not spend the inventory twice.',
            'instruction_context':'7697 p52 step12 four wheels, p53 step13 exactly two continuous orange belts fitted to wheel pairs',
            'evidence':['two existing fully evidenced allocations '+str([a['id'] for a in tread]),'native loose reference copies remote from all wheel attachments; no source rewriting or silent dropping', 'same logical element and colour, complete inventory budget exhausted by proven fitted runs']})
    # Official completion drawing confirms the held item, not the wrong digital print.
    pid='4950:part:14';proof={'set':'4950','canonical_part':'3069bpr0021','canonical_color_id':'7','official_quantity':1,'source_parts':[pid]}
    if [p for p in inventories['4950'] if p['part_num']=='3069bpr0021']!=[{'part_num':'3069bpr0021','color_id':'7','quantity':1,'figure':None}]:raise ValueError('held tile budget changed')
    if pid in previous:raise ValueError('held tile already has an accepted correspondence')
    assignments[pid]={'canonical_part':'3069bpr0021','canonical_color_id':'7','inventory_proof':proof,
        'relationship':'DECORATION_PRINT_CORRECTION','instruction_context':'4950 p23 mainstep22 completion: operator holds the light-gray dynamite tile',
        'connection_context':'Source tile14 in hand8 on figure0; helmet/head mating and T083 operator owner already established.',
        'required_appearance_correction':'Replace source SW computer decoration with official dynamite print 3069bpr0021 in Light Gray; print orientation remains later appearance gate.'}
    progress=[]
    for row in data['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']:raise ValueError('preserve human answers')
            progress.append({'id':'PIN_FOLLOWUP:'+row['id'],'case_id':row['id'],'assignments':selected,'rule':'OFFICIAL_FACTORY_OR_HELD_ITEM_INSTALLATION'})
    for path in [FOLDER/'references/7301.pdf',w.OUT/'cockpit-frame-pass/references/4970.pdf',w.OUT/'ribbed-hose-pass/references/7316.pdf']:
        pin(path)
    for path in (FOLDER/'references').glob('*.png'):pin(path)
    result={'schema':'t084-pin-followup-evidence.v1','production_authorized':False,'composite_allocations':allocations,
        'instruction_correspondence_extensions':progress,'assembly_resolutions':owners,
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    w.write(FILE,result);return result


def extend():
    cache=current();e=r.current_evidence()
    e['composite_allocations']=merge_records(e['composite_allocations'],cache['composite_allocations'],'id')
    e['assembly_resolutions']=merge_records(e['assembly_resolutions'],cache['assembly_resolutions'],'assembly_id')
    e['instruction_correspondence_extensions']=r.merge_instruction_extensions(e.get('instruction_correspondence_extensions',[]),cache['instruction_correspondence_extensions'])
    e['evidence_files'].update(cache['input_sha256']);e['evidence_files'].update(cache['evidence_files']);e['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(r.DECISIONS,e)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();result=build(args.source_root,args.official);extend();print({'factory_allocations':len(result['composite_allocations']),'scope_cases':len(result['assembly_resolutions'])})


def build_round_prints():
    if PRINT_FILE.exists():return current(PRINT_FILE)
    old=r.current_evidence();recon=w.read(w.RECON);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    cat=load_catalog(w.CSV,list(recon['models']));files={};assignments={};budgets=[]
    previous={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    previous|={p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p in row['assignments']}
    configs=[('7316','2','4150pr0040','7',3),
      ('7312','1','4150pr0043','15',1),
      ('7315','1','4150pr0043','15',1),
      ('7311','2','4150pr0031','7',1),
      ('7303','27','4150pr0042','8',1)]
    for sid,mat,canonical,colour,qty in configs:
        inv=inventory_for(sid,*cat[:4])[0]
        options=[p for p in inv if p['part_num'].startswith('4150') and p['color_id']==colour]
        if options!=[{'part_num':canonical,'color_id':colour,'quantity':qty,'figure':None}]:raise ValueError('mixed print family must stay open')
        physical=[p for p in recon['models'][sid]['parts'] if p['source_design_id']=='4150' and p['source_material'].split(',')[0]==mat]
        if len(physical)!=qty or canonical not in cat[6]['P'].get('4150',set()):raise ValueError('printed family relationship/quantity missing')
        ids=[p['source_part'] for p in physical]
        if any(set(ids)&set(a['source_parts']) for a in r.materialized_allocations(old)):raise ValueError('inventory slots already allocated')
        proof={'set':sid,'canonical_part':canonical,'canonical_color_id':colour,'official_quantity':qty,'source_parts':ids}
        budgets.append(proof)
        for pid in set(ids)-previous:
            assignments[pid]={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':proof,
                'relationship':'DECORATION_PRINT_CORRECTION','instruction_context':sid+' official instruction booklet + pinned inventory; exact print installation/pose is not certified by this identity-only rule.',
                'connection_context':'Same physical 4150 2x2 round tile, pinned print-of relationship and unique whole-set colour budget. Native attachment/owner retained; correspondence is separate from final print orientation and pose.',
                'required_appearance_correction':'Use official '+canonical+' in colour '+colour+'; source blank/wrong print is not approved appearance. Final print orientation, pose and geometry remain later gates.'}
        pdf=FOLDER/'references'/('7316.pdf' if sid=='7316' else sid+'.pdf')
        if sid=='7316':pdf=w.OUT/'ribbed-hose-pass/references/7316.pdf'
        files[str(pdf)]=w.sha(pdf)
    progress=[]
    for row in data['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']:raise ValueError('preserve human answer')
            progress.append({'id':'ROUND_PRINT:'+row['id'],'case_id':row['id'],'assignments':selected,'rule':'UNIQUE_OFFICIAL_ROUND_TILE_PRINT_BUDGET'})
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        files[str(path)]=digest
    for image in (FOLDER/'references').glob('*-p*.png'):files[str(image)]=w.sha(image)
    e={'schema':'t084-round-print-evidence.v1','production_authorized':False,'composite_allocations':[],
       'instruction_correspondence_extensions':progress,'print_inventory_budgets':budgets,
       'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.ENRICH,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    w.write(PRINT_FILE,e)
    research=r.current_evidence();research['instruction_correspondence_extensions']=r.merge_instruction_extensions(research.get('instruction_correspondence_extensions',[]),progress)
    research['evidence_files'].update(files);research['evidence_files'].update(e['input_sha256']);research['evidence_files'][str(PRINT_FILE)]=w.sha(PRINT_FILE);w.write(r.DECISIONS,research)
    return e

TILE_FILE=FOLDER/'remaining-tile-evidence.json'

def build_remaining_tiles():
    if TILE_FILE.exists():return current(TILE_FILE)
    old=r.current_evidence();recon=w.read(w.RECON);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    cat=load_catalog(w.CSV,list(recon['models']));assignments={};files={};budgets=[]
    previous={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    previous|={p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p in row['assignments']}
    # Only unique official print budgets; 7316 four-source/three-official,
    # 7310 mixed prints, and 7315 two black prints deliberately excluded.
    for sid,mat,canonical,qty in [('7300','27','3069bpr0046',1),('7302','27','3069bpr0046',1),('7311','27','3069bpr0046',1),('7315','199','3069bpr0090',1)]:
        inv=inventory_for(sid,*cat[:4])[0]
        options=[p for p in inv if p['part_num'].startswith('3069') and p['color_id']=='8']
        if options!=[{'part_num':canonical,'color_id':'8','quantity':qty,'figure':None}] or canonical not in cat[6]['P'].get('3069b',set()):raise ValueError('unique printed tile family missing')
        parts=[p for p in recon['models'][sid]['parts'] if p['source_design_id']=='3069' and p['source_material'].split(',')[0]==mat]
        ids=[p['source_part'] for p in parts]
        if len(ids)!=qty or any(set(ids)&set(a['source_parts']) for a in r.materialized_allocations(old)):raise ValueError('quantity/proxy budget mismatch')
        proof={'set':sid,'canonical_part':canonical,'canonical_color_id':'8','official_quantity':qty,'source_parts':ids}
        budgets.append(proof)
        for pid in set(ids)-previous:
            assignments[pid]={'canonical_part':canonical,'canonical_color_id':'8','inventory_proof':proof,
                'relationship':'DECORATION_PRINT_CORRECTION','instruction_context':'Pinned official '+sid+' set inventory and print-of relationship prove unique element identity; exact instruction print locator and final pose are not certified.',
                'connection_context':'Same physical 1x2 tile, unique complete family budget; preserve original assembly ownership and source transforms. No rule applies to the mixed or surplus source cases.',
                'required_appearance_correction':'Use official Dark Gray '+canonical+'; retain later print, colour and pose correction gate, without treating blank/wrong digital appearance as accepted.'}
    records=[]
    for row in data['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']:raise ValueError('preserve human answers')
            records.append({'id':'UNIQUE_TILE:'+row['id'],'case_id':row['id'],'assignments':selected,'rule':'UNIQUE_PRINT_IDENTITY_WITH_LATER_APPEARANCE_GATE'})
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        files[str(path)]=digest
    e={'schema':'t084-unique-tile-evidence.v1','production_authorized':False,'composite_allocations':[],
       'instruction_correspondence_extensions':records,'print_inventory_budgets':budgets,
       'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.ENRICH,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    w.write(TILE_FILE,e);research=r.current_evidence()
    research['instruction_correspondence_extensions']=r.merge_instruction_extensions(research.get('instruction_correspondence_extensions',[]),records)
    research['evidence_files'].update(files);research['evidence_files'].update(e['input_sha256']);research['evidence_files'][str(TILE_FILE)]=w.sha(TILE_FILE);w.write(r.DECISIONS,research)
    return e
