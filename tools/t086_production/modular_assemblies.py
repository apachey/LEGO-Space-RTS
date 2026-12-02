"""T086 director-authorized modular engineering; three explicit facility recipes.

No legacy procedural building generator is used. Real moulds are rigid. Every
part distinguishes an instruction witness from project-authored engineering.
Coordinates are the existing T084 presentation boundary: studs, +Z up, +Y front.
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T086-Modular-Engineering-2026-10-15'
sys.path.insert(0, str(ROOT / 'tools/t086_examples'))
from architecture import Construction, mm, mv
import digital_assemblies as donor4990
import assemblies as donor7317

IDS = ['building.rock_raiders.hq', 'building.rock_raiders.vehicle_service_bay',
       'building.mar.settlement_station']
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
R90 = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]


def engineering(a, mould, pos, colour, tag, purpose, technique, rot=(0, 0, 0), role='Body'):
    a.part(mould, pos, colour, rot=rot, tag=tag, role=role)
    a.parts[-1]['constructionEvidence'] = dict(
        kind='CUSTOM_LEGO_COMPATIBLE_CONNECTING_ASSEMBLY',
        authority='Content/Presentation/t086-modular-engineering-authorization-2026-10-15.json',
        purpose=purpose, technique=technique, nativeShapeUnscaled=True,
        officialReconstructionClaim=False)


def plate(a, mould, pos, colour, tag, purpose, rot=0):
    engineering(a, mould, pos, colour, tag, purpose,
                'Stud/anti-stud clutch on the stated plate-grid datum; unmodified genuine plate.', (0, 0, rot))


def brick(a, mould, pos, colour, tag, purpose, rot=0):
    engineering(a, mould, pos, colour, tag, purpose,
                'Bonded overlapping standard brick courses; top datum, native 1.2-stud brick height.', (0, 0, rot))


def retained(a, rows, name, transform=I, offset=(0, 0, 0), adaptation=None):
    for source in rows:
        p = copy.deepcopy(source)
        p['position'] = [round(v + offset[k], 5) for k, v in enumerate(mv(transform, p['position']))]
        p['basis'] = mm(transform, p.get('basis', I))
        p['parent'] = 'fixed'
        p['semantic'] = name + '__' + p['semantic']
        p['constructionEvidence'] = dict(
            kind='INSTRUCTION_DERIVED_ADAPTATION' if adaptation else 'INSTRUCTION_EXACT_ASSEMBLY',
            donor='4990' if '4990' in source.get('semantic', '') else '7317',
            adaptation=adaptation or 'Rigid relocation of the complete module; internal part relationships retained.',
            originalInstruction=source.get('instruction'), nativeShapeUnscaled=True,
            officialReconstructionClaim=False)
        a.parts.append(p)


def floor(a, centre, width=24, depth=24, colour='DarkGray'):
    """Bounded vehicle/worker floor, crossed plates and smooth clutched tiles."""
    x0, y0, z0 = centre
    assert width == depth == 24
    for x in (-8, 0, 8):
        for y in (-10, -6, -2, 2, 6, 10):
            plate(a, '3035', (x0+x, y0+y, z0+.4), colour, 'FloorLowerBond', 'Load-bearing operating floor')
    for x in (-9, -3, 3, 9):
        for y in (-8, 0, 8):
            plate(a, '3036', (x0+x, y0+y, z0+.8), colour, 'FloorCrossBond', 'Cross-tie all lower floor seams', 90)
    for x in (-8, 0, 8):
        for y in (i+.5 for i in range(-12, 12)):
            plate(a, '4162', (x0+x, y0+y, z0+1.2), 'LightGray', 'SmoothOperatingSurface', 'Smooth vehicle/worker accommodation floor')
    for sign in (-1, 1):
        for x in range(-11, 12, 2):
            # Native30363 high stud row y0; low toe at y-3.5. High rear edge
            # sits on the floor boundary, so the whole ramp has solid ground.
            engineering(a, '30363', (x0+x, y0+sign*12.5, z0+1.2), 'DarkGray',
                        'GroundAccessRamp', 'Continuous ingress/egress to the operating floor',
                        'Native 18-degree 4x2 slopes on ground; rear stud row meets floor edge; no scaled wedge.',
                        (0, 0, 180 if sign > 0 else 0))


def tool_station(a, x, y, z, colour='DarkTurquoise'):
    # 4990 p2 tools / p30-31 operator workface, adapted as a planted station.
    plate(a, '3032', (x, y, z+.4), 'DarkGray', 'ToolStationFoot', 'Clutched footing for maintenance equipment')
    for dx in (-2, 2):
        brick(a, '3003', (x+dx, y, z+1.6), colour, 'ToolBenchPedestal', 'Load-bearing workshop counter')
    plate(a, '3034', (x, y, z+2), 'LightGray', 'ToolBenchTop', 'Workbench tied across both pedestals')
    for dx in (-2.5, 2.5):
        for top in (1.6, 2.8):
            brick(a, '3005', (x+dx, y+1.5, z+top), 'Black', 'RackUpright', 'Tool-rack support on the rear base studs')
    plate(a, '3666', (x, y+1.5, z+3.2), 'LightGray', 'ToolRackTie', 'Rigid tie between rack uprights')
    # A real spanner is parked flat on the studded bench, not a floating robot hand.
    engineering(a, '4006', (x-1.5, y-.5, z+2.852804), 'LightGray', 'ServiceSpanner',
                'Vehicle fastener maintenance; parked hand tool', 'Loose real tool rests on the counter; retained by raised perimeter, no fake axle drive.', (90, 0, 90))
    engineering(a, '3039', (x+2, y, z+3.2), colour, 'ServiceConsole',
                'Accessible service control', '2x2 slope clutched to workbench studs.')
    plate(a, '2431', (x-1.5, y-.5, z+2.4), 'Yellow', 'ServicePartsTray', 'Smooth real4x1 tool-rest tray on bench')


def static_contract(a, sources, pages):
    a.instruction_source = sources
    a.instruction_pages = pages
    a.animation_applicability = 'NOT_APPLICABLE_TO_CURRENT_STATIC_CANDIDATE'
    a.mechanicalScenario = dict(kind='static-modular-engineering',
        idle='Real structural and mechanical parts parked at rest.',
        work='No service/production payload exists in the current legal building snapshot. Crane/rail/tool joints remain parked; no invented work cycle.',
        disabled='All physical structures remain fixed.')
    mask = a.record['contentBuilding']['footprintMask']
    exit = a.record['contentBuilding']['productionExit']
    x = ((len(mask[0])-exit['width'])//2 + exit['width']/2 - len(mask[0])/2)*2/.32
    a.sockets.update(Socket_Selection=[0, 0, 0], Socket_Health=[0, 0, 28],
                     Socket_ProductionExit=[x, len(mask)/.32, 0])
    a.notes.extend([
        'Instruction-grounded modular LEGO engineering explicitly authorized2026-10-15. This is a composite game facility, never an official LEGO set reconstruction.',
        'All moulds retain native size. Exact donors, derived adaptations and project-authored compatible connections are distinguished per part.',
        'T082 images are historical comparative targets, not official photographs. Gameplay footprints/exits/functions and all accepted unit geometry stay unchanged.',
        'No arbitrary animation or new gameplay events. Transparent details are not relabelled lamps. Mechanisms remain parked pending existing state readout.'])


def bay(a):
    source = donor4990.build(a.record)
    def ref(p): return int(p['instruction']['sourcePartRef'])
    # Retain all four actual source piers, including inclined4476, cylindrical
    # seats, bonded slope/brick load paths and native top plates. Rotate the
    # source portal90deg, move its two support pairs22studs farther apart, and
    # seat them on six-brick-tall bonded plinths. No part is widened or stretched.
    pier_refs = set(range(95, 134)) - {96, 97, 99, 100, 101, 103, 105, 106, 129, 133}
    pier_refs |= {58, 59, 73, 74, 100, 105, 106, 99, 144, 147, 148}
    selected = [p for p in source.parts if ref(p) in pier_refs]
    for p in selected:
        xx, yy, zz = mv(R90, p['position'])
        retained(a, [p], 'Widened4990Pier', R90, (11 if xx > 0 else -11, 0, 6),
                 'Four source piers rigidly repositioned; 22-stud wider column separation, 6-stud raised bonded footings; original piers unchanged internally.')
    floor(a, (0, 0, 0))
    # Four bonded plinths and connected side strips, spanning floor seams.
    for x in (-16, 16):
        for y in (-5, 5):
            plate(a, '3035', (x, y, .4), 'DarkGray', 'PierGroundPlate', 'Planted bridge foundation')
            plate(a, '3035', (x, y, .8), 'DarkGray', 'PierFoundationBond', 'Second foundation course')
            plate(a, '3035', (x, y, 1.2), 'DarkGray', 'PierFloorTie', 'Ties pier foundation to vehicle floor')
            for level in range(5):
                for dy in (-2, 0, 2):
                    brick(a, '3001', (x, y+dy, 2.4+level*1.2), 'DarkGray', 'BondedPierExtension', 'Raise the intact source pier to real vehicle headroom')
            plate(a, '3036', (x, y, 7.6), 'LightGray', 'PierExtensionCap', 'Spreads source pier load across all bonded rows')
    # Two40-stud source-derived laminated rails. This is precisely the p26
    # brick/plate/2653 arrangement repeated with staggered seams, not a resized beam.
    for y in (-3.5, 3.5):
        for x in (-16, -8, 0, 8, 16):
            plate(a, '3460', (x, y, 17.6), 'Yellow', 'LowerBridgeLaminate', 'p26 repeated load-bearing rail lower plate')
        for x in (-12, 4):
            brick(a, '2465', (x, y, 18.8), 'DarkGray', 'Native16StudBridgeBrick', 'p26 brick girder, no length scaling')
        brick(a, '3008', (16, y, 18.8), 'DarkGray', 'Native8StudBridgeBrick', 'Complete40stud rail with real end brick')
        for x in (-16, -8, 0, 8, 16):
            plate(a, '3460', (x, y, 19.2), 'Yellow', 'UpperBridgeLaminate', 'Staggered plate layer locks girder brick seams')
        for x in range(-18, 20, 4):
            brick(a, '2653', (x, y, 20.4), 'LightGray', 'DocumentedGroovedRail', 'Real p26 carriage guide repeated40stud')
            if x not in (-18,18):plate(a, '2431', (x, y, 20.8), 'Black', 'RailTopFinish', 'Smooth source rail cap')
    # Retain the source operator carriage EXACTLY, including its real sliding
    # side guides, seat, controls and retaining bars. Park at the LEFT END of
    # the extended rail, preserving the source end-bar outside the guide mouth.
    carriage = {51, 54, 55, 56, 60, 61, 62, 63, 64, 65, 66, 67, 68, 71, 72,
                76, 79, 81, 83, 84, 91, 92, 352, 353, 354, 355}
    retained(a, [p for p in source.parts if ref(p) in carriage], '4990OperatorCarriage', R90, (-15, 0, 6))
    # End ties use the original rail spacing; open central tool channel stays.
    for x in (18,):
        plate(a, '3034', (x, 0, 20.8), 'Yellow', 'RailCrossTie', 'Cross-bonds twin bridge rails on their uncapped top studs', 90)
    for x in (-21, 21):
        for z in (.4,.8):
            plate(a,'3032',(x,0,z),'DarkGray','ToolBenchGroundPlinth','Two planted plate courses carry the real workbench at operating-floor level')
        tool_station(a, x, 0, .8)
    # Pier cap adds one plate above the extension bricks. Keep all upper source
    # pieces/rails on that same physically stated datum (not a global lift).
    for p in a.parts:
        if p['semantic'].startswith(('Widened4990Pier', '4990OperatorCarriage')) or p['semantic'] in {
                'LowerBridgeLaminate', 'Native16StudBridgeBrick', 'Native8StudBridgeBrick',
                'UpperBridgeLaminate', 'DocumentedGroovedRail', 'RailTopFinish', 'RailCrossTie'}:
            p['position'][2] += .4
    # Canonical8cell/3cell exit is centred at-1world, not visual0. Preserve it:
    # widen the LEFT structure/floor by four actual studs. The whole foundation
    # and every native part still stay inside the unchanged8x6cell mask.
    left_tags={'PierGroundPlate','PierFoundationBond','PierFloorTie','BondedPierExtension','PierExtensionCap'}
    for p in a.parts:
        if p['position'][0]<0 and (p['semantic'].startswith('Widened4990Pier') or p['semantic'] in left_tags):
            p['position'][0]-=4
    for y in range(-11,12,2):
        for z in (.4,.8):
            plate(a,'3020',(-14,y,z),'DarkGray','OffsetExitFloorExtension','Real4stud floor extension accommodates the unchanged off-centre Medium exit')
    for x in (-15.5,-14.5,-13.5,-12.5):
        for y in (-8,0,8):
            plate(a,'4162',(x,y,1.2),'LightGray','SmoothOperatingSurface','Smooth extension of the same operating floor',90)
    for sign in (-1,1):
        for x in (-15,-13):
            engineering(a,'30363',(x,sign*12.5,1.2),'DarkGray','GroundAccessRamp',
                'Full-width actual access along canonical off-centre production axis',
                'Two more unmodified18degree slopes complete the widened4stud side strip.',(0,0,180 if sign>0 else 0))
    # Shared real baseplates connect the floor, all four plinths and tool benches.
    # Their physical.2stud body is the stated foundation, not a hidden offset.
    for p in a.parts:p['position'][2] += .2
    for x in (-16,0,16):
        plate(a,'3857',(x,0,.2),'DarkGray','CommonBayBaseplate','Clutches floor and all structures to one genuine16x32 baseplate array',90)
    a.assembly('Widened4990MaintenancePortal', 'Complete vehicle-scale drive-through with four grounded source piers, twin rails, operating carriage and two tool benches.',
               '4990 p20-29 four-pier architecture and p26 repeated brick/plate girder; p30-32 retained carriage. Custom bonded plinths, crossed operating floor and native30363 access ramps. All loads pass through real clutched parts.')
    a.sockets.update(Socket_ServiceTarget=[-3.125, 0, 1.4], Socket_Worksite=[-21, 0, 4],
                     Socket_RepairVfxLeft=[-20, 0, 3], Socket_RepairVfxRight=[20, 0, 3])
    static_contract(a, '4990', list(range(19, 35)))


def hq(a):
    source = donor4990.build(a.record)
    # Retain every real machine and its documented internal assembly. The old
    #32x32 plate is replaced by joined ground strips beneath the full facility.
    retained(a, [p for p in source.parts if p['instruction'].get('module') != 'common_ground_foundation'],
             'RetainedHQ4990', offset=(0, -4, 0))
    for p in a.parts:
        if p.get('instruction',{}).get('module')=='complete_crane_tower' and p['instruction'].get('sourcePartRef')=='611':
            p['position']=[.25,15.5,9.4]
            p['constructionEvidence'].update(kind='INSTRUCTION_DERIVED_ADAPTATION',
                adaptation='Single transparent round plate moved from the crane deck front row onto the new connected access bridge. Clears that real stud row; no machine or joint removed. Decoration remains non-emissive.')
    plate(a, '4186', (-.25,0,.2), 'DarkGray', 'CommonHQFoundation', 'One genuine48x48 studded baseplate connects every donor and new work facility')
    # Occupied ground operations/Crew release pavilion tied to the original
    # gantry rear crossface. It has counter, clear floor, two real supports and
    # roof, rather than an unexplained open spot on a plate.
    for x in (-4, 4, 12):
        for y in (16, 20):
            plate(a, '3035', (x, y, .6), 'LightGray', 'CrewOperatingDeck', 'Ground Crew occupation and release floor')
    for x in (-2, 10):
        for y in (15, 21):
            brick(a, '3001', (x + (2 if x > 4 else -2), y, 1.8), 'DarkGray', 'CrewCanopyFoot', 'Crew shelter footing')
            engineering(a, '4476', (x, y, 7.8), 'LightGray', 'CrewCanopyStanchion',
                        'Supported open operating canopy', '4990 p20 /7317 p41 inclined stanchion foot and top stud planes; column bottom1.8, top7.8.', (0, 0, 90 if x > 4 else -90))
    for y in (15, 21):
        plate(a, '4282', (4, y, 8.2), 'DarkGray', 'CrewCanopyHeader', 'Cross-tie canopy supports')
    for x in (0, 8):
        for y in (16, 20):
            plate(a, '3035', (x, y, 8.6), 'DarkTurquoise', 'CrewCanopyRoof', 'Shelter open Crew operating space; tied through headers')
    tool_station(a, 4, 17, .6)
    # Connected low open resource receiver, within the crane's handling face.
    for y in (18, 22):
        plate(a, '3035', (-16, y, .6), 'LightGray', 'HQReceiverBase', 'Receiving and staging basin tied to crane foundation')
    for x in (-19, -13):
        for y in (18, 22):
            brick(a, '3001', (x, y, 1.8), 'DarkTurquoise', 'ReceiverSidewall', 'Resource containment wall', 90)
        plate(a, '3034', (x, 20, 2.2), 'Yellow', 'ReceiverSafetyRim', 'Visible receiver edge', 90)
    brick(a, '3001', (-16, 17, 1.8), 'DarkGray', 'ReceiverBack', 'Closed rear between receiving sidewalls')
    for x in (-17, -15):
        engineering(a, '30363', (x, 20.5, 1.8), 'DarkTurquoise', 'ReceiverFeedSlope',
                    'Open ground-facing receiving chute; no processing machinery added', 'Real slopes clutched on receiving deck, descending to external low delivery lip.', (0, 0, 180))
    for x in (-4, 4, 12):
        plate(a, '3034', (x, 23, .6), 'LightGray', 'CrewReleaseWalk', 'Continuous ground Crew exit toward unchanged2x2cell boundary')
    engineering(a,'30134',(13,8,7.4),'LightGray','CrewUpperAccessStair',
                'Meaningful access from ground to the operating canopy and retained crane platform',
                'Native7x4 open stair, lower anti-stud floor.2/top7.4; three bonded plate treads finish at8.6. No stretched ladder.')
    for step in range(3):
        plate(a,'3020',(13,11+step,7.8+.4*step),'LightGray','UpperAccessFinishStep','One-stud offset clutched plate treads connect native stair to work deck')
    plate(a,'3032',(12,14,9.0),'LightGray','UpperAccessLanding','Landing clutches final step and canopy roof to one connected access deck')
    # Connect the occupied canopy to the actual source crane work deck, then
    # provide a second supported plate-stair to the retained command balcony.
    # The three donor machines now share a useful raised access structure.
    plate(a,'3032',(-2,14,9.0),'LightGray','CraneCrewAccessBridge','Clutches cleared44237 crane deck row12.5 and canopy rows14.5/15.5 across the1stud gap; upright columns remain clear')
    for step in range(9):
        plate(a,'3020',(15,13-step,9.4+.4*step),'LightGray','CommandBalconyAccessStep','Bonded plate treads join Crew landing9.0 to command balcony12.6')
    plate(a,'3020',(15,5,13.0),'LightGray','CommandAccessEndCap','Raises final access tread one native plate for the corner landing')
    plate(a,'3034',(18,7,13.0),'LightGray','CommandBalconyAccessLanding','Crosses in front of the retained tower piers, leaving their solid columns intact')
    plate(a,'3022',(16,6,13.4),'LightGray','CommandAccessCornerTie','Clutches final stair cap and transverse balcony bridge at the same13.0 datum')
    plate(a,'3023b',(20,5.5,13.0),'LightGray','CommandBalconyThresholdShim','One plate on the actual3031 balcony front row; inside the open gap between two source piers')
    plate(a,'3022',(20,6,13.4),'LightGray','CommandBalconyThreshold','Clutches equal-height balcony shim and front bridge; no plate penetrates the retained tower piers')
    plate(a,'3031',(16,10,.6),'DarkGray','AccessStairPierFoot','Grounded intermediate support below the command access stair')
    for level in range(8):
        brick(a,'3004',(16,9.5,1.8+1.2*level),'DarkGray','AccessStairLoadPier','Continuous load path below the forward half of one tread; adjacent lower tread stays clear')
    for p in a.parts:
        if not p['semantic'].startswith('RetainedHQ4990'):
            if p['semantic'] != 'CommonHQFoundation':p['position'][0] -= .25  # original4990 common stud grid
    a.assembly('ConnectedCommandReceivingAndCrewFacility',
                'Whole retained4990 command tower/crane/gantry plus sheltered Crew operation, receiving chute and ground release.',
                'Rigidly retained source modules; shared joined floor, source4476 canopy technique, bonded emergency receiver with actual slopes. No processing, extra bank rule or human room invented.')
    a.sockets.update(Socket_OreReceive=[-16.25, 24, .6], Socket_CrewExit=[0, 25, .6],
                     Socket_Service=[4, 17, 3], Socket_Worksite=[20, 4, 12.6])
    static_contract(a, '4990', list(range(6, 35)))


def station(a):
    source = donor7317.build(a.record)
    # Useful original27-part command/dish platform retained, raised onto a real
    # connected rear occupation pavilion. Its internal geometry is unchanged.
    retained(a, source.parts, 'Retained7317ControlPlatform', offset=(0, -8, 13.2))
    floor(a, (0, 0, 0), colour='Tan')
    for side in (-1,1):
        for y in range(-7,8,2):
            engineering(a,'30363',(side*12.5,y,1.2),'Tan','GroundAccessRamp',
                'Actual left/right Worker gate access on the same floor datum',
                'Unmodified18degree slopes on the common baseplate, clear of all four source-family piers.',(0,0,90*side))
    # Lower facility is a scaled-by-assembly four-stanchion architecture, not a
    # scaled part. Four real source4476 posts on bonded planted piers support a
    # two-level reinforced upper deck and the exact command module.
    for x in (-12, 12):
        for y in (-10, 10):
            stand_x=x
            foot_x=x+(2 if x>0 else -2)
            if y>0:
                for z in (.4,.8,1.2):
                    plate(a,'3031',(foot_x,y,z),'Tan','SettlementPierGroundPlinth','Three native plate courses clutch the source-family pier directly to the common base, outside the smooth Worker floor')
            # Rear piers share the actual alcove floor at the same1.2 datum;
            # a second overlapping foundation must not occupy those studs.
            for level in range(3):
                for dy in (-1, 1):
                    brick(a, '3001', (stand_x+(2 if x>0 else -2), y+dy, 2.4+level*1.2), 'SandPurple', 'SettlementBondedPier', 'Raise and widen real source platform load path for canonical off-centre Worker exit')
            plate(a, '3031', (stand_x+(2 if x>0 else -2), y, 5.2), 'Tan', 'StanchionSeat', 'Clutched full native4476 foot seat')
            engineering(a, '4476', (stand_x, y, 11.2), 'Tan', 'Settlement4476UpperStanchion',
                        'Source-family inclined support for occupied pavilion roof', '7317 p41 four-leg technique: native bottom/top separated6studs; footprint enlarged through real foundations.', (0, 0, 90 if x > 0 else -90))
    # A four-way working hall remains open; connected SIDE occupation alcoves
    # supply the receiver/controls/shelter without blocking researched channel4.
    # No human bedroom or invented Martian biology is implied.
    for x in (-8, 0, 8):
        for y in (-9, -3, 3, 9):
            plate(a, '3036', (x, y, 13.2), 'SandPurple', 'OccupiedPavilionRoof', 'Solid LEGO roof shelters rear work volume and carries command platform')
    for side in (-1,1):
        for y in (-14,-10):
            for z in (.4,.8):
                plate(a,'3035',(side*16,y,z),'Tan','OccupiedAlcoveFloor','Connected occupation and local receiver floor beside the unobstructed four-way junction')
            plate(a,'3035',(side*16,y,13.2),'SandPurple','OccupiedPavilionRoof','Supported roof over the occupied side alcove')
        for x in (-2,2):
            for y in range(-16,-8):
                plate(a,'3710',(side*16+x,y+.5,1.2),'Tan','AlcoveStuddedSurface','Real studded operating deck clutches occupation furniture, walls and all roof piers')
        plate(a,'3034',(side*12,-10,13.6),'Tan','AlcoveRoofConnection','Clutches alcove and central hall roof on their shared seam')
    for x in (-18,18):
        for y in (-15,-9):
            for level in range(9):
                brick(a, '3003', (x, y, 2.4+level*1.2), 'SandPurple', 'RearShelterPier', 'Continuous roof support outside Worker corridor')
            for z in (12.4, 12.8):
                plate(a, '3022', (x, y, z), 'Tan', 'RearRoofSeat', 'Two native plate courses meet roof underside')
    for side in (-1,1):
        for z in (2.4,3.6,4.8):
            brick(a,'3010',(side*14,-15.5,z),'SandPurple','BondedRearWorkface','Windbreak behind occupied working alcove, outside every Worker passage')
            brick(a,'3005',(side*16.5,-15.5,z),'SandPurple','AlcoveRearWallBond','Rear wall meets the actual roof pier without overlapping it')
        for x in (side*13,side*15):
            engineering(a,'2362b',(x,-15.5,8.4),'TransBlack','RearOccupationWindow',
                'Light and visibility for occupied work volume','Native1x2x3 transparent panel on rear wall studs; no deformed glazing.',role='Glass')
        # The main source pier occupies the inner half of this alcove. A real
        # compact2x4 working counter fits between its OUTER roof posts; the
        # Bay's8x4 tool bench cannot be transplanted into this occupied space.
        for y in (-13,-11):
            brick(a,'3003',(side*18,y,2.4),'SandPurple','OccupationCounterPedestal','Counter clutches the studded alcove floor between the two actual roof piers')
        plate(a,'3020',(side*18,-12,2.8),'Tan','OccupationCounterTop','Native2x4 counter ties both planted pedestals',90)
        plate(a,'3069b',(side*18,-13.5,3.2),'LightGray','LocalReceivingShelf','Accessible smooth1x2 receiving shelf, clear of the native console overhang; no new resource or storage rule')
        engineering(a,'3039',(side*18,-11,4.0),'SandPurple','ServiceConsole',
                    'Occupied station controls and Worker production workface','Native2x2 console slope clutches the counter; kept clear of the source pier and roof posts.')
    # Broad central lower junction: four genuinely open cardinal working ports
    # into the same unobstructed chamber, large enough for accepted Worker7302.
    # Source-native tiny30585 is not falsely presented as a robot-sized portal.
    for y in (-10, 10):
        for x in (-8, 8):
            brick(a, '3703', (x, y, 12.4), 'SandPurple', 'JunctionRoofGirder', 'Native16stud Technic beam spanning open Worker working bay')
        plate(a, '3034', (0, y, 12.8), 'Tan', 'JunctionGirderSeamBond', 'Locks central beam seam')
    # A suspended utility receiver uses the REAL short factory joiner; its bore
    # is explicitly a small pneumatic fitting, separate from the wide robot gates.
    for x, angle in [(-18, -90), (18, 90)]:
        engineering(a, '30585a', (x, -12, 16.8), 'SandPurple', 'NativeSmallUtilityCoupling',
                    'Real small-bore pneumatic utility connection; not Worker transit',
                    '7317 p66 native mounting on the actual roof stud plane13.2, joiner top16.8, cap17.2. Small service bore is not a Worker gate.', (0, 0, angle))
        plate(a, '3020', (x, -12, 17.2), 'Tan', 'UtilityCouplingCap', 'Cap clutches real native joiner top studs', 90)
    for p in a.parts:p['position'][2]+=.2
    plate(a,'3811',(4,0,.2),'Tan','CommonSettlementBaseplate','Offset32x32 common foundation; full40x32 assembled ground stays inside7x7cell mask')
    for y in (-8,8):
        plate(a,'3865',(-16,y,.2),'Tan','CommonSettlementBaseplate','Two genuine8x16 baseplates complete the40x32 common ground without overlapping or stretching',90)
    a.assembly('OccupiedSettlementAndLowerJunction',
                'Independent station: connected sheltered working/occupation pavilion, accessible Worker working/release floor, resource shelf, broad lower junction and retained7317 control tower.',
                '7317 p41-44 complete control module; p9-29 multi-level support/rail grammar adapted by real beam repetition; genuine brick/grid/panel connections. Broad Worker portals are project-authored LEGO-compatible assemblies, not native23221 tubes.')
    a.sockets.update(Socket_ResourceReceive=[-18, -13.5, 3.4], Socket_TubeExit=[-3.125, 12, 1.4],
                     Socket_Link01=[-12, 0, 5], Socket_Link02=[12, 0, 5],
                     Socket_Link03=[0, 12, 5], Socket_Link04=[0, -12, 5],
                     Socket_Command=[0, -8, 20.4])
    a.notes.append('External wide Tube route geometry is not supplied by the narrow23221 native line. Station wide gates are true open geometry; network routing/actual Tube integration remains BLOCKING_LATER. Fourth socket is reserve metadata, never an invented baseline connection.')
    static_contract(a, '7317', [9, 10, 19, 20, 26, 41, 42, 43, 44, 66])


def build(record):
    a = Construction(record)
    {'building.rock_raiders.hq': hq, 'building.rock_raiders.vehicle_service_bay': bay,
     'building.mar.settlement_station': station}[a.id](a)
    return a


def prepare():
    ART.mkdir(exist_ok=True)
    records = json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    cfg = json.loads((ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/catalog-input.json').read_text())
    cfg['moulds'] = sorted({p['mould'] for r in records if r['identity']['stableId'] in IDS for p in build(r).parts})
    (ART/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
    for r in records:
        if r['identity']['stableId'] in IDS:
            a = build(r)
            print(a.id, len(a.parts), 'real parts;', len({p['mould'] for p in a.parts}), 'moulds')


if __name__ == '__main__':
    prepare()
