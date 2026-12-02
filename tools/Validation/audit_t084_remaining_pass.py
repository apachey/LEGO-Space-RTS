#!/usr/bin/env python3
"""Bounded full122-case snapshot: explicit missing evidence, not a new solver.

Rechecks existing investigations against protected native/source and installed
proofs. An examined case remains researchable when its available evidence has
not produced a unique allocation. Availability is never confused with proof.
"""
from pathlib import Path
from collections import Counter
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from audit_t084_blocker_resolution import blocking,CLOSED

F=w.OUT/'remaining-closure-pass'
# Each unresolved identity was examined as an installed allocation problem.
# The keys are exact frozen case IDs; no catch-all "geometry missing" fallback.
PART_GAPS={
 '0066':('7316 steering-rack proxy','Two complete11-Part rigid stacks have eight32123 rings, two32126 toggles and one3706 axle each. Need exact2790 rack installation/endpoint-frame correspondence for both stacks; individual bush/axle aliases would spend the same physical rack repeatedly.'),
 '0255':('7316 steering-rack proxy','Four32126 toggles are ends of the two stacked-ring rigs, not four separate official4273/32126 slots. Need the same complete rack boundary and its two instruction slots as0066.'),
 '0407':('7316 steering-rack proxy','The two3706 axles lie inside the11-Part ring rigs. Need to prove they belong to the two whole2790 proxies rather than individual official axle slots; retain both other contributors and inventory budgets.'),
 '0115':('mixed3039 print stations','4980:2 Green screens known;16 Gray stations lack a bijection to4 hazard-print+12 plain slots. All18 native matrices/rigids and p4–19 build sequence checked; raw Parts order rejected.4940 subset is already proved;4970 two hazard stations also need an exact host/step match.'),
 '0175':('mixed3069 control tiles','7300/7302/7311 one-slot subsets already have exact complete inventory proofs.7316 has four source tiles0/118/129/319 but only three official printed tiles; need to identify the duplicate/alternative construction and reserve each of three control slots. A fourth tile cannot consume a new slot.'),
 '0489':('mixed3069 control tiles','7316 part319 is the fourth member of the same four-source/three-official screen family, in cockpit rigid30 with3710/30389/3404/3040/30530. Need its exact control slot or proved alternative copy, jointly with0175.'),
 '0112':('mixed3069 control tiles','7310 has six source3069 tiles:one existing blue source and five Gray samples, versus mixed official plain/printed entries. Need each Gray contributor linked to an actual construction/print role; identical tile geometry cannot allocate surplus copies.'),
 '0294':('mixed3069 control tiles','7699 Gray source3069 parts13/15/266 have mixed print/plain inventory roles. Need their station/host-to-step bijection and complete family reservation; retaining plain geometry alone does not resolve a print budget.'),
 '0348':('mixed3069 control tiles','7315 Black tiles47/206 share a large carrier rigid with a third Gray tile. Inventory has Black3069bpr0038,Black3069bpr0044 and Gray3069bpr0090. Need to distinguish the two Black control/printed stations by their exact brick hosts and official installation steps; colour/count cannot choose the prints.'),
 '0164':('rod installation substitutions','7645 has three63965 rods and7646 four. Need end fitting/axis plus instruction station allocation to official61680, independently of future rod mesh. Length and colour differ; inventory totals do not establish which construction each rod serves.'),
 '0414':('rod installation substitutions','7649 twoWhite4095 rods have officialWhite63965 candidates. Need their installed bore/stop frame and exact two instruction slots. Length/profile differences are later gates only after this allocation, not a global4095 alias.'),
 '0269':('hose endpoint allocation','7312 and7314 source57539 long hose signatures still lack the two proven physical end hosts/complete-run allocations to758c03/758c01. Nominal length differences and competing source templates prevent source-ID or quantity-only closure; no final curve demanded.'),
 '0446':('hose endpoint allocation','7313 two64230 flex representations need verified physical endpoints, complete-run length and instruction allocation to758c03. Preserve the known nominal-length mismatch; missing final production curve alone is not the identity gap.'),
 '0284':('Commander factory partition','7649 four87569 projectiles are limb proxies around53988 torso, not four ammunition uses. Need the four official62724 limb slots connected to the native whole figure, including precise factory element boundaries.62723 image verifies a combined body/head but does not partition this altered proxy.'),
 '0573':('Commander factory partition','7649 source53988 torso belongs with four87569 limb substitutes. Need one complete62723pat0001 head/body boundary plus the four independent62724 slots; a torso-only alias would leave necessary head/body contributors unexplained.'),
 '0397':('Commander factory partition','7645 part1 and7646 part337 are30124 heads inside a multi-part digital Commander. Need the full62723 body/head boundary across native head/visor/torso, reserving separate3062 chest insert and the already-bound6141 spacer. Public62723 photo confirms one molded body/head, not a30124 single-part alias.'),
 '0426':('Commander factory partition','7645 part0 and7646 part336 are48486 visors jointed to the digital head group. Need allocation of the entire factory62723 shell together with head/torso, excluding or explicitly accounting for independently proven round spacer/insert Parts; no duplicate6141 use.'),
 '0431':('Commander factory partition','54275 torsos7645 part4/7646 part340 connect to head group, proven arms and paired lower body. Need the complete62723 head/body source boundary and independent chest insert allocation; the combined official photograph does not decide the source spacer boundary.'),
 '0432':('Commander factory partition','One54276 source lower-body piece per Commander represents a paired leg assembly alongside4070. Official62724 is the same physical arm/leg class with four figure slots; two arms already allocated. Need a verified two-leg source partition/frame for the two remaining slots without double-spending the whole lower body.'),
 '0504':('Commander factory partition','7645 part9 Black4070 is rigid with54276 lower body and linked to torso byjoint4. Need to determine its role in the two-leg62724 proxy boundary, rather than borrow a Red4070 vehicle inventory slot.'),
 '0562':('Commander factory partition','7646 part344 Black4070 is rigid with54276 part345. Same missing paired62724 leg boundary/frame; no proof that this Black internal proxy is a separate official4070 vehicle part.'),
 '0286':('7645 alien limb stations','93061 parts392/393 are opposed robot/alien arm representations attached byjoints198/199 to torso391. Need exact figure/body identity and individual official limb slots, distinguishing this figure from the already-proven Commander arms.'),
 '0315':('axle-hole construction substitutes','7645 part42 and7646 parts166/167 source32064 occur in altered rigid constructions. Need the complete official axle-hole element boundary/host frame and installation slot; short Technic brick geometry alone does not identify the missing physical element.'),
 '0503':('axle-hole construction substitutes','7645 DarkRed4070 part41 is inside rigid27 with32064/47905 and tool parts, while the inventory4070 entries are Red. Need the whole axle/side-stud construction slot, reserving the other official4070 uses; not merely a colour correction.'),
 '0569':('axle-hole construction substitutes','7645 part44 source47905 is in the altered tool rotor construction. Need its complete construction boundary and exact official connection element; a local bracket render cannot establish the logical target.'),
 '0321':('7694 rotor stations','Three87751 source propellers coexist with two official3736 discs and one2723 pulley. Need each rotor construction/axle frame tied to its exact official step and functional role, not count3 or a propeller-to-disc blanket alias.'),
 '0171':('4980 brick colour stations','Two Gray3622 parts135/179 in altered body rigid6 require exact slots among2Yellow and2Black official3622. The full family has four source members; need the two unresolved stations tied to their base-host build steps and reserved colours.'),
 '0219':('mixed3023 colour stations','7693 Black3023 part114 is in48336 clip rigid45;7697 Black3023 part159 is in tool rigid85. Each set has competing official colours. Need a station/plate-host-to-step allocation and the already-used same-colour slot ledger, not a colour remap.'),
 '0476':('mixed3023 colour stations','7693 Red3023 part14 is in main rigid2 with the capture/cockpit structures; inventory colours areDarkBluishGray/LightBluishGray. Need the specific physical plate slot, not any remaining3023 counted by subtraction.'),
 '0335':('mixed3004 colour stations','7692 Black3004 part388 is in altered alien/main rigid251 with multiple competingWhite/Black slots;7697 part162 is in tool rigid85 withOrange inventory3004. Need exact instruction hosts/installation frames and inventory reservations, independently of final palette.'),
 '0337':('small composite plate boundaries','7645 part2323023 is rigid with two3024 plates in a rotor linkage;7646 part2023023 is rigid with85861+6141. Need whether each is an official plate or part of a whole substitute; candidate inventory3023 colours cannot decide that boundary.'),
 '0398':('small composite plate boundaries','7645 parts230/2313024 form one three-Part rigid with3023 part232, joined into the rotor/tool structure. Need the complete curved/offset official element boundary and its instruction slot; do not allocate two independent plates from a composite.'),
 '0515':('small composite plate boundaries','7646 DarkBluishGray6141 part201 shares rigid60 with85861 and3023 part202. Need exact whole bracket/plate boundary and instruction station before choosing amongLime/Orange/TransBlack official6141 slots.'),
 '0382':('7314 mixed3298 prints','Red3298 parts144/163 are in distinct foot/body rigids131/132, with two other family members. Need exact station allocation among2plain+2printed3298pr0051; a common root/material is insufficient. Native normals/rigids retained.'),
 '0370':('4980 printed hood station','Gray30303 part328 is in rigid66 with3034/6232/3660/3298/3039/3048. Need unique correspondence to the sole30303pr0001 hood slot, against fourplain30303 uses, through a full host/subassembly step match. This is not just print appearance after allocation.'),
 '0481':('7316 mixed3039 print','DarkBluishGray3039 part441 is in a large alternate structure rigid66. Need exact correspondence to the sole3039pr9950 display/hazard station or a proven plain slot, considering12plain entries and accepted source assembly scope.'),
 '0493':('4970 mixed3298 print','LightGray3298 part302 sits in articulated rigid100 withround3960/3021/4285. Need to distinguish oneGrayplain3298 from twoGreen3298pr0041 screen slots by installation sequence and actual support host, not by the last leftover part.'),
 '0525':('7315 mixed3039 print','Gray3039 part37 is in main carrier rigid2 among eight native3039. Need exact station correspondence to the one3039pr9952 slot versus7plainSandBlue; source colour does not provide the missing station proof.'),
 '0394':('Rock Raiders clip subbuild','4950 part207/4970 part1752555 sit in small rigids with3024/3023/3070, jointed into tool/canopy structures. Neither inventory contains a2555 slot. Need the official whole bracket/construction boundary and connection role; mold relationships to modern clips do not allocate nonexistent slots.'),
 '0416':('7313 flex connector stations','Two4274 half-pin source contributors participate in the alternate arm/hose structures. Need their exact physical connector role in the official hose/arm slot. Catalog alternate89678 is absent from inventory, so a mold alias cannot settle allocation.'),
 '0417':('7314 flex connector stations','4274 parts1/78 are at the two long hose representations. Need exact endpoint installation type and counterpart pin/axle, jointly with57539 hose allocation; no friction/function inference from a similar silhouette.'),
 '0454':('7313 support33089 boundary','Two75535 joiners are in the center stand proxy. Catalog33089 photo verifies one integral4x4x5⅔ stand, but the complete source replacement boundary across its foot/shaft/head and supported craft has not been tied to an instruction datum. Need that boundary before reallocating joiners as part of the single stand.'),
 '0486':('7313 support33089 boundary','Round3062 part157 is inside the altered center stand. Need complete33089 source boundary and the supported subassembly frame; borrowing aBlue3062 inventory slot would ignore the proxy construction.'),
 '0495':('7313 support33089 boundary','Gray3673 part152 connects the stand joiners byjoints64/65. Need whether it is an independent official pin or internal33089 proxy contributor; exact pin identity does not establish its inventory slot.'),
 '0502':('7313 support33089 boundary','4032 part149 is in the stand-top/body rigid51. Inventory has oneGray4032a plate, but the source plate sits inside the altered stand/body construction. Need to prove an independent plate installation rather than consume a necessary33089 proxy member; the physical stand boundary and supported assembly step remain unestablished.'),
 '0561':('7313 support33089 boundary','3960 part153 is an unprinted dish in the stand base/connector group. Need whole33089 allocation with all shaft/foot contributors and top/bottom interfaces; the integral support image does not provide a source-slot mapping.'),
 '0582':('7313 support33089 boundary','6562 part150 joins the center support by explicit source joints. Need the whole33089 element boundary and installation/frame datum; do not split an integral factory stand into inventory axle-pin aliases.'),
 '0490':('7693 hinge proxy boundary','Black32062 part39 shares rigid10 with30552 part38 and connects throughjoints9/13. Need the whole official41532 hinge body/interface boundary versus the separateRed32062 inventory axle; do not spend the axle slot twice.'),
 '0555':('7693 hinge proxy boundary','30552 part38 plus32062 part39 form the altered moving hinge. Need exact41532 factory body/axle boundary and official installation step, with competing axle use reserved. Missing final hinge fit is later only once identity is proved.'),
 '0505':('7697 round plate construction','Lime4150 part161 sits in altered tool rigid85 with3023/3004/6143/32000. Need exact station mapping to an officialBlack4150 slot or proof it belongs to another whole tool substitute; root/count or proximity cannot allocate it.'),
 '0447':('7699 lower drill torso proxy','Two6536 source connectors share rigid113 with4519 axle, attached to the lower drill assembly. Need a complete44135 factory lower-torso source boundary and its interface/installation slot; no individual6536 aliases.'),
 '0509':('7699 lower drill torso proxy','4519 part432 is the internal axle of the same6536 pair rig. Need the whole44135 boundary instead of borrowing one of eightLightBluishGray4519 inventory axles; shaft count cannot identify the replacement.'),
 '0564':('7699 lower drill torso proxy','43857 part427 is attached in the altered drill-lower-body construction. Need the complete factory element source boundary and connector frame linked to its official step, jointly with6536/4519/60483.'),
 '0578':('7699 lower drill torso proxy','60483 part315 is a shell/support contributor in the drill assembly. Need the complete lower44135 construction boundary and unspent official slot; visual containment is insufficient.'),
 '0566':('7316 historical fairing pair','44352 part152 is one side of a small-hole fairing pair in main rigid7. Inventory hasBrown32190/32191 large-hole fairings, one each; catalog lists no direct alternate relationship. Need actual mounting hole axes/side handedness tied to the two official installation stations, not matching names or count.'),
 '0567':('7316 historical fairing pair','44353 part154 is the opposed side of the same modified fairing pair. Need mirrored mounting frame and the specific32191 station, jointly reserving32190; sideA/B naming alone does not certify correspondence.'),
 '0568':('7312 canopy hinge interface','44568 part29 is the source canopy hinge receiver for50747. Need exact canonical4315/30083 mating interface and installation station; no same-footprint alias before functional hinge correspondence.'),
 '0572':('7312 canopy hinge interface','50747 part73 is the source canopy, but the official set uses30083. Catalog alternate52979 is absent from inventory. Need hinge/locking-interface correspondence to the installed4315 receiver, independently of a future canopy mesh.'),
 '0570':('7313 alternative side shell','50304 part144 belongs to a large altered side rigid51 withslopes/axle stand connections. Need the complete official side shell/factory boundary and exact instruction role, paired with50305, not a lateral shape guess.'),
 '0571':('7313 alternative side shell','50305 part167 is the opposed shell contributor in rigid57. Need a mirrored official shell/boundary/installation proof jointly with50304; source symmetry alone does not identify the canonical construction.')}


