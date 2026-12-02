"""Bounded, page-mapped reconstructions. Never generates a building from its mask.

The old procedural assemblies are not called. Source witnesses remain read-only.
Positions use the existing .32 world-unit/stud review pipeline, not new canon.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T086-Production-2026-10-14'
sys.path.insert(0, str(ROOT / 'tools/t086_examples'))
from architecture import Construction, mm, mv

IDS = ['building.mar.pressure_generator', 'building.mar.settlement_station']
C = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]
CI = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
COLOURS = {0: 'Black', 7: 'LightGray', 8: 'DarkGray', 15: 'White',
           19: 'Tan', 38: 'TransOrange', 42: 'TransNeonGreen',
           135: 'PearlSandBlue', 373: 'SandPurple'}


def instructed_part(a, mould, position, colour, page, step, tag, **kwargs):
    a.part(mould, position, colour, tag=tag, **kwargs)
    a.parts[-1]['instruction'] = {'sourceKey': '7317', 'pdfPage': page,
                                'step': step, 'construction': 'OFFICIAL_SUBASSEMBLY'}


def pressure(a):
    # A factory assembly has native registration datums, not stacked dish proxies.
    # The same proven pump used by Eagle is reconstructed independently here.
    base = (0, -7.125, 6)
    centre = (0, .375, 6)
    instructed_part(a, '30584b', base, 'SandPurple', 67, 'factory pump', 'FactoryPumpBase')
    for mould, colour, role in [('30587', 'SandPurple', 'Body'),
                                ('30588', 'SandPurple', 'Body'),
                                ('30589', 'Tan', 'Neutral'),
                                ('23222', 'Black', 'Rubber')]:
        instructed_part(a, mould, centre, colour, 67, 'factory pump', mould, role=role)
    # p67 steps1-2: the real receiver's mounting floor sits on the base's
    # eight front studs. Body bottom is -3.6, top0, bore centre-1.6 studs.
    instructed_part(a, '30585a', (0, -6.125, 9.6), 'SandPurple', 67, 1, 'PumpReceiver')
    instructed_part(a, '3020', (0, -6.625, 10), 'Tan', 67, 2, 'ReceiverCap')
    a.assembly('7317_factory_pump_and_receiver',
               'Three black bellows lobes, moulded valve housing and genuine inlet.',
               'Five native factory components; 30585 bottom9.6-3.6=6 on base studs; cap bottom10-.4=9.6 on joiner studs.')
    a.sockets.update(Socket_Selection=[0, 0, 0], Socket_Health=[0, .375, 15.4],
                     Socket_Energy=[0, .375, 4.8],
                     Socket_TubePressure=[0, -8.625, 8],
                     Socket_AudioPump=[0, .375, 6])
    a.notes.extend([
        'LEGO7317 PDF p67 steps1-2. p66 remote support/joiner modules are not falsely labelled part of the pump.',
        'Native factory parts retain all dimensions. Pump centred from its documented base, with ground foot datum z6; no global repair offset.',
        'Internal LDraw valve/bellows moulds explicitly carry Needs Work notices; no certified internal pneumatic simulation claimed.',
        'No external crank, rotating drum, lamp, piston linkage or invented motion: none is instructed. Pump bellows remain at the documented uncompressed pose.',
        'p67 shows the finned30584b base and shallow30585a inlet, unlike the newer Eagle variant. SandPurple casing and Tan ring/cap follow7317; no accepted Eagle part changes.',
        'BLOCKING_NOW: pump factory internal registration and soft-bellows/inlet contact need an independently verified full assembly datum. Needs Work mould approximation is not waived by matching top/bottom planes.',
    ])
    a.mechanicalScenario = dict(kind='static-instruction-reconstruction',
        idle='Static factory pump at rest; no exposed instructed rotary drive.',
        work='A hand-compressed bellows is the real source mechanism. No verified building event or separate rigid piston geometry drives it yet.',
        disabled='Static geometry. No decorative lamp or weapon emission.')
    a.instruction_source = '7317'
    a.instruction_pages = [66, 67]
    a.animation_applicability = 'NOT_APPLICABLE_TO_CURRENT_STATIC_CANDIDATE'


def station(a):
    # Exact p41-44 platform and control stack, independently compared to p41-44.
    # The source MPD supplies complete parent matrices for each named mould.
    # No source proxy, figure, whole blocked unit or guessed source group enters.
    rows = json.loads((ART / '7317-world-rows.json').read_text())
    selected = [966, 967, 968, 969, 970, 971, 972, 973, 974, 975, 976,
                959, 960, 965, 977, 978, 979, 980, 981, 982, 983, 984,
                985, 986, 999, 1001]
    for ref in selected:
        assert len(rows[str(ref)]) == 1
        t = rows[str(ref)][0]['row'].split()
        mould = t[-1][:-4]
        position = list(map(float, t[2:5]))
        # Source feet: two3034 plates topY149.53546, bottomY157.53546.
        # This source-specific ground datum is established from p41 step1.
        position = [(position[0]-240)/20, (position[2]-220)/20,
                    (157.53546-position[1])/20]
        rotation = [list(map(float, t[5+i*3:8+i*3])) for i in range(3)]
        basis = mm(mm(C, rotation), CI)
        colour = COLOURS[int(t[1])]
        if ref in [968,971]:
            colour='Yellow' # p41 step4: yellow safety grilles; source CAD green is not authority.
        if mould == '3069bpc1':
            # Explicit plain equivalent: do not authenticate an absent print.
            mould = '3069b'
        page = 41 if ref in range(966, 977) else 42 if ref in [959,960,965,977,978,985,986] else 43 if ref in [984,983,999,1001] else 44
        instructed_part(a, mould, position, colour, page, 'platform3', '7317_ref_'+str(ref), basis=basis)
        a.parts[-1]['instruction']['secondaryWorldRowRef'] = ref
    # The original p42-44 console uses two slopes, not four SNOT tool bricks.
    # Mirror the documented first2x2 slope on the opposite end of the same4x2
    # console. The resulting source module is verified separately against p42.
    first = next(p for p in a.parts if p['semantic']=='7317_ref_959')
    import copy
    other = copy.deepcopy(first)
    other['position'][0] = 1.5
    other['basis'] = mm([[ -1,0,0],[0,-1,0],[0,0,1]], first['basis'])
    other['semantic'] = '7317_p42_opposite_console_slope'
    a.parts.append(other)
    a.assembly('7317_four_stanchion_control_platform',
               'Independent planted Martian control platform; four inclined real4476 stanchions, structural4151 deck, console and sprung antenna.',
               'p41 feet and stanchions; p42 bonded console; p43 real axle/spring collars; p44 fixed dish. Native source world matrices, plain print-equivalent tiles disclosed.')
    mask=a.record['contentBuilding']['footprintMask']
    exit=a.record['contentBuilding']['productionExit']
    x=((len(mask[0])-exit['width'])//2+exit['width']/2-len(mask[0])/2)*2/.32
    a.sockets.update(Socket_Selection=[0,0,0], Socket_Health=[0,0,20.2],
                     Socket_Command=[0,0,9.2], Socket_ProductionExit=[x,len(mask)/.32,0])
    a.notes.extend([
        'Official7317 p41-44 platform3, not the whole source1591-part network and not a source vehicle.',
        'No native print authentication: two service tiles use plain3069b. No arbitrary decals have been added.',
        'The target includes a lower multi-way receiver; this instructed control platform is only its upper module. It is NOT a complete Settlement Station until a sourced compatible manifold is demonstrated.',
        'No hidden whole-building lift or dish rotation. The axle and springs support the static source dish.',
    ])
    a.mechanicalScenario = dict(kind='static-instruction-reconstruction', idle='Instructed fixed platform.',
                                work='No invented drive.', disabled='Fixed geometry.')
    a.instruction_source = '7317'
    a.instruction_pages = [41,42,43,44]
    a.animation_applicability = 'NOT_APPLICABLE_TO_CURRENT_STATIC_CANDIDATE'


def build(record):
    a = Construction(record)
    {'building.mar.pressure_generator': pressure,
     'building.mar.settlement_station': station}[a.id](a)
    return a
