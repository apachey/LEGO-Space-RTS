#!/usr/bin/env python3
"""Six installed 7645 visor proxies: identity only, canonical mesh still absent."""
from pathlib import Path
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_family_evidence import local, relative_rotation, checked_allocations
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'correspondence-gates-pass'
FILE = FOLDER / '57702-correspondence-evidence.json'
# Explicit installation slots; no neighbour search or global part alias.
GROUPS = [(262,263,261,264,265,266), (278,273,279,267,272,266),
          (312,276,313,274,275,266), (295,285,296,286,287,288),
          (298,291,299,289,290,288), (314,294,315,292,293,288)]
RULE = '7645_SIX_INSTALLED_VISOR_COMPOSITES'
STEP = '7645 book1 printed p69 main15: substep1 three 6553 on one 57585; substep2 three bushes; substep3 three White57702, repeated 2x; both heads installed on front axle assembly.'


def near(actual, expected, tolerance, message):
    if len(actual) != len(expected) or any(abs(a-b) > tolerance for a,b in zip(actual,expected)):
        raise ValueError(message)


def placement(provenance, number, design):
    entry = provenance[str(number)]
    if entry['designID'] != design or len(entry['rows']) != 1:
        raise ValueError('source-ref geometry provenance changed')
    fields = entry['rows'][0].split()
    if fields[0] != '1' or fields[14] != design+'.dat':
        raise ValueError('documented connector root changed')
    return [float(x) for x in fields[2:5]], [[float(fields[5+3*i+j]) for j in range(3)] for i in range(3)]


def validate_installations(parts, converted):
    rows = {int(p['id'].split(':')[1]):p for p in parts}
    provenance = {p['ref']:p for p in converted}
    expected = {'4697':{g[0] for g in GROUPS}, '41677':{g[1] for g in GROUPS},
                '92208':{g[2] for g in GROUPS}, '57702':set()}
    for design, ids in expected.items():
        actual = {n for n,p in rows.items() if p['design_id']==design and p['materials_raw']=='1'}
        if actual != ids:
            raise ValueError('complete White family changed: '+design)
    if rows[622]['design_id'] != '4697' or rows[622]['materials_raw'] != '194':
        raise ValueError('independent grey T connector changed')
    measurements = []
    hub_slots = {266:set(),288:set()}
    for t,beam,helmet,post,bush,hub in GROUPS:
        for n,design,material in [(t,'4697','1'),(beam,'41677','1'),(helmet,'92208','1'),
                                   (post,'6553','26'),(bush,'32123','194'),(hub,'57585','194')]:
            if (rows[n]['design_id'],rows[n]['materials_raw']) != (design,material):
                raise ValueError('documented installation member changed')
        for n,offset,rotation in [(beam,(0,0,-.158165),((0,-1,0),(1,0,0),(0,0,1))),
                                  (helmet,(0,0,-.558162),((-1,0,0),(0,0,-1),(0,-1,0)))]:
            near(local(rows[n],rows[t]),offset,.00002,'three-member rigid signature changed')
            near(sum(relative_rotation(rows[n],rows[t]),[]),sum((list(x) for x in rotation),[]),
                 .00002,'three-member shell orientation changed')
        near(local(rows[post],rows[t]),(0,.8,-.478165 if t==295 else -.558165),
             .00002,'source axle attachment position changed')
        near([relative_rotation(rows[post],rows[t])[i][2] for i in range(3)],(0,0,-1),
             .00002,'source axle attachment direction changed')
        near(local(rows[bush],rows[t])[:2],(0,.8),.00002,'bush is off its documented axle line')
        if abs(abs(relative_rotation(rows[bush],rows[t])[2][2])-1) > .00002:
            raise ValueError('bush bore axis changed')
        # Pinned 41677 has axle bores at (0,0,0)/(0,0,20), axis +Y.
        # Pinned 6553 shaft is +Y from 20 to 50 LDU; its hub bore is X.
        bo,bm = placement(provenance,beam,'41677'); po,pm = placement(provenance,post,'6553')
        hole = [bo[i]+20*bm[i][2] for i in range(3)]
        delta = [hole[i]-po[i] for i in range(3)]
        in_post = [sum(pm[j][i]*delta[j] for j in range(3)) for i in range(3)]
        near([in_post[0],in_post[2]],(0,0),.001,'proxy bore is off its documented axle')
        near([in_post[1]],(47 if t==295 else 45,),.001,'proxy insertion station changed')
        bore_dot = sum(bm[i][1]*pm[i][1] for i in range(3))
        near([bore_dot],(1,),.00001,'proxy bore and axle are not parallel')
        ho,hm = placement(provenance,hub,'57585')
        hd = [po[i]-ho[i] for i in range(3)]
        hub_local = [sum(hm[j][i]*hd[j] for j in range(3)) for i in range(3)]
        bore_axis = [sum(hm[j][i]*pm[j][0] for j in range(3)) for i in range(3)]
        # 57585 has three distinct radial axles, 120 degrees apart. Its
        # official LDraw diagonal centres round sqrt(3)*10 to 17.32 LDU.
        slots = [(0,0,20),(-17.32,0,-10),(17.32,0,-10)]
        hits = [i for i,s in enumerate(slots) if math.dist(hub_local,s)<.02]
        if len(hits)!=1 or hits[0] in hub_slots[hub]:
            raise ValueError('hub slot is missing, duplicated or displaced')
        slot = hits[0]; hub_slots[hub].add(slot)
        slot_axis = [slots[slot][i]/20 for i in range(3)]
        if abs(sum(bore_axis[i]*slot_axis[i] for i in range(3))) < .9999:
            raise ValueError('post hub bore is not on the assigned radial axle')
        # Connector frame origin below is the source proxy bore centre,
        # never an assertion about the absent canonical 57702 mesh origin.
        measurements.append({'source_parts':[f'7645:part:{i}' for i in (t,beam,helmet)],
            'hub':f'7645:part:{hub}','hub_slot':slot,'post':f'7645:part:{post}',
            'bush':f'7645:part:{bush}','proxy_bore_world_ldraw':hole,
            'shaft_axis_world_ldraw':[pm[i][1] for i in range(3)],
            'shell_normal_world_native':[rows[t]['matrix'][i][0] for i in range(3)],
            'proxy_bore_in_post_ldu':in_post,'bore_axis_dot':bore_dot,
            'hub_post_centre_ldu':hub_local,
            'fit_note':'Source295 sits 2 LDU farther along its axle than the other five; preserved. Identity uses the same distinct shaft, not an exact seating/fit claim.'})
    if any(slots!={0,1,2} for slots in hub_slots.values()):
        raise ValueError('each head must cover its three distinct axles exactly')
    return measurements


