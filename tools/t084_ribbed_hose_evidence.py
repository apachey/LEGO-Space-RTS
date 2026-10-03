#!/usr/bin/env python3
"""Bounded whole-run ribbed-hose evidence. No source/geometry/ownership edits."""
from pathlib import Path
from collections import Counter
import argparse
import math
import lego_prepare
import t084_review_workbench as w
from t084_family_evidence import position,local,material,undecorated,checked_allocations
from t084_cockpit_evidence import merge_records
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'ribbed-hose-pass'
FILE=FOLDER/'family-evidence.json'
# Independent instruction contexts, not aliases inferred from source design ID.
SPECS={
 '4970':('78c14','0','26','RR_14L_LOWER_UPPER_PIN_ENDPOINT_PROXY','4970 pp25–26 step22: two lower front-to-upper rear cab pin runs',[(315,319,97,118),(326,327,122,114)]),
 '4980':('78c14','0','26','RR_14L_ROOF_PIN_ENDPOINT_PROXY','4980 p29 step25: two arched front-to-rear roof runs; final routing visible, no separate installation arrow',[(322,324,171,84),(323,325,174,81)]),
 '7316':('78c13','135','179','MARTIAN_13L_DOCK_BUSH_CORE_PROXY','7316 p50 step16: two docking-bay hoses, lower axle pins to upper 3L pins; bay excluded from target',[(464,511,463,510),(512,513,465,466)]),
 '7692':('78c10','27','119','LIME_10L_TWIN_PIN_CURVED_CORE_PROXY','7692 pp12–13 steps9–11: two upper black pins to lower bracket, green hoses routed in parallel',[(426,432,384,425),(434,435,431,396)]),
 '7694':('78c04','0','26','BLACK_4L_COAXIAL_AXLE_SLEEVE','7694 pp14–15 step15 substeps2–5: each 4L axle sheathed with one hose, angle connector to bush',[(57,58,50,50),(59,60,44,44)]),
 '7699':('78c04','135','179','PEARL_GRAY_4L_COAXIAL_AXLE_SLEEVE','7699 book2 pp18–23 steps25–26: six wheel struts, each 7L axle between connector and red bush sheathed with one hose',[(424,425,405,405),(428,430,418,418),(486,559,488,488),(573,575,508,508),(578,580,531,531),(614,615,546,546)])}


def sleeve_length(a,b,axle):
    av,bv=local(a,axle),local(b,axle)
    if any(abs(v[i])>.005 for v in [av,bv] for i in [0,1]) or abs(abs(av[2]-bv[2])-1.6)>.005:
        raise ValueError('2L sections are not one coaxial contiguous 4L sleeve')
    if abs(sum(a['matrix'][i][2]*b['matrix'][i][2] for i in range(3)))<.999:
        raise ValueError('sleeve section axes differ')
    return 4.0


def core_members(sid,index):
    if sid=='7316':
        start,end,core=(520,536,524) if index==0 else (537,553,541)
        return [('part:'+str(i),'55668' if i==core else '32123') for i in range(start,end+1)]
    if sid=='7692':
        return [('part:'+str(i),'55668' if i in [455,456] else '4274') for i in ([456,429,433] if index==0 else [455,437,436])]
    return []


