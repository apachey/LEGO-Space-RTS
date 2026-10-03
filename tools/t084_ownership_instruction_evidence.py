#!/usr/bin/env python3
"""Bounded instruction ownership proofs, never nearest-component assignment.

These proofs settle scope only. Part identity, flexible geometry, colour and
final fitting remain independent gates. Existing human decisions are immutable.
"""
from pathlib import Path
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_family_evidence import local, material, relative_rotation
from t084_cockpit_evidence import merge_records
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'ownership-instruction-pass'
FILE = FOLDER / 'family-evidence.json'
PAYLOAD_FILE = FOLDER / 'capture-payload-evidence.json'


def current(path=FILE):
    if not path.exists():
        return None
    result = w.read(path)
    if result['production_authorized'] is not False:
        raise ValueError('ownership cannot authorize production')
    for name, digest in result['input_sha256'].items() | result['evidence_files'].items():
        if w.sha(Path(name)) != digest:
            raise ValueError('changed ownership evidence: ' + name)
    return result


def build(source_root):
    if FILE.exists():
        return current()
    enriched = w.read(w.ENRICH)
    human = w.read(w.OUT / 'review-overrides.v1.json')
    qa = w.read(w.QA)
    baseline = w.read(FOLDER / 'before-queue-reduction.json')
    files, native, owners = {}, {}, []

    def pin(path):
        files[str(path)] = w.sha(path)

    for sid in ['7313', '7315', '7316', '7692', '7693']:
        model = next(m for m in qa['models'] if m['set'] == sid)
        path = source_root / model['source_file']
        if w.sha(path) != model['source_sha256']:
            raise ValueError('source changed')
        pin(path)
        native[sid] = {int(p['id'].split(':')[1]): p for p in lego_prepare.read_lxf(path)[0]['parts']}
    for name, digest in w.read(w.RECON)['input_sha256'].items():
        path = w.CSV / (name + '.csv.gz')
        if w.sha(path) != digest:
            raise ValueError('inventory changed')
        pin(path)

    def add(sid, number, ids, parent, rule, steps, construction, context,
            excluded=False, run=None):
        aid = f'{sid}:source-assembly:{number}'
        members = [f'{sid}:part:{i}' for i in ids]
        actual = [p['source_part'] for p in enriched['models'][sid]['parts'] if p['semantic_assembly'] == aid]
        if set(actual) != set(members) or aid in human['assembly_decisions']:
            raise ValueError('membership changed or human-owned child: ' + aid)
        accepted = human['assembly_decisions'].get(parent)
        if excluded:
            if accepted is None or accepted['choice'] != 'SOURCE_ARTIFACT' or accepted['target'] is not None:
                raise ValueError('excluded core requires exact accepted exclusion')
            role, target = 'SOURCE_ARTIFACT', None
        else:
            if accepted:
                if accepted['choice'] not in {'PRODUCTION_UNIT', 'SECONDARY_UNIT', 'INCLUDED_EQUIPMENT'} or not accepted['target']:
                    raise ValueError('definite included parent required')
                target = accepted['target']
            else:
                inherited = next(x for x in baseline['auto_assembly_resolutions'] if x['assembly_id'] == parent)
                target = inherited['target']
                for text in inherited['evidence']:
                    path = Path(text) if text.startswith('/') else w.ROOT / text
                    if path.exists() and path.is_file():
                        pin(path)
            role = 'EQUIPMENT_INCLUDED_WITH_UNIT'
        anchor = native[sid][context[0]]
        record = {'assembly_id': aid, 'source_parts': members, 'role': role,
                  'target': target, 'attachment_owner': parent, 'rule': rule,
                  'instruction_context': steps,
                  'ownership_chain': {'source_group': members, 'official_instruction_steps': steps,
                                      'official_subassembly': construction,
                                      'final_construction': parent, 't083_target': target},
                  'connection_context': [{'source_part': f'{sid}:part:{i}',
                      'design': native[sid][i]['design_id'], 'material': material(native[sid][i]),
                      'local_position': local(native[sid][i], anchor),
                      'local_rotation': relative_rotation(native[sid][i], anchor)} for i in ids + context],
                  'evidence': ['Official instruction page renders visually inspected at full size.',
                      'Exact named source attachment context and hash-pinned inventory retained.',
                      'Scope correspondence only; no geometry, appearance, crew or canonical identity promotion.']}
        if excluded:
            record['exclusion_reason'] = 'Exact component of the already human-excluded hose core; inherit that exclusion only. Docking bay and hose endpoints keep their original separate decisions.'
            record['known_run_id'] = run['id']
            record['known_run_source_parts'] = run['source_parts']
        owners.append(record)

    add('7313', 1, [199], '7313:source-assembly:0', 'INSTRUCTION_COCKPIT_HINGED_HOOD',
        'p8 main18, following main17 paired cockpit hinge mounts', '30407 upper cockpit hood on the main mech', [169, 163, 164])
    add('7315', 0, [0, 1], '7315:source-assembly:1', 'INSTRUCTION_LOADED_ROCK_LAUNCHER',
        'p12 detachable rover substep7; p13 main9 loaded rover enters carrier frame; p14 main11 carrier joins front shuttle',
        'coloured rock/plug in the detachable rover compression launcher carried inside Solar Explorer', [232, 233])
    for number, ids, context in [(4, [516, 517], [110, 109]), (5, [518, 519], [159, 160])]:
        add('7316', number, ids, '7316:source-assembly:0', 'INSTRUCTION_LOADED_ROCK_LAUNCHER',
            'p20 module substeps11–12; p21 main13 launcher module joins robot torso',
            'two coloured rocks/round plugs loaded into paired compression launchers', context)
    hose_file = w.OUT / 'ribbed-hose-pass/family-evidence.json'
    pin(hose_file)
    runs = [x for x in w.read(hose_file)['family_signatures'] if x['set'] == '7316']
    for index, numbers, ids, parent_number in [
            (0, [6, 7, 8, 10], [520, 521, 522, 536], 9),
            (1, [11, 12, 13, 15], [537, 538, 539, 553], 14)]:
        run = next(x for x in runs if x['id'] == f'7316:family:ribbed-hose:{index}')
        parent = f'7316:source-assembly:{parent_number}'
        core = {p['source_part'] for p in enriched['models']['7316']['parts'] if p['semantic_assembly'] == parent}
        expected = {f'7316:part:{i}' for i in range(520 + 17 * index, 537 + 17 * index)}
        if core | {f'7316:part:{i}' for i in ids} != expected or not expected <= set(run['source_parts']):
            raise ValueError('known complete hose core changed')
        for number, pid in zip(numbers, ids):
            if native['7316'][pid]['design_id'] != '32123':
                raise ValueError('unsupported hose-core component')
            add('7316', number, [pid], parent, 'KNOWN_HOSE_CORE_INHERITS_ACCEPTED_EXCLUSION',
                'p50 main16: two complete hoses connect lower axle pins to upper pins of the docking bay',
                'known complete digital hose core; excluded middle core already decided by human',
                [524 + 17 * index], excluded=True, run=run)
    for number, ids in [(3, [84, 85]), (4, [86, 87])]:
        add('7693', number, ids, '7693:source-assembly:5', 'INSTRUCTION_PAIRED_TENTACLE_MODULE',
            'p50 main35 substeps1–3: hinge mount, two tails, two horn tips; p51 main36 completed saucer',
            'paired horn/tail module installed at central saucer hinge', [114, 115, 174])
    add('7693', 2, [83], '7693:source-assembly:0', 'INSTRUCTION_MOUNTED_CAPTURE_PAYLOAD',
        'p4 separate alien/hypersled build substeps1–3; p16 main16 loaded hypersled mounted on human rover',
        'capture payload base carried by the secondary human rover, distinct from free-standing crew', [255, 8])
    # Capture payloads inside two vehicle-mounted tube shells. The round source
    # plugs are only ownership-proved, not silently equated to official 3062b.
    for number, ids, context in [(3, [3], [5, 293]), (4, [4], [5, 293]),
                                 (6, [295], [218, 291]), (7, [296], [218, 291])]:
        add('7692', number, ids, '7692:source-assembly:5', 'INSTRUCTION_MOUNTED_CAPTURE_PAYLOAD',
            'p4 capture payload build; pp64–65 main20 and pp66–67 main21: mirrored tube carrier modules installed on dropship',
            'digital payload components inside the two explicit 58947 tube/57539 shell assemblies', context)

    for pdf in [FOLDER/'references/7313.pdf', FOLDER/'references/7693.pdf',
                w.OUT/'pins-ownership-pass/references/7315.pdf',
                w.OUT/'ribbed-hose-pass/references/7316.pdf', w.OUT/'ribbed-hose-pass/references/7692.pdf']:
        pin(pdf)
    for png in (FOLDER / 'references').glob('*-full-*.png'):
        pin(png)
    result = {'schema': 't084-instruction-ownership-evidence.v1', 'production_authorized': False,
              'composite_allocations': [], 'assembly_resolutions': owners,
              'input_sha256': {str(p): w.sha(p) for p in [w.QA, w.RECON, w.ENRICH,
                  w.OUT/'review-overrides.v1.json', FOLDER/'before-queue-reduction.json', FOLDER/'before-decisions.json']},
              'evidence_files': files, 'scope': 'Ownership only. No blanket part-ID scope, no nearest-owner logic; source, human answers and independent identity/pose gates unchanged.'}
    w.write(FILE, result)
    return result


