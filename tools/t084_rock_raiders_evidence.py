#!/usr/bin/env python3
"""Bounded, instruction-pinned Rock Raiders construction and budget evidence.

This adds contributor proofs; earlier decisions and allocations are immutable.
No source geometry or ownership is changed.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, relative_rotation, material, checked_allocations
from t084_reconcile_source import load_catalog, inventory_for
from t084_cockpit_evidence import merge_records

FOLDER=w.OUT/'rock-raiders-pass'
FILE=FOLDER/'family-evidence.json'
CORE_FILE=FOLDER/'core-family-evidence.json'
CONFIGS={
 '4940:cockpit':('30299',[3,4,5,6,7,8,9,10,19,21,22,23,24,25,26,27,28,30,32,33,34,35,37,39,40,42,48,69,70,71,74,127,129,130,131,132,133,134,135,136,190,192,193,198,199,202,203,204,207],
   'p14 cockpit substeps1–3 and main step16; p22 step22 cage fitted',
   'Raised cockpit floor and rear mounting arms, faceted front rim and cage contacts. Gray steering unit and turquoise console remain separate; foot structures and source-held scanner excluded.'),
 '4950:cockpit':('30299',[19,20,21,22,48,49,50,51,53,54,55,56,57,58,62,63,64,97,100,104,105,106,107,108,109,110,111,112,113,114,115,116,117,170,171,184,185,187,199,202,203,204,205,206,211,214,215,216,217,221],
   'p9 cockpit substeps1–4 and main step7; pp20–21 cage fitted',
   'Raised cockpit with two rear arms, faceted rim and cage contacts; bucket, lower chassis, real gray steering and turquoise console separate. Explicit known extra corner-floor reinforcement variant, no blanket aliases.'),
 '4970:cockpit':('30299',[64,65,66,67,68,71,72,74,77,78,79,83,84,85,87,88,89,90,*range(161,171),172,173,174,176,177,181,182,183,184,185,186,187,188,294,295,296,321,322,325],
   'p5 cockpit substeps1–2, p6 substeps3–5, p7 main step4; cage attached p24 step20',
   'Faceted front floor, two raised rear mounting arms, sloping rim and cage foot contacts; real steering units 0/1/69/70, turquoise panel73 and black plates75/76 are separate.'),
 '4980:cockpit':('30299',[9,183,184,185,186,187,188,190,191,192,193,194,294,296,297,*range(349,358),*range(361,369),*range(370,377),291,292,293,300,301,302,304],
   'p5 cockpit substeps1–3 and main step4; p14 steps22–23 cage installation',
   'Faceted front floor, rear arms, angled rim and cage contacts; keep actual gray brick369, turquoise panels295/298 and control tile299 separate.'),
 '4970:chassis':('30295',[2,3,16,17,19,33,34,35,36,37,39,109,110,111,112,113,124,126,134,136,137,138,152,155,159,160,230,232],
   'p2 main step1, pp3–4 steps2–3, p7 step4 cockpit attached to the chassis',
   'Two plate-built halves, raised side rails, four side socket positions and end facets replace one molded chassis. Four wheels/hoses and cockpit have separate allocations.'),
 '4950:chassis':('30295',[23,24,25,26,27,28,29,30,31,34,35,37,40,41,42,43,44,45,68,70,71,74,82,83,84,85,86,87,88,89,90,164,194,200,212],
   'p3 main step1, p4 step2; chassis receives raised cockpit and side wheels later',
   'Explicit 35-member chassis variant: two plate halves, end rounding plates, raised rails and four side sockets. Loader bucket, cockpit and cage remain separate.'),
 '4970:laser':('30346c01',[249,250,251,252,254,255,256,257,259,260,261,262,263,264,265,266,267,268,269,270,271,272,273,274,275,276,277,278,279,280,281,283,284,285,286],
   'p27 internal battery/switch diagram, p28 substeps1–3, p29 main step23',
   'Long rectangular battery housing, opposed slopes, stepped cylindrical emitter and twin side bar/pin details on turret turntable; external4735/4740/6141 module287–289 and beam282 are separate. Source top cones253/258 remain outside proof, with later pose/scope gate.'),
}


def build(source_root, official):
    if (FOLDER/'expanded-family-evidence.json').exists():
        return current()
    old=w.read(FOLDER/'before-decisions.json');q=w.read(FOLDER/'before-queue-reduction.json')
    data=w.read(w.OUT/'review-data.json');enriched=w.read(w.ENRICH);recon=w.read(w.RECON);qa=w.read(w.QA)
    human=w.read(w.OUT/'review-overrides.v1.json')
    source={p['source_part']:p for m in enriched['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(source,data,human,q['auto_assembly_resolutions'],old)
    catalog=load_catalog(w.CSV,list(recon['models']));inventories={s:inventory_for(s,*catalog[:4])[0] for s in recon['models']}
    files={};native={};allocations=[]
    refmanifest=w.ROOT/'Docs/Development/M85UnitDesign/Batch01RockRaiders/References/source_manifest.json'
    refs=w.read(refmanifest)['references'];files[str(refmanifest)]=w.sha(refmanifest)
    for sid in ['4970','4980','4950','4940']:
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('source changed')
        files[str(path)]=w.sha(path);native[sid]={int(p['id'].split(':')[1]):p for p in lego_prepare.read_lxf(path)[0]['parts']}
        book=w.OUT/'cockpit-frame-pass/references'/f'{sid}.pdf'
        ref=next(x for x in refs if x['setId']==sid)
        if w.sha(book)!=ref['sourceSha256']:raise ValueError('official instructions changed')
        files[str(book)]=w.sha(book)
    for key,(canonical,ids,step,connection) in CONFIGS.items():
        sid,family=key.split(':');members=[native[sid][i] for i in ids]
        if len(ids)!=len(set(ids)) or any(material(p)!='27' or p.get('decoration') for p in members):raise ValueError('unsupported native construction')
        pid=[sid+':'+p['id'] for p in members]
        if any(set(pid)&set(a['source_parts']) for a in old['composite_allocations']+allocations):raise ValueError('construction overlaps earlier allocation')
        inv=[p for p in inventories[sid] if p['part_num']==canonical]
        if inv!=[{'part_num':canonical,'color_id':'8','quantity':1,'figure':None}]:raise ValueError('unique Dark Gray inventory element required')
        geometry=official/'parts'/(canonical+'.dat')
        if not geometry.exists() or '!LDRAW_ORG' not in geometry.read_text():raise ValueError('official geometry absent')
        files[str(geometry)]=w.sha(geometry)
        own={owners[p] for p in pid}
        if len(own)!=1 or None in own:raise ValueError('do not infer split ownership')
        anchor=members[0]
        allocation={'id':sid+':instruction:'+family,'set':sid,'family':canonical,
            'rule':'OFFICIAL_RR_'+canonical.upper()+'_WHOLE_CONSTRUCTION','source_parts':pid,
            'source_quantity':len(pid),'canonical_part':canonical,'canonical_color_id':'8','canonical_quantity':1,'official_quantity':1,
            'scope_status':'OWNED_BY_TARGET','production_target':next(iter(own)),
            'instruction_context':step,'connection_context':connection,
            'verified_native_signature':[{'source_part':sid+':'+p['id'],'design':p['design_id'], 'material':material(p),
                'local_position':local(p,anchor),'local_rotation':relative_rotation(p,anchor)} for p in members],
            'relationship':'COMPOSITE_DIGITAL_SUBSTITUTE',
            'required_appearance_correction':'Replace complete reversible construction with actual '+canonical+' in official Dark Gray. Source Green approximation is not accepted final geometry; validate pose, connections and physical silhouette at geometry gate.',
            'evidence':[sid+' '+step,'pinned inventory: one '+canonical+' Dark Gray','known complete native construction and exact source hash; external accessories excluded','accepted owner retained, no source deletion or final-fit approval']}
        checked_allocations([allocation],Counter({(p['part_num'],p['color_id']):p['quantity'] for p in inventories[sid]}))
        allocations.append(allocation)
    # Only explicit instruction-bound constructions enter the new proofs.
    allocated={p:a for a in allocations for p in a['source_parts']}
    previous={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    progress=[]
    for row in data['part_cases']:
        if row['id'] in human['part_decisions']:continue
        assignments={}
        for pid in row['source_parts']:
            if pid not in allocated or pid in previous:continue
            a=allocated[pid]
            assignments[pid]={k:a[k] for k in ['canonical_part','canonical_color_id','instruction_context','connection_context','relationship','required_appearance_correction']}
            assignments[pid]['allocation_id']=a['id']
        if assignments:progress.append({'case_id':row['id'],'assignments':assignments,'rule':'INSTRUCTION_BOUND_RR_WHOLE_CONTRIBUTORS'})
    for file in (FOLDER/'references').glob('*.png'):files[str(file)]=w.sha(file)
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('inventory changed')
        files[str(path)]=digest
    # Freeze canonical whole geometry dependencies as well as selected roots.
    for name in ['30299.dat','30295.dat','71613.dat','30346.dat','30348.dat','30406.dat']:
        path=official/'parts'/name;files[str(path)]=w.sha(path)
    result={'schema':'t084-instruction-contributor-evidence.v1','production_authorized':False,
        'composite_allocations':allocations,'instruction_part_correspondences':progress,
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    output=FOLDER/'expanded-family-evidence.json' if FILE.exists() else FILE
    if FILE.exists():
        core=w.read(FILE)
        oldids={a['id'] for a in core['composite_allocations']}
        result['composite_allocations']=[a for a in allocations if a['id'] not in oldids]
        covered={p for row in core['instruction_part_correspondences'] for p in row['assignments']}
        result['instruction_correspondence_extensions']=[row|{'assignments':{p:a for p,a in row['assignments'].items() if p not in covered}}
            for row in progress if set(row['assignments'])-covered]
        result['instruction_part_correspondences']=[]
    if output.exists() and w.read(output)!=result:raise ValueError('preserve cached proof')
    w.write(output,result);return result


def current():
    if not FILE.exists():return None
    result=w.read(FILE)
    for path in [FILE,FOLDER/'expanded-family-evidence.json']:
        if not path.exists():continue
        cache=w.read(path)
        if cache['production_authorized'] is not False:raise ValueError('invalid authorization')
        for name,digest in cache['input_sha256'].items()|cache['evidence_files'].items():
            if w.sha(Path(name))!=digest:raise ValueError('changed instruction evidence '+name)
        if path!=FILE:
            result['composite_allocations']+=cache['composite_allocations']
            result['instruction_correspondence_extensions']=cache['instruction_correspondence_extensions']
            result['evidence_files'].update(cache['evidence_files']);result['evidence_files'][str(path)]=w.sha(path)
    from t084_rock_raiders_finishing_evidence import current as finishing
    cache=finishing()
    if cache:
        result['composite_allocations']+=cache['composite_allocations']
        result['composite_allocation_extensions']=cache['composite_allocation_extensions']
        result['instruction_page_errata']=cache['instruction_page_errata']
        result['instruction_correspondence_extensions']=r.merge_instruction_extensions(result.get('instruction_correspondence_extensions',[]),cache['instruction_correspondence_extensions'])
        result['evidence_files'].update(cache['evidence_files']);result['evidence_files'].update(cache['input_sha256'])
    return result


def extend():
    cache=current();research=r.current_evidence()
    for field,key in [('composite_allocations','id'),('instruction_part_correspondences','case_id'),('composite_allocation_extensions','id'),('instruction_page_errata','allocation_id')]:
        research[field]=merge_records(research.get(field,[]),cache.get(field,[]),key)
    research['instruction_correspondence_extensions']=r.merge_instruction_extensions(research.get('instruction_correspondence_extensions',[]),cache.get('instruction_correspondence_extensions',[]))
    research['evidence_files'].update(cache['input_sha256']);research['evidence_files'].update(cache['evidence_files']);research['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(r.DECISIONS,research)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    a=ap.parse_args();d=build(a.source_root,a.official);print({'allocations':len(d['composite_allocations']),'case_proofs':len(d['instruction_part_correspondences'])})