def validate_budget(inventory, old, selected):
    options = [p for p in inventory if p['part_num']=='57702']
    if options != [{'part_num':'57702','color_id':'15','quantity':6,'figure':None}]:
        raise ValueError('six White visor inventory slots changed')
    if any(a['set']=='7645' and a['canonical_part']=='57702' for a in r.materialized_allocations(old)):
        raise ValueError('visor inventory already consumed')
    if any(p.startswith('7645:') and a['canonical_part']=='57702'
           for field in ['instruction_part_correspondences','instruction_correspondence_extensions']
           for row in old.get(field,[]) for p,a in row['assignments'].items()):
        raise ValueError('visor inventory already assigned to another installation')
    if any(p.startswith('7645:') and r.canonical_for(row,p)=='57702'
           for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences']
           for row in old.get(field,[]) for p in row['source_parts']):
        raise ValueError('visor inventory already resolved elsewhere')
    assigned = {p for a in r.materialized_allocations(old) for p in a['source_parts']}
    assigned |= {p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences']
                 for row in old.get(field,[]) for p in row['source_parts']}
    assigned |= {p for field in ['instruction_part_correspondences','instruction_correspondence_extensions']
                 for row in old.get(field,[]) for p,a in row['assignments'].items()
                 if p in selected or (p.startswith('7645:') and a['canonical_part']=='57702')}
    if selected & assigned:
        raise ValueError('contributors already allocated')


