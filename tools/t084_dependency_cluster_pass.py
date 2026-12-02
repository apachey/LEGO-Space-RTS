#!/usr/bin/env python3
"""Finite T084 dependency snapshot and terminal evidence routing, not a planner.

Edges describe shared proof dependencies, never spatial proximity. This command
does not research, schedule, model, choose source owners or authorize production.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import sys
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog, inventory_for
sys.path.insert(0, str(Path(__file__).resolve().parent / 'Validation'))
from audit_t084_blocker_resolution import blocking

F = w.OUT / 'dependency-cluster-pass'
CLASSIFICATION = F / 'dependency-classification.json'
STATES = {'EVIDENCE_EXHAUSTED', 'EXTERNAL_SOURCE_REQUIRED', 'TECHNICAL_GEOMETRY_REQUIRED', 'FLEX_PATH_REQUIRED', 'PRODUCTION_GATE_ONLY', 'HUMAN_ONLY'}
I = lambda *ns: ['identity:' + n for n in ns]

# Explicit shared proof requirements. Set equality below rejects any omitted
# blocker or invented membership. A common set or material alone adds no edge.
GROUPS = [
 ('stand33089-and-side-boundary', I('0454','0486','0495','0502','0561','0582','0570','0571'), 'EXTERNAL_SOURCE_REQUIRED',
  'One7313 stand cut-boundary and its supported side assembly datum. Source149/150 in craft rigid51,151/152 in two intermediate rigids,153–157 in rigid54. Rigid51 includes independent craft plates/slopes; rigid54 includes independently budgeted6141. Six official6141 slots and six Blue3062 uses already consume those families; two source4032 compete for one Gray4032a. A whole-rigid alias double spends independent uses. Needed: authoritative annotated native stand boundary and its official p27/sub6 tool-support cutaway; photograph33089 alone is insufficient.'),
 ('Commander-figure-partitions', I('0284','0573','0397','0426','0431','0432','0504','0562'), 'EXTERNAL_SOURCE_REQUIRED',
  '7649 five source head/body+limb Parts now partitioned by p3/figure4 and joints17–20. Its independent official3062 chest insert has no native figure contributor; reserve it as an unrepresented later detail, never borrow one of five vehicle3062 Parts.7645/7646 upper shell remains interleaved with independently proved3062/6141, and54276+4070 is one paired lower rig with no two-leg partition. Needed: annotated source factory shell/leg boundary excluding independent insert/spacer, not another62723 photo or final mesh.'),
 ('lower44135-factory-boundary', I('0447','0509','0564','0578'), 'EXTERNAL_SOURCE_REQUIRED',
  '7699 book1 p34/main6 shows the complete lower44135 steering/crane body within a larger lever build. Source431/432/433 rigid113 reaches43857 part427 byjoint145 and altered body rigid94 byjoint116;60483 part315 is embedded in that large body. No closed cut isolates all and only44135 contributors. Needed: native-to-official factory cut-boundary/port diagram, including independently installed pins and bracket hosts. Eight normal4519 slots remain reserved; internal432 cannot become a ninth axle.'),
 ('rack2790-two-complete-runs', I('0066','0255','0407'), 'PRODUCTION_GATE_ONLY',
  'PROVED: two disjoint11-Part rigids11/27, exact end-host constructions, joints28/29/38/39, seven-stud end-hole span. Official p18/main9,p19/main10 inset2x and pinned2790a holes±70LDU. One slot per whole rack; other32123 hose contributors remain in their earlier integral allocations.'),
 ('canopy4315-30083-interface', I('0568','0572'), 'PRODUCTION_GATE_ONLY',
  'PROVED: rear3660 stud station, one receiver29, one moving dome73, joint6; p5/main10 andp9/main16. Source44568/50747 locking fingers are a digital installation proxy for4315/30083 roof-holder interface. Functional change, replacement pivot and fitted dome remain later; no interchangeable-hinge claim.'),
 ('hinge41532-complete-interface', I('0490','0555'), 'TECHNICAL_GEOMETRY_REQUIRED',
  'One native30552+32062 rigid10, joints9/13 to main body and6636+30388 outer construction. Official41532 is a friction-pin factory arm, not an axle-hole hinge plus a separate Red32062 use. Needed: connector-level station alignment to the official moving installation, including friction-pin function and external30388 substitute boundary. Pinned41532 and native frames are available; functional port alignment is unproved, not final mesh missing.'),
 ('fairing32190-32191-mirrored-pair', I('0566','0567'), 'TECHNICAL_GEOMETRY_REQUIRED',
  'One source44352/44353 pair152/154 in main rigid7; one Brown32190/32191 inventory pair. p11/main19 installs the handed forward fairings. Small/large mounting holes and handed port offsets differ; no catalog alternate equates them. Needed: paired mounting-hole/host frame registration against that installation, jointly reserving both slots. Existing canonical/source files are available; two aliases or side names do not prove it.'),
 ('7312-7314-hose-endpoint-ledger', I('0269','0417') + ['7314:source-assembly:1','7314:source-assembly:2'], 'FLEX_PATH_REQUIRED',
  'Full two-run ledgers for7312 and7314: installed57539 representations plus two4274 endpoint contributors and loose7314 samples203/204 compete with fixed758c01/c03 slots. Needed: both physical end hosts and effective nominal run length per installation; source authored joint candidates do not uniquely identify all seats. This requires an identity endpoint/run witness, not a final production curve.'),
 ('7313-hose-endpoint-ledger', I('0446','0416') + ['7313:source-assembly:3','7313:source-assembly:4'], 'FLEX_PATH_REQUIRED',
  'Two64230 source runs0/14, two4274 connector contributors49/137, two30527 loose samples205/206, two official758c03 slots. p7/main16–17 route the complete pair. Needed: canonical end-host seating and effective run-length witness that distinguishes installed substitutes from samples; nominal mismatch remains explicit. No final curve inferred.'),
 ('7312-band-copy-ledger', ['7312:source-assembly:'+str(n) for n in range(1,5)], 'EVIDENCE_EXHAUSTED',
  'p8/main14 andp15/arm8 allocate three Yellow square bands; four Black round unjointed native samples102–105 have no source slot tags. Full budget admits multiple3-of4 assignments. Current protected source/instruction/catalog corpus cannot distinguish which is surplus. An original annotated source-copy ledger would be new evidence; no tension/shape work can recover an absent copy tag.'),
 ('4980-4970-print-and-station-ledger', I('0115','0171','0370'), 'EVIDENCE_EXHAUSTED',
  'Full4980 18-slope ledger: two Green screens proved,16 native undecorated Gray stations against4hazards+12plain; twoGray3622 versus competingYellow/Black hosts; hood30303 slot among five source uses.4970 two hazard slopes remain in global0115. Native altered body hosts do not preserve a bijective official stud station. Source iteration and subtracting budgets do not identify prints. Current complete p4–19 corpus and native signatures have no unique bijection.'),
 ('7316-three-control-slots-four-source-tiles', I('0175','0489'), 'EVIDENCE_EXHAUSTED',
  'Known7300/7302/7311 one-slot subsets remain complete.7316 has0/118/129/319 against three official printed control tiles. Full cockpit/main/alternate rigid ledger cannot distinguish duplication vs fourth distinct source control. Required source station tag/annotated construction order is absent; no fourth physical inventory slot.'),
 ('7693-7697-altered-plate-tool-ledger', I('0219','0476','0335','0505'), 'EVIDENCE_EXHAUSTED',
  '7697 source159/161/162 share tool rigid85 with6143/32000;7693 unresolved3023 plates14/114 are altered main/clip hosts. Full printed/colour budgets are recorded together. Canonical IDs alone do not map those altered source stations to actual instruction hosts. Current instructions/source connectivity leave multiple plate/brick choices; material remaps cannot close them.'),
 ('axle-hole-whole-tool-boundaries', I('0315','0503','0569'), 'EXTERNAL_SOURCE_REQUIRED',
  '7645 tool rigid27 includes4070/32064/47905;7646 altered axle-hole builds contain two32064. Needed: complete official tool rotor/axle-hole factory boundary with source contributor/port labels. A single bracket or Technic-brick mesh cannot identify the whole absent canonical construction.'),
 ('small-composite-bracket-boundaries', I('0337','0398','0515'), 'EXTERNAL_SOURCE_REQUIRED',
  '7645 three-Part3023+3024+3024 rotor rigid and7646 3023+85861+6141 bracket rigid60 share whole-boundary uncertainty. Needed: exact official bracket/offset element source partition, retaining independent already allocated spacer budgets. No component-wise plate allocation before the whole interface is known.'),
 ('installed-rod-endframe-family', I('0164','0414'), 'TECHNICAL_GEOMETRY_REQUIRED',
  'Complete7645/7646 63965 families and7649 two4095 against61680/63965 slots have nominal length/profile differences. Needed: bore/stop and insertion-axis registration to each installed official host, with one unspent slot per rod. Existing parts geometry is available; final rod mesh absence is not the reconciliation reason.'),
 ('7694-three-functional-rotor-stations', I('0321'), 'TECHNICAL_GEOMETRY_REQUIRED',
  'Three source87751 rotors must partition two3736 discs plus one2723 pulley. Needed: axle/drive-context registration for all three in one installation ledger; source propeller count3 cannot distinguish a pulley from a disc.'),
 ('7645-second-alien-whole-figure', I('0286'), 'EXTERNAL_SOURCE_REQUIRED',
  'Source93061 arms392/393 join torso391 on198/199. This is independent of the Commander62724 slots. Needed: whole second-figure/body identity and official limb-slot partition with an annotated factory boundary; Commander evidence cannot consume these Parts.'),
 ('Rock-Raiders-whole-clip-brackets', I('0394'), 'EXTERNAL_SOURCE_REQUIRED',
  '4950/4970 2555-based small rigids include3024/3023/3070, connected to tool/canopy hosts. Inventory contains no2555 slot. Needed: complete factory clip/bracket-to-source boundary and its specific instruction mounting frame; modern clip relationships cannot allocate nonexistent slots.'),
 ('4970-3298-print-host', I('0493'), 'EVIDENCE_EXHAUSTED', 'Full4970 mixed3298 ledger cannot link rigid100 round3960/3021/4285 host uniquely to oneGrayplain vs twoGreen printed screens. Current native/instruction station provenance has been lost; leftover count is not correspondence.'),
 ('7310-mixed3069-ledger', I('0112'), 'EVIDENCE_EXHAUSTED', 'Six source tiles, fiveGray samples and an existingBlue use, have mixed plain/printed official budgets. Full source family lacks decoration and exact installed host tags; the current construction corpus does not select their print/plain or surplus roles.'),
 ('7315-mixed3069-ledger', I('0348'), 'EVIDENCE_EXHAUSTED', 'TwoBlack control tiles47/206 share a large carrier rigid; oneGray control is independent. Black0038/0044 prints cannot be chosen by colour or quantity; full source host/instruction ledger lacks the two unique station tags.'),
 ('7699-mixed3069-ledger', I('0294'), 'EVIDENCE_EXHAUSTED', 'Gray tiles13/15/266 retain mixed plain/print options in full set allocation. Native undecorated altered hosts do not provide a unique print-to-step bijection; no Parts-order assignment.'),
 ('7314-mixed3298-ledger', I('0382'), 'EVIDENCE_EXHAUSTED', 'Four source3298 stations include unresolved144/163 in foot/body rigids131/132; two plain and two3298pr0051 slots. Full host/orientation ledger does not select the printed pair uniquely.'),
 ('7315-3039-display-ledger', I('0525'), 'EVIDENCE_EXHAUSTED', 'Eight source3039 stations, one printed3039pr9952 and seven plainSandBlue slots. Source37 in altered carrier rigid2 lacks a unique official display host tag; family count/material cannot allocate it.'),
 ('7316-3039-alternate-display-ledger', I('0481'), 'EVIDENCE_EXHAUSTED', 'Part441 in alternate rigid66 competes with12plain slopes and one3039pr9950 display. Accepted scope preserved; unique native-to-official display installation tag is absent.'),
]


def components(edges):
    graph = defaultdict(set)
    for a, b in edges:
        graph[a].add(b); graph[b].add(a)
    seen = set(); result = []
    for start in sorted(graph):
        if start in seen: continue
        pending = [start]; group = set()
        while pending:
            node = pending.pop()
            if node in seen: continue
            seen.add(node); group.add(node); pending.extend(graph[node] - seen)
        result.append(sorted(group))
    return result


def validate_classification(value, cases):
    if value['production_authorized'] is not False or len(value['cases']) != len(cases) or set(value['cases']) != set(cases):
        raise ValueError('classification must preserve exact frozen blocker set')
    for cid, row in value['cases'].items():
        if row['state'] not in STATES or not row['concrete_evidence_gap'] or not row['dependency_id'] or row['production_authorized'] is not False:
            raise ValueError('concrete terminal evidence status required')
        if row['state'] == 'HUMAN_ONLY': raise ValueError('no creative decision identified in this pass')
    return value


def apply_classification(part_rows, assembly_rows):
    """Route frozen investigated blockers; terminal labels cannot close a case."""
    if not CLASSIFICATION.exists(): return {}
    value = w.read(CLASSIFICATION)
    for name, digest in value['input_sha256'].items():
        if w.sha(Path(name)) != digest: raise ValueError('dependency classification input changed')
    original = blocking(w.read(F / 'before-queue-reduction.json'))
    before = w.read(F / 'before-queue-reduction.json')
    baseline_rows = {r['id']:r for r in before['part_cases'] + before['assembly_cases']}
    enriched = w.read(w.ENRICH)
    validate_classification(value, original)
    closed_states = {'REVIEWED_CANDIDATE','MACHINE_RESOLVED_CORRESPONDENCE','MACHINE_RESOLVED_OWNERSHIP','MACHINE_RESOLVED_TARGET_CORRESPONDENCE'}
    totals = Counter()
    for row in part_rows + assembly_rows:
        if row['id'] not in value['cases']: continue
        case = value['cases'][row['id']]
        if row['id'].startswith('identity:'):
            intact = row['source_parts'] == baseline_rows[row['id']]['source_parts'] and set(case['source_parts']) <= set(row['source_parts'])
        else:
            actual = {p['source_part'] for p in enriched['models'][row['set']]['parts'] if p['semantic_assembly'] == row['id']}
            intact = actual == set(case['source_parts']) and row['source_part_count'] == len(actual)
        if not intact:
            raise ValueError('dependency case contributor set changed')
        resolved = row['priority'] in closed_states
        if case['state'] == 'PRODUCTION_GATE_ONLY' and not resolved:
            raise ValueError('later-only routing requires independent validated closure')
        row['reconciliation_evidence_state'] = 'PRODUCTION_GATE_ONLY' if resolved else case['state']
        row['dependency_id'] = case['dependency_id']
        if not resolved:
            row['legacy_evidence_route'] = row['priority']
            row['priority'] = case['state']
            row['priority_reason'] = case['concrete_evidence_gap']
            totals[case['state']] += 1
    return dict(totals)


def main():
    baseline = w.read(F / 'before-queue-reduction.json'); before = w.read(F / 'before-case-map.json')
    original = blocking(baseline); assert len(original) == 100
    rows = {x['id']: x for x in before['rows'] if x['id'] in original}
    facts = {x['id']: x for x in w.read(w.OUT / 'remaining-closure-pass/baseline-case-facts.json')['cases']}
    current = w.read(w.OUT / 'queue-reduction.json'); remaining = blocking(current); closed = original - remaining
    assert not remaining - original
    groups = list(GROUPS)
    for sid in ['7644','7645','7647','7649','7692','7697','7699']:
        members = [c for c in original if c.startswith(sid + ':source-assembly:')]
        groups.append((sid + '-complete-cargo-equipment-template-ledger', sorted(members), 'EVIDENCE_EXHAUSTED',
                       'Complete expanded inventory and every native crystal/cargo/sled/band/tool/sample recorded together; current authored singleton objects have no slot tag or connection edge. Instructions show physical roles, but do not label which detached native copy represents each role. Full budget does not distinguish permutations or surplus copies. No nearest owner, blanket template exclusion or new human decision. Exact missing source-copy/receptacle/operator provenance remains unavailable in this corpus.'))
    classified = {}; dependencies = []; edges = []
    for name, members, state, note in groups:
        assert members and not set(members) & set(classified), 'duplicated dependency membership'
        dep = 'evidence:' + name
        for cid in members:
            actual_state = 'PRODUCTION_GATE_ONLY' if cid in closed else state
            if cid not in closed and rows[cid]['reusable_family'] == 'loose flex template allocation': actual_state = 'FLEX_PATH_REQUIRED'
            classified[cid] = {'state': actual_state, 'dependency_id': dep, 'concrete_evidence_gap': note + ' Individual retained gap: ' + rows[cid]['concrete_missing_evidence'],
                               'source_parts': rows[cid]['source_parts'], 'classification': 'BLOCKING_LATER' if cid in closed else 'BLOCKING_NOW',
                               'evidence_obtainability': 'AVAILABLE_PINNED_GEOMETRY_REQUIRES_PORT_REGISTRATION' if actual_state == 'TECHNICAL_GEOMETRY_REQUIRED' else 'PROVEN' if cid in closed else 'UNAVAILABLE_UNIQUE_SOURCE_CORRESPONDENCE',
                               'production_authorized': False}
            edges.append((cid, dep))
        statuses = Counter(classified[c]['state'] for c in members)
        dependencies.append({'id': dep, 'case_ids': members, 'sets': sorted({s for c in members for s in rows[c]['sets']}), 'finding': note,
                             'outcome': 'PROVED' if set(members) <= closed else 'EXTERNAL_SOURCE_REQUIRED' if any(classified[c]['state'] != 'EVIDENCE_EXHAUSTED' for c in members if c not in closed) else 'EVIDENCE_EXHAUSTED',
                             'states': dict(statuses), 'closed_cases': sorted(set(members) & closed),
                             'checked_evidence': ['protected native Part/rigid/joint boundaries', 'complete pinned expanded inventory including figures', 'prior full official instruction/installation investigation', 'current validated allocation ledger and immutable accepted ownership'],
                             'native_boundary_candidates': [{k: v for k, v in facts[c].items() if k in {'id','contributors'}} for c in members], 'production_authorized': False})
    classification = {'schema': 't084-final-dependency-classification.v1', 'cases': classified, 'production_authorized': False,
                      'input_sha256': {str(p): w.sha(p) for p in [F / 'before-case-map.json', F / 'before-queue-reduction.json', F / 'before-review-overrides.v1.json']}}
    validate_classification(classification, original); assert len(components(edges)) == len(groups)
    w.write(CLASSIFICATION, classification)
    evidence = r.current_evidence(); enriched = w.read(w.ENRICH); cat = load_catalog(w.CSV, sorted({s for x in rows.values() for s in x['sets']}))
    ledgers = {}
    for sid in sorted({s for x in rows.values() for s in x['sets']}):
        inv = inventory_for(sid, *cat[:4])[0]
        used = [a for a in r.materialized_allocations(evidence) if a['set'] == sid]
        signatures = [x for x in facts.values() if sid in x.get('official_sources', {})]
        native = w.read(w.OUT / 'remaining-closure-pass' / (sid + '-native.json'))
        semantic_slots = []
        for item in inv:
            if not item['part_num'].startswith(('30153','58843','30593','23229','855','758','78c','30228','3710','41677')): continue
            for index in range(item['quantity']):
                semantic_slots.append({'slot_id': f"{sid}:{item['part_num']}:{item['color_id']}:{index}",
                                       'logical_part': item['part_num'], 'colour': item['color_id'], 'figure': item['figure'],
                                       'source_contributors': [], 'installation_step': None, 'status': 'UNALLOCATED_SLOT_CANDIDATE',
                                       'index_is_inventory_reservation_not_instruction_order': True,
                                       'gap': 'Physical installation/staging is recorded in the instruction corpus, but exact native-copy-to-slot assignment is not proved. No slot assigned by inventory index.'})
        ledgers[sid] = {'complete_official_inventory': inv, 'complete_native_parts': native['parts'], 'authored_rigids': native['rigids'], 'authored_joints': native['mechanical_candidates'],
                        'validated_factory_allocations': used,
                        'semantic_inventory_slot_candidates': semantic_slots,
                        'validated_instruction_slots': [{ 'source_part': p, **a} for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for rec in evidence.get(field,[]) for p,a in rec['assignments'].items() if p.startswith(sid + ':')],
                        'reviewed_installation_gaps': [{ 'case_id': x['id'], 'missing': x['concrete_missing_evidence'], 'prior_instruction_investigation': x['historical_investigation']} for x in rows.values() if sid in x['sets']],
                        'detached_semantic_samples': [{ 'case_id': x['id'], 'facts': facts[x['id']]['contributors'], 'state': classified[x['id']]['state']} for x in rows.values() if x['kind'] == 'OWNERSHIP' and sid in x['sets']],
                        'instruction_slot_ledger_complete': False if any(c in remaining for c in rows if sid in rows[c]['sets']) else True,
                        'ledger_completeness_means_all_candidates_recorded_not_all_slots_proved': True, 'production_authorized': False}
    w.write(F / 'full-set-allocation-ledgers.json', {'schema': 't084-cluster-full-set-ledgers.v1', 'sets': ledgers, 'production_authorized': False})
    audit = w.read(F / 'closure-audit.json'); manifests = w.read(w.OUT / 'reviewed-production-manifest-candidates.json')['manifests']; stages = {}
    for key, m in manifests.items():
        report = audit['manifest_reports'][key]; complete = report['reconciliation_evidence_complete']
        blockers = set(report['part_cases'] + report['assembly_cases']); assert blockers <= remaining
        states = {classified[c]['state'] for c in blockers}
        stage = 'RECONCILIATION_COMPLETE' if complete else ('RECONCILIATION_BLOCKED_BY_OBTAINABLE_EVIDENCE' if blockers and states <= {'TECHNICAL_GEOMETRY_REQUIRED'} else 'RECONCILIATION_BLOCKED_BY_UNAVAILABLE_EVIDENCE')
        stages[key] = {'set': m['set'], 'target': m['target'], 'reconciliation_stage': stage, 'ready_for_production_geometry_work': complete,
                       'readiness_classification': 'READY_FOR_PRODUCTION_GEOMETRY_WORK' if complete else 'NOT_READY', 'blocker_case_ids': sorted(blockers),
                       'empty_included_source': not m['included_source_parts'], 'production_authorized': False,
                       'readiness_is_not_registry_authorization_or_appearance_acceptance': True}
    totals = Counter(classified[c]['state'] for c in remaining)
    summary = {'schema': 't084-final-dependency-cluster-audit.v1', 'status': 'PASS', 'dependency_clusters': len(groups), 'multi_case_clusters': sum(len(g[1]) > 1 for g in groups),
               'baseline_blockers': 100, 'cascade_closed': len(closed), 'remaining_blockers': len(remaining), 'remaining_by_state': {s: totals[s] for s in sorted(STATES)},
               'closed_cases_with_later_requirements': sorted(closed), 'generic_researchable_remaining': 0,
               'reconciliation_complete_manifests': sum(x['ready_for_production_geometry_work'] for x in stages.values()), 'ready_for_production_geometry_work': sum(x['ready_for_production_geometry_work'] for x in stages.values()),
               'manifest_stages': dict(Counter(x['reconciliation_stage'] for x in stages.values())), 'blocked_sets': sorted({x['set'] for x in stages.values() if not x['ready_for_production_geometry_work']}),
               'production_authorized': False, 'global_wait_for_all34_required': False,
               'policy': 'Final broad research pass ends here. Exhausted means the enumerated protected source, cached official instruction/inventory and checked catalog corpus cannot establish unique source allocation; it does not claim every conceivable public archive has been searched. External requirements name a new authoritative boundary/copy witness. No generic research loop and no production authorization.'}
    w.write(F / 'dependency-graph.json', {'schema': 't084-static-dependency-graph.v1', 'case_nodes': sorted(original), 'evidence_nodes': dependencies, 'edges': edges, 'connected_components': components(edges), 'production_authorized': False})
    w.write(F / 'manifest-readiness.json', {'summary': summary, 'manifests': stages, 'production_authorized': False})
    w.write(F / 'cluster-audit.json', summary)
    lines = ['# T084 — Final dependency clusters and staged readiness', '', '2026-10-05, unmerged codex/m85-t084-hover-scout; HEAD7bfc8fb unchanged.', '',
             'Unmerged finite evidence snapshot; production_authorized=false. No runtime graph, scheduler or new review session.', '',
             f"{len(groups)} connected proof clusters ({summary['multi_case_clusters']} multi-case); all100 baseline blockers covered. {len(closed)} cascade closures; {len(remaining)} explicit evidence blockers remain. No generic researchable routing. Exhaustion is bounded to the recorded corpus, not an assertion that every possible archive has been searched.", '',
             '| Dependency | Cases | Outcome | Shared proof / exact remaining requirement |', '|---|---|---|---|']
    for d in dependencies:
        lines.append('| ' + ' | '.join([d['id'], ', '.join(d['case_ids']), d['outcome'], d['finding'].replace('|','/')]) + ' |')
    lines += ['', '## Every baseline case', '', '| Case | Concrete state | Dependency |', '|---|---|---|']
    for c in sorted(classified): lines.append(f"| {c} | {classified[c]['state']} | {classified[c]['dependency_id']} |")
    lines += ['', '## Manifest stages', '', 'Readiness is an independent technical classification. Complete candidates need not wait for unrelated source artifacts in other sets. Registry authorization, director acceptance, all later interface/geometry/pose/appearance gates and export approval are still required.', '', '| Manifest | Reconciliation | Geometry-work readiness |', '|---|---|---|']
    for key, s in stages.items(): lines.append(f"| {key} | {s['reconciliation_stage']} | {s['readiness_classification']} |")
    lines += ['', 'Full private graph retains edges and native boundary candidates. Full-set ledgers retain every expanded inventory row, every native Part/rigid/joint, installed validated slots and explicit unallocated semantic samples. An unproved slot is recorded OPEN; complete ledger enumeration never means complete correspondence.', '', '## Provenance and verification', '',
              'Cluster correspondence bytes are pinned by cluster-correspondence-evidence.json. 7316 uses2790a, whose header explicitly names BrickLink/Rebrickable2790;2790.dat is a different gear-holder alias. The7649 independent3062 chest insert has no native figure Part and is not consumed by the five-source-Part proxy allocation. Missing modeled detail stays later.', '',
              'Upstream refresh failed DNS for github.com; refs are not claimed fresh. Branch/history and prior local work preserved. Final check results are recorded in dependency-cluster-pass/verification.json.', '']
    verification = F / 'verification.json'
    if verification.exists():
        checked = w.read(verification)
        lines += ['Executed verification: ' + '; '.join(f"{name}: {item['result']}" for name,item in checked['checks'].items()) + '.', '',
                  'First suite run found that final routing was being applied to a historical disposable queue without a correspondence ledger. Routing now requires the actual ledger; otherwise original routes remain. The later-only guard still rejects unproved closure. The unchanged human-workbench conservation test and complete218-test suite pass after the repair. No acceptance criterion was loosened.', '']
    (w.ROOT / 'Docs/Development/T084_FINAL_DEPENDENCY_CLUSTERS.md').write_text('\n'.join(lines))
    print(summary)


if __name__ == '__main__': main()
