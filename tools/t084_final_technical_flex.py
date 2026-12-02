#!/usr/bin/env python3
"""Final offline thirteen-case physical-witness audit; never generates an asset.

Checks physical sections and source cuts, including counterexamples to unique
registration. Unproved registrations remain blockers. Earlier ledgers are inputs.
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
import t084_7693_hinge_evidence as hinge
import t084_technical_flex_pass as previous

w, frames, resolver, reducer, graph = hinge.w, hinge.frames, hinge.resolver, hinge.reducer, hinge.graph
ROOT, OFFICIAL, SOURCE = w.ROOT, hinge.OFFICIAL, hinge.SOURCE
PRIOR_OUT = hinge.OUT
PRIOR = PRIOR_OUT/'reconciliation-snapshot'
OUT = ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06'
FILE = OUT/'physical-witness-audit.json'
CASES = {'identity:0566','identity:0567','identity:0414','identity:0269','identity:0417',
         '7314:source-assembly:1','7314:source-assembly:2','identity:0446','identity:0416',
         '7313:source-assembly:3','7313:source-assembly:4','7649:source-assembly:2','7649:source-assembly:11'}
SETS = ['7312','7313','7314','7316','7649']
require, near, point = hinge.require, hinge.near, hinge.point


def section_refs(name, files):
    text = hinge.geometry(name, files)
    return [(line, *frames.reference(line)) for line in text.splitlines() if line.startswith('1 ')]


def placed(placements, num):
    rows = placements[str(num)]['rows']
    require(len(rows)==1 and rows[0].startswith('1 '), 'whole rigid placement required')
    m,name = frames.reference(rows[0])
    return np.array(m),name


def feature(m, datum, axis, **fields):
    return {**fields, 'datum':point(m,datum).tolist(), 'axis':frames.unit(np.asarray(m)[:3,:3]@axis)}


def fairings(native, placements, files):
    # Check shaft, bore and stop surfaces omitted by the old generic primitive
    # scan. Explicit mold sections define these features, not nearest vertices.
    text6553=hinge.geometry('6553.dat',files)
    require('1 16 0 0 0 0 0 -1 0 1 0 1 0 0 bush0.dat' in text6553,
            '6553 transverse axle socket changed')
    require('50' in text6553, '6553 shaft tip section absent')
    hinge.geometry('32014.dat',files);hinge.geometry('32062.dat',files)
    hinge.geometry('s/32013s01.dat',files)
    require('0 0 29' in (OFFICIAL/'parts/s/32013s01.dat').read_text(), 'angled connector seat changed')
    parts={p['id']:p for p in native['parts']}
    hosts=[]
    for p in native['parts']:
        if p['design_id'] not in {'6553','32014','32062'}:continue
        num=p['id'].split(':')[1];m,name=placed(placements,num)
        fields={'source_part':'7316:'+p['id'],'design':p['design_id'],
                'native_rigid':next(r['id'] for r in native['rigids'] if p['id'] in r['members'])}
        if p['design_id']=='6553':
            hosts += [feature(m,[0,0,0],[1,0,0],kind='transverse_axle_socket',stop_interval_ldu=[-10,10],**fields),
                      feature(m,[0,20,0],[0,1,0],kind='external_1.5L_axle_shoulder',tip_local=[0,50,0],**fields)]
        elif p['design_id']=='32062':
            hosts += [feature(m,[0,0,0],[1,0,0],kind='2L_axle',end_interval_ldu=[-20,20],**fields)]
        else:
            hosts += [feature(m,[0,0,0],[1,0,0],kind='central_pin_hole',**fields)]
            halves=[np.array(ref) for line,ref,child in section_refs('32014.dat',files)
                    if child=='s/32013s01.dat']
            require(len(halves)==2,'two independently oriented angle-connector halves required')
            for index,half in enumerate(halves):
                hosts += [feature(m,point(half,[0,0,30]),half[:3,:3]@[0,0,-1],
                    kind=f'angled_axle_socket_{index}',canonical_half_transform=half.tolist(),**fields)]
    pair=[]
    for num,canonical in [(152,'32190'),(154,'32191')]:
        m,name=placed(placements,num)
        source=frames.primitives(OFFICIAL,name,evidence_files=files)
        target=frames.primitives(OFFICIAL,canonical+'.dat',evidence_files=files)
        require(len(source)==len(target)==4,'four-port handed fairing required')
        near([p['datum'] for p in source],[p['datum'] for p in target],'fairing datum layout changed')
        checks=[]
        for index,p in enumerate(source):
            a=feature(m,p['datum'],p['axis'])
            comparisons=[{'host':b,**frames.coaxial(a,b)} for b in hosts]
            parallel=[c for c in comparisons if c['axis_alignment']>.99999]
            # No acceptance threshold widened to fit a source mismatch.
            exact=[c for c in parallel if c['radial_residual_ldu']<.002 and abs(c['axial_offset_ldu'])<50]
            checks.append({'port_index':index,'world':a,'typed_physical_seats':exact,
                           'parallel_seat_checks':parallel,
                           'signed_source_target_axis_dot':float(np.dot(p['axis'],target[index]['axis']))})
        require(not any(c['typed_physical_seats'] for c in checks),'new physical seat found; analyze before routing')
        rigid=next(r for r in native['rigids'] if f'part:{num}' in r['members'])
        pair.append({'source_part':f'7316:part:{num}','canonical_part':canonical,'source_frame_ldraw':m.tolist(),
                     'source_rigid':rigid['id'],'source_in_body_rigid':rigid['id']=='7',
                     'port_registration':checks,'port_layout_equal':True,
                     'handedness_preserved':bool(np.linalg.det(m[:3,:3])>0),
                     'slot':'7316 printedp11/main19, handed Brown fairing pair',
                     'result':'OPEN — equal hole layout has no physical source-to-host seat'})
    return {'pair':pair,'hosts':hosts,'instruction_step':'printedp11/main19',
            'rigid_id_erratum':'19 is the official main build step; actual native rigid19 contains237–244 and neither fairing. Both fairings are in native rigid7.',
            'residual':'A dimensioned correspondence from each body-rigid7 fairing mounting face to its actual main19 shaft/stop host; source panels have no matching typed shaft/bore seat in the specified host family.'}


def rods(native, placements, files):
    """Show why two clips fix the line, but cannot fix the axial phase."""
    for name in ['4095.dat','63965a.dat','6188.dat','60470a.dat','60470b.dat','clip3.dat','clip6.dat','4589.dat']:
        hinge.geometry(name,files)
    clip=(OFFICIAL/'p/clip3.dat').read_text()
    require('4 2 0 0 -8 0 3.7 0 1.53 -1.53 0 3.7 5-8cyli.dat' in clip,
            'clip cavity centre/axis changed')
    require('4 2 0 0 -8 0 -3.69552 0 -1.53073 -1.53073 0 3.69552 5-8cyli.dat'
            in (OFFICIAL/'p/clip6.dat').read_text(),'source C-clip cavity frame changed')
    cone=(OFFICIAL/'parts/4589.dat').read_text()
    require('0 0 0 4 0 0 0 12 0 0 0 4 4-4cyli.dat' in cone,'cone bore changed')
    rows=[]
    for rod,cone_num,host in [(278,281,225),(280,279,224)]:
        rm,rn=placed(placements,rod);cm,cn=placed(placements,cone_num);hm,hn=placed(placements,host)
        require(rn=='4095.dat' and cn=='6188.dat' and hn=='60470b.dat','rod/clip/cone boundary changed')
        rel=np.linalg.inv(rm)@hm;cone_rel=np.linalg.inv(rm)@cm
        centres=[point(rel,[x,2,-20]) for x in [-10,10]]
        axis=frames.unit(rel[:3,0]);require(abs(axis[1])>.99999,'clip axis not parallel to bar')
        near(centres[1]-centres[0],[0,20 if rod==278 else -20,0], 'two clip stations changed')
        require(all(abs(p[0])<.002 and abs(p[2]-.2)<.002 for p in centres),
                'source clip radial datum changed')
        near(cone_rel[:3,3],[0,5.2,0],'source cone insertion origin changed')
        # 8-LDU-wide U-clips, verified by the opposed x=-4,+4 side faces.
        interval=[min(c[1] for c in centres)-4,max(c[1] for c in centres)+4]
        lower,upper=interval[1]+8,interval[0]+104
        require(upper-lower>60,'axial freedom counterexample absent')
        alternatives=[]
        for phase in [0.,10.]:
            require(phase-104<=interval[0] and phase-8>=interval[1], 'counterexample not inside both clips')
            alternatives.append({'rod_stop_phase_ldu':phase,'canonical_long_shaft_interval':[phase-104,phase-8],
                                 'both_clips_supported':True,'cone_can_translate_with_rod':True})
        # Native cone is a separate rigid whose only joint is to this rod.
        joints=[j for j in native['mechanical_candidates'] if f'part:{cone_num}' in j['members']]
        require(len(joints)==1 and set(joints[0]['members'])=={f'part:{cone_num}',f'part:{rod}'},
                'cone acquired an independent fixed-body seating witness')
        rows.append({'source_part':f'7649:part:{rod}','canonical_part':'63965','canonical_geometry':'63965a.dat',
                     'clip_host':f'7649:part:{host}','cone':f'7649:part:{cone_num}',
                     'host_in_rod_frame':rel.tolist(),'cone_in_rod_frame':cone_rel.tolist(),
                     'physical_clip_centres_in_rod_frame':[c.tolist() for c in centres],
                     'radial_source_mold_datum_difference_ldu':.2,
                     'clip_support_interval_ldu':interval,'allowable_canonical_axial_phase_interval_ldu':[lower,upper],
                     'nonunique_axial_registration_witnesses':alternatives,
                     'source_short_tip_in_cone_ldu':12-5.2,
                     'source_geometry':{'shaft_radius':4,'stop_radius':6,'long_interval':[-120,-4],'stop':[-4,0],'short_interval':[0,12]},
                     'canonical_geometry':{'shaft_radius':4,'stop_radius':6,'long_interval':[-104,-8],'stop':[-8,0],'short_interval':[0,16]},
                     'cone_round_bore':{'radius':4,'interval':[0,12],'farther_profile':'axlehole, not an assumed circular bore'},
                     'instruction_step':'7649 book1 printedp33/main24,2x rod+TransLightBlue cone',
                     'result':'OPEN — typed clip/cone roles identified, axial stop phase and cone insertion depth not fixed'})
    return {'installations':rows,'residual':'An independently fixed axial stop/shoulder relative to each60470 clip host and measured63965-to4589 insertion depth; two clips constrain an axis but admit at least the0/10LDU phase alternatives. The source cone moves with the rod and cannot supply that missing datum.'}


def flex_run(native, num, adapter, host_num, placements, files):
    raw=previous.measured_flex(native,num)
    parts={p['id']:p for p in native['parts']};p=parts[f'part:{num}']
    terminal_bones={p['bones'][0]['id'],p['bones'][-1]['id']}
    terminal_rigids=[r for r in native['rigids'] if set(r['bone_refs'])&terminal_bones]
    rigid_summaries=[]
    for r in terminal_rigids:
        unrelated=[pid for pid in r['members'] if pid!=p['id']]
        rigid_summaries.append({'rigid':r['id'],'terminal_bone_refs':sorted(set(r['bone_refs'])&terminal_bones),
                                'non_hose_parts':unrelated,'shared_body_is_not_a_host_selection':bool(unrelated)})
    record={**raw,'terminal_rigid_summaries':rigid_summaries,
            'nominal_12L_authority':'30527c02.dat (758c01/DarkGray ends)' if native['set']=='7312' else '30527c01.dat (758c03/Black ends)',
            'canonical_end_origin_span_ldu':224,'canonical_757_bore':{'radius':4,'depth':16},
            'canonical_760_bore':{'radius':4,'depth':8},'path_rescaled':False,'production_geometry_generated':False}
    if p['design_id']=='57539':
        record.update(source_virtual_handle_convention={'historical_tool':'t084_materialize_lsynth.hose_section_rows',
            'handle_length_ldu':20,'section_end_origin_span_ldu':340,'needs_endpoint_validation':True},
            nominal_source_bone_length_ldu=raw['bone_polyline_studs']*20,
            source_end_origin_curve_studs_under_historical_convention=raw['bone_polyline_studs']-2)
    else:
        record['64230_endpoint_handle_semantics_verified']=False
    am,an=placed(placements,adapter);hm,hn=placed(placements,host_num)
    rel=np.linalg.inv(am)@hm
    hinge.geometry(an,files);hinge.geometry(hn,files)
    adapter_joints=[j for j in native['mechanical_candidates'] if f'part:{adapter}' in j['members']]
    record['adapter']={'source_part':f'{native["set"]}:part:{adapter}','design':parts[f'part:{adapter}']['design_id'],
        'joints':[previous.joint_summary(j) for j in adapter_joints],
        'candidate_host':f'{native["set"]}:part:{host_num}','host_design':parts[f'part:{host_num}']['design_id'],
        'host_in_adapter_frame':rel.tolist(),'physical_seating_proven':False}
    if an=='4274.dat' and hn in {'3700.dat','6541.dat'}:
        # Independently inspect actual pin-to-Technic-brick bore; .5LDU is
        # retained as a failed physical datum, not hidden in a widened tolerance.
        pin=feature(np.eye(4),[0,0,0],[1,0,0])
        seats=[{**port,'registration':frames.coaxial(pin,port)} for port in frames.primitives(OFFICIAL,hn,rel.tolist(),files)]
        require(len(seats)==2 and all(abs(s['registration']['radial_residual_ldu']-.5)<.002 for s in seats),
                'halfpin host radial datum changed')
        record['adapter']['physical_bore_checks']=seats
        record['adapter']['stop_plane_in_adapter_frame']=[0,0,0]
        record['adapter']['source_pin_vs_host_radial_datum_difference_ldu']=.5
    record['remaining_witness']='Both canonical tabbed cap-to-host seating frames, including insertion direction/depth, and this installation’s12L length-preserving centerline. The native curve has a different profile/length; no new curve is implied by two endpoints.'
    return record


def analyze():
    files={str(Path(__file__).resolve()):w.sha(Path(__file__))}
    baseline=w.read(OUT/'baseline-cases.json');require(set(baseline)==CASES,'scope must remain exactly13 cases')
    native={};placements={}
    for sid in SETS:
        model=next(m for m in w.read(w.QA)['models'] if m['set']==sid)
        source=SOURCE/model['source_file'];cache=w.OUT/'remaining-closure-pass'/f'{sid}-native.json'
        native[sid]=w.read(cache);native[sid]['set']=sid
        fresh=json.loads(json.dumps(lego_prepare.read_lxf(source)[0]));fresh['set']=sid
        require(w.sha(source)==model['source_sha256'] and previous.same_native(native[sid],fresh),'source snapshot mismatch')
        pp=w.CONVERTED/f'{sid}-provenance.json';placements[sid]={p['ref']:p for p in w.read(pp)}
        for path in [source,cache,pp]:files[str(path)]=w.sha(path)
    cat=hinge.load_catalog(w.CSV,SETS)
    inventories={s:hinge.inventory_for(s,*cat[:4])[0] for s in SETS}
    for name,digest in w.read(w.RECON)['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz');require(w.sha(path)==digest,'pinned inventory changed');files[str(path)]=digest
    for name in ['30527c01.dat','30527c02.dat','757.dat','760.dat','57539.dat','4274.dat','71923.dat']:
        hinge.geometry(name,files)
    # Profile names are not interchangeable across the two catalog systems.
    require('Rebrickable 758c03' in (OFFICIAL/'parts/30527c01.dat').read_text(),'Black cap mapping changed')
    require('Rebrickable 758c01' in (OFFICIAL/'parts/30527c02.dat').read_text(),'DarkGray cap mapping changed')
    groups={'7316-handed-seats':fairings(native['7316'],placements['7316'],files),
            '7649-rod-stop-phase':rods(native['7649'],placements['7649'],files)}
    runs={}
    for sid,specs in [('7312',[(74,75,18),(76,77,10)]),('7314',[(0,1,3),(77,78,59)]),
                      ('7313',[(0,49,31),(14,137,26)])]:
        runs[sid]=[flex_run(native[sid],*spec,placements[sid],files) for spec in specs]
        expected='758c01' if sid=='7312' else '758c03'
        require([(x['part_num'],x['quantity']) for x in inventories[sid] if x['part_num'].startswith('758c')]==[(expected,2)],
                'competing tabbed hose slot')
    groups['7312-7314-tabbed-runs']={'runs':{s:runs[s] for s in ['7312','7314']},
        'official_slots':{'7312':'printedp8/main15,2x DarkGray-ended12L','7314':['printedp8/armA10','printedp13/armB10']},
        'residual':'One verified cap/host frame pair and installed224LDU cap-origin path per slot; the19L/17L source donor cannot be rescaled to produce either12L installation.'}
    groups['7313-tabbed-runs']={'runs':runs['7313'],'official_slots':'printedp7/main16,2x, completedp8/main17',
        'residual':'Register both757/760 cap seats on the body/arm hosts, replacing the4274/64230 interface; then supply each installed12L centerline. 8.525L raw bone spans and shared rigid17 do not determine that path.'}
    en=w.read(w.ENRICH)
    sample_specs=[('7314','30527',[(1,203),(2,204)]),('7313','30527',[(3,205),(4,206)]),
                  ('7649','71923',[(2,47),(11,771)])]
    samples={}
    for sid,design,specs in sample_specs:
        previous.detached(native[sid],design,[n for _,n in specs])
        for group,num in specs:
            cid=f'{sid}:source-assembly:{group}';pid=f'{sid}:part:{num}'
            require({p['source_part'] for p in en['models'][sid]['parts'] if p['semantic_assembly']==cid}=={pid},'template boundary changed')
            samples[cid]={'source_part':pid,'native':previous.part(native[sid],num),'joint_count':0,
                'installed_slots_proven':0,'surplus_proven':False,
                'copy_binding_present':False,'status':'OPEN','slot_budget':2}
    groups['7649-two-14L-arches']={'templates':[samples[c] for c in sorted(samples) if c.startswith('7649:')],
        'inventory':[x for x in inventories['7649'] if x['part_num'].startswith('78c')],
        'source_installed_hose_parts':[p['id'] for p in native['7649']['parts'] if p['design_id'] in {'72504','55668','57539','64230'}],
        'official_slots':'book2 printedp18/main24 assembles sphere; p19/main25 installs2xBlack78c14 arches',
        'copy_permutation_witness':[['part:47','part:771'],['part:771','part:47']],
        'residual':'The installed14L endpoint pair and path for each sphere/body arch, plus a native copy/slot tag (or proof both slots are already allocated). Both source71923 samples are unjointed straight single-bone objects; the two copy permutations remain indistinguishable.'}
    require(not groups['7649-two-14L-arches']['source_installed_hose_parts'],'installed path appeared; investigate it')
    studio={}
    for name,header in [('4095',(0,13)),('63965',(0,13)),('44352',(0,2)),('44353',(0,2)),
                        ('6553',(0,7)),('30527c01',(0,12)),('30527c02',(0,12)),('57539',(0,13))]:
        path=hinge.STUDIO/(name+'.conn');raw=path.read_bytes();files[str(path)]=w.sha(path)
        require(struct.unpack('<HH',raw[:4])==header,'bounded first connectivity record changed')
        values=struct.unpack('<12f',raw[4:52])
        studio[name]={'first_header':list(header),'first_frame_floats':list(values),
            'first_datum':list(values[9:]),'remaining_variable_records_interpreted':False,
            'connector_semantics_authority':'Independently matched DAT surface; no invented generic binary schema'}
    # Studio connectivity still refers to the old18LDU stub; never use that
    # metadata to overwrite the pinned corrected63965a16LDU geometry.
    studio_rod=Path('/Applications/Studio 2.0/ldraw/parts/63965.dat')
    files[str(studio_rod)]=w.sha(studio_rod)
    require('0 18 0' in studio_rod.read_text() and studio['63965']['first_datum']==[0.,18.,0.],
            'Studio rod shell/connector comparison changed')
    near(studio['6553']['first_datum'],[0,50,0],'6553 shaft tip corroboration')
    near(studio['44352']['first_datum'],[0,-30,-20],'source fairing port corroboration')
    groups['7649-rod-stop-phase']['studio_revision_difference']={
        'studio_short_stub_ldu':18,'pinned_corrected_short_stub_ldu':16,
        'studio_metadata_is_not_a_new_insertion_witness':True}
    results={}
    assignments=[('7316-handed-seats',['identity:0566','identity:0567']),('7649-rod-stop-phase',['identity:0414']),
        ('7312-7314-tabbed-runs',['identity:0269','identity:0417','7314:source-assembly:1','7314:source-assembly:2']),
        ('7313-tabbed-runs',['identity:0446','identity:0416','7313:source-assembly:3','7313:source-assembly:4']),
        ('7649-two-14L-arches',['7649:source-assembly:2','7649:source-assembly:11'])]
    for cluster,cs in assignments:
        for cid in cs:
            results[cid]={'case_id':cid,'status':'OPEN','classification':baseline[cid]['priority'],
                'cluster':cluster,'residual_witness':groups[cluster]['residual'],
                'investigation_status':'PARKED_EXISTING_CORPUS_INSUFFICIENT',
                'resume_only_with':'New measured host/stop or installed path/copy witness for this exact installation',
                'production_authorized':False}
            if cid in samples:results[cid]['sample']=samples[cid]
    detailed={
        'identity:0566':'7316:part:152→32190: a host-entry/stop frame for the right-handed official main19 slot. Its four source hole axes currently meet no typed6553/32014/32062 seat; native rigid7 membership is not that connection.',
        'identity:0567':'7316:part:154→32191: the independent left-handed main19 host-entry/stop frame. Mirror shell and hole layout alone do not select the host/entry side.',
        'identity:0414':'7649:parts278/280→twoWhite63965: each60470b double clip fixes the bar line (retained0.2LDU source datum difference) but leaves >60LDU axial freedom; the cones281/279 have no independent body anchor. Need axial stop and63965-to4589 seating-depth witness for each slot.',
        'identity:0269':'7312:74/76 and7314:0/77: four independently registered757/760 tab-cap endpoint pairs and four installed12L centerlines. Current57539 curves are19L /17L under the historical handle convention; no length-preserving12L runs exist in the recorded native paths.',
        'identity:0417':'7314:1/78: determine whether each4274 stud/pin proxy is consumed by the757 cap or an independent connector at6541 hosts3/59. Physical source pin/bore radial datums differ0.5LDU; both complete12L allocation chains must precede cap attribution.',
        'identity:0446':'7313:0/14: two independent757/760 endpoint seating frames and installed12L runs for p7/main16. Raw64230 polylines measure170.5LDU/8.525L; the shared body rigid17 does not supply the tabbed cap/end roll or the missing12L centerline.',
        'identity:0416':'7313:49/137: resolve4274-to757 cap boundary and insertion/stop at3700 hosts31/26 (source radial datum differs0.5LDU), then bind each to its proven12L run. No separate halfpin inventory slot or complete hose allocation currently proves exclusion/consumption.'}
    for cid,sample in samples.items():
        sid=cid.split(':')[0]
        detailed[cid]=(sample['source_part']+': no native copy/installed-slot binding. ' +
            ('Supply both sphere/body cap-seat pairs and14L arches (7649 book2 p19/main25), or prove both slots consumed elsewhere. The47/771 permutation and unjointed single-bone samples do not prove surplus.' if sid=='7649' else
             f'Prove both installed12L runs and their unique inventory allocation in{sid}, then determine whether this loose30527 is surplus. No surplus conclusion may precede those two allocations.'))
    for cid,note in detailed.items():results[cid]['residual_witness']=note
    # Exact existing instruction bytes only, no new network/candidate searches.
    refs=w.OUT/'ownership-instruction-pass/references'
    paths=[refs/'7316/p-11.png',refs/'7316/p-10.png',refs/'7313/p-07.png',refs/'7313/p-08.png',
           refs/'7314/p-08.png',refs/'7314/p-13.png',refs/'7649-b1/p-33.png',refs/'7649-b2/p-18.png',refs/'7649-b2/p-19.png',
           w.OUT/'pins-ownership-pass/references/7312.pdf',w.OUT/'pins-ownership-pass/references/7312-partial-contact.png',
           w.OUT/'ribbed-hose-pass/references/7316.pdf',refs/'7313.pdf',
           ROOT/'ArtSource/M85/T083/ReconMechRPV1/References/lego_7314_official_instructions.pdf',
           w.OUT/'blocker-resolution/references/7649-book1.pdf',w.OUT/'whole-substitution-pass/references/7649-book2.pdf',
           PRIOR/'automated-resolution/decisions.json',PRIOR/'queue-reduction.json',w.RECON,w.QA,w.ENRICH,
           OUT/'baseline-cases.json',Path(previous.__file__),Path(frames.__file__),Path(hinge.__file__)]
    for path in paths:files[str(path)]=w.sha(path)
    return {'schema':'t084-final-13-physical-witness-audit.v1','completed_date':'2026-10-07',
        'production_authorized':False,'scope':sorted(CASES),'cases':results,'clusters':groups,
        'samples':samples,'inventory':inventories,'studio_fixed_first_records':studio,'new_proofs':{},'blocking_later':[],
        'evidence_files':files,'parked_excluded':['identity:0164','7648/57702'],
        'interpretation':'Zero closures is a physical-witness result, not a mesh-missing waiver or reclassification to manufacture progress.'}


def cascade(result,destination=None):
    dest=destination or OUT/'reconciliation-snapshot';dest.mkdir(parents=True,exist_ok=True)
    for name in ['review-data.json','review-overrides.v1.json']:shutil.copyfile(PRIOR/name,dest/name)
    evidence=copy.deepcopy(w.read(PRIOR/'automated-resolution/decisions.json'))
    evidence['evidence_files'].update(result['evidence_files']);evidence['evidence_files'][str(FILE)]=w.sha(FILE)
    w.write(dest/'automated-resolution/decisions.json',evidence)
    before_queue=w.read(PRIOR/'queue-reduction.json');before=hinge.blocking(before_queue)
    require(len(before)==88,'current88 baseline required')
    saved=w.OUT,reducer.OUT
    try:
        w.OUT=reducer.OUT=dest;resolver.current_evidence()
        with redirect_stdout(io.StringIO()):reducer.build();w.rebuild()
        queue=w.read(dest/'queue-reduction.json');remaining=hinge.blocking(queue)
        require(remaining==before and queue==before_queue,'unproved cases must not close or reroute')
        manifests=w.read(dest/'reviewed-production-manifest-candidates.json')
        prior=w.read(PRIOR/'reviewed-production-manifest-candidates.json')
        en=w.read(w.ENRICH)
        for key,m in manifests['manifests'].items():
            if 'technical_followup_gates' in prior['manifests'][key]:
                m['technical_followup_gates']=copy.deepcopy(prior['manifests'][key]['technical_followup_gates'])
            ids=[p['source_part'] for p in m['included_source_parts']+m['excluded_or_pending_source_parts']]
            require(len(ids)==len(set(ids)) and set(ids)=={p['source_part'] for p in en['models'][m['set']]['parts']}
                    and m['coverage'] and m['production_authorized'] is False,'source coverage/authorization failed')
        require(manifests==prior,'negative findings must preserve every manifest and source ownership')
        w.write(dest/'reviewed-production-manifest-candidates.json',manifests)
        ready=copy.deepcopy(w.read(PRIOR_OUT/'manifest-readiness.json')['manifests'])
        require(len(ready)==34 and sum(x['ready_for_production_geometry_work'] for x in ready.values())==15,'readiness changed')
        counts=dict(Counter(r['priority'] for r in queue['part_cases']+queue['assembly_cases'] if r['id'] in remaining))
        summary={'before':w.read(PRIOR_OUT/'cascade-audit.json')['after'],
            'after':{**counts,'unresolved':88,'complete_manifests':15},'investigated_cases':13,
            'closed_cases':[],'newly_ready':[],'production_authorized':False,
            'exact_source_parts':sum(len(m['parts']) for m in en['models'].values()),'source_models':len(en['models']),
            'all34_manifests_recomputed':True,'all34_core_manifests_byte_identical':True,
            '61680':'UNCHANGED_OPEN_NOT_REINVESTIGATED','7648':'UNCHANGED_NOT_REINVESTIGATED','no_production_started':True}
        updated=copy.deepcopy(w.read(PRIOR_OUT/'dependency-graph.json'))
        updated.update(schema='t084-static-dependency-graph.final-13-witness-audit.v1',
            baseline_graph_sha256=w.sha(PRIOR_OUT/'dependency-graph.json'),closed_in_this_batch=[],
            current_blocker_case_nodes=sorted(remaining),final_actionable_batch_findings=result['cases'])
        for d in updated['evidence_nodes']:
            cs=set(d['case_ids'])&CASES
            if cs:d['final_physical_witness_findings']=[result['cases'][c] for c in sorted(cs)]
        updated['current_edges']=[e for e in updated['edges'] if e[0] in remaining or e[1] in remaining]
        updated['current_connected_components']=graph.components(updated['current_edges'])
        if destination is None:
            w.write(OUT/'cascade-audit.json',summary);w.write(OUT/'dependency-graph.json',updated)
            w.write(OUT/'manifest-readiness.json',{'summary':summary,'manifests':ready,'production_authorized':False})
        return summary,updated,ready
    finally:w.OUT,reducer.OUT=saved


def build():
    result=analyze();w.write(FILE,result);cascade(result)
    print(json.dumps(w.read(OUT/'cascade-audit.json')))


if __name__=='__main__':build()
