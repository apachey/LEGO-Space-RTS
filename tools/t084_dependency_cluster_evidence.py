#!/usr/bin/env python3
"""Three installation-bound cluster proofs, never production geometry aliases."""
from pathlib import Path
from collections import Counter
import argparse
import math
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_reduce_review_queue as reduce
from t084_part_identity_evidence import current
from t084_family_evidence import local
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'dependency-cluster-pass'
FILE = FOLDER / 'cluster-correspondence-evidence.json'


def validate_allocations(value):
    expected = {
        '7316:rack:2790:0': ('7316','2790','7', {f'7316:part:{n}' for n in range(183,194)}),
        '7316:rack:2790:1': ('7316','2790','7', {f'7316:part:{n}' for n in range(300,311)}),
        '7649:Commander:head-body': ('7649','62723pat0001','34', {'7649:part:48'}),
        '7312:canopy:receiver': ('7312','4315','0', {'7312:part:29'}),
        '7312:canopy:dome': ('7312','30083','40', {'7312:part:73'})}
    expected.update({f'7649:Commander:limb:{i}': ('7649','62724','34', {f'7649:part:{n}'}) for i,n in enumerate(range(49,53))})
    if value['production_authorized'] is not False or {a['id'] for a in value['composite_allocations']} != set(expected) or len(value['composite_allocations']) != len(expected):
        raise ValueError('exact three cluster partitions required')
    used = set()
    for a in value['composite_allocations']:
        sid, canonical, colour, members = expected[a['id']]
        if (a['set'], a['canonical_part'], a['canonical_color_id']) != (sid, canonical, colour) or set(a['source_parts']) != members or len(a['source_parts']) != len(members):
            raise ValueError('cluster source boundary or logical inventory slot changed')
        if a['canonical_quantity'] != 1 or a['official_quantity'] != 1 or a['source_quantity'] != len(members) or a['production_authorized'] is not False or not a['instruction_context'] or not a['connection_context']:
            raise ValueError('one whole allocation per factory slot required')
        if used & members: raise ValueError('cluster contributor double spending')
        used.update(members)
    return value


def racks(native):
    parts = {p['id']: p for p in native['parts']}
    results = []
    for rigid_id, joints in [('11', [28, 29]), ('27', [38, 39])]:
        rigid = next(g for g in native['rigids'] if g['id'] == rigid_id)
        if Counter(parts[p]['design_id'] for p in rigid['members']) != Counter({'32123': 8, '32126': 2, '3706': 1}):
            raise ValueError('complete rack boundary changed')
        ends = [j for j in native['mechanical_candidates'] if set(j['members']) & set(rigid['members'])]
        if {j['id'] for j in ends} != {f'joint:{j}' for j in joints}:
            raise ValueError('both exact rack installation hosts required')
        for j in ends:
            if Counter(parts[p]['design_id'] for p in j['members'] if p not in rigid['members']) != Counter({'6553': 1, '32014': 1, '4519': 1, '30553': 1}):
                raise ValueError('rack pin/hinge host changed')
            # Native altered construction has a measured submillimetre residual;
            # this is an identity witness, explicitly not final seating approval.
            if math.dist(*j['connection_points_source']) > .0003:
                raise ValueError('rack authored endpoints detached')
            if math.dist(*j['axes_source_candidate']) > .00002:
                raise ValueError('rack insertion axes changed')
        span = math.dist(ends[0]['connection_points_source'][0], ends[1]['connection_points_source'][0])
        if abs(span - 5.6) > .0001:
            raise ValueError('rack end-hole span must be seven studs')
        results.append({'rigid': rigid, 'parts': [parts[p] for p in rigid['members']], 'joints': ends, 'end_hole_span_studs': span / .8})
    if set(results[0]['rigid']['members']) & set(results[1]['rigid']['members']):
        raise ValueError('rack source double spending')
    return results