def build(source_root,official):
    qa=w.read(w.QA);recon=w.read(w.RECON);data=w.read(w.OUT/'review-data.json')
    old=w.read(FOLDER/'before-decisions.json');catalog=load_catalog(w.CSV,list(SPECS))
    manifests=w.read(FOLDER/'before-reviewed-production-manifest-candidates.json')['manifests']
    owners={p['source_part']:m['target'] for m in manifests.values() for p in m['included_source_parts']}
    evidence_files={}
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('pinned catalog changed')
        evidence_files[str(path)]=digest
    from t084_resolve_review import official_colour_bridge
    bridge=official_colour_bridge(official/'LDConfig.ldr',catalog[5])
    if bridge.get('26')!={'0'} or bridge.get('119')!={'27'}:raise ValueError('black/lime colour bridge changed')
    # Silver179 has no exact official colour bridge. Inventory/installation
    # establish Pearl Light Gray135; appearance correction remains mandatory.
    for n in ['LDConfig.ldr','parts/72504.dat','parts/71923.dat','parts/71945.dat','parts/71949.dat','parts/71952.dat','parts/71944k01.dat','parts/71944k02.dat','parts/2458.dat','parts/6232.dat','parts/6562.dat','parts/6558.dat','parts/3706.dat','parts/44294.dat']:
        path=official/n;evidence_files[str(path)]=w.sha(path)
    lengths={'78c04':('71952',4),'78c10':('71949',10),'78c13':('71945',13),'78c14':('71923',14)}
    for canonical,(design,length) in lengths.items():
        text=(official/'parts'/(design+'.dat')).read_text()
        if canonical not in text or f'Hose {length:2d}L' not in text:raise ValueError('official hose length identity changed')
    for p in (FOLDER/'references').iterdir():
        if p.suffix in {'.pdf','.png','.json'}:evidence_files[str(p)]=w.sha(p)
    # New download independently agrees with the immutable T083 source proof.
    proof=w.ROOT/'Docs/Development/M85UnitDesign/Batch02Astronauts/mx71_recon_dropship_source_evidence_20260925_v2.json'
    if w.sha(FOLDER/'references/7692.pdf')!=w.read(proof)['officialSources'][0]['officialInstructionSha256']:raise ValueError('7692 instructions changed')
    evidence_files[str(proof)]=w.sha(proof)
    signatures,allocations=[],[]
    for sid,(canonical,colour,mat,rule,step,runs) in SPECS.items():
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('unverified native run snapshot')
        evidence_files[str(path)]=w.sha(path);parts=lego_prepare.read_lxf(path)[0]['parts'];lookup={p['id']:p for p in parts}
        expected={f'part:{i}' for run in runs for i in run[:2]}
        if expected!={p['id'] for p in parts if p['design_id']=='72504'}:raise ValueError('native end representation coverage changed')
        inventory=Counter()
        for p in inventory_for(sid,*catalog[:4])[0]:inventory[(p['part_num'],p['color_id'])]+=p['quantity']
        if inventory[(canonical,colour)]!=len(runs):raise ValueError('official hose quantity/colour changed')
        for index,(a,b,ca,cb) in enumerate(runs):
            ends=[lookup[f'part:{a}'],lookup[f'part:{b}']];members=ends[:]
            for pid,design in core_members(sid,index):
                p=lookup[pid]
                if p['design_id']!=design:raise ValueError('curved core signature changed')
                members.append(p)
            if any(material(p)!=mat or not undecorated(p) for p in members):raise ValueError('hose representation colour/print changed')
            connectors=[lookup[f'part:{ca}'],lookup[f'part:{cb}']]
            if sid in ['7694','7699']:sleeve_length(*ends,connectors[0])
            core=next((p for p in members if p['design_id']=='55668'),None)
            body_path=[position({'matrix':bone['matrix']}) for bone in core['bones']] if core else []
            if core and len(body_path)!=17:raise ValueError('source core bone signature changed')
            source_ids=[sid+':'+p['id'] for p in members]
            targets={owners.get(pid) for pid in source_ids}
            scope='OWNED_BY_TARGET' if len(targets)==1 and None not in targets else 'UNRESOLVED_SPLIT_SCOPE'
            allocation={'id':sid+':family:ribbed-hose:'+str(index),'set':sid,'family':'ribbed-hose','rule':rule,
                        'source_parts':source_ids,'canonical_part':canonical,'canonical_color_id':colour,'canonical_quantity':1,
                        'official_length_studs':lengths[canonical][1], 'source_end_parts':[sid+':'+p['id'] for p in ends],
                        'connection_endpoints':[{'source_part':sid+':'+p['id'],'design':p['design_id'],
                                                 'end_origin_in_connector_frame':local(end,p)} for end,p in zip(ends,connectors)],
                        'source_body_bone_path':body_path,'source_body_length_studs':sum(math.dist(x,y) for x,y in zip(body_path,body_path[1:]))/.8 if body_path else None,
                        'end_origin_chord_studs':math.dist(position(ends[0]),position(ends[1]))/.8,
                        'representation':'COMPOSITE_LENGTH_PROXY' if core else 'LOGICAL_COAXIAL_COMPOSITE' if sid in ['7694','7699'] else 'ENDPOINT_ONLY_LENGTH_PROXY',
                        'path_policy':'Native body Bones retained as diagnostic path; full official hose length/fitting unapproved' if core else 'Coaxial straight 4L axis' if sid in ['7694','7699'] else 'Only ends represented; official instruction route required. No source middle/path fabricated',
                        'source_colour':mat,'colour_relationship':'EXACT_BLACK_OR_LIME' if mat!='179' else 'INVENTORY_PEARL_LIGHT_GRAY_CORRECTION_REQUIRED_SOURCE_179_UNBRIDGED',
                        'scope_status':scope,'required_appearance_correction':'Use one complete official '+canonical+' hose in inventory colour '+colour+'; verify physical length, route, connector fit and metallic material at later geometry gate. Never export the source approximation as canonical.',
                        'evidence':[step,'pinned inventory: '+str(len(runs))+' '+canonical+' colour '+colour,
                                    'official LDraw '+lengths[canonical][0]+'.dat explicitly identifies '+canonical+' and physical length; 72504 is 2L only',
                                    'known hash-pinned complete endpoint/core membership; connection frames retained; quantity one per full physical run'],
                        'production_authorized':False}
            signatures.append(allocation)
            if scope=='OWNED_BY_TARGET':allocations.append(allocation)
        checked_allocations([a for a in signatures if a['set']==sid],inventory)
    allocated={pid:a for a in allocations for pid in a['source_parts']}
    oldids={p['case_id'] for p in old['part_resolutions']};humanids=set(w.read(w.OUT/'review-overrides.v1.json')['part_decisions'])
    resolutions,progress=[],[]
    for row in data['part_cases']:
        selected=[pid for pid in row['source_parts'] if pid in allocated]
        if not selected:continue
        if row['id'] in oldids|humanids:raise ValueError('hose research overlaps an existing part decision')
        aa=[allocated[p] for p in selected];byset={a['set']:a['canonical_part'] for a in aa}
        record={'case_id':row['id'],'source_parts':selected,'canonical_part':next(iter(byset.values())) if len(set(byset.values()))==1 else None,
                'canonical_part_by_set':byset,'canonical_color_by_set':{a['set']:a['canonical_color_id'] for a in aa},
                'choice':'RESEARCH_COMPOSITE_PROXY','rule':'EVIDENCED_COMPLETE_RIBBED_HOSE_RUNS',
                'composite_allocation_ids':sorted({a['id'] for a in aa}),
                'required_appearance_correction':'Use the complete official hose and inventory colour from the explicit per-run allocation; verify route, length, fit and material at the later geometry gate.',
                'evidence':sorted({e for a in aa for e in a['evidence']})}
        if set(selected)==set(row['source_parts']):resolutions.append(record)
        else:
            record['remaining_source_parts']=[p for p in row['source_parts'] if p not in allocated]
            record['closure_status']='PARTIAL_CORRESPONDENCE_CASE_STAYS_BLOCKING'
            progress.append(record)
    result={'schema':'t084-family-evidence.v1','production_authorized':False,
            'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.QA,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-reviewed-production-manifest-candidates.json']},
            'evidence_files':evidence_files,'part_resolutions':resolutions,'partial_part_correspondences':progress,
            'composite_allocations':allocations,'family_signatures':signatures,'rules':sorted({a['rule'] for a in allocations}),
            'confirmed_inventory_variants':list(lengths),'target_end_placements_applied':sum(len(a['source_end_parts']) for a in allocations),
            'unresolved':['7316 docking-bay hose bodies/bushes are human-excluded while four ends inherit main-target membership; retain all choices and do not promote a split run','7316/7692 loose 71923 14L source templates are retained unassigned; not extra hoses and not automatically paired or discarded','source Silver179 lacks exact official colour bridge; inventory Pearl Light Gray135 is required, metallic appearance remains unapproved'],
            'scope':'Only enumerated hash-pinned complete runs with verified inventory and official installation context; correspondence is not production fit/appearance approval'}
    w.write(FILE,result);print({'rules':len(result['rules']),'whole_cases':len(resolutions),'partial_cases':len(progress),'applied_end_placements':result['target_end_placements_applied'],'runs':len(allocations)})
    return result


def current():
    if not FILE.exists():return None
    data=w.read(FILE)
    if data.get('schema')!='t084-family-evidence.v1' or data.get('production_authorized') is not False:raise ValueError('invalid hose evidence')
    for path,digest in data['input_sha256'].items()|data['evidence_files'].items():
        if w.sha(Path(path))!=digest:raise ValueError('stale hose evidence: '+path)
    return data


def extend_research():
    from t084_resolve_review import current_evidence,DECISIONS
    family,research=current(),current_evidence()
    for field,key in [('part_resolutions','case_id'),('partial_part_correspondences','case_id'),('composite_allocations','id')]:
        research[field]=merge_records(research.get(field,[]),family[field],key)
    research['evidence_files'].update(family['input_sha256']);research['evidence_files'].update(family['evidence_files']);research['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(DECISIONS,research)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source-root',type=Path,required=True);parser.add_argument('--official',type=Path,required=True);args=parser.parse_args();build(args.source_root,args.official)