def extend():
    cache = current()
    evidence = r.current_evidence()
    evidence['assembly_resolutions'] = merge_records(evidence['assembly_resolutions'], cache['assembly_resolutions'], 'assembly_id')
    evidence['evidence_files'].update(cache['input_sha256'])
    evidence['evidence_files'].update(cache['evidence_files'])
    evidence['evidence_files'][str(FILE)] = w.sha(FILE)
    w.write(r.DECISIONS, evidence)


def payload_followup(official):
    """Instruction correspondence of selected payloads, not a 30593 alias.

    The historical digital sled differs from the official integral-pin sled.
    Only the two vehicle-carried 7692 copies and the unique 7693 rover payload
    consume inventory slots. Staged surplus/other sets remain unresolved.
    """
    if PAYLOAD_FILE.exists():
        return current(PAYLOAD_FILE)
    ownership = current()
    recon = w.read(w.RECON)
    catalog = load_catalog(w.CSV, list(recon['models']))
    data = w.read(w.OUT/'review-data.json')
    assignments, budgets = {}, []
    for sid, ids in [('7692', [4, 296]), ('7693', [83])]:
        rows = [p for p in inventory_for(sid, *catalog[:4])[0] if p['part_num'] == '58843']
        if rows != [{'part_num': '58843', 'color_id': '15', 'quantity': len(ids), 'figure': None}]:
            raise ValueError('capture payload inventory changed')
        budget = {'set': sid, 'canonical_part': '58843', 'canonical_color_id': '15',
                  'official_quantity': len(ids), 'source_parts': [f'{sid}:part:{i}' for i in ids]}
        budgets.append(budget)
        for pid in budget['source_parts']:
            owner = next(a for a in ownership['assembly_resolutions'] if pid in a['source_parts'])
            if owner['rule'] != 'INSTRUCTION_MOUNTED_CAPTURE_PAYLOAD' or not owner['target']:
                raise ValueError('missing instruction-proved payload owner')
            assignments[pid] = {'canonical_part': '58843', 'canonical_color_id': '15',
                'inventory_proof': budget, 'relationship': 'SINGLE_PART_DIGITAL_SUBSTITUTE',
                'instruction_context': owner['instruction_context'], 'connection_context': owner['connection_context'],
                'required_appearance_correction': 'Use official White 58843 integral-pin Mars Mission sled at the later geometry gate. The older 30593 digital sled is a substitute, not a modern mold alias; final physical fit and carried-figure pose remain unapproved.'}
    progress = [{'id': 'capture-payload:'+row['id'], 'case_id': row['id'],
                 'rule': 'INSTRUCTION_CAPTURE_SLED_SUBSTITUTE_EXACT_PAYLOAD_BUDGET',
                 'assignments': {p: a for p, a in assignments.items() if p in row['source_parts']}}
                for row in data['part_cases'] if set(row['source_parts']) & assignments.keys()]
    geometry = official/'parts/30593.dat'
    if 'Life on Mars' not in geometry.read_text():
        raise ValueError('historical digital geometry identification changed')
    result = {'schema': 't084-instruction-payload-correspondence.v1', 'production_authorized': False,
              'composite_allocations': [], 'instruction_correspondence_extensions': progress,
              'payload_inventory_budgets': budgets,
              'input_sha256': {str(p): w.sha(p) for p in [w.RECON, w.QA, FILE, w.OUT/'review-data.json', w.OUT/'review-overrides.v1.json']},
              'evidence_files': {str(geometry): w.sha(geometry)},
              'scope': 'Exact instruction-carried payloads only. Unassigned 7692 copy0 and all other 30593 contributors remain open. Missing official 58843 geometry is a later technical gate, never certified here.'}
    w.write(PAYLOAD_FILE, result)
    evidence = r.current_evidence()
    evidence['instruction_correspondence_extensions'] = r.merge_instruction_extensions(evidence.get('instruction_correspondence_extensions', []), progress)
    evidence['evidence_files'].update(result['input_sha256'])
    evidence['evidence_files'].update(result['evidence_files'])
    evidence['evidence_files'][str(PAYLOAD_FILE)] = w.sha(PAYLOAD_FILE)
    w.write(r.DECISIONS, evidence)
    return result


