#!/usr/bin/env python3
"""Bounded, offline track/Aero Tube evidence pass. Never edits source models.

Correspondence only: canonical appearance and pose remain separate gates.
Spatial candidates are accepted only with rigid end signatures, axial contacts,
official instruction topology and exact inventory allocation.
"""
from collections import Counter
from pathlib import Path
import argparse
import math
import sys
import lego_prepare
import t084_review_workbench as w
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'track-aero-pass'
FILE = FOLDER / 'family-evidence.json'
RULE_TRACK = 'OFFICIAL_TWO_WHEEL_CONTINUOUS_TREAD_PROXY'
RULE_TUBE = 'OFFICIAL_AERO_TUBE_PORT_TO_PORT_RUN'
RULE_JOINER = 'OFFICIAL_AERO_JOINER_RIGID_COMPOSITE'


def position(p):
    return [p['matrix'][i][3] for i in range(3)]


def local(p, anchor):
    m = anchor['matrix']
    v = [position(p)[i] - position(anchor)[i] for i in range(3)]
    return [sum(m[j][i] * v[j] for j in range(3)) for i in range(3)]


def relative_rotation(p, anchor):
    return [[sum(anchor['matrix'][k][i]*p['matrix'][k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def axis(p):
    return [p['matrix'][i][2] for i in range(3)]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def material(p):
    return p['materials_raw'].split(',')[0]


def undecorated(p):
    return set((p.get('decoration_raw') or '0').split(',')) == {'0'}


def rigid_matches(parts, template, allow_internal_omission=False):
    """Exact type/layout signature in the brick's frame, not a radius cluster.

    The independently recorded 7690 pump variant omits one internal brick;
    all other 30 positions must exist. It is never geometry approval.
    """
    result = []
    for anchor in parts:
        if anchor['design_id'] != '32064':
            continue
        members, missing = [], []
        for entry in template:
            design, v = entry[:2]
            rotation = entry[2] if len(entry) > 2 else None
            hits = [p for p in parts if p['design_id'] == design and material(p) == material(anchor)
                    and undecorated(p)
                    and math.dist(local(p, anchor), v) < .005
                    and (rotation is None or max(abs(relative_rotation(p,anchor)[i][j]-rotation[i][j]) for i in range(3) for j in range(3)) < .005)]
            if len(hits) == 1:
                members.append(hits[0])
            else:
                missing.append((design, v))
        omission = (allow_internal_omission and len(missing) == 1
                    and missing[0][0] == '32064'
                    and math.dist(missing[0][1], [0, 0, -1.6]) < .005)
        if not missing or omission:
            if len({p['id'] for p in members}) != len(members):
                raise ValueError('ambiguous rigid template')
            result.append({'anchor': anchor, 'parts': members, 'internal_omission': bool(missing)})
    consumed = [p['id'] for m in result for p in m['parts']]
    if len(consumed) != len(set(consumed)):
        raise ValueError('overlapping joiner allocations')
    return result


def port_contact(ring, anchor):
    v = local(ring, anchor)
    return (math.hypot(v[0] - .4, v[1] - .58) < .55
            and .3 < v[2] < 1.6 and abs(dot(axis(ring), axis(anchor))) > .85)


def axial_bridge(a, b):
    v = [position(b)[i] - position(a)[i] for i in range(3)]
    length = math.dist(position(a), position(b))
    if not .65 < length < .9:
        return False
    return abs(dot(axis(a), axis(b))) > .99 and abs(dot(axis(a), v)) / length > .99


def checked_allocations(allocations, inventory):
    seen = set()
    quantities = Counter()
    for a in allocations:
        if not a['source_parts'] or len(set(a['source_parts'])) != len(a['source_parts']):
            raise ValueError('invalid reversible source membership')
        if seen.intersection(a['source_parts']):
            raise ValueError('source double allocation')
        seen.update(a['source_parts'])
        quantities[(a['canonical_part'], a['canonical_color_id'])] += a['canonical_quantity']
    for key, qty in quantities.items():
        if qty > inventory.get(key, 0):
            raise ValueError('canonical inventory double spending: ' + str(key))
    return quantities


def build(source_root, official):
    recon = w.read(w.RECON)
    data = w.read(w.OUT / 'review-data.json')
    old = w.read(FOLDER / 'before-decisions.json')
    qa = w.read(w.QA)
    catalog = load_catalog(w.CSV, list(recon['models']))
    inventory = {s: Counter({}) for s in ['7317', '7690', '7691', '7697']}
    for sid in inventory:
        for p in inventory_for(sid, *catalog[:4])[0]:
            inventory[sid][(p['part_num'], p['color_id'])] += p['quantity']
    evidence_files = {}
    for name, digest in recon['input_sha256'].items():
        path = w.CSV / (name + '.csv.gz')
        if w.sha(path) != digest:
            raise ValueError('changed pinned catalog')
        evidence_files[str(path)] = digest
    native = {}
    for sid in inventory:
        model = next(m for m in qa['models'] if m['set'] == sid)
        path = source_root / model['source_file']
        if w.sha(path) != model['source_sha256']:
            raise ValueError('source changed: ' + sid)
        evidence_files[str(path)] = w.sha(path)
        native[sid] = lego_prepare.read_lxf(path)[0]['parts']
    refs = FOLDER / 'references'
    pinned = {'7317.pdf': 'a1335dde068f98300c23d84e7a0a3d0e7a84d23146125dfcd5a30d03d8a30e17',
              '7690-book1.pdf': '42fe89e0b0996a36104423ba2b62964456f09933285ce8c1d692aaa441d6e700',
              '7690-book2.pdf': 'f9ae107d1a5b5258c0b9390734fc5ed02a20e58c969cb527423e6090becedcd3',
              '7697.pdf': '4c2066be74288f4f459c9e277ad189d5b6248b16188f574b1213a27d7e84398e'}
    for name, digest in pinned.items():
        if w.sha(refs / name) != digest:
            raise ValueError('changed official instruction book')
    for path in refs.iterdir():
        if path.suffix in {'.pdf', '.png'}:
            evidence_files[str(path)] = w.sha(path)
    book = w.ROOT / 'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf'
    evidence_files[str(book)] = w.sha(book)
    for name in ['53992-f1.dat', '53992k01.dat', '53992k02.dat', '23221.dat', '23221k01.dat', '23221k02.dat', '30585a.dat', '30585b.dat']:
        path = official / 'parts' / name
        if '!LDRAW_ORG Part' not in path.read_text():
            raise ValueError('nonofficial geometry')
        evidence_files[str(path)] = w.sha(path)
    from t084_resolve_review import official_colour_bridge
    colors = official_colour_bridge(official / 'LDConfig.ldr', catalog[5])
    if any(colors.get(k) != {v} for k, v in [('106', '25'), ('40', '47'), ('182', '182')]):
        raise ValueError('family colour bridge changed')
    evidence_files[str(official / 'LDConfig.ldr')] = w.sha(official / 'LDConfig.ldr')
    ref = next(p for p in native['7691'] if p['id'] == 'part:53')
    template = [(p['design_id'], local(p, ref), relative_rotation(p, ref)) for p in native['7691']
                if material(p) == '40' and math.dist(local(p, ref), [0]*3) < 3.01]
    assert len(template) == 31
    a_ref = next(p for p in native['7317'] if p['id'] == 'part:259')
    a_template = [(p['design_id'], local(p, a_ref), relative_rotation(p, a_ref)) for p in native['7317']
                  if material(p) == '136' and -.805 < local(p,a_ref)[0] < 1.605
                  and -.645 < local(p,a_ref)[1] < 1.925 and -.805 < local(p,a_ref)[2] < .005]
    assert len(a_template) == 27
    signatures, allocations = [], []
    instructions = {
        '7317': 'official pp68–69 steps1/3: pump-to-hangar, then five branch/terminal tubes; thirteen ports including standalone joiner; joiner revision unresolved',
        '7690': 'official book1 p48 end-band preparation, p49 pump-to-three-port router and three outgoing runs; book2 pp28–29 three terminal connections on gantry',
        '7691': 'official p25 step3 tube-to-pump; p26 opposite end to white craft, seating explicitly illustrated',
    }
    for sid in ['7317', '7690', '7691']:
        parts = native[sid]
        lookup = {p['id']: p for p in parts}
        modules = rigid_matches(parts, template, sid == '7690')
        expected_joiners = {'7317': 4, '7690': 8, '7691': 2}[sid]
        if len(modules) != expected_joiners:
            raise ValueError('joiner template coverage changed: ' + sid)
        for m in modules:
            m['canonical_part'] = '30585b'
        if sid == '7317':
            short = rigid_matches(parts, a_template)
            if len(short) != 9:
                raise ValueError('7317 short joiner signature changed')
            for m in short:
                m['canonical_part'] = '30585a'
            modules += short
        clusters = [c for c in recon['models'][sid]['proxy_clusters'] if ':proxy:aero-tube:' in c['id']]
        groups = [[lookup[pid] for pid in c['source_parts']] for c in clusters]
        # 7690's split is a single axial seam, with no rigid port in between.
        seam = None
        if sid == '7690':
            bridges = []
            for i, a in enumerate(groups):
                for j in range(i+1, len(groups)):
                    for p in a:
                        for q in groups[j]:
                            if axial_bridge(p, q):
                                bridges.append((i, j, p, q))
            if len(bridges) != 1:
                raise ValueError('ambiguous Aero Tube axial seam')
            i, j, a, b = bridges[0]
            if any(port_contact(a, m['anchor']) or port_contact(b, m['anchor']) for m in modules):
                raise ValueError('seam is an actual joiner')
            seam = {'source_parts': [sid+':'+a['id'], sid+':'+b['id']],
                    'gap_ldd': math.dist(position(a), position(b)),
                    'axis_alignment': abs(dot(axis(a), axis(b))), 'no_joiner_at_seam': True}
            groups[i] += groups[j]
            del groups[j]
        expected = {'7317': 6, '7690': 4, '7691': 1}[sid]
        if len(groups) != expected:
            raise ValueError('tube quantity conflict')
        if sid != '7317' and (inventory[sid][('23221','182')] != expected
                              or inventory[sid][('30585b','47')] != expected * 2):
            raise ValueError('full-set tube/joiner inventory quantity conflict')
        used_ports = []
        for i, group in enumerate(groups):
            contacts = []
            for m in modules:
                hits = [p for p in group if port_contact(p, m['anchor'])]
                if not hits:
                    continue
                # One contact per port: preserve all rings, choose its closest
                # axial endpoint. Report unseated fan geometry separately.
                p = min(hits, key=lambda p: local(p, m['anchor'])[2])
                v = local(p, m['anchor'])
                aligned = abs(dot(axis(p), axis(m['anchor'])))
                contacts.append({'anchor': sid+':'+m['anchor']['id'], 'ring': sid+':'+p['id'],
                                 'ring_in_port_frame': v, 'axis_alignment': aligned,
                                 'source_seating_requires_correction': math.hypot(v[0]-.4, v[1]-.58) > .025 or aligned < .99})
            # Only Mars Mission complete 3-stud end signatures are certified.
            if sid != '7317' and (len(contacts) != 2 or len({c['anchor'] for c in contacts}) != 2):
                raise ValueError('tube lacks two distinct axial end contacts: ' + sid + ':' + str(i))
            used_ports.extend(c['anchor'] for c in contacts)
            source_materials = sorted({material(p) for p in group})
            expected_material = '182' if sid != '7317' else '27'
            if source_materials != [expected_material] or any(p['design_id'] != '4185' for p in group):
                raise ValueError('tube signature/color changed')
            if any(not undecorated(p) for p in group):
                raise ValueError('decorated tube substitute is not this family')
            ids = [sid+':'+p['id'] for p in group]
            signatures.append({'set': sid, 'kind': 'tube_run', 'source_parts': ids, 'source_signature': {'design': '4185', 'material': source_materials, 'ring_count': len(group)},
                               'canonical_part': '23221', 'canonical_quantity': 1, 'contacts': contacts,
                               'official_instruction_context': instructions[sid], 'seam': seam if sid == '7690' and a in group else None,
                               'status': 'PROVEN_CORRESPONDENCE_APPEARANCE_OPEN' if sid != '7317' else 'UNRESOLVED_INVENTORY_COLOUR_AND_JOINER_REVISION',
                               'source_path': [{'source_part': sid+':'+p['id'], 'position_ldd': position(p), 'local_z_axis': axis(p), 'source_bone_count': len(p['bones'])} for p in group],
                               'canonical_geometry': '23221.dat; 6 LDU corrugation pitch, 32-stud length; source ring spacing is not canonical geometry'})
            if sid != '7317':
                allocations.append({'id': sid+':family:aero-run:'+str(i), 'set': sid, 'family': 'aero', 'rule': RULE_TUBE,
                                    'source_parts': ids, 'canonical_part': '23221', 'canonical_color_id': '182', 'canonical_quantity': 1,
                                    'contacts': contacts, 'required_appearance_correction': 'replace pulley rings with official Aero Tube corrugated profile and physical length; preserve endpoints, pose not approved',
                                    'evidence': [instructions[sid], 'two rigid joiners, axial contacts, exact tube and port counts; pinned inventory', 'official 23221 geometry names BrickLink x153']})
        if sid != '7317' and (len(used_ports) != expected*2 or len(set(used_ports)) != len(used_ports)):
            raise ValueError('tube port double use or missing port')
        for m in modules:
            signatures.append({'set': sid, 'kind': 'joiner', 'anchor': sid+':'+m['anchor']['id'],
                               'source_parts': [sid+':'+p['id'] for p in m['parts']], 'canonical_part': m['canonical_part'],
                               'status': 'PROVEN_CORRESPONDENCE_APPEARANCE_OPEN' if sid != '7317' else 'SOURCE_VARIANT_IDENTIFIED_PINNED_INVENTORY_REVISION_OPEN',
                               'internal_omission': m['internal_omission']})
            if sid != '7317':
                allocations.append({'id': sid+':family:joiner:'+m['anchor']['id'], 'set': sid, 'family': 'aero', 'rule': RULE_JOINER,
                                    'source_parts': [sid+':'+p['id'] for p in m['parts']], 'canonical_part': '30585b', 'canonical_color_id': '47', 'canonical_quantity': 1,
                                    'required_appearance_correction': 'replace full rigid digital cuff with official 30585b clear joiner; internal source approximation is not approved',
                                    'evidence': [instructions[sid], '31-position rigid composite signature; 7690 pump variant has exactly one missing internal brick', 'BrickLink verifies eight clear joiners in 7690 and two in 7691; pinned inventory agrees']})
        checked_allocations([a for a in allocations if a['set'] == sid], inventory[sid])
    # Tread identity is a genuine proxy, never a modern-mold correspondence.
    sid = '7697'
    parts = native[sid]
    wheels = [p for p in parts if p['design_id'] == '56145']
    links = [p for p in parts if p['design_id'] == '3873']
    if len(wheels) != 4 or len(links) != 94 or {material(p) for p in links} != {'106'}:
        raise ValueError('tread family changed')
    if inventory[sid][('53992','25')] != 2:
        raise ValueError('full-set tread inventory quantity conflict')
    if any(not undecorated(p) for p in links):
        raise ValueError('decorated tread substitute is not this family')
    planes = sorted({round(position(p)[0], 2) for p in links})
    assert len(planes) == 2
    for i, x in enumerate(planes):
        group = [p for p in links if round(position(p)[0], 2) == x]
        pair = [p for p in wheels if abs(position(p)[0]-x) < .03]
        if len(group) != 47 or len(pair) != 2 or abs(math.dist(position(pair[0]), position(pair[1]))*25 - 240) > .01:
            raise ValueError('unsupported tread wheel configuration')
        # The full ring surrounds both wheels in its plane, not just two nearby origins.
        for p in pair:
            for axis_index in [1, 2]:
                if not min(position(q)[axis_index] for q in group) < position(p)[axis_index] < max(position(q)[axis_index] for q in group):
                    raise ValueError('tread does not enclose its wheels')
        allocations.append({'id': sid+':family:tread:'+str(i), 'set': sid, 'family': 'track', 'rule': RULE_TRACK,
                            'source_parts': [sid+':'+p['id'] for p in group], 'canonical_part': '53992', 'canonical_color_id': '25', 'canonical_quantity': 1,
                            'wheel_source_parts': [sid+':'+p['id'] for p in pair], 'wheel_pitch_ldu': 240,
                            'required_appearance_correction': 'replace 47 separate links with continuous 36-ridge official 53992-f1 formed tread; do not certify source approximation',
                            'evidence': ['official 7697 p52 step12 wheels, p53 step13 two continuous orange belts', 'pinned inventory and BrickLink x1681: two orange 53992/13972 logical treads', 'official 53992-f1 comments locate two 54087 wheel centres at -120/+120 LDU; source rims have the same 240 LDU pitch']})
    checked_allocations([a for a in allocations if a['set'] == sid], inventory[sid])
    signatures.extend(a for a in allocations if a['family'] == 'track')
    # Close a case only when EVERY original member belongs to proven allocations
    # with one logical identity. No partial row, human answer or old result is replaced.
    allocated = {pid: a for a in allocations for pid in a['source_parts']}
    old_ids = {p['case_id'] for p in old['part_resolutions']}
    human_ids = set(w.read(w.OUT / 'review-overrides.v1.json')['part_decisions'])
    resolutions = []
    for row in data['part_cases']:
        if row['id'] in old_ids | human_ids or not row['source_parts'] or not all(p in allocated for p in row['source_parts']):
            continue
        aa = [allocated[p] for p in row['source_parts']]
        if len({a['canonical_part'] for a in aa}) != 1 or len({a['rule'] for a in aa}) != 1:
            continue
        resolutions.append({'case_id': row['id'], 'source_parts': row['source_parts'], 'canonical_part': aa[0]['canonical_part'],
                            'choice': 'RESEARCH_COMPOSITE_PROXY', 'rule': aa[0]['rule'], 'evidence': aa[0]['evidence'],
                            'canonical_color_by_set': {a['set']: a['canonical_color_id'] for a in aa},
                            'required_appearance_correction': aa[0]['required_appearance_correction'],
                            'composite_allocation_ids': sorted({a['id'] for a in aa})})
    result = {'schema': 't084-family-evidence.v1', 'production_authorized': False,
              'input_sha256': {str(p): w.sha(p) for p in [w.RECON, w.QA, w.ENRICH, w.OUT/'review-data.json', w.OUT/'review-overrides.v1.json', FOLDER/'before-decisions.json']},
              'evidence_files': evidence_files, 'part_resolutions': resolutions, 'composite_allocations': allocations,
              'family_signatures': signatures, 'rigid_joiner_template': template, 'short_joiner_template': a_template,
              'unresolved': ['7317 pinned inventory collapses thirteen joins to 30585b; BrickLink documents nine 30585a plus four revised 30585b; no blanket mold rule',
                             '7317 pinned 23221 color40 is Trans-Brown, source material27 maps to solid Dark Gray, not inventory Trans-Brown; colour/appearance remains explicit',
                             '7697 source loose 53992 parts479/480 remain unassigned alternative representations; never count two extra belts or silently discard them',
                             'canonical flex path/length and proxy replacement geometry remain production appearance gates'],
              'external_evidence': ['https://www.bricklink.com/catalogItemIn.asp?P=30585b&in=S',
                                    'https://www.bricklink.com/catalogItemInv.asp?S=7317-1&bt=5&sortAsc=A&sortBy=0&viewChk=Y&viewItemType=M&viewType=P',
                                    'https://www.bricklink.com/v2/catalog/catalogitem.page?P=x1681'],
              'rules': sorted({a['rule'] for a in allocations})}
    w.write(FILE, result)
    print({'rules': len(result['rules']), 'part_cases': len(resolutions), 'allocations': len(allocations), 'run_count_7690': 4})
    return result


def extend_research(rule=None):
    """Append new evidence, preserving every prior decision verbatim."""
    from t084_resolve_review import current_evidence, DECISIONS
    family = current()
    research = current_evidence()
    if not family or not research:
        raise ValueError('missing family or existing research')
    selected = [r for r in family['part_resolutions'] if rule is None or r['rule'] == rule]
    existing = {r['case_id']: r for r in research['part_resolutions']}
    for record in selected:
        if record['case_id'] in existing and existing[record['case_id']] != record:
            raise ValueError('family rule attempted to replace an existing resolution')
        existing[record['case_id']] = record
    research['part_resolutions'] = list(existing.values())
    from t084_cockpit_evidence import merge_records
    research['composite_allocations'] = merge_records(research.get('composite_allocations', []), family['composite_allocations'], 'id')
    research['evidence_files'][str(FILE)] = w.sha(FILE)
    research['evidence_files'].update(family['input_sha256'])
    research['evidence_files'].update(family['evidence_files'])
    w.write(DECISIONS, research)
    return research


def current():
    if not FILE.exists():
        return None
    data = w.read(FILE)
    if data.get('production_authorized') is not False or data.get('schema') != 't084-family-evidence.v1':
        raise ValueError('invalid family evidence')
    for path, digest in data['input_sha256'].items() | data['evidence_files'].items():
        if w.sha(Path(path)) != digest:
            raise ValueError('stale family evidence: ' + path)
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--official', type=Path, required=True)
    args = parser.parse_args()
    build(args.source_root, args.official)
