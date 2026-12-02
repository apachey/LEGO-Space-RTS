#!/usr/bin/env python3
"""Bounded 7693 hinge station proof and additive reconciliation cascade.

No mesh generation, source edits, production authorization or broad case research.
Canonical seating derives from the collar face and host bore, not raw joints.
"""
from collections import Counter
from contextlib import redirect_stdout
import copy
import io
import json
import math
from pathlib import Path
import shutil
import struct
import sys

import numpy as np
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as resolver
import t084_reduce_review_queue as reducer
import t084_connection_frames as frames
import t084_dependency_cluster_pass as graph
from t084_reconcile_source import load_catalog, inventory_for
from t084_technical_flex_pass import same_native

sys.path.insert(0, str(Path(__file__).resolve().parent/'Validation'))
from audit_t084_blocker_resolution import blocking, manifest_part_blockers, CLOSED

ROOT = w.ROOT
OUT = ROOT/'Artifacts/T084-7693-Hinge-Registration-2026-10-06'
BASE = ROOT/'Artifacts/T084-Technical-Flex-Pass-2026-10-06'
PRIOR = BASE/'reconciliation-snapshot'
OFFICIAL = Path('/private/tmp/t084-ldraw-official-2026-08/ldraw')
STUDIO = Path('/Applications/Studio 2.0/ldraw/connectivity')
SOURCE = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
CASES = {'identity:0490','identity:0555'}
MEMBERS = ['7693:part:38','7693:part:39']
FILE = OUT/'hinge-evidence.json'


def require(value, message):
    if not value:
        raise ValueError(message)


def point(matrix, value):
    return (np.asarray(matrix) @ np.array([*value,1.]))[:3]


def near(a,b,message,tolerance=.002):
    require(math.dist(np.asarray(a).reshape(-1),np.asarray(b).reshape(-1))<tolerance,message)


def geometry(name, files):
    path = next(p for p in [OFFICIAL/'parts'/name,OFFICIAL/'p'/name] if p.is_file())
    if str(path) in files:
        return path.read_text()
    files[str(path)] = w.sha(path)
    text = path.read_text()
    for line in text.splitlines():
        if line.startswith('1 '):
            _,child=frames.reference(line)
            geometry(child,files)
    return text


def ref(text, suffix):
    rows = [l for l in text.splitlines() if l.startswith('1 ') and l.lower().replace('\\','/').endswith(suffix)]
    require(len(rows)==1,'unique reference required: '+suffix)
    return frames.reference(rows[0])[0]


def studio_hinge(name, files):
    """Only first fixed-size hinge record, independently matched to DAT geometry.

    No invented generic .conn schema: retain header/12 floats and raw bytes.
    All three checked files start with the single-finger (6,27) record.
    Later variable-length records are not parsed or given guessed semantics.
    """
    path=STUDIO/(name+'.conn');files[str(path)]=w.sha(path);raw=path.read_bytes()
    header=struct.unpack('<HH',raw[:4]);values=struct.unpack('<12f',raw[4:52])
    require(header==(6,27),'independently checked first hinge record changed')
    return {'header':list(header),'matrixFloats':list(values),'datum':list(values[9:12]),
            'source':str(path),'laterRecordsInterpreted':False}