def audit_remaining():
    """Retain an explicit row for every original ownership question."""
    original = [a for a in w.read(w.OUT/'pins-ownership-pass/full-ownership-audit.json')['rows'] if not a['closed']]
    proofs = {a['assembly_id']: a for a in current()['assembly_resolutions']}
    queue = w.read(w.OUT/'queue-reduction.json')
    active = {a['id'] for a in queue['assembly_cases'] if a['priority'] not in {'MACHINE_RESOLVED_OWNERSHIP', 'REVIEWED_CANDIDATE'}}
    rows = []
    hose_designs = {'30527', '71923'}
    for a in original:
        aid = a['assembly_id']
        proof = proofs.get(aid)
        designs = {x['design'] for x in a['diagnostic']}
        if proof:
            unresolved = None
            family = proof['rule']
        elif designs & hose_designs:
            family = 'LOOSE_FLEX_REFERENCE_VS_INSTALLED_RUN'
            unresolved = 'Official construction uses complete installed flex/hoses. A straight native reference has no proved complete path/connection-to-subbuild allocation; existing fitted substitutes and different nominal lengths prevent a blanket part-ID owner.'
        elif designs & {'85543', '85544'}:
            family = 'RUBBER_BAND_QUANTITY_AND_PATH_ALLOCATION'
            unresolved = 'Instruction installation is identified, but native loose samples lack the fitted path. 7312 has four round black samples versus three yellow square bands; 7644 has two red samples versus one official band; 7314 has one sample but gripper fitting is not proved.'
        elif designs == {'30153'}:
            family = 'STAGED_CRYSTAL_CARGO_ALLOCATION'
            unresolved = 'Native crystal has no uniquely proved instruction receptacle/installed attachment. Green colour and nearby vehicle/figure cannot distinguish staged cargo, loose accessory and a fitted crystal; no nearest-owner decision made.'
        elif designs == {'30593'}:
            family = 'CAPTURE_PAYLOAD_SCOPE_ALLOCATION'
            unresolved = 'Separate capture payload build is shown in official instructions, but this source copy is not yet tied to a unique carried capsule/sub-build. No blanket crew exclusion or historical-to-modern sled alias; surplus 7692 copy stays open.'
        elif designs == {'30228'}:
            family = 'FIGURE_HELD_TOOL_ATTACHMENT'
            unresolved = 'Official operator/tool context exists, but exact source hand ownership and final inclusion must be matched without borrowing the separate accepted source-assembly crew decision.'
        elif designs == {'41677'}:
            family = 'CRANE_SUBBUILD_ATTACHMENT'
            unresolved = 'Exact instruction sub-build/beam installation not established; surrounding large source assembly has an accepted UNSURE answer which is not replaced.'
        else:
            family = 'UNMAPPED_INSTRUCTION_ATTACHMENT'
            unresolved = 'No uniquely established instruction step + physical source attachment + final target chain; proximity and same colour rejected as sufficient evidence.'
        sid = aid.split(':')[0]
        rows.append({'assembly_id': aid, 'source_parts': a['source_parts'],
                     'closed': aid not in active, 'proof': proof,
                     'family': family, 'unresolved_reason': unresolved,
                     'official_instruction_source': 'https://www.lego.com/en-us/service/building-instructions/'+sid,
                     'instruction_chain_status': 'COMPLETE_SCOPE_ONLY' if proof else 'INCOMPLETE_EXPLICIT_OPEN'})
    assert len(rows) == 63 and sum(x['closed'] for x in rows) == len(proofs)
    w.write(FOLDER/'full-ownership-audit.json', {'schema': 't084-instruction-ownership-audit.v1',
        'examined': 63, 'closed': len(proofs), 'remaining': len(active), 'rows': rows,
        'policy': 'Instruction construction sequence is authority. Missing physical mapping is explicit; no proximity/nearest-component inference, no changed human decisions.'})
    recon = w.read(w.RECON)
    catalog = load_catalog(w.CSV, list(recon['models']))
    passes = []
    for family, designs, official_ids in [
            ('LOOSE_FLEX_REFERENCE_VS_INSTALLED_RUN', hose_designs, {'758c03','78c10','78c13','78c14'}),
            ('RUBBER_BAND_QUANTITY_AND_PATH_ALLOCATION', {'85543','85544'}, {'23229','85543','85544'})]:
        selected = [a for a in rows if not a['closed'] and a['family'] == family]
        passes.append({'family': family, 'ownership_cases_examined': len(selected), 'closures': 0,
            'source_groups': [a['assembly_id'] for a in selected],
            'inventories': {s: [p for p in inventory_for(s, *catalog[:4])[0] if p['part_num'] in official_ids]
                           for s in sorted({a['assembly_id'].split(':')[0] for a in selected})},
            'native_diagnostics': [{k: v for k,v in a.items() if k != 'diagnostic'} | {
                'native_representations': [{k:v for k,v in p.items() if k != 'nearest_diagnostic_only'} for p in a['diagnostic']]}
                for a in original if a['assembly_id'] in {x['assembly_id'] for x in selected}],
            'conclusion': 'No additional safe closure: complete instruction-to-native fitted path/copy allocation is missing. Do not spend inventory twice or substitute a different physical length/shape by ID.'})
    passes[0]['installation_locators'] = {'7313': 'p7 main16 fitted arm hoses', '7314': 'pp8,13 arm hose builds',
        '7316': 'p50 main16 two dock hoses', '7692': 'p12 main9 two 10L hoses on alien wing assembly',
        '7649': 'walker drill-arm flex runs; exact step-to-straight-template map remains unproved'}
    passes[1]['installation_locators'] = {'7312': 'p8 main14 two front bands; p15 arm substep8 third band',
        '7314': 'p9 main12 gripper band', '7644': 'book1 p54 main21 single transmission band'}
    w.write(FOLDER/'low-yield-family-research.json', {'passes': passes,
        'stop_reason': 'Two consecutive instruction/path allocation families give zero additional safe closure; retain explicit evidence gaps, do not guess poses or copy allocation.'})
    closure = w.read(FOLDER/'closure-audit.json')
    remaining_ids = (set(x['id'] for x in queue['part_cases'] if x['current_target_source_parts'] and x['priority'] not in {
        'REVIEWED_CANDIDATE','MACHINE_RESOLVED_CORRESPONDENCE','MACHINE_RESOLVED_TARGET_CORRESPONDENCE'}) | active)
    prior = w.read(w.OUT/'pins-ownership-pass/remaining-classification.json')
    technical = set(prior['technical_case_ids']) & remaining_ids
    research = remaining_ids - technical
    assert len(remaining_ids) == closure['remaining_production_blocking_cases']
    w.write(FOLDER/'remaining-classification.json', {'remaining':len(remaining_ids),
        'automatic_or_researchable':len(research), 'technical_evidence_blocked':len(technical),
        'confirmed_genuinely_human_only':0, 'research_case_ids':sorted(research),
        'technical_case_ids':sorted(technical), 'human_case_ids':[],
        'policy':'Conservative continuation of the frozen prior technical classification; examined-but-open ownership rows remain researchable, not silently promoted to human-only or declared solved.'})


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root', type=Path, required=True)
    ap.add_argument('--payload-followup', type=Path)
    ap.add_argument('--audit', action='store_true')
    args = ap.parse_args()
    result = build(args.source_root)
    extend()
    if args.payload_followup:
        payload_followup(args.payload_followup)
    if args.audit:
        audit_remaining()
    print({'ownership_proofs': len(result['assembly_resolutions']),
           'rules': len({x['rule'] for x in result['assembly_resolutions']})})
