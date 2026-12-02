#!/usr/bin/env python3
"""Bounded installed panel/socket proofs; never authorizes geometry or production."""
from pathlib import Path
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'mixed-panel-pass'
FILE = FOLDER / '7314-installed-panels-evidence.json'
SOCKET_FILE = FOLDER / '7697-installed-socket-evidence.json'
MOUNTS = [(69, 70, '2450', (0, .32, .8)),
          (182, 181, '2450', (.8, .32, .8)),
          (123, 124, '3039', (0, .96, -.8)),
          (153, 154, '3039', (0, .96, -.8))]


def validate_mounts(parts):
    """Check documented local stud planes, not nearest-neighbour ownership."""
    rows = {p['id']: p for p in parts}
    if {p['id'] for p in parts if p['design_id'] == '4150'} != {
            'part:69', 'part:123', 'part:128', 'part:153', 'part:158', 'part:182'}:
        raise ValueError('complete six-disc family changed')
    measurements = []
    for disc, support, design, expected in MOUNTS:
        p, anchor = rows[f'part:{disc}'], rows[f'part:{support}']
        if p['design_id'] != '4150' or anchor['design_id'] != design:
            raise ValueError('documented support changed')
        m, n = anchor['matrix'], p['matrix']
        delta = [n[i][3] - m[i][3] for i in range(3)]
        local = [sum(m[j][i] * delta[j] for j in range(3)) for i in range(3)]
        normal = sum(m[i][1] * n[i][1] for i in range(3))
        if any(abs(a-b) > .00002 for a, b in zip(local, expected)) or abs(normal-1) > .00002:
            raise ValueError('documented stud plane/normal changed')
        measurements.append({'source_part': '7314:'+p['id'], 'support': '7314:'+anchor['id'],
                             'support_design': design, 'local_offset_ldd': local,
                             'parallel_stud_normal': normal})
    return measurements


def validate_budget(inv, relations):
    options = {(p['part_num'], p['color_id'], p['quantity']) for p in inv
               if p['part_num'].startswith('4150')}
    if options != {('4150', '335', 2), ('4150pr0023', '7', 2), ('4150pr0041', '7', 2)}:
        raise ValueError('complete plain/vent/flame budget changed')
    if not {'4150pr0023', '4150pr0041'} <= relations['P'].get('4150', set()):
        raise ValueError('print/base relationship changed')


def validate_socket_mount(parts):
    rows = {p['id']: p for p in parts}
    if [p['id'] for p in parts if p['design_id'] == '60176'] != ['part:131']:
        raise ValueError('unique socket family changed')
    socket, brick, axle = (rows[f'part:{i}'] for i in [131, 149, 135])
    if (brick['design_id'], axle['design_id']) != ('57909', '32062'):
        raise ValueError('ball/axle attachment changed')
    # The pinned converter transform for 57909 and its LDraw sphere at
    # (40,10,0) yield this native ball centre, in LDD units.
    ball_local = (-1.2, .56, -.4)
    ball = [brick['matrix'][i][3] + sum(brick['matrix'][i][j]*ball_local[j]
            for j in range(3)) for i in range(3)]
    if any(abs(ball[i]-socket['matrix'][i][3]) > .00002 for i in range(3)):
        raise ValueError('ball centre is not in the documented socket')
    delta = [axle['matrix'][i][3]-socket['matrix'][i][3] for i in range(3)]
    local = [sum(socket['matrix'][j][i]*delta[j] for j in range(3)) for i in range(3)]
    dot = sum(socket['matrix'][i][0]*axle['matrix'][i][0] for i in range(3))
    if any(abs(a-b) > .00002 for a,b in zip(local, (.8,0,0))) or abs(dot-1) > .00002:
        raise ValueError('cross axle position/axis changed')
    return {'ball_brick': '7697:part:149', 'socket': '7697:part:131',
            'ball_centre_native_local': ball_local, 'ball_centre_world': ball,
            'axle': '7697:part:135', 'axle_local_offset': local, 'axle_axis_dot': dot}