def analyze():
    files={str(Path(__file__).resolve()):w.sha(Path(__file__))}
    qa=w.read(w.QA);model=next(m for m in qa['models'] if m['set']=='7693')
    source=SOURCE/model['source_file']
    require(w.sha(source)==model['source_sha256'],'protected source bytes changed')
    native_path=w.OUT/'remaining-closure-pass/7693-native.json'
    native=w.read(native_path)
    fresh=json.loads(json.dumps(lego_prepare.read_lxf(source)[0]))
    require(same_native(native,fresh),'cached native frames differ from source')
    placement_path=w.CONVERTED/'7693-provenance.json'
    for p in [source,native_path,placement_path,w.QA,w.ENRICH,w.RECON,PRIOR/'automated-resolution/decisions.json',
              PRIOR/'queue-reduction.json',BASE/'dependency-graph.json',BASE/'manifest-readiness.json']:
        files[str(p)]=w.sha(p)
    parts={p['id']:p for p in native['parts']}
    rigid=next(r for r in native['rigids'] if r['id']=='10')
    require(rigid['members']==['part:38','part:39'],'complete digital hinge boundary changed')
    require(parts['part:38']['design_id']=='30552' and parts['part:39']['design_id']=='32062',
            'hinge contributors changed')
    joints=[j for j in native['mechanical_candidates'] if set(j['members']) & set(rigid['members'])]
    require({j['id'] for j in joints}=={'joint:9','joint:13'},'hinge cut changed')
    require({e['rigidRef'] for j in joints for e in j['endpoints_source_local']}=={'2','9','10'},'hosts changed')
    require(next(r for r in native['rigids'] if r['id']=='9')['members']==['part:36','part:37'],
            'moving boom boundary changed')
    adjacency={r['id']:set() for r in native['rigids']}
    for j in native['mechanical_candidates']:
        if j['id']=='joint:13':continue
        a,b=[e['rigidRef'] for e in j['endpoints_source_local']]
        adjacency[a].add(b);adjacency[b].add(a)
    cut={'9'};pending=['9']
    while pending:
        for rid in sorted(adjacency[pending.pop()]-cut):cut.add(rid);pending.append(rid)
    require(cut=={'7','8','9'},'moving crane cut must not reconnect to fixed chassis')
    cut_parts=sorted(p for r in native['rigids'] if r['id'] in cut for p in r['members'])
    require(set(cut_parts)=={f'part:{n}' for n in range(30,38)},'complete moving boundary changed')
    placements={p['ref']:p for p in w.read(placement_path)}
    matrices={}
    for num,design in [(15,'3176'),(16,'3176'),(30,'32013'),(31,'32062'),(32,'30553'),
                       (33,'3647'),(34,'40340'),(35,'4716'),(36,'6636'),(37,'30388'),(38,'30552'),(39,'32062')]:
        p=placements[str(num)]
        require(p['designID']==design and len(p['rows'])==1,'host/contributor placement changed')
        m,n=frames.reference(p['rows'][0]);require(n==design+'.dat','whole canonical source mold required')
        matrices[str(num)]=np.array(m)
        geometry(n,files)
    text41532=geometry('41532.dat',files)
    hinge_ref=np.array(ref(geometry('s/41532s01.dat',files),'clh3.dat'))
    source_ref=np.array(ref(geometry('30552.dat',files),'clh3.dat'))
    finger=geometry('clh3.dat',files)
    # Paired pivot caps establish the X-axis and midpoint, not clh3's origin.
    caps=[frames.reference(l)[0] for l in finger.splitlines() if l.startswith('1 ') and l.endswith('4-4disc.dat')]
    cap_centres=[np.array([m[i][3] for i in range(3)]) for m in caps]
    pair=[p for p in cap_centres if abs(p[0])==2 and abs(p[1])<1e-8 and p[2]==-10]
    require(len(pair)==2,'opposed hinge pivot cap geometry changed')
    local_pivot=(pair[0]+pair[1])/2
    near(local_pivot,[0,0,-10],'primitive pivot changed')
    source_pivot=point(source_ref,local_pivot)
    canonical_pivot=point(hinge_ref,local_pivot)
    source_conn=studio_hinge('30552',files);canonical_conn=studio_hinge('41532',files)
    near(source_conn['datum'],source_pivot,'Studio source hinge disagrees with shell')
    near(canonical_conn['datum'],canonical_pivot,'Studio target hinge disagrees with shell')
    outer_conn=studio_hinge('30388',files)
    near(outer_conn['datum'],[70,10,0],'Studio other-end single finger changed')
    # clh4 mating seat is centred on localZ=4 (paired disc caps); after the
    # 30388 left reference atX=-66 it is X=-70, Y=10, Z=0, axis localZ.
    outer_text=geometry('30388.dat',files)
    double_refs=[frames.reference(l)[0] for l in outer_text.splitlines() if l.startswith('1 ') and l.endswith('clh4.dat')]
    require(len(double_refs)==2,'two halves of double finger required')
    centres=[point(m,[0,0,4]) for m in double_refs]
    near(centres[0],centres[1],'double-finger halves separated')
    outer_pivot=centres[0]
    near(outer_pivot,[-70,10,0],'outer pivot frame changed')
    clh4=geometry('clh4.dat',files)
    require('1 16 3 0 4' in clh4 and '4-4disc.dat' in clh4,'double finger pivot cap witness absent')
    source_world=point(matrices['38'],source_pivot)
    outer_world=point(matrices['37'],outer_pivot)
    near(source_world,outer_world,'actual source/moving-host pivot detached')
    near(frames.unit(matrices['38'][:3,0]),frames.unit(-matrices['37'][:3,2]),'hinge axis mismatch')
    # 6636 remains attached to the actual six studs of30388, not a pivot host.
    tile_in_boom=np.linalg.inv(matrices['37'])@matrices['36']
    near(tile_in_boom[:3,3],[0,-8,0],'boom tile stud plane changed')
    near(tile_in_boom[:3,:3].reshape(-1),np.eye(3).reshape(-1),'boom tile orientation changed')
    hole_text=geometry('s/48995s01.dat',files)
    require('1 16 0 0 -30 6 0 0 0 8 0 0 0 6 4-4cylo.dat' in hole_text,
            '3176 circular bore must be radius6 over Y0..8')
    entries=[point(matrices[n],[0,0,-30]) for n in ['15','16']]
    near(entries[1]-entries[0],[0,8,0],'two coaxial host plates must stack')
    axis=frames.unit(matrices['39'][:3,0])
    for entry in entries:
        delta=entry-matrices['39'][:3,3]
        require(np.linalg.norm(delta-np.dot(delta,axis)*np.array(axis))<.002,'source axle not in real circular host bore')
    near(matrices['39'][:3,3],entries[0],'source axle midpoint vs entry plane changed')
    native_tip=point(matrices['39'],[20,0,0])
    # Existing LDD-to-LDraw world frame flips Y/Z and scales by25.
    jpoints={j['id']:np.array(j['connection_points_source'][0])*np.array([25,-25,-25]) for j in joints}
    near(jpoints['joint:13'],source_world,'joint13 no longer references actual finger pivot')
    near(jpoints['joint:9'],native_tip,'joint9 no longer references far axle tip')
    pin_ref=np.array(ref(text41532,'confric.dat'))
    pin=geometry('confric.dat',files)
    require('1 16 0 -2 0 8 0 0 0 2 0 0 0 8 4-4cyli.dat' in pin,
            'radius8 collar Y=-2..0 witness changed')
    require('1 16 0 -20 0' in pin,'pin tip witness changed')
    pin_root=point(pin_ref,[0,0,0]);pin_stop=point(pin_ref,[0,-2,0]);pin_tip=point(pin_ref,[0,-20,0])
    near(canonical_pivot,[0,0,-20],'actual canonical pivot changed')
    near(pin_stop,[0,0,12],'collar front face changed')
    near(pin_tip,[0,0,30],'actual canonical pin tip changed')
    # Solve two perpendicular axes + collar/entry-plane position. No scaling,
    # nearest-shell fit, independent offsets, or raw-anchor coincidence rule.
    rotation=matrices['38'][:3,:3].copy()
    canonical=np.eye(4);canonical[:3,:3]=rotation
    canonical[:3,3]=entries[0]-rotation@pin_stop
    installed_pivot=point(canonical,canonical_pivot)
    boom_delta=installed_pivot-outer_world
    canonical_outer=matrices['37'].copy();canonical_outer[:3,3]+=boom_delta
    canonical_tile=matrices['36'].copy();canonical_tile[:3,3]+=boom_delta
    cut_frames={}
    for pid in cut_parts:
        num=pid.split(':')[1];m=matrices[num].copy();m[:3,3]+=boom_delta
        cut_frames['7693:'+pid]=m.tolist()
    # Translate the entire moving branch; every internal joint/part relation is
    # preserved. This is a connection-frame witness, never a generated asset.
    for j in native['mechanical_candidates']:
        if all(e['rigidRef'] in cut for e in j['endpoints_source_local']):
            a,b=[np.array(v)*np.array([25,-25,-25]) for v in j['connection_points_source']]
            near((a+boom_delta)-(b+boom_delta),a-b,'moving branch joint relation changed')
    near(point(canonical,pin_stop),entries[0],'collar does not seat on host entry')
    near(point(canonical_outer,outer_pivot),installed_pivot,'canonical moving-host pivot detached')
    near(np.linalg.inv(canonical_outer)@canonical_tile,tile_in_boom,'tile relationship changed')
    near(boom_delta,[0,-2,0],'expected derived collar correction changed')
    require(abs(np.linalg.det(rotation)-1)<2e-6,'registration must not mirror or scale')
    pin_end=point(canonical,pin_tip)
    near(pin_end,entries[0]+np.array([0,18,0]),'canonical effective insertion depth changed')
    cat=load_catalog(w.CSV,['7693']);inv=inventory_for('7693',*cat[:4])[0]
    for name in ['inventories','inventory_minifigs','inventory_parts','parts','colors','part_relationships']:
        path=w.CSV/(name+'.csv.gz');files[str(path)]=w.sha(path)
    require([i for i in inv if i['part_num']=='41532']==[{'part_num':'41532','color_id':'0','quantity':1,'figure':None}],
            'sole official Black41532 allocation changed')
    require([i for i in inv if i['part_num']=='32062']==[{'part_num':'32062','color_id':'4','quantity':1,'figure':None}],
            'separate Red32062 slot changed')
    require(parts['part:31']['materials_raw']=='21' and parts['part:39']['materials_raw']=='26','separate red axle role changed')
    pdf=w.OUT/'ownership-instruction-pass/references/7693.pdf'
    for p in [pdf,*sorted(OUT.glob('instruction-*.png'))]:files[str(p)]=w.sha(p)
    return {'nativeBoundary':rigid,'sourceJoints':joints,'sourceHosts':[parts[f'part:{n}'] for n in [15,16,31,36,37]],
        'sourcePlacements':{n:m.tolist() for n,m in matrices.items()},
        'sourcePrimitivePivot':source_pivot.tolist(),'canonicalPrimitivePivot':canonical_pivot.tolist(),
        'sourcePivotWorld':source_world.tolist(),'sourceOuterPivotWorld':outer_world.tolist(),
        'outerLocalPivot':outer_pivot.tolist(),'sourceJointSpanLdu':math.dist(*jpoints.values()),
        'oldCanonicalReferenceSpanLdu':math.dist(pin_root,[hinge_ref[i,3] for i in range(3)]),
        'canonicalPivotToTipLdu':math.dist(canonical_pivot,pin_tip),'canonicalPivotToStopLdu':math.dist(canonical_pivot,pin_stop),
        'pinStopLocal':pin_stop.tolist(),'pinTipLocal':pin_tip.tolist(),'hostEntryPlanesWorld':[p.tolist() for p in entries],
        'hostBoreRadiusLdu':6,'hostStackDepthLdu':16,'canonicalEffectivePinLengthLdu':18,'tipBeyondHostStackLdu':2,
        'canonicalRegistration':canonical.tolist(),'canonicalMovingHostRegistration':canonical_outer.tolist(),
        'canonicalTileRegistration':canonical_tile.tolist(),'derivedMovingHostTranslationLdu':boom_delta.tolist(),
        'movingHostRigidCut':sorted(cut),'movingHostSourceParts':['7693:'+p for p in cut_parts],
        'canonicalMovingCutFrames':cut_frames,'internalMovingJointIds':['joint:11','joint:12'],
        'sourceProxyAxleLengthLdu':40,'sourceHasAxialStop':False,
        'rawSourceCanBeReplacedWithoutMovingHostCorrection':False,
        'physicalStationRegistrationProved':True,'productionFitApproved':False,
        'axisRoles':{'host':'circular 3176 bore; friction pin, not keyed axle port',
            'movingHost':'30388 double finger at [-70,10,0]; hinge axis localZ',
            'tile':'6636 underside on30388 stud plane; not a bearing or pivot',
            'proxy':'30552 axlehole plus Black32062; no global axle/friction-pin equivalence'},
        'studioFirstHingeRecords':{'30552':source_conn,'41532':canonical_conn,'30388':outer_conn},
        'inventory':inv,'inventoryVersion':cat[0]['7693'],
        'inventorySource':'https://rebrickable.com/sets/7693-1/',
        'instructionContext':'7693 printedp8/main10 thenp9/main11: two3176 circular-hole plates, sole Black41532 insertion. p13/sub1 builds30388+White6636; p13/sub2 mates its double-finger end to41532 and30553 at the opposite end. p13/sub3 reserves the separate Red32062 at the30553/White32013 drill end; p15/main14 installs the completed crane.',
        'evidence_files':files}