def build(source_root, official):
    if FILE.exists():
        return current(FILE)
    qa, recon = w.read(w.QA), w.read(w.RECON)
    data, human = w.read(w.OUT/'review-data.json'), w.read(w.OUT/'review-overrides.v1.json')
    old = w.read(FOLDER/'before-decisions.json')
    model = next(m for m in qa['models'] if m['set']=='7645')
    source = source_root/model['source_file']
    if w.sha(source)!=model['source_sha256']:
        raise ValueError('protected native source changed')
    measurements = validate_installations(lego_prepare.read_lxf(source)[0]['parts'],w.read(Path(model['provenance_file'])))
    cat = load_catalog(w.CSV,list(recon['models']))
    selected = {p for m in measurements for p in m['source_parts']}
    validate_budget(inventory_for('7645',*cat[:4])[0],old,selected)
    enriched = w.read(w.ENRICH)
    parts = {p['source_part']:p for m in enriched['models'].values() for p in m['parts']}
    owners = reduce.effective_part_targets(parts,data,human,
        w.read(FOLDER/'before-queue-reduction.json')['auto_assembly_resolutions'],old)
    allocations, assignments = [], {}
    correction = 'PRODUCTION_GEOMETRY_MISSING_57702: retain all three native Parts; canonical mesh/mesh origin absent. Exact seating, keyed shell rotation, fit, silhouette and appearance remain OPEN/BLOCKING_LATER; do not export replacement.'
    for measure in measurements:
        ids = measure['source_parts']; target = {owners[p] for p in ids}
        if len(target)!=1 or not next(iter(target)):
            raise ValueError('whole visor contributors require one existing target owner')
        aid = '7645:visor57702:'+ids[0].split(':')[-1]
        context = f"{measure['hub']} distinct radial slot {measure['hub_slot']} → {measure['post']} → {measure['bush']} → proxy beam bore. Coaxial bore checked against pinned source geometry; body signature fixes facing within the rotor plane. No canonical shell/origin/fit authority."
        allocation = {'id':aid,'set':'7645','family':'57702','rule':RULE,'source_parts':ids,
            'source_quantity':3,'canonical_part':'57702','canonical_color_id':'15','canonical_quantity':1,
            'official_quantity':1,'scope_status':'OWNED_BY_TARGET','production_target':next(iter(target)),
            'instruction_context':STEP,'connection_context':context,
            'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','verified_native_signature':measure,
            'required_appearance_correction':correction,'evidence':[STEP,'six exact inventory slots; no other use or prior allocation','8914 printed p9 main8 substeps1/2 confirms visor rim cross axle bore; catalog photos corroborate shell/rim polarity']}
        allocations.append(allocation)
        for pid in ids:
            assignments[pid]={'allocation_id':aid,'canonical_part':'57702','canonical_color_id':'15',
                'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','instruction_context':STEP,
                'connection_context':context,'required_appearance_correction':correction}
    checked_allocations(allocations,{('57702','15'):6})
    progress = []
    for row in data['part_cases']:
        matches = {p:a for p,a in assignments.items() if p in row['source_parts']}
        if matches:
            if row['id'] in human['part_decisions']:
                raise ValueError('immutable human answer')
            progress.append({'id':'VISOR57702:'+row['id'],'case_id':row['id'],'rule':RULE,'assignments':matches})
    if {p['case_id'] for p in progress}!={'identity:0173','identity:0186','identity:0190'}:
        raise ValueError('three dependent case memberships changed')
    refs = FOLDER/'references'
    files = [source,Path(model['provenance_file']),w.OUT/'automated-resolution/ldd-ldraw-mapping.xml',
        w.OUT/'ownership-instruction-pass/references/7645-book1.pdf',
        w.OUT/'mixed-panel-pass/references/high-resolution/7645-b1-p69.png',
        w.OUT/'mixed-panel-pass/continued-negative-diagnostics.json',refs/'provenance.json',
        refs/'8914.pdf',refs/'8914-detail-09.png',refs/'bricklink-57702-white.png',
        refs/'bricklink-57702-large.png',refs/'bricklink-57702.html',refs/'lego-8914.html']
    files += [official/'parts'/name for name in ['6553.dat','57585.dat','41677.dat','32123a.dat']]
    for name,digest in recon['input_sha256'].items():
        path = w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest: raise ValueError('pinned inventory changed')
        files.append(path)
    result = {'schema':'t084-visor-correspondence-evidence.v1','production_authorized':False,
        'composite_allocations':allocations,'instruction_correspondence_extensions':progress,
        'production_gates':[{'id':'PRODUCTION_GEOMETRY_MISSING_57702','classification':'BLOCKING_LATER',
            'status':'OPEN','set':'7645','canonical_part':'57702','source_parts':sorted(selected),
            'identity_correspondence':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','canonical_mesh_available':False,
            'canonical_connector_frame':'NOT_CERTIFIED','fit_pose':'OPEN','appearance':'OPEN',
            'required_evidence':'Verified canonical mesh and connector datum, then seating/keyed shell orientation/fit/appearance review; source attachment frame proves identity only.',
            'production_authorized':False}],
        'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',
            w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-queue-reduction.json']},
        'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result)
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root',type=Path,required=True)
    ap.add_argument('--official',type=Path,required=True)
    args=ap.parse_args(); build(args.source_root,args.official)
