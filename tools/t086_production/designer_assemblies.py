"""Director-delegated four-building LEGO design continuation,2026-10-16.

Explicit native-part assemblies, not a facade/roster generator. Stud coordinates,
+Z up. Previous accepted models and rejected iterations are never rebuilt here.
"""
import copy
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16'
sys.path.insert(0,str(ROOT/'tools/t086_examples'))
from architecture import Construction,mm,mv
import assemblies as source7317

IDS=['building.mar.settlement_station','building.mar.routing_laboratory',
     'building.ast.solar_energy_array','building.rock_raiders.crystal_vault']
AUTH='Content/Presentation/t086-designer-authorization-2026-10-16.json'


def control_source():
    record=next(r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
                if r['identity']['stableId']=='building.mar.settlement_station')
    return source7317.build(record)


def part(a,mould,p,colour,tag,purpose,rot=(0,0,0),basis=None,source=None,role='Body'):
    a.part(mould,p,colour,rot=rot,basis=basis,role=role,tag=tag)
    a.parts[-1]['constructionEvidence']=dict(
        kind='INSTRUCTION_DERIVED_ADAPTATION' if source else 'CUSTOM_LEGO_COMPATIBLE_CONNECTING_ASSEMBLY',
        authority=AUTH,purpose=purpose,nativeShapeUnscaled=True,
        technique='Native stud/anti-stud, brick/plate courses or the stated real hinge/axle interface. No stretched or invented part.',
        source=source,officialWholeSetReconstructionClaim=False)


def plate(a,mould,p,colour,tag,purpose,angle=0):
    part(a,mould,p,colour,tag,purpose,(0,0,angle))


def brick(a,mould,p,colour,tag,purpose,angle=0):
    part(a,mould,p,colour,tag,purpose,(0,0,angle))


