#!/usr/bin/env python3
"""7692 p24 three long non-friction pins, individually keyed to beam holes."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_family_evidence import local,relative_rotation
from t084_partial_installation_evidence import near
from t084_part_identity_evidence import current,unique_budget
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'station-allocation-pass'
FILE=FOLDER/'7692-pin-stations-evidence.json'
STATIONS=[(196,39,5,1),(141,37,6,-1),(217,41,7,1)]


def validate_stations(native):
    parts={int(p['id'].split(':')[1]):p for p in native['parts']}
    if {n for n,p in parts.items() if p['design_id']=='32556'}!={141,196,217}:
        raise ValueError('complete long non-friction family changed')
    body=next(z for z in native['rigids'] if z['id']=='16')
    for n,design,colour in [(97,'32018','26'),(122,'32018','26'),(91,'3700','199'),
                            (96,'45705','182'),(180,'6558','26'),(186,'6558','26')]:
        if (parts[n]['design_id'],parts[n]['materials_raw'])!=(design,colour):
            raise ValueError('cockpit / separate long friction construction changed')
    if not {'part:91','part:97','part:122','part:96'}<=set(body['members']):
        raise ValueError('recipient must be cockpit, not rover')
    near(local(parts[122],parts[97]),(0,0,-.8),'parallel Black beam separation changed')
    near(local(parts[91],parts[97]),(4.8,0,.8),'central Dark3700 station changed')
    joints={j['id']:j for j in native['mechanical_candidates']};rows=[]
    for n,jid,hole,direction in STATIONS:
        if parts[n]['materials_raw']!='194':raise ValueError('Gray source pin changed')
        x=.4+.8*hole
        near(local(parts[n],parts[97]),(x,.58,-.4 if direction<0 else .4),'pin station origin changed')
        near(sum(relative_rotation(parts[n],parts[97]),[]),
             [direction,0,0,0,1,0,0,0,direction],'alternating pin insertion direction changed')
        joint=joints[f'joint:{jid}']
        if set(joint['members'])!=set(body['members'])|{f'part:{n}'} or joint['motion']!='hinge':
            raise ValueError('explicit cockpit pin joint changed')
        if math.dist(*joint['connection_points_source'])>.00002:raise ValueError('pin joint residual changed')
        rows.append({'source_part':f'7692:part:{n}','official_slot':f'7692:p24:step1:Black32018:hole{hole}',
            'beam_hole_zero_based':hole,'beam_hole_one_based':hole+1,
            'source_origin_in_97':local(parts[n],parts[97]),'source_axis_in_97':[0,0,direction],
            'recipient_parts':['7692:part:97','7692:part:122']+(['7692:part:91'] if hole==6 else []),
            'joint':joint,'instruction_context':f'7692 printed p24/main1 1:1 template, hole{hole} zero-based: '+
                ('middle pin projects from opposite beam face; p25/main2 adds Dark3700 at this middle station.' if direction<0 else 'outer pin projects from same beam face as the other outer pin; p25/main2 joins second Black32018.'),
            'canonical_part':'32556a','canonical_color_id':'71','functional_type':'LONG_NON_FRICTION_PIN'})
    return rows


def build(source_root,official):
    if FILE.exists():return current(FILE)
    qa=w.read(w.QA);recon=w.read(w.RECON);old=w.read(FOLDER/'before-decisions.json')
    model=next(m for m in qa['models'] if m['set']=='7692');source=source_root/model['source_file']
    if w.sha(source)!=model['source_sha256']:raise ValueError('protected LXF changed')
    native=lego_prepare.read_lxf(source)[0];slots=validate_stations(native)
    cat=load_catalog(w.CSV,['7692']);inv=inventory_for('7692',*cat[:4])[0]
    budget=unique_budget('7692','32556','32556a','71',sorted(s['source_part'] for s in slots),recon,inv,'32556')
    if any(set(a['source_parts'])&set(budget['source_parts']) or (a['set']=='7692' and a['canonical_part']=='32556a') for a in r.materialized_allocations(old)):
        raise ValueError('pin inventory already consumed by composite')
    known={p:a for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p,a in row['assignments'].items() if a['canonical_part']=='32556a'}
    if set(known)!= {'7697:part:1','7697:part:74'}:raise ValueError('prior known subset changed')
    if 'identity:0195' in w.read(w.OUT/'review-overrides.v1.json')['part_decisions']:raise ValueError('human answer cannot change')
    assignments={s['source_part']:{'canonical_part':'32556a','canonical_color_id':'71','inventory_proof':budget,
        'relationship':'MODERN_MOLD_SAME_FUNCTIONAL_LOGICAL_PART','instruction_context':s['instruction_context'],
        'connection_context':str(s),'required_appearance_correction':'BLOCKING_LATER: single-slot historical mold, final seating, fit/pose and appearance remain unapproved. Preserve native Parts and existing Black2780/6558 allocations; no friction/non-friction alias.'} for s in slots}
    files=[source,w.OUT/'ribbed-hose-pass/references/7692.pdf']+[FOLDER/f'7692-p{p}.png' for p in [4,24,25]]
    for name in ['32556a.dat','32556b.dat','3673.dat','6558.dat','32018.dat','3700.dat']:files.append(official/'parts'/name)
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest:raise ValueError('protected inventory changed')
        files.append(p)
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'station_measurements':slots,
        'instruction_correspondence_extensions':[{'id':'PIN_STATIONS:identity:0195','case_id':'identity:0195','rule':'7692_P24_ALTERNATING_LONG_NON_FRICTION_STATIONS','assignments':assignments}],
        'supersedes':'Earlier p4 rover identification was wrong: p4 has three short3673, while p24/main1 explicitly shows the three long32556a and an alternating-face 1:1 template. Original negative journal remains historical.',
        'reference_provenance':{'url':'https://www.lego.com/en-us/service/building-instructions/7692','authority':'existing official LEGO PDF exact bytes, printed p24 1:1 station diagram; frozen expanded inventory; pinned roots identify pin lengths/function, not final fitted pose'},
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();build(args.source_root,args.official)
