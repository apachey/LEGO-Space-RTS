"""Bounded connector repair of the director's successful Eagle candidate.

No new architecture generator. Read the frozen placements, preserve the gantry,
restore the instructed 30585 joiners, and relocate one complete pump module.
Run with Blender 4.4 --background --python this_file -- OUTPUT.
"""
import copy, hashlib, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T086-Eagle-Connection-Audit-2026-10-13'
SID = 'building.ast.mb01_eagle_command_base'
OLD = ROOT / 'Artifacts/T086-Methodology-Rework-2026-10-13/BuildArchitectureV3' / SID
sys.path.insert(0, str(ROOT / 'tools/t086_examples'))
from architecture import Construction


def construction(record):
    a = Construction(record)
    original = json.loads((OLD / 'assembly.json').read_text())
    prior = json.loads((OLD / 'candidate.json').read_text())
    # Proxy-built solid housing occupied the circular bore of the missing joiner.
    # Keep its instructed lower platform, upper tiles and outboard supports.
    removed_refs = []
    for p in original:
        if not p['semantic'].startswith('7690_verified_part_'):
            continue
        x, y, z = p['position']
        if any(abs(x - cx) < 2.01 for cx in (-21.65001335145, 8.34999809265)) and 6.9999 < y < 9.5001 and 14.2999 < z < 17.7001:
            removed_refs.append(p['semantic'])
    removed_tags = {'GroundTubeTerminalFoundation', 'TerminalBondedValveBody',
                    'IndependentActualTubePort', 'LinkedGroundTie', 'PumpFeedAdaptedRoute',
                    'FrameToGroundTerminal_-19', 'FrameToGroundTerminal_9'}
    a.parts = [copy.deepcopy(p) for p in original if p['semantic'] not in removed_refs and p['semantic'] not in removed_tags]
    # Pump 7690 book 1 pp47-49 is a separate ground-standing module. Rotate the
    # WHOLE module 180 degrees; retain every internal relative transform.
    for p in a.parts:
        if p['semantic'] == 'PumpRegisteredBase' or p['semantic'].startswith('FactoryPump_'):
            x, y, z = p['position']
            p['position'] = [-18 - (x + 15), -8.5 - (y - 6), z]
            p['rotation'] = [0, 0, 180]
        if p['semantic'] == 'ScannerPedestal':
            p['position'] = [-8.64999, 1.00001, 25.2]
        if p['semantic'] == 'ScannerBearing':
            p['position'] = [-8.64999, 1.00001, 25.6]
        if p['semantic'] == 'CommandDish':
            # 4740 is a stud-mounted dish, not a hinged dish. Remove the invented
            # 35-degree tilt; rotation remains on the actual vertical stud axis.
            p['position'] = [-8.64999, 1.00001, 26.0]
            p['rotation'] = [0, 0, 0]
    for p in a.parts:
        if p['semantic'] in ('GroundWorkerLane', 'SmoothLaneSurface'):
            p['position'][1] += 2
        if p['semantic']=='SmoothLaneSurface':
            p['position'][2] += .4
        if p['semantic']=='SeparateOperationsLamp':
            p['position'][2] += .4
    a.joints = copy.deepcopy(prior['mechanisms'])
    a.joints['Pivot_CommandArray']['position'] = [-8.64999, 1.00001, 25.6]
    a.sockets = copy.deepcopy(prior['sockets'])
    a.sockets['Socket_ResourceReceive'] = [-19, 22.5, 2.4]
    a.sockets['Socket_Lamp'] = [-12,14,2.0]
    a.socket_parents = copy.deepcopy(prior['socketParents'])
    a.decals = json.loads((OLD / 'project-surface-ink.json').read_text())
    a.notes = copy.deepcopy(prior['notes']) + [
        'Director-reported connection repair; original successful candidate preserved byte-for-byte.',
        '7690 book1 pp47-49 pump; book2 pp23-30 hose/joiner connections. Native 30585b circular bores replace omitted joiner proxies. Adapted placement, not certified exact official reconstruction.',
        'The extra scanner dish is seated on its vertical stud; no fabricated tilt hinge. No new pump animation or gameplay authority.'
    ]
    a.subassemblies = copy.deepcopy(prior['subassemblies'])
    a.connections = copy.deepcopy(prior['connections'])
    a.mechanicalScenario = copy.deepcopy(prior['mechanicalScenario'])
    a.mechanicalScenario.update(kind='static-instruction-repair', idle='Static instructed construction; stud-mounted dish has no instructed tilt hinge or scan drive.', work='No invented machinery motion; optional operations lights only.', disabled='Fixed mechanical geometry; optional separate status lamps.')
    a.joints['Pivot_CommandArray'].update(mode='static', driver='Static stud-mounted dish; no instructed movable radar mount established for this added assembly.')
    for x in (-12,14):
        a.plate(2,2,x,14,0,'White',tag='OperationsLampFoundation')
    # Native 30585b datum: top studs z0, mounting bottom z-3.6,
    # bore centre z-1.6; front mouth y-2.5, rear mouth y+.5.
    for x in (-21.65001335145, 8.34999809265):
        a.part('30585b', (x, 8.5, 17.6), 'White', tag='Instruction30585UpperJoiner')
    for x in (-19, 16):
        a.plate(4, 4, x, 20, 0, 'White', tag='GroundTubeTerminalFoundation')
        a.part('30585b', (x, 20, 4), 'White', rot=(0,0,180), tag='Instruction30585GroundJoiner')
    # Positive-Y upper mouths leave their bores straight before bending. Ground
    # mouths are approached on their true axes; no diagonal tube into solid walls.
    routes = {
        'FrameToGroundTerminal_-19': [(-21.65001335145, 9, 16), (-21.65001335145, 12, 16), (-21, 14, 15.2), (-19, 16, 12.5), (-19, 17, 8.5), (-19, 17, 5), (-19, 17.7, 3.2), (-19, 18.5, 2.4), (-19, 19.5, 2.4)],
        'FrameToGroundTerminal_9': [(8.34999809265, 9, 16), (8.34999809265, 12, 16), (10.5, 14, 15.2), (14, 16, 12.5), (16, 17, 8.5), (16, 17, 5), (16, 17.7, 3.2), (16, 18.5, 2.4), (16, 19.5, 2.4)],
        'PumpFeedAdaptedRoute': [(-18, -7.8, 4.4), (-18, -5, 4.4), (-22, -3, 5), (-21.65001335145, 1, 12), (-21.65001335145, 3.5, 16), (-21.65001335145, 6, 16)]
    }
    for tag, path in routes.items():
        a.tube(path, 'Orange', '23221k01', .3, tag)
    a.connections.extend([
        {'assembly': 'Instruction30585UpperJoiner', 'connection': 'Native circular bore; bottom seated on existing 3032 platform; upper tiles retained where their studs fit. Pump uses left front mouth; discharge uses rear mouth.'},
        {'assembly': 'Instruction30585GroundJoiner', 'connection': 'Native 3.6-stud-height joiner on 4x4 plate, source documented module. Upper hose enters rear mouth, front mouth remains available at resource interaction point.'}
    ])
    a.repair_trace = dict(predecessorGlbSha256=prior['glbSha256'], removedProxyHousingParts=removed_refs,
                         removedUnconnectedTerminalMould='58947', pumpRigidTransform=dict(rotationZ=180, newBaseDatum=[-18,-8.5,6]),
                         routesStuds=routes, source='7690', sourcePages=['book1:47-49','book2:23-30'],
                         scanner='Correct vertical stud seating; horizontal dish, no undocumented hinge',
                         floorCorrection='Tiles top datum .8 on plate top .4; lamp top datum2.0 on brick top1.6; two2x2 native lamp foundation plates')
    return a


def record():
    return next(r for r in json.loads((ROOT / 'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'] if r['identity']['stableId'] == SID)


def main():
    import export as pipeline
    pipeline.ART = ART
    pipeline.build = construction
    dest = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
    pipeline.moulds()
    r = pipeline.generate(record(), dest)
    a = construction(record())
    r.update(exemplarVersion='eagle-connection-repair-v2', connectionRepair=a.repair_trace,
             generatorSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             candidateStatus='CONNECTION_REPAIR_AWAITING_VISUAL_QA', directorAccepted=False)
    pipeline.save(dest / SID / 'candidate.json', r)
    pipeline.save(dest / 'connection-repair.json', a.repair_trace)


if __name__ == '__main__':
    main()
