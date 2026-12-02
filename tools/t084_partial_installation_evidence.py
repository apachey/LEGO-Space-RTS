#!/usr/bin/env python3
"""Partial cases: installed 7697 launcher and mirrored 7645 tall slopes."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, relative_rotation
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER=w.OUT/'partial-hose-pass'
FILE=FOLDER/'partial-installations-evidence.json'
LAUNCHER=[156,157,158,159,160,162,163,164]


def near(v,e,note):
    if len(v)!=len(e) or any(abs(a-b)>.00002 for a,b in zip(v,e)):raise ValueError(note)


def validate_launcher(native):
    parts={int(p['id'].split(':')[1]):p for p in native['parts']}
    if {n for n,p in parts.items() if p['design_id']=='6143'}!={156,157,158}:
        raise ValueError('complete cylinder family changed')
    offsets={156:(0,1.92,0),157:(0,.96,0),158:(0,0,0),159:(0,-.32,-.8),160:(.8,-.64,.8),
             161:(0,-.32,.8),162:(0,-1.6,.8),163:(.8,-1.6,-.8),164:(0,-1.6,-.8)}
    designs={156:'6143',157:'6143',158:'6143',159:'3023',160:'3021',161:'4150',162:'3004',163:'32000',164:'32000'}
    for n,off in offsets.items():
        if parts[n]['design_id']!=designs[n]:raise ValueError('factory proxy signature changed')
        near(local(parts[n],parts[158]),off,'factory proxy local frame changed')
    for n in [156,157]:near(sum(relative_rotation(parts[n],parts[158]),[]),[1,0,0,0,1,0,0,0,1],'cylinder stack axis changed')
    if parts[161]['materials_raw']!='119,0':raise ValueError('separate loaded ammo marker changed')
    joints={j['id']:j for j in native['mechanical_candidates']}
    records=[]
    for j,pin,residual in [(85,165,.010339), (86,166,0)]:
        entry=joints[f'joint:{j}']
        if set(entry['members']) != {f'part:{n}' for n in range(156,165)}|{f'part:{pin}'} or parts[pin]['design_id']!='2780':
            raise ValueError('explicit launcher pin attachment changed')
        for axis in entry['axes_source_candidate']:near(axis,(1,0,0),'side pin axis changed')
        near([math.dist(*entry['connection_points_source'])],[residual],'documented pin residual changed')
        records.append(entry)
    near([math.dist(*[j['connection_points_source'][1] for j in records])],[.8],'one-stud pin pitch changed')
    # Full proxy height is three brick courses plus a 1.6-native base:
    # 2.88+1.6 = 4.48 native / .96 = 4 2/3 bricks. No mesh/fit claim.
    return {'mount_joints':records,'tube_courses':3,'proxy_height_native':4.48,
        'catalog_height_bricks':4+2/3,'side_pin_pitch_studs':1,
        'separate_loaded_ammunition_source_part':'7697:part:161',
        'fit_note':'joint85 has retained ~0.103mm residual; final connector datum/seating/mesh OPEN.'}


def converted_placement(rows,n,filename):
    p=next(p for p in rows if p['ref']==str(n));t=p['rows'][0].split()
    if len(p['rows'])!=1 or t[14]!=filename:raise ValueError('pinned converted source root changed')
    return [float(x) for x in t[2:5]],[[float(t[5+3*i+j]) for j in range(3)] for i in range(3)]


def validate_slopes(native,converted):
    rows={int(p['id'].split(':')[1]):p for p in native['parts']}
    if {n for n,p in rows.items() if p['design_id']=='30499'}!={124,131} or any(rows[n]['materials_raw']!='1' for n in [124,131]):
        raise ValueError('complete White tall slope family changed')
    near(local(rows[131],rows[124]),(.8,0,-.8),'mirrored slope installation changed')
    near(sum(relative_rotation(rows[131],rows[124]),[]),[-1,0,0,0,1,0,0,0,-1],'opposed slope facing changed')
    po,pm=converted_placement(converted,119,'3709b.dat');measure=[]
    if rows[119]['design_id']!='3709' or rows[119]['materials_raw']!='1':raise ValueError('upper stud bridge changed')
    for n in [124,131]:
        so,sm=converted_placement(converted,n,'3684a.dat');contacts=[]
        for stud in [(-10,0,0),(10,0,0)]:
            world=[so[i]+sum(sm[i][j]*stud[j] for j in range(3)) for i in range(3)]
            v=[sum(pm[j][i]*(world[j]-po[j]) for j in range(3)) for i in range(3)]
            # Four distinct two-stud slope tops below the standard 2x4 plate
            # underside, eight LDU below its upper face. Never nearest-part inference.
            if abs(v[1]-8)>.001 or min(abs(v[0]-x) for x in [-30,-10,10,30])>.001 or abs(abs(v[2])-10)>.001:
                raise ValueError('slope studs do not seat on documented 2x4 bridge underside')
            contacts.append(v)
        measure.append({'source_part':f'7645:part:{n}','bridge':'7645:part:119','top_stud_centres_in_bridge_ldu':contacts})
    if len({tuple(round(x,2) for x in v) for m in measure for v in m['top_stud_centres_in_bridge_ldu']})!=4:
        raise ValueError('duplicate slope installation slot')
    return measure


def build(source_root,official):
    if FILE.exists():return current(FILE)
    old=w.read(FOLDER/'before-decisions.json');data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    qa=w.read(w.QA);recon=w.read(w.RECON);cat=load_catalog(w.CSV,['7697','7645'])
    models={m['set']:m for m in qa['models']};sources={sid:source_root/models[sid]['source_file'] for sid in ['7697','7645']}
    for sid,p in sources.items():
        if w.sha(p)!=models[sid]['source_sha256']:raise ValueError('protected native source changed')
    native={sid:lego_prepare.read_lxf(p)[0] for sid,p in sources.items()}
    launcher=validate_launcher(native['7697']);converted=w.read(Path(models['7645']['provenance_file']));slopes=validate_slopes(native['7645'],converted)
    for sid,canonical,colour,qty in [('7697','53990','0',1),('7645','3684b','15',2)]:
        inv=inventory_for(sid,*cat[:4])[0]
        if [p for p in inv if (p['part_num']==canonical if canonical=='53990' else p['part_num'].startswith('3684'))] != [{'part_num':canonical,'color_id':colour,'quantity':qty,'figure':None}]:
            raise ValueError('full official family inventory budget changed')
        if any(a['set']==sid and a['canonical_part']==canonical for a in r.materialized_allocations(old)):raise ValueError('competing inventory allocation')
        if any(p.startswith(sid+':') and r.canonical_for(row,p)==canonical for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(f,[]) for p in row['source_parts']):raise ValueError('inventory already consumed')
    raw={p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(raw,data,human,w.read(FOLDER/'before-queue-reduction.json')['auto_assembly_resolutions'],old)
    ids=[f'7697:part:{n}' for n in LAUNCHER]
    if {owners[p] for p in ids}!={'unit.astronauts.mt51_claw_tank'}:raise ValueError('launcher accepted ownership changed')
    consumed={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    consumed|={p for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(f,[]) for p in row['source_parts']}
    consumed|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(f,[]) for p in row['assignments']}
    if consumed&set(ids+['7645:part:124','7645:part:131']):raise ValueError('source contributor already used')
    step='7697 printed p56 main15/substep4 installs unique Black53990 on 32523/connector bracket; p57 installs bracket on tank; p61 main18 loads six separate53993 discs.'
    correction='PRODUCTION_GEOMETRY_MISSING_53990: preserve eight source proxy Parts. Exact shell/connector datum, final pin seating and appearance remain OPEN/BLOCKING_LATER. Separate loaded source161 is ammunition, not launcher inventory.'
    a={'id':'7697:installed53990:0','set':'7697','family':'disc-launcher','rule':'7697_INSTALLED_53990_FACTORY_PROXY',
       'source_parts':ids,'source_quantity':8,'canonical_part':'53990','canonical_color_id':'0','canonical_quantity':1,
       'official_quantity':1,'scope_status':'OWNED_BY_TARGET','production_target':next(iter({owners[p] for p in ids})),
       'instruction_context':step,'connection_context':'LXF joints85/86 connect side pins165/166 to the complete launcher rigid; joints87/88 connect pins to accepted bracket. Two parallel X-axis pin stations at one-stud pitch; p56/sub3–4 same mounting interface. Three 2x2 round brick courses + base produce catalog4 2/3-brick height.',
       'verified_native_signature':launcher,'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','required_appearance_correction':correction,'production_authorized':False}
    assignments={p:{'allocation_id':a['id'],'canonical_part':'53990','canonical_color_id':'0','relationship':a['relationship'],
        'instruction_context':step,'connection_context':a['connection_context'],'required_appearance_correction':correction} for p in ids}
    slopeids=[m['source_part'] for m in slopes];budget={'set':'7645','canonical_part':'3684b','canonical_color_id':'15','official_quantity':2,'source_parts':slopeids}
    for measure in slopes:
        p=measure['source_part']
        if owners[p]!='unit.astronauts.mobile_mining_platform':raise ValueError('slope ownership changed')
        assignments[p]={'canonical_part':'3684b','canonical_color_id':'15','relationship':'INSTRUCTION_CONFIRMED_MOLD_CORRESPONDENCE',
            'inventory_proof':budget,'instruction_context':'7645 book1 printed p61 main7 installs 2x White75-degree2x2x3 slopes around one YellowTechnic tower; p65 main11 adds paired upright liftarms; p62/main8 upper plate already bridges the two slope tops.',
            'connection_context':'Mirrored source124/131 with four distinct top studs seated at exact standard underside grid of White3709 bridge119; pinned30499→3684a converter preserves tall-slope footprint/height, inventory identifies smooth3684b. '+str(measure),
            'required_appearance_correction':'BLOCKING_LATER: smooth3684b molded shell/top-stud variant versus source3684a hollow-stud geometry, lower seating/final fit and appearance not certified; preserve native Parts.'}
    progress=[]
    for row in data['part_cases']:
        found={p:v for p,v in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:raise ValueError('human answer cannot change')
            progress.append({'id':'PARTIAL_INSTALLATION:'+row['id'],'case_id':row['id'],'rule':'INSTRUCTION_BOUND_PARTIAL_CORRESPONDENCE','assignments':found})
    files=list(sources.values())+[Path(models['7645']['provenance_file']),w.OUT/'track-aero-pass/references/7697.pdf',
        w.OUT/'track-aero-pass/references/7697-page56.png',w.OUT/'track-aero-pass/references/7697-page57.png',w.OUT/'track-aero-pass/references/7697-page61.png',
        w.OUT/'ownership-instruction-pass/references/7645-book1.pdf',w.OUT/'ownership-instruction-pass/references/7645-b1/p-61.png',
        w.OUT/'ownership-instruction-pass/references/7645-b1/p-62.png',w.OUT/'ownership-instruction-pass/references/7645-b1/p-65.png',official/'parts/3684a.dat',official/'parts/3709b.dat']
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest:raise ValueError('protected inventory changed')
        files.append(p)
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':[a],
        'instruction_correspondence_extensions':progress,
        'production_gates':[{'id':'PRODUCTION_GEOMETRY_MISSING_53990','classification':'BLOCKING_LATER','status':'OPEN','set':'7697','canonical_part':'53990',
            'source_parts':ids,'identity_correspondence':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','canonical_mesh_available':False,'fit_pose':'OPEN','appearance':'OPEN',
            'required_evidence':'Verified canonical53990 shell and connector datum, final seating and appearance. Loaded ammo161 remains a distinct allocation question.','production_authorized':False}],
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-queue-reduction.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();build(args.source_root,args.official)