def build_socket(source_root, official):
    if SOCKET_FILE.exists():
        return current(SOCKET_FILE)
    recon, qa = w.read(w.RECON), w.read(w.QA)
    catalog = load_catalog(w.CSV, list(recon['models']))
    options = [p for p in inventory_for('7697', *catalog[:4])[0]
               if p['part_num'] in {'32174','60176'}]
    if [(p['part_num'],p['color_id'],p['quantity']) for p in options] != [('32174','15',1)]:
        raise ValueError('unique White physical socket budget changed')
    source = source_root / next(m['source_file'] for m in qa['models'] if m['set']=='7697')
    if w.sha(source) != next(m['source_sha256'] for m in qa['models'] if m['set']=='7697'):
        raise ValueError('source changed')
    native = lego_prepare.read_lxf(source)[0]['parts']
    mount = validate_socket_mount(native)
    mapping = w.OUT/'automated-resolution/ldd-ldraw-mapping.xml'
    import xml.etree.ElementTree as ET
    transforms = {p.attrib['ldraw']:p.attrib for p in ET.parse(mapping).getroot().iter('Transformation')
                  if p.attrib.get('ldraw') in {'32174.dat','60176.dat'}}
    if set(transforms) != {'32174.dat','60176.dat'} or any(
            transforms['32174.dat'][k] != transforms['60176.dat'][k]
            for k in ['tx','ty','tz','ax','ay','az','angle']):
        raise ValueError('socket alignment mapping changed')
    geometry = {name:(official/'parts'/name).read_text() for name in
                ['32174.dat','60176.dat','s/32174s01.dat','s/60176s01.dat','s/60176s02.dat','57909.dat']}
    if ('Single Round Ball Socket' not in geometry['32174.dat'] or
        'Single Angled Ball Socket' not in geometry['60176.dat'] or
        '40 10 0 -12.81' not in geometry['57909.dat'] or
        '20 0 0' not in geometry['32174.dat'] or '20 0 0' not in geometry['60176.dat']):
        raise ValueError('documented ball/cross-axle geometry changed')
    previous = r.current_evidence()
    if any('7697:part:131' in row.get('assignments', row.get('source_parts',[]))
           for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences',
                         'instruction_part_correspondences','instruction_correspondence_extensions']
           for row in previous.get(field,[])) or any('7697:part:131' in a['source_parts'] for a in r.materialized_allocations(previous)):
        raise ValueError('cannot overwrite prior socket proof')
    human = w.read(w.OUT/'review-overrides.v1.json')
    row = next(p for p in w.read(w.OUT/'review-data.json')['part_cases'] if p['id']=='identity:0544')
    if row['source_parts'] != ['7697:part:131'] or row['id'] in human['part_decisions']:
        raise ValueError('socket case or human correspondence changed')
    proof = {'set':'7697','canonical_part':'32174','canonical_color_id':'15',
             'official_quantity':1,'source_parts':['7697:part:131']}
    assignment = {'canonical_part':'32174','canonical_color_id':'15','inventory_proof':proof,
        'relationship':'INSTALLATION_BOUND_SINGLE_PART_SUBSTITUTE',
        'instruction_context':'7697 p44 main3 installs ball brick57909 in gun housing; p45 main6 installs White32174 onto that ball, main7 inserts 3L cross axle and main8 adds two White41669 shields.',
        'connection_context':'Native ball149 centre coincides with socket131 origin; axle135 is coaxial with socket cross axle bore at local(.8,0,0). Pinned mapping gives both sockets the same local alignment. One exact White32174 inventory slot. Round and angled socket surfaces differ; this is a functional digital substitute, never a global mold alias.',
        'required_appearance_correction':'Replace digital60176 with White32174. Exact round socket surface, articulation range, replacement pose and fitting remain later production gates.'}
    refs = FOLDER/'references/high-resolution'
    paths = [source,mapping,w.OUT/'track-aero-pass/references/7697.pdf',refs/'7697-p44.png',refs/'7697-p45.png']
    paths += [official/'parts'/name for name in geometry]
    paths += [w.CSV/(name+'.csv.gz') for name in recon['input_sha256']]
    result = {'schema':'t084-installation-identity-evidence.v1','production_authorized':False,
        'composite_allocations':[], 'native_mount':mount,
        'instruction_correspondence_extensions':[{'id':'INSTALLATION_SOCKET:identity:0544',
            'case_id':'identity:0544','rule':'7697_INSTALLED_WHITE_ROUND_BALL_SOCKET',
            'assignments':{'7697:part:131':assignment}}],
        'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'restored-before-decisions.json']},
        'evidence_files':{str(p):w.sha(p) for p in paths}}
    w.write(SOCKET_FILE,result)
    return result