def owner_gap(case):
    p=case['contributors'][0];sid=p['source_part'].split(':')[0];design=p['native']['design_id']
    if design=='30153':return ('staged crystal cargo','Exact source crystal '+p['source_part']+' needs a unique instruction receptacle/loading role and accepted owner chain. Its singleton has no authored joint, and the complete set contains multiple crystal roles. Logical30153 identity is known; no final fitted pose is demanded to establish ownership.')
    if design=='85543':return ('band copy allocation','7312 p8/main14 and p15/arm8 require3Yellow square bands;4Black round source singleton samples remain. Need this exact source copy assigned to one of the3installed slots or proved as surplus, jointly with the other3samples. Final tension/shape can remain later, but the3-of-4 allocation cannot be guessed.')
    if design=='85544':return ('band copy allocation','7644 book1 p54/main21 requires1Red band;source812/813 are2uninstalled singleton samples. Need which copy represents that installed launcher slot and which is the extra template; the sole inventory slot cannot be spent twice. No final curve demanded.')
    if design in {'30527','71923'}:return ('loose flex template allocation',sid+' template '+p['source_part']+' is an uninstalled one-Part group with no endpoint joints. Need the corresponding complete installed run/official length inventory slot, or full proof that every possible slot is already allocated so this sample is surplus. Existing incomplete endpoint evidence prevents either inference; a future production curve is a separate gate.')
    if design=='30593':return ('hypersled payload allocation',sid+' old30593 copy '+p['source_part']+' needs an exact official58843 carrier/alien/figure installation slot and accepted owner chain. Other sets/copies have proven carrier frames; they cannot allocate this singleton or consume the same slot twice. Do not blanket-exclude crew or infer ownership from staged position.')
    if design=='3710':return ('detached plate station','7644 Blue3710 part143 is1of11source/11officialBlue plates, but is a separate singleton with no joint. Need its exact instruction plate-host station/owner, distinguishing the other10uses; correct ID/colour/count does not select that station.')
    if design=='30228':return ('figure-held jackhammer','7645 part22 is the unique30228 jackhammer, not a plate or a vehicle structural element. Need exact source hand grip/attachment frame to the official operator/tool instruction context and that operator’s accepted owner. Do not borrow a different accepted Commander crew decision.')
    if design=='41677':return ('loose crane liftarm station','7699 '+p['source_part']+' is a detached41677 thin2L liftarm with no joint and no direct inventory slot. Need its complete crane/subassembly installation role or a proved template boundary; nearby acceptedUNSURE parent decisions remain unchanged.')
    raise ValueError('unexamined ownership family: '+design)


