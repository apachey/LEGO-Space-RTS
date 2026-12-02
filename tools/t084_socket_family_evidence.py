#!/usr/bin/env python3
"""Seven7699 sockets: six suspension ball joints and one cannon ball joint.

Correspondence does not approve replacement transform: native angled socket
and round32174 have different shell/socket datums and require later fit work.
"""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_family_evidence import local
from t084_partial_installation_evidence import near,converted_placement
from t084_part_identity_evidence import current,unique_budget
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'joiner-allocation-pass';FILE=FOLDER/'7699-socket-evidence.json'
PAIRS=[(409,406),(422,421),(487,495),(507,517),(530,539),(545,554)]


def validate_sockets(native,converted):
    parts={int(p['id'].split(':')[1]):p for p in native['parts']}
    if {n for n,p in parts.items() if p['design_id']=='60176'}!={197}|{a for a,b in PAIRS}:
        raise ValueError('complete socket family changed')
    if {n for n,p in parts.items() if p['design_id']=='32476'}!={b for a,b in PAIRS}:
        raise ValueError('complete suspension ball family changed')
    rows=[]
    for a,b in PAIRS:
        if parts[a]['materials_raw']!='26' or parts[b]['materials_raw']!='26':raise ValueError('Black suspension joint changed')
        # Native32476 sphere datum is established by the pinned converter:
        # ball at root(0,0,0), source local(5.04,2.8,0). No nearest-part search.
        if math.dist(local(parts[a],parts[b]),(5.04,2.8,0))>.0001:
            raise ValueError('native suspension ball centre changed')
        so,sm=converted_placement(converted,a,'60176.dat');bo,bm=converted_placement(converted,b,'32476.dat')
        frame=[sum(sm[j][i]*(bo[j]-so[j]) for j in range(3)) for i in range(3)]
        # Existing converter rounding residual <=.003LDU. This is a measured
        # diagnostic source seating, not an exact replacement tolerance.
        if math.dist(frame,(0,0,-26))>.003:raise ValueError('pinned suspension ball/socket seating changed')
        rows.append({'socket':f'7699:part:{a}','ball_limb':f'7699:part:{b}','native_ball_local':local(parts[a],parts[b]),
            'pinned_ball_in_socket_ldu':frame,'instruction_context':'7699 book2 printed p20/sub8 (4x), p23/sub8 (2x): Black32174 clips onto Black32476 ball, and its cross-axle bore holds vertical suspension axle.'})
    if (parts[197]['materials_raw'],parts[198]['design_id'])!=('26','50923'):raise ValueError('cannon socket/ball construction changed')
    near(local(parts[197],parts[198]),(0,0,0),'native cannon ball centre changed')
    q=next(j for j in native['mechanical_candidates'] if j['id']=='joint:72')
    if q['motion']!='ball' or set(q['members'])!={f'part:{n}' for n in range(194,209)}:
        raise ValueError('explicit cannon ball joint changed')
    if math.dist(*q['connection_points_source'])>.00002:raise ValueError('cannon ball residual changed')
    rows.append({'socket':'7699:part:197','ball_limb':'7699:part:198','explicit_joint':q,
        'native_ball_local':local(parts[197],parts[198]),'instruction_context':'7699 book1 printed p42 main14/sub2 Black32174 under54271 cannon; installation onto50923 ball shown on page. Native joint72 confirms the same ball-mounted cannon assembly.'})
    return rows


def build(source_root,official):
    if FILE.exists():return current(FILE)
    qa=w.read(w.QA);recon=w.read(w.RECON);old=w.read(FOLDER/'after-arms-decisions.json');cat=load_catalog(w.CSV,['7699'])
    model=next(m for m in qa['models'] if m['set']=='7699');source=source_root/model['source_file']
    if w.sha(source)!=model['source_sha256']:raise ValueError('protected native source changed')
    native=lego_prepare.read_lxf(source)[0];cp=Path(model['provenance_file']);slots=validate_sockets(native,w.read(cp))
    ids=sorted(s['socket'] for s in slots);budget=unique_budget('7699','60176','32174','0',ids,recon,inventory_for('7699',*cat[:4])[0],'32174')
    consumed={p for f in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(f,[]) for p in row['source_parts']}
    consumed|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(f,[]) for p in row['assignments']}
    consumed|={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    if consumed&set(ids):raise ValueError('socket source already allocated')
    if 'identity:0161' in w.read(w.OUT/'review-overrides.v1.json')['part_decisions']:raise ValueError('human decision cannot change')
    files=[source,cp,w.OUT/'automated-resolution/7699-book1.pdf',w.OUT/'automated-resolution/7699-book2.pdf']
    files += [FOLDER/f'7699-b{b}-p{p}.png' for b,p in [(1,42),(2,20),(2,23)]]
    for name in ['60176.dat','32174.dat','32476.dat','50923.dat','s/60176s01.dat','s/60176s02.dat','s/32174s01.dat']:
        files.append(official/'parts'/name)
    for name,digest in recon['input_sha256'].items():
        p=w.CSV/(name+'.csv.gz')
        if w.sha(p)!=digest:raise ValueError('protected inventory changed')
        files.append(p)
    assignments={s['socket']:{'canonical_part':'32174','canonical_color_id':'0','inventory_proof':budget,
        'relationship':'INSTALLATION_BOUND_SINGLE_PART_SUBSTITUTE','instruction_context':s['instruction_context'],
        'connection_context':str(s),
        'required_appearance_correction':'BLOCKING_LATER: native60176 angled socket is not32174 round shell. Socket/shell datum, cross-axle seating, fitted suspension/cannon pose and appearance need verification; do not reuse the source replacement transform unchanged. Retain source Part.'} for s in slots}
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'socket_measurements':slots,
        'instruction_correspondence_extensions':[{'id':'7699_SOCKETS:identity:0161','case_id':'identity:0161','rule':'SEVEN_INSTALLED_7699_BALL_SOCKET_SLOTS','assignments':assignments}],
        'reference_provenance':{'url':'https://www.lego.com/en-us/service/building-instructions/7699','authority':'existing official LEGO PDFs, exact hashes; pinned LDraw supplies diagnostic source connector evidence, not replacement fit approval'},
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'after-arms-decisions.json',FOLDER/'after-arms-queue.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args();build(args.source_root,args.official)