def commander(native):
    parts = {p['id']: p for p in native['parts']}
    ids = {f'part:{n}' for n in range(48, 53)}
    if {p['id'] for p in native['parts'] if p['design_id'] in {'53988', '87569'}} != ids:
        raise ValueError('whole Commander source boundary changed')
    if parts['part:48']['design_id'] != '53988' or any(parts[f'part:{n}']['design_id'] != '87569' for n in range(49, 53)):
        raise ValueError('Commander head/body and four limb partition changed')
    ends = [j for j in native['mechanical_candidates'] if set(j['members']) & ids]
    if {j['id'] for j in ends} != {f'joint:{n}' for n in range(17, 21)}:
        raise ValueError('Commander boundary has unexplained shared contributors')
    for j, limb in zip(sorted(ends, key=lambda j: j['id']), range(49, 53)):
        if set(j['members']) != {'part:48', f'part:{limb}'} or math.dist(*j['connection_points_source']) > .00002:
            raise ValueError('Commander individual limb station changed')
    # Upper and lower opposed ports are determined by the authored torso frame,
    # not native Parts ordering or green material.
    for left, right in [(ends[0], ends[1]), (ends[2], ends[3])]:
        if math.dist(left['axes_source_candidate'][0], [-v for v in right['axes_source_candidate'][0]]) > .00002:
            raise ValueError('Commander opposed limb ports required')
    return {'parts': [parts[p] for p in sorted(ids)], 'joints': ends,
            'station_roles': {'49': 'upper opposed port A', '50': 'upper opposed port B', '51': 'lower opposed port A', '52': 'lower opposed port B'}}


def canopy(native):
    parts = {p['id']: p for p in native['parts']}
    if {p['id'] for p in native['parts'] if p['design_id'] in {'44568', '50747'}} != {'part:29', 'part:73'}:
        raise ValueError('complete installed canopy interface changed')
    if parts['part:28']['design_id'] != '3660' or parts['part:29']['design_id'] != '44568' or parts['part:73']['design_id'] != '50747':
        raise ValueError('canopy receiver mounting host changed')
    if math.dist(local(parts['part:29'], parts['part:28']), [-.8, .96, .8]) > .00002:
        raise ValueError('receiver stud station changed')
    joint = next(j for j in native['mechanical_candidates'] if j['id'] == 'joint:6')
    if {a['rigidRef'] for a in joint['endpoints_source_local']} != {'3', '10'} or math.dist(*joint['connection_points_source']) > .00002:
        raise ValueError('canopy pivot/context changed')
    receiver = next(g for g in native['rigids'] if 'part:29' in g['members'])
    moving = next(g for g in native['rigids'] if 'part:73' in g['members'])
    if 'part:28' not in receiver['members'] or moving['members'] != ['part:73']:
        raise ValueError('canopy source boundary changed')
    return {'receiver': parts['part:29'], 'mounting_host': parts['part:28'], 'canopy': parts['part:73'], 'joint': joint,
            'functional_difference': 'Source uses locking fingers; official4315/30083 uses the roof-holder hinge. Identity installation correspondence does not certify functional or fit equivalence.'}


