#!/usr/bin/env python3
"""Bounded offline proof overlay for exactly nineteen T084 technical cases.

Historical reconciliation, ownership, manifests and production assets are read
only. Resolver/reducer/34-manifest cascade runs in an isolated derived snapshot.
No mesh generation, production authorization, network research or human review.
"""
from collections import Counter
from contextlib import redirect_stdout
import copy
import io
import json
import math
from pathlib import Path
import shutil
import sys

import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as resolver
import t084_reduce_review_queue as reducer
import t084_dependency_cluster_pass as graph
import t084_connection_frames as frames
from t084_family_evidence import local, position
from t084_reconcile_source import load_catalog, inventory_for

sys.path.insert(0, str(Path(__file__).resolve().parent/'Validation'))
from audit_t084_blocker_resolution import blocking, manifest_part_blockers, CLOSED

OUT = w.ROOT/'Artifacts/T084-Technical-Flex-Pass-2026-10-06'
HISTORY = w.OUT
OFFICIAL = Path('/private/tmp/t084-ldraw-official-2026-08/ldraw')
SOURCE = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
SNAPSHOT = OUT/'reconciliation-snapshot'
STATES = {'TECHNICAL_GEOMETRY_REQUIRED', 'FLEX_PATH_REQUIRED'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_native(a, b):
    """Only tolerate arithmetic round-off, never source/structure differences.

    Source XML bytes are independently SHA pinned. Re-evaluation of joint matrix
    products on the bundled Python differs from cached products by a few ULPs.
    1e-12 LDD units is far below any connector residual used in this analysis.
    """
    if isinstance(a, float) and isinstance(b, (float,int)):
        return abs(a-b)<1e-12
    if isinstance(a,dict) and isinstance(b,dict):
        return a.keys()==b.keys() and all(same_native(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(same_native(x,y) for x,y in zip(a,b))
    return type(a)==type(b) and a==b


def part(native, number):
    return next(p for p in native['parts'] if p['id'] == f'part:{number}')


def joint_summary(j):
    return {k:j[k] for k in ['id','endpoints_source_local','connection_points_source','axes_source_candidate']}


def frame_at(point, anchor):
    d = [point[i]-anchor['matrix'][i][3] for i in range(3)]
    return [sum(anchor['matrix'][j][i]*d[j] for j in range(3)) for i in range(3)]


def detached(native, design, numbers):
    require({p['id'] for p in native['parts'] if p['design_id']==design} == {f'part:{i}' for i in numbers},
            'complete native detached family changed')
    for num in numbers:
        p = part(native,num)
        groups = [g for g in native['rigids'] if p['id'] in g['members']]
        require(len(p['bones'])==1 and len(groups)==1 and groups[0]['members']==[p['id']]
                and not any(p['id'] in j['members'] for j in native['mechanical_candidates']),
                'a fitted/attached component cannot be called a surplus template')


def validate_installed_lime(native, evidence, inv):
    """Identity allocation witness; intentionally does not approve curved pose."""
    hoses = [a for a in resolver.materialized_allocations(evidence)
             if a['set']=='7692' and a['canonical_part']=='78c10']
    require({a['id'] for a in hoses}=={'7692:family:ribbed-hose:0','7692:family:ribbed-hose:1'},
            'both established physical runs required')
    require([i for i in inv if i['part_num'].startswith('78c')] ==
            [{'part_num':'78c10','color_id':'27','quantity':2,'figure':None}], 'competing hose inventory slot')
    specs = [(426,432,384,425,[456,429,433]), (434,435,431,396,[455,437,436])]
    records = []
    for index,(a,b,ca,cb,core) in enumerate(specs):
        allocation = next(h for h in hoses if h['id'].endswith(':'+str(index)))
        ids = [f'7692:part:{i}' for i in [a,b,*core]]
        require(allocation['source_parts']==ids and allocation['canonical_quantity']==1
                and allocation['canonical_color_id']=='27' and allocation['scope_status']=='OWNED_BY_TARGET',
                'installed run partition changed')
        measured = [local(part(native,end),part(native,host)) for end,host in [(a,ca),(b,cb)]]
        require(all(math.dist(v,r['end_origin_in_connector_frame'])<1e-7
                    for v,r in zip(measured,allocation['connection_endpoints'])), 'installed endpoint frame changed')
        require(all(part(native,n)['materials_raw'].split(',')[0]=='119' for n in [a,b,*core]), 'lime family changed')
        require(all(part(native,n)['design_id']=='72504' for n in [a,b]), 'endpoint sleeve identity changed')
        require(part(native,core[0])['design_id']=='55668' and len(part(native,core[0])['bones'])==17,
                'installed curved core missing')
        records.append({'allocation':allocation, 'remeasured_end_frames':measured,
                        'production_flex_pose':'OPEN — prior 8L digital core is an identity proxy for official10L; no path approved'})
    require(len({p for a in hoses for p in a['source_parts']})==10, 'shared installed contributors')
    require({p['id'] for p in native['parts'] if p['design_id']=='72504'}==
            {'part:426','part:432','part:434','part:435'}, 'additional installed hose endpoint use')
    detached(native,'71923',[458,459])
    return records


def validate_rotors(native, placements, official, evidence_files, inv):
    require({p['id'] for p in native['parts'] if p['design_id']=='87751'}=={'part:39','part:61','part:62'},
            'entire source rotor family required')
    require([(i['part_num'],i['color_id'],i['quantity']) for i in inv if i['part_num'] in {'2723','3736'}]
            == [('2723','0',1),('3736','15',2)], 'functional rotor inventory changed')
    by_ref = {int(p['ref']):p for p in placements}

    def placement(num):
        lines = [l for l in by_ref[num]['rows'] if l.startswith('1 ')]
        require(len(lines)==1, 'one whole canonical component placement required')
        return frames.reference(lines[0])

    def port(num, primitive):
        transform,name = placement(num)
        candidates = [p for p in frames.primitives(official,name,transform,evidence_files)
                      if p['primitive']==primitive]
        require(len(candidates)==1, 'unique typed connector required')
        return candidates[0]

    rows = []
    # IDs are independently bound to axle, wheel and joint topology, never Parts order.
    for rotor,axle,wheel,jid,wjid,canonical,colour,step in [
        (39,32,40,27,28,'2723','0','7694 printedp13/main14: one central Black2723 axle disc within the Orange rear wheel shell; axle/hub built in preceding steps'),
        (61,54,64,33,36,'3736','15','7694 printedpp14–15/main15/sub1–5,2x: White3736 hub in front wheel on3L axle, connected to the4L hose-sheathed angle strut; port A'),
        (62,46,63,34,35,'3736','15','7694 printedpp14–15/main15/sub1–5,2x: White3736 hub in mirrored front wheel on3L axle, connected to the4L hose-sheathed angle strut; port B')]:
        a,b,p = part(native,axle),part(native,wheel),part(native,rotor)
        host = next(g for g in native['rigids'] if a['id'] in g['members'])
        rjoint = next(j for j in native['mechanical_candidates'] if j['id']==f'joint:{jid}')
        wjoint = next(j for j in native['mechanical_candidates'] if j['id']==f'joint:{wjid}')
        require(set(rjoint['members'])==set(host['members'])|{p['id']}
                and set(wjoint['members'])==set(host['members'])|{b['id']}, 'independent wheel/rotor host topology changed')
        require(a['design_id']==('3706' if rotor==39 else '3705') and b['design_id']=='2515',
                'central6L versus paired3L wheel axles required')
        for j in [rjoint,wjoint]:
            require(math.dist(*j['connection_points_source'])<.00005, 'authored wheel connection detached')
            require(abs(sum(x*y for x,y in zip(*j['axes_source_candidate'])))>.99999, 'wheel connection axes disagree')
        rp,ap = port(rotor,'connhole.dat'),port(axle,'axlehol8.dat')
        axis_check = frames.coaxial(rp,ap)
        require(axis_check['axis_alignment']>.99999 and axis_check['radial_residual_ldu']<.002,
                'rotor not coaxial with its physical wheel axle')
        # Pinned2515b explicitly describes the axial hole along localZ (Pin Hole block).
        wm,wn = placement(wheel)
        require(wn=='2515b.dat', 'wheel inner support geometry changed')
        evidence_files[str(official/'parts'/wn)] = w.sha(official/'parts'/wn)
        wp = {'datum':[wm[i][3] for i in range(3)], 'axis':frames.unit([wm[i][2] for i in range(3)])}
        wheel_check = frames.coaxial(rp,wp)
        require(wheel_check['axis_alignment']>.99999 and wheel_check['radial_residual_ldu']<.002
                and abs(abs(wheel_check['axial_offset_ldu'])-10)<.002, 'rotor/wheel sleeve station changed')
        if rotor!=39:
            require(host['id']=='12' and {'part:57','part:58','part:59','part:60'} <=
                    {pid for j in native['mechanical_candidates'] if set(host['members'])<=set(j['members']) for pid in j['members']},
                    'paired hose-sleeved front wheel station absent')
        else:
            require(host['id']=='7' and Counter(part(native,int(i.split(':')[1]))['design_id'] for i in host['members'])==
                    Counter({'32014':4,'3708':2,'3706':1,'32123':2}), 'central drive/hub boundary changed')
        # Interface provenance: source connhole and target axle-hole are not an interchangeable mold claim.
        frames.primitives(official,canonical+'.dat',evidence_files=evidence_files)
        rows.append({'source_part':f'7694:part:{rotor}', 'axle':a['id'], 'wheel':b['id'],
                     'host_rigid':host['id'], 'rotor_joint':joint_summary(rjoint), 'wheel_joint':joint_summary(wjoint),
                     'source_rotor_port':rp, 'source_axle_port':ap, 'axle_registration':axis_check,
                     'wheel_registration':wheel_check, 'canonical_part':canonical, 'canonical_color_id':colour,
                     'instruction_context':step,
                     'functional_difference':'Digital propeller is a station proxy, not a friction/pin/axle interchange. Canonical axle-hole datum/fit, shell, target colour and appearance remain BLOCKING_LATER.'})
    return rows


def measured_flex(native, number):
    p = part(native,number)
    points = [position({'matrix':b['matrix']}) for b in p['bones']]
    require(len(points)>1 and all(math.dist(a,b)>1e-7 for a,b in zip(points,points[1:])), 'undeformed/degenerate path')
    bone_ids = {b['id'] for b in p['bones']}
    bone_rigids = {g['id'] for g in native['rigids'] if set(g.get('bone_refs',[])) & bone_ids}
    chain = [next(g for g in native['rigids'] if b['id'] in g.get('bone_refs',[])) for b in p['bones']]
    links = []
    for a,b in zip(chain,chain[1:]):
        if a['id']==b['id']:
            continue
        ids = {a['id'],b['id']}
        candidates = [j for j in native['mechanical_candidates'] if {e['rigidRef'] for e in j['endpoints_source_local']}==ids]
        links.append({'rigids':[a['id'],b['id']], 'authored_joint_ids':[j['id'] for j in candidates]})
    boundary = [j for j in native['mechanical_candidates']
                if len({e['rigidRef'] for e in j['endpoints_source_local']} & bone_rigids)==1]
    # Joint membership can contain the full machine rigid. Bone refs, not proximity,
    # identify where the flexible chain actually crosses its source boundary.
    return {'source_part':p['id'], 'design':p['design_id'], 'bones':len(points),
            'bone_polyline_studs':sum(math.dist(a,b) for a,b in zip(points,points[1:]))/.8,
            'end_chord_studs':math.dist(points[0],points[-1])/.8,
            'source_path':points, 'first_frame':p['bones'][0]['matrix'], 'last_frame':p['bones'][-1]['matrix'],
            'source_boundary_joint_candidates':[joint_summary(j) for j in boundary],
            'bone_chain_topology':links,
            'terminal_rigids':[chain[0],chain[-1]],
            'terminal_seat_canonical_verified':False,
            'boundary_host_members':[{ 'joint':j['id'], 'members':j['members']} for j in boundary],
            'official_length_studs':12, 'profile':'758c01 tabbed DarkGray ends' if native.get('set')=='7312' else '758c03 tabbed Black ends',
            'closure':False, 'production_pose_approved':False}


def build():
    require(w.OUT==HISTORY, 'must start against immutable historical ledger')
    baseline = w.read(OUT/'baseline-targets.json')
    require(len(baseline)==19 and Counter(x['classification']['state'] for x in baseline.values())==
            Counter({'TECHNICAL_GEOMETRY_REQUIRED':7,'FLEX_PATH_REQUIRED':12}), 'bounded scope changed')
    old = resolver.current_evidence()
    qa = w.read(w.QA)
    files = {str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,graph.CLASSIFICATION,
             HISTORY/'automated-resolution/decisions.json',HISTORY/'review-overrides.v1.json',
             OUT/'baseline-targets.json',Path(__file__),Path(frames.__file__)]}
    native = {}
    sets = sorted({pid.split(':')[0] for x in baseline.values() for pid in x['classification']['source_parts']})
    for sid in sets:
        model = next(m for m in qa['models'] if m['set']==sid)
        source = SOURCE/model['source_file']
        require(w.sha(source)==model['source_sha256'], 'protected LXF changed')
        cached = HISTORY/'remaining-closure-pass'/f'{sid}-native.json'
        native[sid] = w.read(cached)
        fresh = json.loads(json.dumps(lego_prepare.read_lxf(source)[0]))
        require(same_native(native[sid],fresh), 'native snapshot differs from source')
        files.update({str(p):w.sha(p) for p in [source,cached]})
    cat = load_catalog(w.CSV,sets)
    invs = {s:inventory_for(s,*cat[:4])[0] for s in sets}
    for name,digest in w.read(w.RECON)['input_sha256'].items():
        p = w.CSV/(name+'.csv.gz')
        require(w.sha(p)==digest, 'pinned catalog changed')
        files[str(p)] = digest
    results = {cid:{'case_id':cid, 'before':x['classification']['state'],
                    'after':x['classification']['state'], 'dependency_id':x['classification']['dependency_id'],
                    'source_parts':x['classification']['source_parts'], 'status':'OPEN', 'production_authorized':False}
               for cid,x in baseline.items()}
    proofs = {'instruction_correspondence_extensions':[], 'assembly_resolutions':[]}
    investigations = {}

    placements_path = w.CONVERTED/'7694-provenance.json'
    files[str(placements_path)] = w.sha(placements_path)
    rotor_rows = validate_rotors(native['7694'], w.read(placements_path), OFFICIAL, files, invs['7694'])
    prior_rotor_target = w.read(HISTORY/'reviewed-production-manifest-candidates.json')['manifests']['7694:unit.astronauts.t3_trike']
    require(not any(p.get('canonical_identity') in {'2723','3736'} for p in prior_rotor_target['included_source_parts']),
            'official rotor slots already assigned to another source representation')
    # A target assignment never consumes a contributor already used by another rule.
    used = {p for a in resolver.materialized_allocations(old) for p in a['source_parts']}
    used |= {p for field in ['instruction_part_correspondences','instruction_correspondence_extensions']
             for rec in old.get(field,[]) for p in rec['assignments']}
    require(not used & {x['source_part'] for x in rotor_rows}, 'rotor slot already consumed')
    assignments = {}
    for row in rotor_rows:
        members = [x['source_part'] for x in rotor_rows if x['canonical_part']==row['canonical_part']]
        assignments[row['source_part']] = {'canonical_part':row['canonical_part'],
            'canonical_color_id':row['canonical_color_id'], 'relationship':'RESEARCH_COMPOSITE_PROXY',
            'required_appearance_correction':row['functional_difference'], 'instruction_context':row['instruction_context'],
            'connection_context':row,
            'inventory_proof':{'set':'7694','canonical_part':row['canonical_part'], 'canonical_color_id':row['canonical_color_id'],
                               'official_quantity':len(members), 'source_parts':members}}
    proofs['instruction_correspondence_extensions'].append({'id':'technical-flex-pass:7694:three-rotor-stations',
        'case_id':'identity:0321','assignments':assignments,'rule':'THREE_TYPED_AXLE_WHEEL_INSTRUCTION_STATIONS'})
    results['identity:0321'].update(status='PROVED',after='PRODUCTION_GATE_ONLY',finding='Three distinct axle/wheel stations bijectively bind one Black2723 disc and two White3736 pulleys; no propeller alias.')
    investigations['7694-functional-rotors'] = rotor_rows

    installed = validate_installed_lime(native['7692'],old,invs['7692'])
    en = w.read(w.ENRICH); human = w.read(HISTORY/'review-overrides.v1.json')
    for group,num in [(13,458),(14,459)]:
        cid = f'7692:source-assembly:{group}'; pid = f'7692:part:{num}'
        require(cid not in human['assembly_decisions'], 'human ownership cannot be overridden')
        require({p['source_part'] for p in en['models']['7692']['parts'] if p['semantic_assembly']==cid}=={pid},
                'template assembly boundary changed')
        note = '7692 pp12–13/main9–11: both Lime78c10 slots already allocated to complete distinct endpoint/core runs426/432/456/429/433 and434/435/455/437/436, with host frames384/425 and431/396 remeasured. Unjointed undeformed14L71923 sample has no remaining inventory slot. Source kept as template; no14L→10L alias or fitted flexible path inferred.'
        proofs['assembly_resolutions'].append({'assembly_id':cid,'source_parts':[pid], 'role':'SOURCE_ARTIFACT','target':None,
            'rule':'FULL_INSTALLED_FAMILY_WITH_UNINSTALLED_SURPLUS_TEMPLATE', 'exclusion_reason':note,
            'instruction_context':note, 'connection_context':{'native':part(native['7692'],num),'joint_count':0,
                'installed_allocation_ids':[a['allocation']['id'] for a in installed]}, 'evidence':[note]})
        results[cid].update(status='PROVED',after='PRODUCTION_GATE_ONLY',finding=note)
    investigations['7692-template-allocation'] = {'installed_runs':installed, 'templates':[part(native['7692'],n) for n in [458,459]],
                                                   'inventory':invs['7692'], 'production_flex_pose':'OPEN'}

    # Hinge: compare both fixed port datums, not the centroid of the shell.
    hinge = native['7693']
    hjs = [next(j for j in hinge['mechanical_candidates'] if j['id']==f'joint:{n}') for n in [9,13]]
    source_span = math.dist(hjs[0]['connection_points_source'][0],hjs[1]['connection_points_source'][0])*25
    hports = frames.primitives(OFFICIAL,'41532.dat',evidence_files=files)
    pin = next(p for p in hports if p['primitive']=='confric.dat')
    # clh3 is the pivot primitive explicitly referenced by canonical hinge subpart.
    sub = OFFICIAL/'parts/s/41532s01.dat'; files[str(sub)] = w.sha(sub)
    finger_rows = [l for l in sub.read_text().splitlines() if l.startswith('1 ') and l.endswith('clh3.dat')]
    require(len(finger_rows)==1, 'canonical hinge finger datum changed')
    finger,_ = frames.reference(finger_rows[0]); canonical_span = math.dist(pin['datum'],[finger[i][3] for i in range(3)])
    investigations['7693-hinge-interface'] = {'source_joints':[joint_summary(j) for j in hjs],
        'source_external_datum_span_ldu':source_span, 'canonical_pin':pin,
        'canonical_finger_reference':finger_rows[0], 'canonical_datum_span_ldu':canonical_span,
        'source_boundary':['7693:part:38','7693:part:39'], 'final_geometry_missing_is_not_identity_reason':True}
    for cid in ['identity:0490','identity:0555']:
        results[cid]['finding'] = f'Joint9/13 external datums span{source_span:.6f}LDU versus canonical41532 pin/finger{canonical_span:.6f}LDU. No single rigid transform registers both. Required: verified moving-host connection station/cut including30388/6636 outer host and friction-pin versus axle function; no final-mesh waiver.'

    # Mirrored fairings: matching hole axes alone is insufficient without a host.
    pp = w.CONVERTED/'7316-provenance.json'; files[str(pp)] = w.sha(pp)
    all_ports = []
    for row in w.read(pp):
        for line in row['rows']:
            if not line.startswith('1 '): continue
            m,name = frames.reference(line)
            try:
                ports = frames.primitives(OFFICIAL,name,m,files)
            except FileNotFoundError:
                continue
            for p in ports: p.update(source_part='7316:part:'+str(row['ref']),design=row['designID'])
            all_ports += ports
    fairing = {}
    for num,source_design,target in [(152,'44352','32190'),(154,'44353','32191')]:
        sp = frames.primitives(OFFICIAL,source_design+'.dat',evidence_files=files)
        tp = frames.primitives(OFFICIAL,target+'.dat',evidence_files=files)
        require(len(sp)==len(tp)==4 and all(math.dist(a['datum'],b['datum'])<1e-8
            and abs(sum(x*y for x,y in zip(a['axis'],b['axis'])))>.99999 for a,b in zip(sp,tp)), 'paired mounting datum mismatch')
        actual = [p for p in all_ports if p['source_part']==f'7316:part:{num}']
        seats = []
        for p in actual:
            candidates = []
            for q in all_ports:
                if q['source_part'] in {'7316:part:152','7316:part:154'}: continue
                check = frames.coaxial(p,q)
                if check['axis_alignment']>.99999 and check['radial_residual_ldu']<.03 and abs(check['axial_offset_ldu'])<40:
                    candidates.append({'host':q, 'registration':check})
            seats.append({'port':p,'recognized_connector_candidates':candidates})
        fairing[str(num)] = {'source_ports':sp,'canonical_ports':tp,'registered_port_layout':True,'source_world_seats':seats}
    investigations['7316-handed-fairings'] = {'pair':fairing,'inventory':[i for i in invs['7316'] if i['part_num'] in {'32190','32191'}],
        'erratum':'Pinned source/target four mounting datums and axes match, contrary to earlier generic offset gap. Large/small shell opening differs. Exact installed source-to-host station remains unproved.'}
    for cid in ['identity:0566','identity:0567']:
        results[cid]['finding'] = 'All four handed source/canonical mounting datums match. Checked transformed primitive corpus yields no validated pin/axle host seat at the source fairings. Needed: registration to the actual main19 forward6553/32014/32062 installation; identical holes plus one inventory pair do not establish that station. Later shell/fit/appearance stay open.'

    rod_facts = []
    for sid,nums in [('7645',[47,259,324]),('7646',[102,103,205,206]),('7649',[278,280])]:
        for num in nums:
            p = part(native[sid],num)
            joints = [j for j in native[sid]['mechanical_candidates'] if p['id'] in j['members']]
            rod_facts.append({'source_part':sid+':'+p['id'], 'design':p['design_id'], 'matrix':p['matrix'],
                'joints':[joint_summary(j) for j in joints],
                'joint_points_in_rod_frame':[frame_at(j['connection_points_source'][0],p) for j in joints],
                'host_boundaries':[{'joint':j['id'],'members':j['members']} for j in joints],
                'inventory':[i for i in invs[sid] if i['part_num'] in {'61680','63965'}]})
    for name in ['63965.dat','63965a.dat','4095.dat']:
        p = OFFICIAL/'parts'/name; files[str(p)] = w.sha(p)
    search_roots = [OFFICIAL/'parts', Path('/Applications/Studio 2.0/ldraw/parts')]
    candidates = [str(p) for root in search_roots if root.is_dir() for p in root.rglob('*.dat')
                  if p.name.lower()=='61680.dat' or '61680' in p.read_text(errors='replace')]
    mapping = HISTORY/'automated-resolution/ldd-ldraw-mapping.xml'; files[str(mapping)] = w.sha(mapping)
    investigations['installed-rod-frames'] = {'rods':rod_facts, 'local61680_references':candidates,
        'mapping61680_present':'61680' in mapping.read_text(),
        'canonical63965_intervals_ldu':{'total':[-104,16],'thick_stop':[-8,0]},
        'source4095_intervals_ldu':{'total':[-120,12],'thick_stop':[-4,0]},
        'exact_verified_seating':False}
    results['identity:0164']['finding'] = 'Seven63965 installed rods retain every endpoint/host frame, but61680 round-cap/partially-flat shaft has no attributed geometry or connector profile in the checked pinned/Studio/mapping corpus. Need its physical bore/stop/insertion datum plus station registration for3+4 slots; total rod count is insufficient.'
    rod_spans = [math.dist(x['joints'][0]['connection_points_source'][0],x['joints'][1]['connection_points_source'][0])/.8 for x in rod_facts if x['source_part'].startswith('7649:')]
    results['identity:0414']['finding'] = 'Two4095 6.6L rods versus two63965 6L slots: pinned corrected63965 stop[-8,0]/body[-104,16]LDU differs from4095 stop[-4,0]/body[-120,12]. Authored endpoint spans are'+','.join(f'{v:.6f}' for v in rod_spans)+'stud, so these joint anchors cannot serve as one common physical seating witness. Need both actual bore/collar/cone seats; no shortening/repositioning guessed.'

    flex = {}
    for sid,nums in [('7312',[74,76]),('7314',[0,77]),('7313',[0,14])]:
        flex[sid] = [measured_flex(native[sid],num) for num in nums]
        for run in flex[sid]:
            run['profile'] = '758c01 tabbed DarkGray ends' if sid=='7312' else '758c03 tabbed Black ends'
            if run['design']=='57539':
                run['57539_virtual_handle_trim_studs'] = 2
                run['57539_end_origin_curve_studs'] = run['bone_polyline_studs']-2
            run['remaining_witness'] = 'Both physical tabbed hose end seats and a12L centerline supported by these installation steps; authored joint origins are candidates, not certified tabbed seating.'
    # Local exact families retained; no straight rigid or rescaled surrogate exported.
    for name in ['57539.dat','758c01.dat','30527.dat','30527c02.dat','30527c03.dat','4274.dat','71923.dat','71949.dat']:
        p = OFFICIAL/'parts'/name; files[str(p)] = w.sha(p)
    investigations['7312-7314-flex-runs'] = flex
    gap19 = '57539 Bone runs are19L,17L after its virtual handles, versus official758c01/c03 12L. Source end frames/joints are retained but do not identify both physical tabbed seats. Need an instruction-supported12L path with actual end seating/profile; neither rescale nor straight approximation is evidence.'
    for cid in ['identity:0269','identity:0417','7314:source-assembly:1','7314:source-assembly:2']:
        results[cid]['finding'] = gap19 + (' Loose30527 samples cannot be excluded until both installed slots are proven.' if cid.startswith('7314:') else '')
    gap85 = 'Both64230 Bone runs measure8.524998L against official758c03 12L; halfpins49/137 and last source Bones cross the altered body boundary. Need exact two tabbed end seats, profile and installed12L path before distinguishing the two loose30527 samples. No related-set path transfer or length-only closure.'
    for cid in ['identity:0446','identity:0416','7313:source-assembly:3','7313:source-assembly:4']:
        results[cid]['finding'] = gap85
    detached(native['7649'],'71923',[47,771])
    investigations['7649-missing-installed-flex-path'] = {'templates':[part(native['7649'],n) for n in [47,771]],
        'other_source_hose_parts':[p['id'] for p in native['7649']['parts'] if p['design_id'] in {'72504','55668','57539','64230'}],
        'inventory':[i for i in invs['7649'] if i['part_num'].startswith('78c')],
        'installed_source_path_present':False}
    for cid in ['7649:source-assembly:2','7649:source-assembly:11']:
        results[cid]['finding'] = 'Two undeformed unjointed71923 samples47/771 are the only hose-family source geometry; no installed source endpoints/core or physical host-frame tag exists. Official book2 shows two arched78c14 runs, but does not name the native copy or give the3D installed curve. Need actual end-seat registration and installed14L run/copy witness; no template exclusion while slots are unrepresented.'

    images = [HISTORY/'ribbed-hose-pass/references'/f'7694-scan-{n:02}.png' for n in [13,14,15,19]]
    images += [HISTORY/'ribbed-hose-pass/references/7692.pdf', HISTORY/'ownership-instruction-pass/references/7316/p-11.png',
        HISTORY/'ownership-instruction-pass/references/7313-contact-1.png', HISTORY/'ownership-instruction-pass/references/7314-contact-1.png',
        HISTORY/'ownership-instruction-pass/references/7693-contact-1.png',
        HISTORY/'ownership-instruction-pass/references/7649-b2-contact-1.png']
    for p in images: files[str(p)] = w.sha(p)
    result = {'schema':'t084-technical-flex-proof-overlay.v1','production_authorized':False,
        'scope':sorted(results), 'cases':results, 'investigations':investigations, 'new_proofs':proofs,
        'blocking_later':[{'id':'PRODUCTION_ROTOR_STATION_FIT_7694_'+x['source_part'].split(':')[-1],
            'classification':'BLOCKING_LATER', 'set':'7694','source_parts':[x['source_part']], 'canonical_part':x['canonical_part'],
            'geometry_authority':'PINNED_OFFICIAL_LDRAW_AVAILABLE', 'fit_pose':'OPEN','appearance':'OPEN',
            'production_authorized':False, 'required_evidence':'Canonical axle-hole insertion/origin, wheel seating, replacement shell clearance and correct official colour after digital-propeller replacement; no new production build authorized.'} for x in rotor_rows],
        'catalog_errata':['2723 is the axle-hole disc;3736 is the5D pulley, contrary to swapped historical gap nouns. The canonical IDs/inventory remain unchanged.'],
        'evidence_files':files}
    w.write(OUT/'technical-flex-evidence.json',result)
    cascade(result,old)
    return result


def cascade(result,old):
    SNAPSHOT.mkdir(parents=True,exist_ok=True)
    for name in ['review-data.json','review-overrides.v1.json']:
        shutil.copyfile(HISTORY/name,SNAPSHOT/name)
    evidence = copy.deepcopy(old)
    for field,records in result['new_proofs'].items():
        evidence.setdefault(field,[]).extend(records)
    evidence.setdefault('technical_followup_gates',[]).extend(result['blocking_later'])
    evidence['evidence_files'].update(result['evidence_files'])
    evidence['evidence_files'][str(OUT/'technical-flex-evidence.json')] = w.sha(OUT/'technical-flex-evidence.json')
    w.write(SNAPSHOT/'automated-resolution/decisions.json',evidence)
    before = blocking(w.read(HISTORY/'queue-reduction.json'))
    require(len(before)==93, 'current baseline must be93, not100 historical blockers')
    old_w,old_r = w.OUT,reducer.OUT
    try:
        w.OUT = reducer.OUT = SNAPSHOT
        # Existing validators, fixed human decisions, resolver, reducer and coverage
        # are used unchanged; only their derived destination is scoped here.
        resolver.current_evidence()
        with redirect_stdout(io.StringIO()):
            reducer.build()
            w.rebuild()
        queue = w.read(SNAPSHOT/'queue-reduction.json')
        remaining = blocking(queue)
        closed = before-remaining
        require(not remaining-before and closed=={c for c,x in result['cases'].items() if x['status']=='PROVED'},
                'cascade must close exactly demonstrated cases')
        require(queue['summary']['all_source_cases_preserved'], 'queue lost a source case')
        rows = {x['id']:x for x in queue['part_cases']+queue['assembly_cases']}
        old_rows = {x['id']:x for x in w.read(HISTORY/'queue-reduction.json')['part_cases']+w.read(HISTORY/'queue-reduction.json')['assembly_cases']}
        require(all(rows[c]['priority']==old_rows[c]['priority'] for c in before-set(result['cases'])), 'off-scope evidence routing changed')
        data = w.read(SNAPSHOT/'review-data.json'); human = w.read(SNAPSHOT/'review-overrides.v1.json')
        covered = resolver.whole_target_coverage(evidence,data,human)
        manifests = w.read(SNAPSHOT/'reviewed-production-manifest-candidates.json')
        original_manifests = w.read(HISTORY/'reviewed-production-manifest-candidates.json')
        require(len(manifests['manifests'])==34 and manifests['production_authorized'] is False, 'manifest scope/authorization changed')
        readiness = {}; en = w.read(w.ENRICH)
        for key,m in manifests['manifests'].items():
            later = [g for g in result['blocking_later'] if g['set']==m['set']]
            if later:
                m['technical_followup_gates'] = later
            all_ids = [p['source_part'] for p in m['included_source_parts']+m['excluded_or_pending_source_parts']]
            expected = {p['source_part'] for p in en['models'][m['set']]['parts']}
            require(len(all_ids)==len(set(all_ids)) and set(all_ids)==expected and m['coverage'], 'exact source coverage failed')
            require(m['source_file_sha256']==original_manifests['manifests'][key]['source_file_sha256']
                    and m['production_authorized'] is False, 'source provenance/production scope changed')
            # Ownership is preserved except the two proved surplus template exclusions.
            included = {p['source_part'] for p in m['included_source_parts']}
            old_included = {p['source_part'] for p in original_manifests['manifests'][key]['included_source_parts']}
            require(included==old_included, 'accepted source ownership changed')
            pids = manifest_part_blockers(queue,included,covered)
            aids = [a['id'] for a in queue['assembly_cases'] if a['priority'] not in CLOSED and a['set']==m['set']]
            unknown = [p['source_part'] for p in m['included_source_parts'] if not p.get('canonical_identity')]
            complete = bool(included) and not (pids or aids or unknown)
            states = {rows[c]['priority'] for c in pids+aids}
            stage = 'RECONCILIATION_COMPLETE' if complete else ('RECONCILIATION_BLOCKED_BY_OBTAINABLE_EVIDENCE'
                if states and states<=STATES else 'RECONCILIATION_BLOCKED_BY_UNAVAILABLE_EVIDENCE')
            readiness[key] = {'set':m['set'], 'target':m['target'], 'reconciliation_stage':stage,
                'ready_for_production_geometry_work':complete, 'readiness_classification':'READY_FOR_PRODUCTION_GEOMETRY_WORK' if complete else 'NOT_READY',
                'blocker_case_ids':sorted(pids+aids), 'unknown_identity_source_parts':unknown, 'production_authorized':False,
                'readiness_is_not_production_authorization':True}
        w.write(SNAPSHOT/'reviewed-production-manifest-candidates.json',manifests)
        previous = w.read(graph.F/'manifest-readiness.json')['manifests']
        require(all(readiness[k]['ready_for_production_geometry_work'] for k,v in previous.items() if v['ready_for_production_geometry_work']),
                'previous complete manifest regressed')
        newly = [k for k,v in readiness.items() if v['ready_for_production_geometry_work'] and not previous[k]['ready_for_production_geometry_work']]
        totals = Counter(rows[c]['priority'] for c in sorted(remaining))
        summary = {'before':{'TECHNICAL_GEOMETRY_REQUIRED':7,'FLEX_PATH_REQUIRED':12,'unresolved':93,'complete_manifests':14},
            'after':{**dict(totals),'unresolved':len(remaining),'complete_manifests':sum(v['ready_for_production_geometry_work'] for v in readiness.values())},
            'closed_cases':sorted(closed), 'investigated_cases':19,'newly_reconciliation_complete':newly,
            'newly_ready_for_production_geometry_work':newly, 'new_production_authorizations':0, 'production_authorized':False,
            'exact_source_parts':sum(len(m['parts']) for m in en['models'].values()), 'source_models':len(en['models']),
            'historical_evidence_preserved':True,'later_only_gates':result['blocking_later']}
        prior_graph = w.read(graph.F/'dependency-graph.json')
        summary['active_dependency_clusters_before'] = len(graph.components([e for e in prior_graph['edges'] if e[0] in before or e[1] in before]))
        summary['active_dependency_clusters_after'] = len(graph.components([e for e in prior_graph['edges'] if e[0] in remaining or e[1] in remaining]))
        w.write(OUT/'manifest-readiness.json',{'summary':summary,'manifests':readiness,'production_authorized':False})
        updated = copy.deepcopy(prior_graph)
        updated.update(schema='t084-static-dependency-graph.technical-flex-overlay.v1', baseline_graph_sha256=w.sha(graph.F/'dependency-graph.json'),
                       current_blocker_case_nodes=sorted(remaining),closed_in_this_batch=sorted(closed),production_authorized=False)
        for d in updated['evidence_nodes']:
            current = set(d['case_ids']) & remaining
            d['current_blocker_case_ids'] = sorted(current)
            d['current_states'] = dict(Counter(rows[c]['priority'] for c in sorted(current)))
            d['technical_flex_findings'] = [result['cases'][c] for c in d['case_ids'] if c in result['cases']]
        # The static graph retains historical nodes/edges. Its current view has no closed-case edges.
        updated['current_edges'] = [e for e in updated['edges'] if e[0] in remaining or e[1] in remaining]
        updated['current_connected_components'] = graph.components(updated['current_edges'])
        w.write(OUT/'dependency-graph.json',updated)
        w.write(OUT/'cascade-audit.json',summary)
    finally:
        w.OUT,reducer.OUT = old_w,old_r


if __name__=='__main__':
    build()
    print(json.dumps(w.read(OUT/'cascade-audit.json'),ensure_ascii=False))