def finish(a,key,pages):
    a.instruction_source=key;a.instruction_pages=pages
    a.animation_applicability='NOT_APPLICABLE_TO_CURRENT_STATIC_CANDIDATE'
    a.mechanicalScenario=dict(kind='static-designer-continuation',idle='Genuine mechanisms parked at rest.',
        work='No invented production/research/transfer event. Static functional architecture before animation.',disabled='Native structures remain fixed.')
    mask=a.record['contentBuilding']['footprintMask'];ex=a.record['contentBuilding'].get('productionExit')
    a.sockets.update(Socket_Selection=[0,0,0],Socket_Health=[0,0,24])
    if ex:
        x=((len(mask[0])-ex['width'])//2+ex['width']/2-len(mask[0])/2)*2/.32
        a.sockets['Socket_ProductionExit']=[x,len(mask)/.32,0]
    a.notes.extend([
        'Explicit director-delegated layout/appearance judgement2026-10-16; final human visual acceptance remains pending.',
        'Genuine native moulds and legitimate assembly interfaces; exact source/derived/custom parts distinguished. No primitive building shell.',
        'Canon, footprint, costs, capacities, weapons, simulation and accepted-unit scales remain unchanged.',
        'No claimed physical manufacturing certificate; source, geometry, support/contact and actual renderer evidence retained.'])


def ground40x32(a):
    plate(a,'3811',(4,0,.2),'Tan','CommonSettlementBaseplate','Real32x32 common base')
    for y in (-8,8):plate(a,'3865',(-16,y,.2),'Tan','CommonSettlementBaseplate','Native8x16 completes40x32 ground',90)


def cross_floor(a):
    #24x24 centre with true smooth access on all four sides, no overlapping pods.
    for x in (-8,0,8):
        for y in (-10,-6,-2,2,6,10):plate(a,'3035',(x,y,.6),'DarkGray','FloorLowerBond','Central working junction')
    for x in (-9,-3,3,9):
        for y in (-8,0,8):plate(a,'3036',(x,y,1.0),'DarkGray','FloorCrossBond','Crossed floor seams',90)
    for x in (-8,0,8):
        for y in range(-12,12):
            colour='DarkGray' if abs(y+.5)<6 or x==0 else 'LightGray'
            plate(a,'4162',(x,y+.5,1.4),colour,'SmoothOperatingSurface','Native tile colours delineate the four-way Worker working/release junction')
    for side in (-1,1):
        for v in range(-11,12,2):
            part(a,'30363',(v,side*12.5,1.4),'Tan','GroundAccessRamp','Native floor-to-ground approach',(0,0,180 if side>0 else 0))
        for v in range(-7,8,2):
            part(a,'30363',(side*12.5,v,1.4),'Tan','GroundAccessRamp','Side approach between the occupation pods',(0,0,90*side))


def low_control_core(a,offset):
    source=control_source()
    # Retain the actual deck/controls and lower round collar; replace the tall
    # two-spring eight-wide dish mast with a native short axle/four-wide dish.
    omitted={967,969,970,972,974,975,979,980,981,982,983,999,1001}
    for p in source.parts:
        ref=p.get('instruction',{}).get('secondaryWorldRowRef')
        if ref in omitted:continue
        q=copy.deepcopy(p);q['parent']='fixed';q['position']=[q['position'][k]+offset[k] for k in range(3)]
        q['semantic']='7317CompactCommand__'+q['semantic']
        q['constructionEvidence']=dict(kind='INSTRUCTION_EXACT_ASSEMBLY',donor='7317',
            originalInstruction=q['instruction'],nativeShapeUnscaled=True,
            adaptation='Deck/console/lower-collar module retained internally; original feet and tall antenna are explicitly replaced.',
            officialWholeSetReconstructionClaim=False)
        a.parts.append(q)
    axle=next(p for p in source.parts if p.get('instruction',{}).get('secondaryWorldRowRef')==983)
    def pos(x,y,z):return [x+offset[0],y+offset[1],z+offset[2]]
    part(a,'32062',pos(0,0,11),'Black','CompactCommandAxle','Native2L axle replaces original8L; same original vertical axle basis',basis=axle['basis'],source='7317 p43 axle/collar technique, shortened by genuine2L axle')
    part(a,'3960',pos(0,0,12),'LightGray','CompactCommandDish','Native4wide dish on the source lower collar; no umbrella-like8wide dish',source='7317 p44 small dish, lower placement on shorter native axle')
    part(a,'6141',pos(0,0,12.4),'TransOrange','CommandBeaconCap','Native round source cap; non-emissive',source='7317 p44 top cap',role='Glass')


def occupation_pod(a,sx,sy,role):
    x=sx*16;y=sy*12
    for z in (.6,1.0,1.4):
        for dy in (-2,2):plate(a,'3035',(x,y+dy,z),'Tan','OccupationPodFloor','Studded grounded8x8 functional module')
    for z in (2.6,7.4):
        brick(a,'3008',(x,sy*15.5,z),'Tan','PodRearWall','Bonded window sill/lintel; visible occupied module rather than a blind box')
        for edge in (sx*12.5,sx*19.5):brick(a,'3009',(edge,y,z),'Tan','PodSideWall','Six-stud side sill/lintel between transverse corner rows',90)
    for dx in (-2,2):
        part(a,'2362b',(x+dx,sy*15.5,6.2),'TransBlack','OuterOccupationWindow','Native protective glazing exposes the working interior from the outside',role='Glass')
    for edge in (sx*12.5,sx*19.5):
        part(a,'2362b',(edge,y,6.2),'TransBlack','SideOccupationWindow','Four-stud side window between genuine corner posts',(0,0,90),role='Glass')
        for dy in (-2.5,2.5):
            for z in (3.8,5.0,6.2):brick(a,'3005',(edge,y+dy,z),'Tan','SideWindowPost','Stud-aligned corner post')
    brick(a,'3008',(x,sy*8.5,2.6),'Tan','WorkfaceSill','Accessible working/receiving face')
    for dx in (-3.5,3.5):
        for z in (3.8,5.0,6.2):brick(a,'3005',(x+dx,sy*8.5,z),'Tan','WorkfaceJamb','Real one-stud corner post between side wall and glazing')
    for dx in (-2,2):
        part(a,'2362b',(x+dx,sy*8.5,6.2),'TransBlack','OccupationWindow','Native transparent protective panel on the workface sill',role='Glass')
    brick(a,'3008',(x,sy*8.5,7.4),'Tan','WorkfaceLintel','Clutches posts and window top studs')
    part(a,'4476',(sx*14,sy*13,7.4),'DarkGray','7317PodStanchion','Source-family inclined leg now carries an occupied module roof from its actual floor',
         (0,0,90*sx),source='7317 p41 native four-leg load path; four legs individually relocated without shape changes')
    for dy in (-2,2):plate(a,'3035',(x,y+dy,7.8),'DarkGray','PodRoofBond','Cross-supported roof, never a giant common flat slab')
    for dx in range(-4,4):
        for end in (-1,1):
            part(a,'4286',(x+dx+.5,y+end*1.5,9.0),'SandPurple','7317FacetedPodRoof','Genuine SandPurple source-family33degree slope; eight fixed facets per side',
                 (0,0,180 if end>0 else 0),source='7317 SandPurple4286 structural palette')
    for half in (-.5,.5):brick(a,'3008',(x,y+half,9.0),'Tan','RoofRidgeBlock','Native roof ridge ties both floor plates')
    for z in (9.4,9.8,10.2):plate(a,'3034',(x,y,z),'DarkGray','RoofRidgeTie','Bonded two-stud roof spine and bearing seat')
    # Different useful workfaces, within identical buildable module interfaces.
    brick(a,'3003',(x,sy*10,2.6),'DarkGray','WorkCounterBase',role)
    plate(a,'3022',(x,sy*10,3.0),'LightGray','WorkCounterTop',role)
    if role=='LocalReceiving':
        plate(a,'3068b',(x,sy*10,3.4),'DarkTurquoise','LocalReceivingShelf','Visible local delivery shelf; no new resource rule')
    else:
        part(a,'3039',(x,sy*10.5,4.2),'DarkGray','ServiceConsole',role,(0,0,180 if sy<0 else 0))
    # Low equipment pods leave the working junction and compact command dominant.
    part(a,'3941',(sx*18,sy*12,11.4),'DarkGray','PodAuxiliaryHousing','Genuine round equipment housing on the actual roof spine')
    plate(a,'4032a',(sx*18,sy*12,11.8),'Tan','PodServiceCollar','Actual native round studded service cap')
    for dy in (-.5,.5):
        plate(a,'2412b',(sx*18,sy*12+dy,12.2),'Black','PodServiceVent','Two genuine grille tiles finish the auxiliary equipment, without another parasol silhouette')


def station(a):
    ground40x32(a);cross_floor(a)
    for sx,sy,role in [(-1,1,'LocalReceiving'),(1,1,'WorkerProductionWorkface'),(-1,-1,'LocalReserveControls'),(1,-1,'AuxiliaryEnergyWorkface')]:
        occupation_pod(a,sx,sy,role)
    # A narrow bridge, not a slab: occupied corner modules carry real crossing
    # beams and one compact command core. Four Worker approaches stay open.
    for y in (-11.5,11.5):
        for x in (-8,8):brick(a,'3703',(x,y,11.4),'DarkGray','JunctionBridgeBeam','Native16stud beam bridges the two grounded pod ridges')
        plate(a,'3020',(0,math.copysign(11,y),11.8),'Tan','BridgeSeamTie','One anti-stud row clutches the one-stud bridge beam; the other row overhangs, never half a stud off-grid')
    for x in (-3.5,3.5):
        for y in (-8,0,8):brick(a,'3008',(x,y,12.6),'DarkGray','CommandBridgeSpine','Three native8stud bricks span between the two transverse bridges',90)
    low_control_core(a,(0,0,6.2))
    brick(a,'3005',(14.5,11.5,12.6),'Black','WorkerStatusLampHousing','Separate lamp body clutches the bridge, clear of every service inlet')
    part(a,'6141',(14.5,11.5,13.0),'TransNeonGreen','WorkerStatusLampLens','Separate real status lens, distinct from the source non-emissive antenna cap',role='Glass')
    # Ground workfaces are reached directly. The upper core is an equipment
    #bridge; a stair must not obstruct any of the four Worker approaches.
    a.assembly('MartianSettlementWorkingCluster','Four joined occupied working pods, local receiving/production/reserve/energy functions and a compact command bridge over a dominant four-way junction.',
        '7317 source deck/console and native4476 stanchions; genuine SandPurple faceted roofs, bonded walls/windows, common grounded floor and repeated native beams. No giant umbrella roof, tall spring mast, human housing or new network rule.')
    a.sockets.update(Socket_ResourceReceive=[-16,10,3.4],Socket_TubeExit=[-3.125,12,1.4],Socket_Command=[0,0,15.4],
        Socket_Link01=[-12,0,5],Socket_Link02=[12,0,5],Socket_Link03=[0,12,5],Socket_Link04=[0,-12,5],
        Socket_Lamp=[14.5,11.5,13.0],Socket_AudioOperations=[0,0,14])
    a.notes.append('Three baseline / fourth researched Tube channels unchanged. All four wide architectural approaches fit the unchanged Worker; external narrow23221 line remains a separate blocker.')
    finish(a,'7317',[9,10,19,26,41,42,43,44,66])


def hinge_tilt(a,centre,angle,items,tag):
    #3937/3938 share their real axle centre at local LDrawY10 =>Z-.5.
    # Transform the top and attached native parts together about that centre.
    theta=math.radians(angle);rot=[[1,0,0],[0,math.cos(theta),-math.sin(theta)],[0,math.sin(theta),math.cos(theta)]]
    pivot=[centre[0],centre[1],centre[2]-.5]
    for mould,p,c,name,rz in items:
        local=[p[k]-pivot[k] for k in range(3)];out=mv(rot,local);out=[out[k]+pivot[k] for k in range(3)]
        z=math.radians(rz);basis=mm(rot,[[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]])
        part(a,mould,out,c,name,tag,basis=basis,source='Real3937/3938 shared-axis hinge; rigid top assembly, no scaling')


def solar(a):
    for x in (-8,8):
        for y in (-8,0,8):plate(a,'3865',(x,y,.2),'LightGray','SolarCommonBase','Six native16x8 bases form32x24 field')
    # Two coherent rails / six rectangular panels, matching accepted composition.
    for row in (-1,1):
        y=row*6;hy=y+.5
        for x in (-12,-4,4,12):plate(a,'3034',(x,y,.6),'DarkGray','ArrayFoundationBeam','Continuous row foundation across baseplate seams')
        for x in (-10,0,10):
            for dx in (-2,2):
                brick(a,'3003',(x+dx,y,1.8),'DarkGray','SolarBearingFoot','Planted native hinge pedestal')
                part(a,'3937',(x+dx,hy,3.0),'Black','SolarHingeBase','Fixed3937 lower half on a real pedestal stud row',source='7315 articulated field-panel mounting adapted to native3937/3938')
            items=[('3938',(x+dx,hy,3.0),'Black','SolarHingeTop',0) for dx in (-2,2)]
            for dy in (-2,2):items.append(('3035',(x,y+dy,3.8),'LightGray','SolarPanelBackplate',0))
            for dx in (-2,0,2):
                for dy in (-2,0,2):items.append(('3068b',(x+dx,y+dy,4.2),'DarkBlue','SolarCellTile',0))
            for dy in (-3.5,3.5):items.append(('4162',(x,y+dy,4.2),'Black','SolarPanelEdge',0))
            for dx in (-3.5,3.5):items.append(('6636',(x+dx,y,4.2),'Black','SolarPanelEdge',90))
            hinge_tilt(a,(x,hy,3.0),12,items,'Eight-by-eight flat photovoltaic panel; smooth genuine tile cells and black frame, parked12degree tilt')
        hinge_tilt(a,(0,hy,3.0),12,[('3034',(x,y,3.4),'DarkGray','ContinuousPanelHingeRail',0) for x in (-12,-4,4,12)],'One continuous native upper rail physically joins all three panels of this row')
    plate(a,'3031',(0,0,.6),'DarkGray','ArrayControllerFoot','Connected control/energy interface on central service gap')
    brick(a,'3001',(0,0,1.8),'LightGray','ArrayController','Grounded control box')
    part(a,'3039',(-1,.5,3.0),'Blue','ArrayControlSlope','Manual controller; not an invented sunlight/output rule')
    plate(a,'2412b',(1,.5,2.2),'Yellow','ControllerVent','Separate equipment ventilation on controller studs')
    brick(a,'3005',(1.5,-.5,3.0),'Black','ArrayLampHousing','Separate grounded status lamp')
    part(a,'6141',(1.5,-.5,3.4),'TransNeonGreen','ArrayLampLens','Real status lens',role='Glass')
    a.assembly('SixPanelSolarField','Two rows of three rectangular flat native-part panels with real continuous foundations and aligned hinges.',
        '7315 panel support/modularity grammar; explicit accepted six-rectangle composition. Genuine3937/3938 hinges,12degree rigid mounting and standard smooth tile cells. Cell seams are real tile boundaries, no extruded fake grid or official-print claim.')
    a.sockets.update(Socket_Energy=[0,0,1.8],Socket_PanelLeft=[0,-6,3],Socket_PanelRight=[0,6,3],Socket_Lamp=[1.5,-.5,3.4],Socket_AudioEnergy=[0,0,1.8])
    finish(a,'7315',[18,19,20,21,22,23])


def vault(a):
    # One source-family industrial cage, one meaningful crystal cassette, one
    # transfer hatch. No unrelated vehicle or sealed generic glass cube.
    #5x5cell mask is31.25studs: a32x32 base cannot fit. The two crossed
    #plate layers themselves form the grounded24x24 foundation (datum below).
    for x in (-8,0,8):
        for y in (-10,-6,-2,2,6,10):plate(a,'3035',(x,y,.6),'DarkGray','VaultLowerFloor','24x24 bonded grounded operating floor')
    for x in (-9,-3,3,9):
        for y in (-8,0,8):plate(a,'3036',(x,y,1.0),'DarkTurquoise','VaultCrossFloor','Crosses every lower floor seam',90)
    for x in (-9,9):
        for y in (-9,9):
            plate(a,'3031',(x,y,1.4),'DarkGray','VaultGirderFoot','Real four-stud support pad')
            part(a,'58827',(x,y,13.4),'Lime','8964CageGirder','Complete native girder, source8964 lower cage method; never a resized beam',source='8964-2 p14-18 four native girder posts and bonded rectangular top')
            plate(a,'3022',(x,y,13.8),'Black','VaultPostCap','Caps actual source girder top')
    for y in (-9.5,9.5):
        for x in (-5,5):brick(a,'6111',(x,y,15.0),'DarkGray','CageUpperBeam','Two real10stud bricks span one cage side')
        plate(a,'3034',(0,math.copysign(9,y),15.4),'Yellow','CageUpperTie','One anti-stud row bonds the native one-stud beam seam on its actual stud row')
    for x in (-9.5,9.5):
        for y in (-5,5):brick(a,'6111',(x,y,16.2),'DarkGray','CageSideBeam','Crossed second-layer native10stud side beams',90)
        plate(a,'2431',(x,0,16.6),'Yellow','CageSideSeamTie','Bonds side-beam seam',90)
    # Raised visible receiving cassette with real floor, seating and retaining rim.
    for x in (-3,3):
        for y in (-2,2):
            brick(a,'3003',(x,y,2.2),'DarkGray','CassettePedestal','Planted support below crystal cassette')
            brick(a,'3003',(x,y,3.4),'DarkTurquoise','CassettePedestal','Industrial cassette support')
    # Three clearly visible storage seats fill the cage with its actual purpose.
    # Repeated native shelves, not enlarged crystals or an invented capacity.
    for level in (3.8,7.8,11.8):
        for y in (-2,2):plate(a,'3035',(0,y,level),'LightGray','CassetteDeck','Whole8x8 clutched storage shelf')
        for x in (-2.5,-.5,1.5):
            part(a,'30385',(x,.5,level),'TransNeonGreen','StoredCrystal','Real single-stud socket placed on the shelf half-integer stud rows; decorative count is not gameplay capacity',source='4990 /4970 native crystal handling',role='Glass')
        for dz in (1.2,2.4,3.6):
            brick(a,'3008',(0,-3.5,level+dz),'DarkTurquoise','RackRearBond','Bonded rear retention and support for the next shelf')
            for x in (-3,3):brick(a,'3003',(x,3,level+dz),'DarkTurquoise','RackFrontPost','Two genuine load-bearing front posts frame the protected crystal seat')
        if level>3.8:
            part(a,'2362b',(0,3.5,level+3.6),'TransClear','CassetteRetentionWindow','Narrow clear protective front insert exposes stored crystals between two actual posts; open industrial cage remains visible',role='Glass')
        else:
            brick(a,'3004',(1,3.5,5.0),'DarkTurquoise','CassetteFrontStop','Left feed opening meets the transfer tray')
    for y in (-2,2):plate(a,'3035',(0,y,15.8),'DarkGray','VaultRackTopBond','Clutches all rear/front support studs')
    for y in (-3.5,3.5):plate(a,'4162',(0,y,16.2),'Yellow','StorageHeader','Visible retained storage rack header')
    # Narrow protective glazing leaves the open cage / stored crystals visible.
    for x in (-8,8):
        for y in (-3,3):
            brick(a,'3003',(x,y,2.2),'DarkGray','GuardPanelFoot','Grounded protective insert')
            part(a,'2362b',(x+math.copysign(.5,x),y,5.8),'TransBlack','VaultProtectiveInsert','Narrow native guard clutches the outer actual stud row of its two-wide foot',(0,0,90),role='Glass')
    # Transfer runway on the FRONT LEFT; no vehicle-sized exit is invented.
    for y in (6,10):
        for z in (2.2,3.4):brick(a,'3003',(-2,y,z),'DarkGray','TransferTraySupport','Real grounded lift-height support for the level feed tray')
        plate(a,'3032',(-2,y,3.8),'LightGray','CrystalTransferTray','Level left feed tray fully overlaps the two-stud cassette feed opening')
    for x in (-4.5,.5):
        for y in (6,10):brick(a,'3004',(x,y,5.0),'DarkTurquoise','HatchRail','Actual1x2 side stops',90)
    # Real hinge-clamps parked closed beside the cassette.
    for side in (-1,1):
        brick(a,'3003',(side*6,0,2.2),'DarkGray','ClampPedestal','Supported closed-lock clamp')
        plate(a,'3022',(side*6,0,2.6),'DarkGray','ClampSeat','Clutched hinge mounting shim')
        part(a,'3937',(side*6,.5,3.8),'Black','CassetteClampBase','Genuine mechanical hinge clutches the actual half-integer pedestal stud row')
        hinge_tilt(a,(side*6,.5,3.8),0,[('3938',(side*6,.5,3.8),'Black','CassetteClampTop',0),('3020',(side*5,0,4.2),'Yellow','CassetteClampJaw',0)],'Paired visible closed clamps mechanically hold the cassette edge')
    brick(a,'3001',(0,-10,2.2),'DarkGray','VaultControlFoot','Rear service control')
    part(a,'3039',(0,-9.5,3.4),'DarkTurquoise','VaultServiceConsole','Accessible rear control face')
    brick(a,'3005',(1.5,-10.5,3.4),'Black','VaultLampHousing','Separate rear service lamp body')
    part(a,'6141',(1.5,-10.5,3.8),'TransNeonGreen','VaultLampLens','Separate subdued service lens; stored crystals are not lamps',role='Glass')
    a.assembly('OpenIndustrialCrystalCage','Four source-family real truss columns, reinforced open roof frame, visible crystal cassette, paired locks and a low left transfer hatch.',
        '8964-2 p14-18 cage load path adapted to independent crystal handling.4990/4970 crystal/container motifs, native hinge locks, real transparent protective inserts and bonded floor. No artificial crystal emission, extra withdrawal economy or copied drill machine.')
    # Unlike the other three buildings this floor is made of normal plates
    #directly on ground, without a.2stud baseplate body beneath it.
    for p in a.parts:p['position'][2]-=.2
    a.sockets.update(Socket_CrystalReceive=[-2,12,3.6],Socket_CrystalChamber=[0,0,3.6],Socket_TransferVfx=[-2,6,3.6],Socket_Lamp=[1.5,-10.5,3.6],Socket_AudioClamp=[-6,.5,3.6])
    finish(a,'8964-2 /4990 /4970',[14,15,16,17,18,26])


def routing(a):
    for x in (-8,8):
        for y in (-8,0,8):plate(a,'3865',(x,y,.2),'DarkGray','RoutingCommonBase','Native32x24 common field foundation')
    # Compact real7317 control platform, at right, reached by a native stair.
    source=control_source()
    for p in source.parts:
        ref=p.get('instruction',{}).get('secondaryWorldRowRef')
        if ref in {979,980,981,982,983,999,1001}:continue
        q=copy.deepcopy(p);q['parent']='fixed';q['position']=[q['position'][0]+9,q['position'][1]-1,q['position'][2]+.6]
        q['semantic']='7317ResearchPlatform__'+q['semantic'];q['constructionEvidence']=dict(kind='INSTRUCTION_EXACT_ASSEMBLY',donor='7317',originalInstruction=q['instruction'],nativeShapeUnscaled=True,adaptation='Whole four-leg deck/controls; tall command antenna omitted for research apparatus.',officialWholeSetReconstructionClaim=False);a.parts.append(q)
    for p in source.parts:
        if p.get('instruction',{}).get('secondaryWorldRowRef') in [969,974]:
            part(a,p['mould'],[p['position'][0]+9,p['position'][1]-1,.6],p['colour'],'ResearchPlatformFootBond','Planted extra source-shaped plate supports the whole platform at native stair height',basis=p['basis'])
    part(a,'30134',(9,7,7.4),'DarkGray','ResearchAccessStair','Actual floor access to source control platform',(0,0,180),source='Native30134 service stair')
    plate(a,'3032',(9,4,7.8),'DarkGray','ResearchLanding','Joins real stair landing to source deck')
    # Low indexed route drum: genuine complete turntable, not a reskinned pump.
    plate(a,'3031',(-7,0,.6),'SandPurple','RouteDrumFoot','Grounded demonstration turntable bed')
    brick(a,'3001',(-7,0,1.8),'DarkGray','RouteDrumBed','Turntable support')
    part(a,'3403',(-7,0,3.0),'Black','RouteDrumBearing','Native bottom turntable element; factory mate retained',source='4990 actual3403/3404 same-origin turntable connection; presentation demo only')
    part(a,'3404',(-7,0,3.0),'DarkGray','RouteDrumTop','Native mating top at the same factory origin; fixed indexed pose',source='4990 actual3403/3404 turntable connection')
    plate(a,'4151b',(-7,0,3.4),'DarkGray','DemonstrationDrumDeck','Native8x8 grille plate, central4x4 clutch engages the real turntable')
    for z in (4.6,5.8):
        for angle in (0,90,180,270):
            part(a,'48092',(-7,0,z),'Tan','CircularResearchHousing','Four genuine quarter-round bricks form a low eight-wide drum, clutched to the grille perimeter',(0,0,angle))
        part(a,'3941',(-7,0,z),'DarkGray','RouteDrumHousing','Real round2x2 mechanical drum centre')
    plate(a,'4032a',(-7,0,6.2),'Tan','RouteDrumCollar','Native round studded collar')
    plate(a,'3020',(-7,0,6.6),'SandPurple','IndexedPointer','Rigid pointer set to one marked demonstration throat')
    part(a,'3039',(-7,.5,7.8),'Tan','RoutingIndicatorConsole','Visible indexed research workface on the central spindle')
    # Three short native throats, not real transport endpoints or a planner.
    for x,y,angle in [(-12,7,0),(-7,8,0),(-2,7,0)]:
        plate(a,'3031',(x,y,.6),'SandPurple','DemoThroatFoot','Real planted demonstration fitting')
        brick(a,'3001',(x,y,1.8),'DarkGray','DemoThroatSeat','Connected inlet footing')
        part(a,'30585a',(x,y+.5,5.4),'SandPurple','DemonstrationThroat','Actual small hollow service fitting illustrates research examples, never a Station',
             (0,0,angle),source='7317 p66 native30585a inlet; no unit/cargo transit claim')
        plate(a,'3020',(x,y,5.8),'Tan','DemoThroatCap','Actual fitting cap')
    # Physical low tie reaches the control platform foundation.
    for x in (-4,4):plate(a,'3034',(x,-6,.6),'SandPurple','ResearchEquipmentTie','Common clutched control/apparatus base')
    for x in (-9,-5):
        plate(a,'3022',(x,-9,.6),'DarkGray','IndexFoot','Grounded index-marker foot outside the full drum envelope')
        for z in (1.8,3.0):brick(a,'3003',(x,-9,z),'DarkGray','IndexMarkerSupport','Physical display index pedestal')
        plate(a,'2412b',(x,-8.5,3.4),'Yellow','DemonstrationIndexMark','Fixed physical index mark, not arbitrary lamps')
    a.assembly('RoutingResearchDemonstrator','Eccentric raised7317 research workface beside a low real indexed drum and three native demonstration ports.',
        '7317 platform/control/short inlets, real3403/3404 bearing, source-family layered equipment. No new Station, cargo route, persistent planner, selector gameplay or invented research animation.')
    a.sockets.update(Socket_Research=[9,-1,8.2],Socket_RouteSwitch=[-7,0,5],Socket_Network=[-7,8,3.8],Socket_Lamp=[9,-1,10.2],Socket_AudioOperations=[-7,0,3])
    finish(a,'7317 /4990',[26,41,42,43,66])


def build(record):
    a=Construction(record)
    {'building.mar.settlement_station':station,'building.ast.solar_energy_array':solar,
     'building.rock_raiders.crystal_vault':vault,'building.mar.routing_laboratory':routing}[a.id](a)
    return a


def prepare():
    ART.mkdir(exist_ok=True)
    cfg=json.loads((ROOT/'Artifacts/T086-Modular-Engineering-2026-10-15/catalog-input.json').read_text())
    records=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    assemblies={r['identity']['stableId']:build(r) for r in records if r['identity']['stableId'] in IDS}
    cfg['moulds']=sorted({p['mould'] for a in assemblies.values() for p in a.parts})
    (ART/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
    for sid,a in assemblies.items():print(sid,len(a.parts),'parts',len({p['mould'] for p in a.parts}),'moulds')


if __name__=='__main__':prepare()
