#!/usr/bin/env python3
"""Three bounded two-slot30542 installations with one shared digital holder."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER=w.OUT/'remaining-closure-pass'
FILE=FOLDER/'grabber-pair-evidence.json'
# sid: socket, holder, two (finger triple, ball, finger joint, ball joint), socket joint
PAIRS={'7314':[(76,198,[(194,195,196,197,149,150),(199,200,201,202,152,151)],73)],
       '7316':[(328,329,[(331,332,333,330,48,46),(335,336,337,334,49,47)],45),
               (363,364,[(366,367,368,365,65,63),(369,370,371,372,66,64)],62)]}


def validate_native(native,sid):
    parts={int(p['id'].split(':')[1]):p for p in native['parts']}
    joints={int(j['id'].split(':')[1]):j for j in native['mechanical_candidates']}
    colour='26' if sid=='7314' else '106';out=[]
    def part(n,design,material):
        if (parts[n]['design_id'],parts[n]['materials_raw'].split(',')[0])!=(design,material):
            raise ValueError('grabber physical contributor changed')
    def joint(n,members,motion):
        j=joints[n]
        if set(j['members'])!={f'part:{p}' for p in members} or j['motion']!=motion or math.dist(*j['connection_points_source'])>.00002:
            raise ValueError('grabber explicit joint changed')
        return j
    for i,(socket,holder,fingers,socket_joint) in enumerate(PAIRS[sid]):
        part(socket,'30396','21' if sid=='7314' else '26');part(holder,'6571',colour)
        slots=[];connections=[joint(socket_joint,[socket,holder],'ball')]
        for slot,(a,b,c,ball,jfinger,jball) in enumerate(fingers):
            for n,design in [(a,'32015'),(b,'32062'),(c,'32015'),(ball,'6628')]:part(n,design,colour)
            rigid=next(z for z in native['rigids'] if f'part:{a}' in z['members'])
            if set(rigid['members'])!={f'part:{p}' for p in [a,b,c]}:raise ValueError('complete finger rigid changed')
            connections.extend([joint(jfinger,[a,b,c,ball],'hinge'),joint(jball,[ball,holder],'ball')])
            slots.append({'slot_id':f'{sid}:30542:pair{i}:finger{slot}',
                          'source_parts':[f'{sid}:part:{p}' for p in [a,b,c,ball]],
                          'native_signatures':[parts[p] for p in [a,b,c,ball]]})
        out.append({'id':f'{sid}:30542:pair{i}','individual_slots':slots,
                    'shared_interface_source_parts':[f'{sid}:part:{holder}'],
                    'socket_source_part':f'{sid}:part:{socket}', 'connections':connections})
    expected={int(p.split(':')[-1]) for z in out for p in z['shared_interface_source_parts']+[p for s in z['individual_slots'] for p in s['source_parts']]}
    actual={n for n,p in parts.items() if p['design_id'] in ['32015','6571','6628']}
    if not actual<=expected:raise ValueError('unallocated grabber family contributor')
    return out


def validate_allocations(evidence):
    """Keep ordinary one-slot contract; accept only these exact paired installations."""
    rows=[a for a in evidence.get('composite_allocations',[]) if a.get('paired_factory_interface')]
    for a in rows:
        if a['set'] not in PAIRS:raise ValueError('unknown paired factory set')
        expected={f'{sid}:30542:pair{i}':({f'{sid}:part:{x}' for finger in fingers for x in finger[:4]},f'{sid}:part:{holder}')
                  for sid,configs in PAIRS.items() for i,(socket,holder,fingers,j) in enumerate(configs)}
        if a['id'] not in expected:raise ValueError('unknown paired factory allocation')
        individual,holder=expected[a['id']];slots=a['individual_slots'];shared=a['shared_interface_source_parts']
        flattened=[p for s in slots for p in s['source_parts']]
        if (a['canonical_part']!='30542' or a['canonical_color_id']!=('0' if a['set']=='7314' else '25')
            or a['canonical_quantity']!=2 or a['official_quantity']!=2 or a['source_quantity']!=9
            or len(slots)!=2 or len({s['slot_id'] for s in slots})!=2
            or len(flattened)!=8 or len(set(flattened))!=8 or set(flattened)!=individual
            or shared!=[holder] or set(a['source_parts'])!=individual|{holder} or len(a['source_parts'])!=9
            or a['scope_status']!='OWNED_BY_TARGET' or not a['production_target']
            or a['production_authorized'] is not False or not a.get('verified_native_signature')
            or not a.get('instruction_context') or not a.get('connection_context')):
            raise ValueError('paired factory interface must retain two slots and one disjoint shared holder')
    if rows and {a['id'] for a in rows}!={'7314:30542:pair0','7316:30542:pair0','7316:30542:pair1'}:
        raise ValueError('complete three-pair inventory allocation required')
    return {a['id'] for a in rows}


def build(source_root):
    if FILE.exists():return current(FILE)
    old=w.read(FOLDER/'before-decisions.json');qa=w.read(w.QA);data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    raw={p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners=reduce.effective_part_targets(raw,data,human,w.read(FOLDER/'before-queue-reduction.json')['auto_assembly_resolutions'],old)
    cat=load_catalog(w.CSV,list(PAIRS));allocations=[];assignments={};files=[];gates=[]
    consumed={p for a in r.materialized_allocations(old) for p in a['source_parts']}
    for sid in PAIRS:
        model=next(m for m in qa['models'] if m['set']==sid);path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('protected source changed')
        native=lego_prepare.read_lxf(path)[0];signatures=validate_native(native,sid);files.append(path)
        colour='0' if sid=='7314' else '25';inv=inventory_for(sid,*cat[:4])[0]
        if [p for p in inv if p['part_num']=='30542']!=[{'part_num':'30542','color_id':colour,'quantity':len(signatures)*2,'figure':None}]:raise ValueError('paired inventory changed')
        if any(p['part_num'] in ['6571','6628'] for p in inv):raise ValueError('digital interfaces cannot consume separate official inventory')
        for sig in signatures:
            ids=[p for s in sig['individual_slots'] for p in s['source_parts']]+sig['shared_interface_source_parts']
            if consumed&set(ids) or len({owners[p] for p in ids})!=1 or not owners[ids[0]]:raise ValueError('unconsumed same-owner pair required')
            context=f'{sid} official printed '+('p9/main12' if sid=='7314' else 'p29/main16 repeated twice')+'/sub1: two30542 halves mate at clasp/pivot; sub2 rubber band surrounds the pair; sub3 installs complete pair in30396 socket. Catalog front/rear photos show integral pivot pin and complementary half-ball/clasp. Source socket is independently preserved.'
            correction='BLOCKING_LATER: production30542 pair mesh, exact half-ball/hinge connector frames, transform, final fit/pose, rubber-band path and appearance OPEN. Source6571 common sphere is allocated once to the two-slot pair; it is not an additional inventory element or duplicated in individual slots.'
            a={'id':sig['id'],'set':sid,'family':'30542-paired-grabber','rule':'OFFICIAL_TWO_HALF_GRABBER_INTERFACE',
               'paired_factory_interface':True,'individual_slots':sig['individual_slots'],'shared_interface_source_parts':sig['shared_interface_source_parts'],
               'source_parts':ids,'source_quantity':9,'canonical_part':'30542','canonical_color_id':colour,'canonical_quantity':2,'official_quantity':2,
               'scope_status':'OWNED_BY_TARGET','production_target':owners[ids[0]],'instruction_context':context,'connection_context':str(sig),
               'verified_native_signature':sig,'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','required_appearance_correction':correction,'production_authorized':False}
            allocations.append(a)
            for p in ids:assignments[p]={'allocation_id':a['id'],'canonical_part':'30542','canonical_color_id':colour,
                'relationship':a['relationship'],'instruction_context':context,'connection_context':a['connection_context'],'required_appearance_correction':correction}
        all_ids=[p for a in allocations if a['set']==sid for p in a['source_parts']]
        gates.append({'id':'PRODUCTION_GEOMETRY_MISSING_30542_'+sid,'set':sid,'canonical_part':'30542','source_parts':all_ids,
                      'classification':'BLOCKING_LATER','status':'OPEN','canonical_mesh_available':False,'fit_pose':'OPEN','appearance':'OPEN',
                      'required_evidence':'Exact30542 paired half-ball/pivot mesh and connector frames; certified replacement transform and fitted pose; band trajectory and appearance. Catalog images establish identity boundary, not mesh authority.','production_authorized':False})
    records=[]
    for row in data['part_cases']:
        found={p:a for p,a in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:raise ValueError('human decision cannot change')
            records.append({'id':'GRABBER_PAIR:'+row['id'],'case_id':row['id'],'rule':'OFFICIAL_TWO_HALF_GRABBER_INTERFACE','assignments':found})
    files += [FOLDER/'30542-bricklink.png',FOLDER/'30542-rebrickable.jpg',w.OUT/'part-identity-pass/references/7314/p-09.png',w.OUT/'ribbed-hose-pass/references/7316.pdf',w.OUT/'ribbed-hose-pass/references/7316-scan-29.png']
    files += [w.CSV/(name+'.csv.gz') for name in w.read(w.RECON)['input_sha256']]
    result={'schema':'t084-part-identity-evidence.v1','composite_allocations':allocations,'instruction_correspondence_extensions':records,'production_gates':gates,
            'production_authorized':False,'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
            'evidence_files':{str(p):w.sha(p) for p in files},'reference_provenance':[
                {'url':'https://img.bricklink.com/ItemImage/PL/30542.png','authority':'BrickLink catalog photo; physical element boundary only, not official production geometry'},
                {'url':'https://rebrickable.com/media/parts/photos/0/30542-0-a8d4b813-88f0-4a85-995f-409a6f482d7d.jpg','authority':'Rebrickable catalog reverse photo; molded clasp/pivot evidence only'},
                {'url':'https://www.lego.com/en-us/service/building-instructions/7314','authority':'retained official p9 render'},
                {'url':'https://www.lego.com/en-us/service/building-instructions/7316','authority':'retained exact official PDF, p29'}]}
    validate_allocations(result);w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True)
    build(ap.parse_args().source_root)