def build(source_root, official):
    if FILE.exists():
        return current(FILE)
    recon, qa = w.read(w.RECON), w.read(w.QA)
    catalog = load_catalog(w.CSV, list(recon['models']))
    validate_budget(inventory_for('7314', *catalog[:4])[0], catalog[6])
    model = next(m for m in qa['models'] if m['set'] == '7314')
    source = source_root / model['source_file']
    if w.sha(source) != model['source_sha256']:
        raise ValueError('source changed')
    native = lego_prepare.read_lxf(source)[0]['parts']
    measurements = validate_mounts(native)
    previous = r.current_evidence()
    selected = {f'7314:part:{i}' for i in [69, 182, 123, 153]}
    proved = {p for field in ['part_resolutions', 'partial_part_correspondences', 'whole_part_correspondences']
              for row in previous.get(field, []) for p in row['source_parts']}
    proved |= {p for field in ['instruction_part_correspondences', 'instruction_correspondence_extensions']
               for row in previous.get(field, []) for p in row['assignments']}
    proved |= {p for a in r.materialized_allocations(previous) for p in a['source_parts']}
    if selected & proved:
        raise ValueError('cannot overwrite prior contributor proofs')
    configs = [([69, 182], '4150pr0041',
                '7314 p7 main9 and p12 main9: flame round tile on red 2450 wedge over the articulated arm; hose/cylinder block behind it'),
               ([123, 153], '4150pr0023',
                '7314 p22 foot substep6, explicitly 2x; main10 connects both feet: red/black vent tile above the four-slope foot shell')]
    assignments, rules = {}, {}
    for numbers, canonical, step in configs:
        ids = [f'7314:part:{n}' for n in numbers]
        proof = {'set': '7314', 'canonical_part': canonical, 'canonical_color_id': '7',
                 'official_quantity': 2, 'source_parts': ids}
        rules[canonical] = {'instruction_context': step, 'inventory_proof': proof,
                            'mount_measurements': [m for m in measurements if m['source_part'] in ids]}
        for pid in ids:
            assignments[pid] = {'canonical_part': canonical, 'canonical_color_id': '7',
                'inventory_proof': proof, 'relationship': 'INSTALLATION_BOUND_PRINT_ALLOCATION',
                'instruction_context': step,
                'connection_context': 'Official arm wedge versus repeated foot shell distinguishes the two prints. Documented local support offsets and parallel stud normals are checked in native transforms; complete six-disc inventory retains the two plain Sand Red discs 128/158. No colour or proximity-only allocation.',
                'required_appearance_correction': 'Use Light Gray '+canonical+' instead of blank digital disc; print orientation, exact mold surface, final geometry and fit remain later production gates.'}
    human = w.read(w.OUT / 'review-overrides.v1.json')
    progress = []
    for row in w.read(w.OUT / 'review-data.json')['part_cases']:
        members = {p:a for p,a in assignments.items() if p in row['source_parts']}
        if members:
            if row['id'] in human['part_decisions']:
                raise ValueError('immutable human correspondence')
            progress.append({'id': 'INSTALLATION_7314:'+row['id'], 'case_id': row['id'],
                             'rule': '7314_ARM_FLAME_FOOT_VENT_SPLIT', 'assignments': members})
    if {p for row in progress for p in row['assignments']} != selected:
        raise ValueError('assignment outside research cases')
    refs = FOLDER / 'references/high-resolution'
    paths = [source, w.ROOT/'ArtSource/M85/T083/ReconMechRPV1/References/lego_7314_official_instructions.pdf',
             refs/'7314-p7.png', refs/'7314-font-p22.png',
             official/'parts/4150.dat', official/'parts/4150ps1.dat',
             official/'parts/2450.dat', official/'parts/3039.dat']
    paths += [w.CSV/(name+'.csv.gz') for name in recon['input_sha256']]
    result = {'schema': 't084-installation-identity-evidence.v1', 'production_authorized': False,
              'composite_allocations': [], 'instruction_correspondence_extensions': progress,
              'reusable_rules': rules, 'native_mounts': measurements,
              'preserved_plain_source_parts': ['7314:part:128', '7314:part:158'],
              'input_sha256': {str(p):w.sha(p) for p in [w.RECON, w.QA, w.OUT/'review-data.json',
                               w.OUT/'review-overrides.v1.json', FOLDER/'restored-before-decisions.json']},
              'evidence_files': {str(p):w.sha(p) for p in paths}}
    w.write(FILE, result)
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root', type=Path, required=True)
    ap.add_argument('--official', type=Path, required=True)
    ap.add_argument('--socket', action='store_true')
    args = ap.parse_args()
    result = build_socket(args.source_root, args.official) if args.socket else build(args.source_root, args.official)
    print({'assignments': sum(len(x['assignments']) for x in result['instruction_correspondence_extensions']),
           'production_authorized': False})