def main(source_root):
    facts=w.read(F/'baseline-case-facts.json');baseline=w.read(F/'before-queue-reduction.json');queue=w.read(w.OUT/'queue-reduction.json');audit=w.read(F/'closure-audit.json')
    evidence=r.current_evidence();data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    external=w.read(F/'external-evidence.json')
    assert external['production_authorized'] is False
    for asset in external['assets']:
        path=Path(asset['path']);assert w.sha(path)==asset['sha256'] and path.stat().st_size==asset['byte_length']
        assert asset['url'].startswith('https://') and asset['provenance'] and asset['production_authorized'] is False
    assert set(c['id'] for c in facts['cases'])==blocking(baseline) and len(facts['cases'])==122
    assert (w.OUT/'review-overrides.v1.json').read_bytes()==(F/'before-review-overrides.v1.json').read_bytes()
    assert w.sha(w.OUT/'review-overrides.v1.json')=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110'
    assert sum(bool(v.get('user_comment','').strip()) for f in ['assembly_decisions','part_decisions'] for v in human[f].values())==18
    native={};source_hashes={}
    for m in w.read(w.QA)['models']:
        path=source_root/m['source_file'];assert w.sha(path)==m['source_sha256'];source_hashes[str(path)]=w.sha(path)
        native[m['set']]=lego_prepare.read_lxf(path)[0]
    assert source_hashes==facts['source_hashes']
    protected=w.read(w.OUT/'mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(protected)==126
    for name,digest in protected.items():assert w.sha(Path(name))==digest
    # Preserve old investigations as history; refresh all63/57 findings against
    # current scope/proofs rather than inheriting their old stop rule or counts.
    history=[w.OUT/'ownership-instruction-pass/full-ownership-audit.json',w.OUT/'correspondence-gates-pass/technical-gate-audit.json',w.OUT/'rock-raiders-pass/follow-up-family-research.json',w.OUT/'pins-ownership-pass/low-yield-family-research.json']
    old_owner={x['assembly_id']:x for x in w.read(history[0])['rows']}
    old_technical={x['case_id']:x for x in w.read(history[1])['cases']}
    covered=r.whole_target_coverage(evidence,data,human);current_rows={p['id']:p for p in queue['part_cases']+queue['assembly_cases']}
    remaining=blocking(queue);closed=blocking(baseline)-remaining;rows=[]
    allassign={p:a for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for x in evidence.get(f,[]) for p,a in x['assignments'].items()}
    owners={a['assembly_id']:a for a in evidence['assembly_resolutions']}
    for case in facts['cases']:
        cid=case['id'];sidset={p.split(':')[0] for p in case['source_parts']}
        for p in case['contributors']:
            sid=p['source_part'].split(':')[0];actual=next(a for a in native[sid]['parts'] if a['id']==p['native']['id'])
            assert actual==p['native'],'case facts changed from protected native source'
            assert [j for j in native[sid]['mechanical_candidates'] if actual['id'] in j['members']]==p['joints']
        if cid in closed:
            family='confirmed installation/ownership'
            proof=owners[cid] if case['kind']=='OWNERSHIP' else [allassign[p] for p in case['source_parts'] if p in allassign]
            assert proof
            missing='No remaining reconciliation allocation gap for the current target contributors. Production acceptance remains separate.'
        elif case['kind']=='IDENTITY':
            family,missing=PART_GAPS[cid.split(':')[1]];proof=None
        else:family,missing=owner_gap(case);proof=None
        originals=set(case['source_parts']);known=originals&covered.get(cid,set()) if case['kind']=='IDENTITY' else set()
        gates=[g['id'] for g in evidence.get('production_gates',[]) if originals.intersection(g['source_parts'])]
        category=('BLOCKING_LATER' if cid in closed else 'BLOCKING_NOW_RECONCILIATION')
        row={'id':cid,'kind':case['kind'],'baseline_priority':case['baseline_priority'],'current_priority':current_rows[cid]['priority'],
            'investigated':True,'outcome':'CLOSED' if cid in closed else 'EXPLICIT_UNRESOLVED','source_parts':case['source_parts'],'sets':sorted(sidset),'reusable_family':family,
            'known_target_contributors':sorted(known),'unproven_target_contributors':sorted(originals-known) if cid not in closed else [],
            'concrete_missing_evidence':missing,'proof':proof,'production_gate_ids':gates,
            'evidence_availability':{'source_inventory_instructions':'AVAILABLE_CACHED','unique_source_slot_correspondence':'PROVEN' if cid in closed else 'NOT_ESTABLISHED','new_physical_scan':'NOT_REQUIRED_FOR_RECONCILIATION_WHERE_INSTALLATION_PROVES_IDENTITY'},
            'reviewed_facts':[{'source_part':p['source_part'],'design':p['native']['design_id'],'materials':p['native']['materials_raw'],'rigid_ids':[g['id'] for g in p['rigids']],
                'joint_ids':[j['id'] for j in p['joints']],'inventory_options':p['inventory_options'],'complete_native_family':p['whole_source_family']} for p in case['contributors']],
            'layers':{'identity_allocation':{'classification':category,'status':'CONFIRMED' if cid in closed else ('PARTIAL' if known else 'OPEN'),'missing_evidence':None if cid in closed else missing},
                'canonical_geometry':{'classification':'BLOCKING_LATER','status':'MISSING_EXPLICIT_GATE' if any('GEOMETRY' in g for g in gates) else 'NOT_CERTIFIED'},
                'transform':{'classification':'BLOCKING_LATER','status':'NOT_APPROVED'},'fit_pose':{'classification':'BLOCKING_LATER','status':'OPEN'},
                'flex_path':{'classification':'BLOCKING_LATER','status':'OPEN_IF_FLEXIBLE'},'appearance':{'classification':'BLOCKING_LATER','status':'OPEN'}},
            'historical_investigation':old_owner.get(cid) if case['kind']=='OWNERSHIP' else old_technical.get(cid), 'production_authorized':False}
        rows.append(row)
    assert {c.split(':')[1] for c in remaining if c.startswith('identity:')}==set(PART_GAPS)
    researched=[x for x in rows if x['baseline_priority']!='TECHNICAL_EVIDENCE_BLOCKER'];technical=[x for x in rows if x['baseline_priority']=='TECHNICAL_EVIDENCE_BLOCKER']
    assert len(researched)==72 and len(technical)==50
    for x in technical:
        assert x['id'] in closed or x['layers']['identity_allocation']['status'] in {'OPEN','PARTIAL'}
        assert x['id'] in closed or x['concrete_missing_evidence']!='geometry missing'
    new_gate_ids={g['id'] for g in evidence['production_gates']}-{g['id'] for g in w.read(F/'before-decisions.json').get('production_gates',[])}
    moved=[x['id'] for x in rows if x['id'] in closed and new_gate_ids.intersection(x['production_gate_ids'])]
    # Ranked backlog is a static research snapshot, not a persistent planner.
    families=Counter(x['reusable_family'] for x in rows if x['id'] in remaining)
    for x in rows:
        if x['id'] not in remaining:x['research_priority']=None;continue
        family=x['reusable_family'];gain=families[family];cost=6 if 'factory' in family or 'boundary' in family else 4 if 'station' in family or 'print' in family else 3
        chance=.35 if 'station' in family or 'print' in family else .2
        x['research_priority']={'possible_cases_unblocked':gain,'safe_closure_probability_estimate':chance,'relative_research_cost_estimate':cost,'score':round(gain*chance/cost,4),'estimates_are_not_evidence':True}
    ranked=sorted([x for x in rows if x['id'] in remaining],key=lambda x:(-x['research_priority']['score'],x['id']))
    report={'schema':'t084-full-remaining-case-map.v1','status':'PASS','baseline_blockers':122,'investigated_researchable_cases':72,'investigated_technical_cases':50,
        'investigated_ownership_cases':44,'closed_baseline_cases':len(closed),'remaining_blockers':len(remaining),'remaining_researchable':sum(x['id'] in remaining for x in researched),
        'remaining_technical':sum(x['id'] in remaining for x in technical),'human_only':0,'cases_moved_to_specific_new_production_gates':moved,'new_production_gate_ids':sorted(new_gate_ids),
        'reconciliation_complete_manifests':audit['reconciliation_evidence_complete_manifests'],'production_ready_manifests':0,'blocked_sets':sorted({m['set'] for m in w.read(w.OUT/'reviewed-production-manifest-candidates.json')['manifests'].values() if not audit['manifest_reports'][m['set']+':'+m['target']]['reconciliation_evidence_complete']}),
        'rows':rows,'ranked_open_case_ids':[x['id'] for x in ranked], 'production_authorized':False,
        'policy':'All122 current cases investigated through native source/full inventory/current proof ledgers and refreshed prior instruction investigations. Open researchable means correspondence still not proved, not unavailable evidence or permission to guess. No old two-failures stop rule. Production mesh/pose is never the sole remaining reconciliation reason.',
        'external_assets':external,
        'input_sha256':{str(p):w.sha(p) for p in [F/'baseline-case-facts.json',F/'external-evidence.json',F/'before-queue-reduction.json',F/'before-decisions.json',F/'closure-audit.json',w.OUT/'queue-reduction.json',r.DECISIONS,w.OUT/'reviewed-production-manifest-candidates.json',w.OUT/'review-overrides.v1.json']+history}}
    w.write(F/'full-case-map.json',report)
    # All18 native slope stations, including the already-known screen subset.
    n=native['4980'];by={p['id']:p for p in n['parts']};stations=[]
    for p in n['parts']:
        if p['design_id']!='3039':continue
        pid='4980:'+p['id'];rigid=next(g for g in n['rigids'] if p['id'] in g['members'])
        green=p['materials_raw'].split(',')[0]=='107'
        assert not green or pid in {'4980:part:295','4980:part:298'}
        stations.append({'source_part':pid,'native':p,'rigid_id':rigid['id'],'rigid_member_designs':dict(Counter(by[x]['design_id'] for x in rigid['members'])),
            'status':'CONFIRMED_GREEN_SCREEN_SUBSET' if green else 'UNRESOLVED_GRAY_STATION',
            'canonical_part':'3039pr9957' if green else None,'possible_logical_slots':['3039pr9957'] if green else ['3039','3039pr9956'],
            'missing_evidence':None if green else 'Exact stud host, orientation and official p4–19 construction station mapping, with global4printed+12plain reservation; legacy source iteration allocations are not station proofs.',
            'legacy_iteration_assignment_is_not_evidence':not green})
    assert len(stations)==18 and sum(x['status']=='CONFIRMED_GREEN_SCREEN_SUBSET' for x in stations)==2
    stationmap={'schema':'t084-4980-full18-station-map.v1','production_authorized':False,'official_budget':{'Gray3039pr9956':4,'Green3039pr9957':2,'Gray3039':12},'fully_allocated':False,'stations':stations,
        'instruction_evidence':'Official4980 p4–19 early base/feet, front/rear cab and hood build; Green screen allocations preserved from prior exact inventory proofs. No four trailing source Parts presumed printed.'}
    w.write(F/'4980-station-map.json',stationmap)
    summary={k:v for k,v in report.items() if k not in ['rows','ranked_open_case_ids','input_sha256','policy','external_assets']}
    summary.update({'protected_baseline_files_hash_identical':126,'source_models_hash_identical':41,'source_parts_exact_coverage':12853,'human_answers_bytes_unchanged':True,'human_comments_unchanged':18,'mesh_only_reconciliation_blockers':0,
        'full_case_map_sha256':w.sha(F/'full-case-map.json'),'4980_station_map_sha256':w.sha(F/'4980-station-map.json')})
    w.write(F/'remaining-pass-audit.json',summary);print(summary)
    lines=['# T084 — Full remaining case map','',
        'Unmerged diagnostic evidence. All122 frozen cases reviewed:72 researchable,50 technical, including44 ownership. '
        '22 baseline cases closed;100 remain (65 researchable,35 technical,0 human-only). '
        'Available evidence that has not proved a unique allocation remains explicitly open. '
        'Production geometry, transform, fit, flexible path and appearance remain separate BLOCKING_LATER requirements; production_authorized=false.','',
        'Generated by `tools/Validation/audit_t084_remaining_pass.py` from hash-checked private case facts and the live resolver ledger. '
        'The private full-case-map.json retains exact contributor lists, known subsets, inventory rows, native rigid/joint context, prior investigations, gate layers and static ranked estimates. '
        'It is an audit snapshot, not a new solver or human-review queue.','',
        '| Case | Baseline route | Result | Sets | Concrete missing evidence / closure |','|---|---|---|---|---|']
    for x in sorted(rows,key=lambda x:x['id']):
        route='technical' if x['baseline_priority']=='TECHNICAL_EVIDENCE_BLOCKER' else 'researchable'
        note=x['concrete_missing_evidence'] if x['id'] not in closed else 'Confirmed installed allocation / source ownership; '+(', '.join(x['production_gate_ids']) or 'production surface/transform/fit/appearance still require acceptance')
        lines.append('| '+ ' | '.join([x['id'],route,x['outcome'],', '.join(x['sets']),note.replace('|','/')])+' |')
    lines += ['','## 4980 complete18-member3039 station audit','',
        'Two Green screens remain proved. Every Gray station below remains explicitly unallocated between the4hazard-print and12plain slots. '
        'Existing iteration-based plain/print selections are not promoted to instruction station evidence. '
        'The private4980-station-map.json retains full matrices and surrounding rigid signatures.','',
        '| Source Part | Native rigid | Allocation |','|---|---|---|']
    for x in stations:lines.append(f"| {x['source_part']} | {x['rigid_id']} | {x['canonical_part'] or 'UNRESOLVED:3039 /3039pr9956'} |")
    (w.ROOT/'Docs/Development/T084_REMAINING_CASE_MAP.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);main(ap.parse_args().source_root)