def build(source_root, official):
    if FILE.exists():
        return validate_allocations(current(FILE))
    old = r.current_evidence(); data = w.read(w.OUT / 'review-data.json'); human = w.read(w.OUT / 'review-overrides.v1.json')
    raw = {p['source_part']: p for m in w.read(w.ENRICH)['models'].values() for p in m['parts']}
    owners = reduce.effective_part_targets(raw, data, human, w.read(w.OUT / 'queue-reduction.json')['auto_assembly_resolutions'], old)
    cat = load_catalog(w.CSV, ['7316', '7649', '7312']); qa = w.read(w.QA)
    used = {p for a in r.materialized_allocations(old) for p in a['source_parts']}
    used |= {p for f in ['instruction_part_correspondences', 'instruction_correspondence_extensions'] for x in old.get(f, []) for p in x['assignments']}
    used |= {p for f in ['part_resolutions', 'partial_part_correspondences', 'whole_part_correspondences'] for x in old.get(f, []) for p in x['source_parts']}
    allocs = []; assignments = {}; files = []; ctxs = {}
    steps = {
        '7316': 'Official printed p18/main9 builds four6553+32014+4519+30553 end hosts; p19/main10 inset2x installs one2790 rack between each pair. Full source rigids11/27 match both end hosts, explicit joints28/29 and38/39, parallel hole axes and seven-stud end-hole span. Pinned2790a.dat, not misleading2790.dat gear-holder alias, has holes at x=±70LDU. Both exact LightGray inventory slots reserved once.',
        '7649': 'Official booklet1 printed p3/figure4: one combined62723pat0001 head/body and four62724 limbs, two upper and two lower. Native whole figure is53988 combined head/body part48 with four87569 limb proxies49–52, individually authored joints17–20 at opposed upper/lower ports. This complete five-Part partition has no independent projectile or head use and reserves the one figure inventory once.',
        '7312': 'Official printed p5/main10 mounts the sole Black4315 receiver on the cockpit rear White3660 construction; p9/main16 installs the sole TransBlack30083 dome on that receiver. Native44568 part29 has the same specific rear3660 stud host station and50747 part73 is its single moving dome on joint6. The complete pair has no second receiver/canopy use. Locking-finger source vs roof-holder official function remains an explicit later replacement requirement.'}
    for sid in steps:
        m = next(m for m in qa['models'] if m['set'] == sid); path = source_root / m['source_file']
        if w.sha(path) != m['source_sha256']:
            raise ValueError('protected source changed')
        native = lego_prepare.read_lxf(path)[0]; files.append(path); inv = inventory_for(sid, *cat[:4])[0]
        if sid == '7316':
            contexts = racks(native); configs = [(f'7316:rack:2790:{i}', ctx['rigid']['members'], '2790', '7', ctx) for i, ctx in enumerate(contexts)]
            assert [p for p in inv if p['part_num'] == '2790'] == [{'part_num': '2790', 'color_id': '7', 'quantity': 2, 'figure': None}]
        elif sid == '7649':
            ctx = commander(native); configs = [('7649:Commander:head-body', ['part:48'], '62723pat0001', '34', ctx)]
            configs += [(f'7649:Commander:limb:{i}', [f'part:{n}'], '62724', '34', ctx) for i, n in enumerate(range(49, 53))]
            assert [p for p in inv if p['part_num'].startswith('627')] == [{'part_num': '62723pat0001', 'color_id': '34', 'quantity': 1, 'figure': 'fig-006973'}, {'part_num': '62724', 'color_id': '34', 'quantity': 4, 'figure': 'fig-006973'}]
        else:
            ctx = canopy(native); configs = [('7312:canopy:receiver', ['part:29'], '4315', '0', ctx), ('7312:canopy:dome', ['part:73'], '30083', '40', ctx)]
            assert [p for p in inv if p['part_num'] in {'4315', '30083'}] == [{'part_num': '30083', 'color_id': '40', 'quantity': 1, 'figure': None}, {'part_num': '4315', 'color_id': '0', 'quantity': 1, 'figure': None}]
        ctxs[sid] = [c[4] for c in configs]
        for aid, members, canonical, colour, ctx in configs:
            ids = [sid + ':' + p for p in members]
            if set(ids) & used or len({owners[p] for p in ids}) != 1 or not owners[ids[0]]:
                raise ValueError('cluster allocation conflicts with prior proof/ownership')
            correction = f'BLOCKING_LATER_{sid}_{canonical}_FRAME_FIT_APPEARANCE: exact canonical interface, replacement transform, final fit/pose, function and appearance remain OPEN; production_authorized=false.'
            allocs.append({'id': aid, 'set': sid, 'family': canonical, 'source_parts': ids, 'source_quantity': len(ids), 'canonical_part': canonical, 'canonical_color_id': colour,
                          'canonical_quantity': 1, 'official_quantity': 1, 'scope_status': 'OWNED_BY_TARGET', 'production_target': owners[ids[0]], 'rule': 'COMPLETE_INSTALLATION_CLUSTER_PARTITION',
                          'inventory_slot': aid, 'whole_inventory_budget': [p for p in inv if p['part_num'] == canonical], 'verified_native_signature': ctx,
                          'instruction_context': steps[sid], 'connection_context': str(ctx), 'relationship': 'CONFIRMED_DIGITAL_COMPOSITE_PROXY', 'production_authorized': False})
            for p in ids:
                assignments[p] = {'allocation_id': aid, 'canonical_part': canonical, 'canonical_color_id': colour, 'relationship': 'CONFIRMED_DIGITAL_COMPOSITE_PROXY',
                                  'instruction_context': steps[sid], 'connection_context': str(ctx), 'required_appearance_correction': correction}
            used.update(ids)
    progress = []
    for row in data['part_cases']:
        found = {p: a for p, a in assignments.items() if p in row['source_parts']}
        if found:
            if row['id'] in human['part_decisions']:
                raise ValueError('human decision immutable')
            progress.append({'id': 'DEPENDENCY_CLUSTER:' + row['id'], 'case_id': row['id'], 'rule': 'COMPLETE_INSTALLATION_CLUSTER_PARTITION', 'assignments': found})
    files += [w.OUT / 'ownership-instruction-pass/references/7316' / f'p-{n:02}.png' for n in [18, 19]]
    files += [w.OUT / 'ownership-instruction-pass/references/7649-b1/p-03.png', w.OUT / 'pins-ownership-pass/references/7312-inspect-05.png', w.OUT / 'pins-ownership-pass/references/7312-inspect-09.png']
    files += [w.OUT / 'ribbed-hose-pass/references/7316.pdf', w.OUT / 'blocker-resolution/references/7649-book1.pdf', w.OUT / 'pins-ownership-pass/references/7312.pdf']
    files += [official / 'parts' / (name + '.dat') for name in ['2790a', '4315', '30083', '44568', '50747']]
    files += [w.CSV / (name + '.csv.gz') for name in w.read(w.RECON)['input_sha256']]
    w.write(FILE, {'schema': 't084-part-identity-evidence.v1', 'production_authorized': False, 'composite_allocations': allocs, 'instruction_correspondence_extensions': progress,
                   'reserved_unrepresented_figure_details': [{'set': '7649', 'part': '3062b', 'colour': '42', 'quantity': 1, 'source_parts': [], 'classification': 'BLOCKING_LATER', 'requirement': 'Official Commander chest insert has no native figure contributor. Add only in a future authorized geometry task; do not consume vehicle round bricks.', 'production_authorized': False}],
                   'input_sha256': {str(p): w.sha(p) for p in [w.QA, w.RECON, w.ENRICH, w.OUT / 'review-data.json', w.OUT / 'review-overrides.v1.json', FOLDER / 'before-decisions.json']},
                   'evidence_files': {str(p): w.sha(p) for p in files}, 'reference_provenance': {s: 'https://www.lego.com/en-us/service/building-instructions/' + s for s in steps},
                   'catalog_provenance': ['https://library.ldraw.org/parts/3101', 'https://www.bricklink.com/v2/catalog/catalogitem.page?P=2790', 'https://www.bricklink.com/v2/catalog/catalogitem.page?C=84&P=53988', 'https://www.bricklink.com/catalogItemInv.asp?M=mm010&viewCodes=Y'],
                   'catalog_bytes': 'Web text checked; catalog HTML bytes not downloaded. Catalog names do not certify production geometry.'})
    return validate_allocations(current(FILE))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--source-root', type=Path, required=True); ap.add_argument('--official', type=Path, required=True)
    args = ap.parse_args(); build(args.source_root, args.official)