def build():
    OUT.mkdir(exist_ok=True)
    analysis=analyze()
    old=w.read(PRIOR/'automated-resolution/decisions.json')
    used={p for a in resolver.materialized_allocations(old) for p in a['source_parts']}
    used|={p for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for rec in old.get(f,[]) for p in rec['assignments']}
    require(not used & set(MEMBERS),'hinge contributors already allocated')
    require(not any(a['set']=='7693' and a['canonical_part']=='41532' for a in resolver.materialized_allocations(old)),
            'canonical slot already spent')
    owners=None
    saved=w.OUT
    try:
        w.OUT=PRIOR
        data=w.read(PRIOR/'review-data.json');human=w.read(PRIOR/'review-overrides.v1.json')
        raw={p['source_part']:p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
        owners=reducer.effective_part_targets(raw,data,human,w.read(PRIOR/'queue-reduction.json')['auto_assembly_resolutions'],old)
    finally:w.OUT=saved
    require(owners[MEMBERS[0]]==owners[MEMBERS[1]]=='unit.aliens.etx_alien_strike','accepted source ownership changed')
    later='BLOCKING_LATER: exact production shell/pose/clearance and appearance review remain unauthorized. Apply the collar-derived moving-host correction, not a raw-joint rigid replacement; do not reuse the Red32062 slot.'
    allocation={'id':'7693:hinge:41532:crane','set':'7693','family':'41532','canonical_part':'41532',
        'canonical_color_id':'0','canonical_quantity':1,'official_quantity':1,'source_parts':MEMBERS,
        'source_quantity':2,'scope_status':'OWNED_BY_TARGET','production_target':owners[MEMBERS[0]],
        'rule':'PHYSICAL_HOST_COLLAR_AND_DOUBLE_FINGER_REGISTRATION','production_authorized':False,
        'relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY','instruction_context':analysis['instructionContext'],
        'connection_context':analysis,'required_appearance_correction':later}
    assignment={p:{'canonical_part':'41532','canonical_color_id':'0','relationship':'CONFIRMED_DIGITAL_COMPOSITE_PROXY',
        'allocation_id':allocation['id'],
        'instruction_context':analysis['instructionContext'],'connection_context':analysis,
        'required_appearance_correction':later,'inventory_proof':{'set':'7693','canonical_part':'41532',
        'canonical_color_id':'0','official_quantity':1,'source_parts':MEMBERS}} for p in MEMBERS}
    result={'schema':'t084-7693-hinge-registration.v1','production_authorized':False,
        'cases':{c:{'status':'PROVED','before':'TECHNICAL_GEOMETRY_REQUIRED','after':'PRODUCTION_GATE_ONLY',
                    'source_parts':[MEMBERS[0] if c.endswith('0555') else MEMBERS[1]]} for c in sorted(CASES)},
        'analysis':analysis,'evidence_files':analysis['evidence_files'],
        'new_proofs':{'composite_allocations':[allocation], 'instruction_correspondence_extensions':[
            {'id':'7693-hinge:'+c,'case_id':c,'assignments':{p:assignment[p]},
             'rule':'ONE_FACTORY_HINGE_SLOT_WITH_DISTINCT_RED_AXLE_RESERVED'}
             for c,p in [('identity:0555',MEMBERS[0]),('identity:0490',MEMBERS[1])]]},
        'blocking_later':[{'id':'PRODUCTION_HINGE_HOST_FIT_7693_41532','set':'7693','canonical_part':'41532',
            'source_parts':MEMBERS,'classification':'BLOCKING_LATER','production_authorized':False,
            'required_evidence':later,'fit_pose':'OPEN','appearance':'OPEN','canonical_mesh_available':True}]}
    w.write(FILE,result)
    cascade(result)
    return result


def cascade(result, destination=None):
    dest=destination or OUT/'reconciliation-snapshot';dest.mkdir(parents=True,exist_ok=True)
    for name in ['review-data.json','review-overrides.v1.json']:shutil.copyfile(PRIOR/name,dest/name)
    evidence=copy.deepcopy(w.read(PRIOR/'automated-resolution/decisions.json'))
    for f,rows in result['new_proofs'].items():evidence.setdefault(f,[]).extend(rows)
    evidence.setdefault('technical_followup_gates',[]).extend(result['blocking_later'])
    evidence['evidence_files'].update(result['evidence_files']);evidence['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(dest/'automated-resolution/decisions.json',evidence)
    before_queue=w.read(PRIOR/'queue-reduction.json');before=blocking(before_queue)
    require(len(before)==90,'baseline must be current90, not previous93/100')
    saved=w.OUT,reducer.OUT
    try:
        w.OUT=reducer.OUT=dest
        resolver.current_evidence()
        with redirect_stdout(io.StringIO()):reducer.build();w.rebuild()
        queue=w.read(dest/'queue-reduction.json');remaining=blocking(queue)
        require(before-remaining==CASES and not remaining-before,'cascade must close exactly two proved cases')
        rows={r['id']:r for r in queue['part_cases']+queue['assembly_cases']}
        old_rows={r['id']:r for r in before_queue['part_cases']+before_queue['assembly_cases']}
        require(all(rows[c]==old_rows[c] for c in before-CASES),'off-scope blocker changed')
        require(queue['summary']['all_source_cases_preserved'],'source case coverage lost')
        data=w.read(dest/'review-data.json');human=w.read(dest/'review-overrides.v1.json')
        covered=resolver.whole_target_coverage(evidence,data,human)
        manifests=w.read(dest/'reviewed-production-manifest-candidates.json')
        prior=w.read(PRIOR/'reviewed-production-manifest-candidates.json')['manifests']
        require(len(manifests['manifests'])==34 and manifests['production_authorized'] is False,'manifest scope changed')
        readiness={};en=w.read(w.ENRICH)
        for key,m in manifests['manifests'].items():
            included={p['source_part'] for p in m['included_source_parts']}
            require(included=={p['source_part'] for p in prior[key]['included_source_parts']},'source ownership changed')
            ids=[p['source_part'] for p in m['included_source_parts']+m['excluded_or_pending_source_parts']]
            require(len(ids)==len(set(ids)) and set(ids)=={p['source_part'] for p in en['models'][m['set']]['parts']}
                    and m['coverage'],'exact source coverage failed')
            require(m['source_file_sha256']==prior[key]['source_file_sha256'] and m['production_authorized'] is False,
                    'source provenance/authorization changed')
            # These existing additive gate annotations are outside w.rebuild's
            # core manifest fields; retain them verbatim across the new overlay.
            if 'technical_followup_gates' in prior[key]:
                m['technical_followup_gates']=copy.deepcopy(prior[key]['technical_followup_gates'])
            if set(MEMBERS)<=included:
                m.setdefault('technical_followup_gates',[]).extend(result['blocking_later'])
            else:require(m==prior[key],'off-scope manifest changed')
            pids=manifest_part_blockers(queue,included,covered)
            aids=[a['id'] for a in queue['assembly_cases'] if a['priority'] not in CLOSED and a['set']==m['set']]
            unknown=[p['source_part'] for p in m['included_source_parts'] if not p.get('canonical_identity')]
            complete=bool(included) and not(pids or aids or unknown)
            states={rows[c]['priority'] for c in pids+aids}
            stage='RECONCILIATION_COMPLETE' if complete else ('RECONCILIATION_BLOCKED_BY_OBTAINABLE_EVIDENCE'
                if states and states<={'TECHNICAL_GEOMETRY_REQUIRED','FLEX_PATH_REQUIRED'} else 'RECONCILIATION_BLOCKED_BY_UNAVAILABLE_EVIDENCE')
            readiness[key]={'set':m['set'],'target':m['target'],'reconciliation_stage':stage,
                'ready_for_production_geometry_work':complete,'readiness_classification':'READY_FOR_PRODUCTION_GEOMETRY_WORK' if complete else 'NOT_READY',
                'blocker_case_ids':sorted(pids+aids),'unknown_identity_source_parts':unknown,'production_authorized':False,
                'readiness_is_not_production_authorization':True}
        previous=w.read(BASE/'manifest-readiness.json')['manifests']
        require(all(readiness[k]['ready_for_production_geometry_work'] for k,v in previous.items() if v['ready_for_production_geometry_work']),
                'existing complete manifest regressed')
        newly=[k for k,v in readiness.items() if v['ready_for_production_geometry_work'] and not previous[k]['ready_for_production_geometry_work']]
        counts=dict(Counter(rows[c]['priority'] for c in sorted(remaining)))
        summary={'before':w.read(BASE/'cascade-audit.json')['after'],'after':{**counts,'unresolved':len(remaining),
                 'complete_manifests':sum(v['ready_for_production_geometry_work'] for v in readiness.values())},
                 'closed_cases':sorted(CASES),'investigated_cases':2,'newly_ready':newly,'production_authorized':False,
                 'exact_source_parts':sum(len(m['parts']) for m in en['models'].values()),'source_models':len(en['models']),
                 '61680':'UNCHANGED_OPEN','no_production_started':True}
        updated=copy.deepcopy(w.read(BASE/'dependency-graph.json'))
        updated.update(schema='t084-static-dependency-graph.7693-hinge-overlay.v1',baseline_graph_sha256=w.sha(BASE/'dependency-graph.json'),
                       current_blocker_case_nodes=sorted(remaining),closed_in_this_batch=sorted(CASES),production_authorized=False)
        for d in updated['evidence_nodes']:
            current=set(d['case_ids']) & remaining;d['current_blocker_case_ids']=sorted(current)
            d['current_states']=dict(Counter(rows[c]['priority'] for c in sorted(current)))
            if set(d['case_ids']) & CASES:d['hinge_registration_findings']=[result['cases'][c] for c in sorted(CASES)]
        updated['current_edges']=[e for e in updated['edges'] if e[0] in remaining or e[1] in remaining]
        updated['current_connected_components']=graph.components(updated['current_edges'])
        w.write(dest/'reviewed-production-manifest-candidates.json',manifests)
        if destination is None:
            w.write(OUT/'manifest-readiness.json',{'summary':summary,'manifests':readiness,'production_authorized':False})
            w.write(OUT/'dependency-graph.json',updated);w.write(OUT/'cascade-audit.json',summary)
        return summary,updated,readiness
    finally:w.OUT,reducer.OUT=saved


if __name__=='__main__':
    build();print(json.dumps(w.read(OUT/'cascade-audit.json')))
