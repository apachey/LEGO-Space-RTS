"""Three deliberately designed, versioned LEGO assemblies. No 31-wide generator.

Only CAD placement primitives live here: a complete official structural witness,
a closed industrial flow line, and an original radial restraint architecture.
Positions in studs; hard moulds are never stretched. +Z up, +Y front.
"""
from pathlib import Path
import math,json,collections,sys
ROOT=Path(__file__).resolve().parents[2];STUD=.32
IDS=['building.ast.mb01_eagle_command_base','building.rock_raiders.ore_processing_plant','building.ali.resonance_core']
COLORS={0:'Black',1:'Blue',2:'Green',3:'DarkTurquoise',4:'Red',7:'LightBluishGray',8:'DarkBluishGray',14:'Yellow',15:'White',19:'Tan',25:'Orange',27:'Lime',33:'TransDarkBlue',40:'TransBlack',43:'TransLightBlue',47:'TransClear',57:'TransOrange',71:'LightBluishGray',72:'DarkBluishGray',256:'Black',272:'DarkBlue',42:'TransNeonGreen'}
BRICK={(1,1):'3005',(2,1):'3004',(4,1):'3010',(6,1):'3009',(8,1):'3008',(2,2):'3003',(4,2):'3001'}
PLATE={(1,1):'3024',(2,1):'3023b',(2,2):'3022',(4,2):'3020',(4,4):'3031',(6,4):'3032',(8,2):'3034',(8,4):'3035',(8,6):'3036',(10,4):'3030'}
class Construction:
 def __init__(self,record):
  self.record=record;self.id=record['identity']['stableId'];self.name=self.id.split('.')[-1];self.faction=record['identity']['faction'];self.parts=[];self.joints={};self.decals=[];self.sockets={};self.socket_parents={};self.notes=[];self.subassemblies=[];self.connections=[];self.mechanicalScenario={}
 def part(self,mould,p,c='Black',parent='fixed',rot=(0,0,0),role='Body',tag='',importance='Hero',basis=None):
  item=dict(mould=mould,position=list(p),rotation=list(rot),colour=c,parent=parent,role=role,importance=importance,datum=[0,0,0],semantic=tag or mould)
  if basis:item['basis']=basis
  self.parts.append(item)
 def brick(self,w,d,x,y,z,c,parent='fixed',tag='BondedWall'):
  dims=(w,d);r=0
  if dims not in BRICK:dims=(d,w);r=90
  self.part(BRICK[dims],(x,y,z+1.2),c,parent,(0,0,r),tag=tag)
 def plate(self,w,d,x,y,z,c,parent='fixed',tag='StructuralPlate'):
  dims=(w,d);r=0
  if dims not in PLATE:dims=(d,w);r=90
  self.part(PLATE[dims],(x,y,z+.4),c,parent,(0,0,r),tag=tag)
 def pivot(self,name,p,axis,driver,parent='fixed'):
  self.joints[name]=dict(position=list(p),axis=axis,mode='causal',amplitude=0,period=0,parent=parent,driver=driver);return name
 def assembly(self,name,purpose,connection):
  self.subassemblies.append(dict(name=name,purpose=purpose));self.connections.append(dict(assembly=name,connection=connection))
 def hinge_pin(self,p,parent='fixed',axis='X'):
  rot=(0,0,0) if axis=='X' else (0,0,90) if axis=='Y' else (0,-90,0)
  self.part('3706',p,'LightBluishGray',parent,rot,role='Neutral',tag='Axle6L')
 def tile(self,w,x,y,z,c,parent='fixed',angle=0,tag='FinishedSurface'):
  self.part({1:'3070b',2:'3069b',4:'2431',6:'6636',8:'4162'}[w],(x,y,z),c,parent,(0,0,angle),tag=tag)
 def tube(self,points,c,mould='71944k02',pitch=.3125,tag='ConnectedFlexibleConduit'):
  # Flexible LDraw sections, correctly oriented on a measured tangent. No resized hard bricks.
  path=[]
  for k in range(len(points)-1):
   q0=points[max(0,k-1)];q1=points[k];q2=points[k+1];q3=points[min(len(points)-1,k+2)]
   for step in range(20):
    t=step/20;path.append([.5*(2*q1[d]+(-q0[d]+q2[d])*t+(2*q0[d]-5*q1[d]+4*q2[d]-q3[d])*t*t+(-q0[d]+3*q1[d]-3*q2[d]+q3[d])*t*t*t) for d in range(3)])
  path.append(list(points[-1]));lengths=[0]
  for k in range(1,len(path)):lengths.append(lengths[-1]+math.dist(path[k],path[k-1]))
  count=math.ceil(lengths[-1]/pitch);cursor=1
  def sample(distance):
   nonlocal cursor
   while cursor<len(path)-1 and lengths[cursor]<distance:cursor+=1
   t=(distance-lengths[cursor-1])/max(1e-9,lengths[cursor]-lengths[cursor-1]);return [path[cursor-1][d]+(path[cursor][d]-path[cursor-1][d])*t for d in range(3)]
  for k in range(count+1):
   p=sample(min(k*pitch,lengths[-1]));before=sample(max(0,k*pitch-.01));after=sample(min(lengths[-1],k*pitch+.01))
   tangent=[after[d]-before[d] for d in range(3)];norm=math.sqrt(sum(v*v for v in tangent));tangent=[v/max(norm,1e-9) for v in tangent]
   helper=[1,0,0] if abs(tangent[0])<.9 else [0,1,0]
   cross=lambda u,v:[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
   x=cross(helper,tangent);n=math.sqrt(sum(v*v for v in x));x=[v/n for v in x]
   if mould=='71944k02':z=tangent;y=cross(z,x)
   else:y=tangent;z=cross(x,y)
   basis=[[x[d],y[d],z[d]] for d in range(3)]
   self.part(mould,p,c,role='Conduit',tag=tag,importance='Support',basis=basis)

def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,b):return [sum(a[i][k]*b[k] for k in range(3)) for i in range(3)]
def official_base_rows():
 # The successful T084 world-parent technique, read only; no unit allocation or reconciliation mutation.
 sys.path.insert(0,str(ROOT/'tools/t084_production_batch'));from world_rows import world_rows
 provenance=json.loads((ROOT/'Artifacts/T084-Library-QA/converted/7690-provenance.json').read_text())
 lookup=collections.defaultdict(collections.deque)
 for item in provenance:
  for row in item['rows']:lookup[row.strip()].append(item['ref'])
 lines=[]
 for row in (ROOT/'Artifacts/T084-Library-QA/converted/7690.mpd').read_text().splitlines():
  if row.strip() in lookup and lookup[row.strip()]:lines.append('0 !T084_SOURCE_REF '+lookup[row.strip()].popleft())
  lines.append(row)
 resolved=world_rows('\n'.join(lines));recon=json.loads((ROOT/'Artifacts/T084-Reconciliation/reconciliation.json').read_text())['models']['7690']['parts']
 selected=[];excluded=[]
 for item in provenance:
  ref=int(item['ref'])
  if not 19<=ref<=313:continue
  info=recon[ref]
  if info['proxy_cluster'] or len(item['rows'])!=1 or item['rows'][0].split()[-1] in ('ls01.dat','4185a.dat'):
   excluded.append(dict(ref=ref,reason='Source flexible/proxy geometry; independently rebuilt physical tubing instead'));continue
  for entry in resolved[item['ref']]:selected.append(dict(ref=ref,**entry))
 return selected,excluded

def source_hose_paths():
 sys.path.insert(0,str(ROOT/'tools/t084_production_batch'));from world_rows import world_rows
 provenance=json.loads((ROOT/'Artifacts/T084-Library-QA/converted/7690-provenance.json').read_text());lookup=collections.defaultdict(collections.deque)
 for item in provenance:
  for row in item['rows']:lookup[row.strip()].append(item['ref'])
 lines=[]
 for row in (ROOT/'Artifacts/T084-Library-QA/converted/7690.mpd').read_text().splitlines():
  if lookup[row.strip()]:lines.append('0 !T084_SOURCE_REF '+lookup[row.strip()].popleft())
  lines.append(row)
 resolved=world_rows('\n'.join(lines));result={}
 for ref in ['43','264']:
  points=[]
  for item in resolved[ref]:
   t=item['row'].split();x,y,z=map(float,t[2:5]);points.append([x/20-.65,z/20-1,-y/20-.1847])
  result[ref]=points
 return result

def eagle(a):
 a.assembly('7690_AFrameAndCommandDeck','Recognizable official white two-level A-frame, orange operator enclosure, black cross rails and technical transfer stand.','Source complete MPD parent matrices; individual genuine moulds. Unrelated vehicles, figures, loose equipment and source hose proxies excluded.')
 C=[[1,0,0],[0,0,1],[0,-1,0]];Ci=[[1,0,0],[0,0,-1],[0,1,0]]
 rows,excluded=official_base_rows();a.notes.append('Official7690-derived structural witness, independently reconstructed from genuine pinned moulds. ADAPTED, not certified exact official fidelity. Hose/pump layout and ground worker lane adapted; source proxies not imported.')
 # The source base is centered near x=-6,y=5 and rests at source LDraw y=-11.694.
 for item in rows:
  t=item['row'].split();p=mv(C,list(map(float,t[2:5])));p=[p[0]/20-.65,p[1]/20-1,p[2]/20-.1847]
  m=[list(map(float,t[5+i*3:8+i*3])) for i in range(3)];basis=mm(mm(C,m),Ci);mould=t[-1][:-4]
  role='Glass' if int(t[1]) in (33,43,47,57) else 'Body'
  a.part(mould,p,COLORS[int(t[1])],role=role,tag='7690_verified_part_'+str(item['ref']),basis=basis)
 # Real pneumatic bellows, not a stack of plates masquerading as a pump. The lower valve mould needs-work disclaimer is retained.
 a.assembly('PneumaticTransferPump','Large black bellows seated in white pump casing; orange corrugated feed terminates in the transfer stand.','Canonical30584a base and30587/30588/30589/23222 concentric placement, source factory axes; no bellows scaling animation.')
 pump=(-15,6,6)
 a.part('30584a',pump,'White',tag='PumpRegisteredBase')
 top=(-15,6+7.5,6)
 for mold,c,role in [('30587','White','Body'),('30588','Orange','Tool'),('30589','LightBluishGray','Neutral'),('23222','Black','Rubber')]:a.part(mold,top,c,role=role,tag='FactoryPump_'+mold)
 # 23221 is the actual wide Life-on-Mars/Mars-Mission corrugated transfer hose. It is formed from its licensed flexible sections; no pulley proxies.
 # Three deliberate transfer routes: same white A-frame/orange hose silhouette as official7690,
 # fitted inside the canonical ground mask. Unverified historical LS centreline geometry is NOT reused.
 for x,head in [(-19,(-21.65,6.3,15.5)),(9,(8.35,6.1,15.5))]:
  a.plate(4,4,x,17,0,'White',tag='GroundTubeTerminalFoundation')
  for yy in [16,18]:a.brick(4,2,x,yy,.4,'White',tag='TerminalBondedValveBody')
  a.part('58947',(x,17,1.6),'TransOrange',rot=(0,0,0),role='Glass',tag='IndependentActualTubePort')
  a.tube([head,(head[0],9,14),(x,13,9),(x,17,3)],'Orange','23221k01',.3,'FrameToGroundTerminal_'+str(x))
 # Independently routed pump feed bridges the pneumatic base coupling to the lower transfer station.
 a.tube([(-8.5,6,6),(-5,11,7),(0,12,12),(5,10,16),(10,7,16),(12,5,16)],'Orange','23221k01',.3,'PumpFeedAdaptedRoute')
 # Complete broad forecourt: bonded foundations beneath actual stands; ground production lane stays open, 3x3cell /6world exit beyond +Y boundary.
 for x,y in [(-19,4),(-11,4),(-3,4),(5,4),(13,4)]:a.plate(8,4,x,y,0,'LightBluishGray',tag='LinkedGroundTie')
 for x in [-7,1,9]:
  a.plate(8,6,x,12,0,'LightBluishGray',tag='GroundWorkerLane')
  for yy in [10,12,14]:a.tile(8,x,yy,.4,'White',tag='SmoothLaneSurface')
 for x in [-12,14]:
  a.brick(2,2,x,14,.4,'White',tag='LaneLightFoot');a.part('6141',(x,14,1.6),'TransLightBlue',role='Lamp',tag='SeparateOperationsLamp')
 # Independent command scanner on a real pedestal. No pump motion without a presentation resource-delivery readout.
 a.assembly('CommandScanner','Small dish on top-deck bearing; bounded operational scan.','Round plate/axle retained; entire building and bellows remain fixed.')
 a.part('3941',(-13,3,24),'White',tag='ScannerPedestal')
 a.part('4032a',(-13,3,24.4),'Black',tag='ScannerBearing')
 pivot=a.pivot('Pivot_CommandArray',(-13,3,24.4),'Z','Operational command readiness; slow paused scan')
 a.part('4740',(-13,3,25),'LightBluishGray',pivot,(35,0,0),role='Tool',tag='CommandDish')
 a.sockets.update(Socket_Selection=(0,0,0),Socket_Health=(0,0,28),Socket_ResourceReceive=(-15,12,1),Socket_ProductionExit=(0,25,0),Socket_Command=(-4,3,22),Socket_Lamp=(-12,14,1.6),Socket_AudioOperations=(15,3,12))
 a.mechanicalScenario={'kind':'command-scan','idle':'Operational command antenna only; no invented pumping or unit animation.','work':'Production lane is clear; building stays static. No new machinery invented to satisfy an animation count.','disabled':'Scanner stops and separate status lamps dim; authoritative command HQ remains available per canon.'}
 a.excludedSource=excluded

def hopper_wall(a,x,y,z,length,side,colour):
 # A steep receiving bin: joined slope course atop bonded walls; broad visible mouth.
 if side in ('left','right'):
  sign=-1 if side=='left' else 1
  for yy in range(int(y-length/2+1),int(y+length/2),2):
   a.brick(2,2,x+sign*5,yy,z,colour,tag='HopperLoadWall');a.part('3039',(x+sign*5,yy,z+2.4),colour,rot=(0,0,90 if sign<0 else -90),tag='FlaredHopperRim')
 else:
  for xx in range(int(x-4),int(x+5),2):a.brick(2,2,xx,y,z,colour,tag='HopperEndWall')

def ore(a):
 a.assembly('RaisedCrusherBed','Heavy four-legged inclined processing tower; braced load path beneath jaws and intake.','Bonded plate/brick courses; four bonded brick piers and perforated transverse beams carry the upper housing, Technic pin holes carry the jaw shaft.')
 # Connected plinths only under functional masses; no rectangular footprint-filling stud plate.
 for x,y in [(-9,-4),(-9,6),(0,0),(8,0)]:
  a.plate(8,6,x,y,0,'DarkBluishGray',tag='BondedIndustrialFoundation')
 for x in [-13,-5]:
  
  for yy in [-7,-3]:
   for zz in [.4,1.6,2.8,4,5.2,6.4]:a.brick(2,2,x,yy,zz,'DarkBluishGray',tag='CrusherBondedPier')
  a.plate(2,2,x,-7,7.6,'DarkBluishGray');a.plate(2,2,x,-3,7.6,'DarkBluishGray')
  a.plate(8,4,x,-5,8,'DarkBluishGray',tag='HousingLoadPlate')
 for y in [-8,-2]:a.plate(10,4,-9,y,8.4,'DarkBluishGray',tag='TowerTransverseTie')
 for x in [-13,-5]:
  for y in [-8,-4]:
   for z in [8.8,10]:a.brick(2,2,x,y,z,'DarkTurquoise',tag='CrusherHousingBearingWall')
 a.assembly('IntakeHopper','Wide flared front mouth; sloped floor directs delivered Ore into the actual jaw chamber.','Hopper bottom sits on connected foundation; sidewalls use full bricks/slope bricks, not a hollow colour box.')
 a.plate(8,6,-9,6,.4,'DarkBluishGray',tag='ReceivingFloor')
 hopper_wall(a,-9,6,.8,8,'left','DarkTurquoise');hopper_wall(a,-9,6,.8,8,'right','DarkTurquoise');hopper_wall(a,-9,9,.8,8,'front','DarkTurquoise')
 for x in [-12,-8]:a.part('3039',(x,5,2.6),'DarkBluishGray',rot=(0,0,0),tag='OreFeedSlope')
 for x in [-14,-4]:a.tile(4,x,8,3.2,'Yellow',angle=90,tag='FunctionalHazardRim')
 # Intake lift: actual conveyor elements formed into a rising closed track, drive axles in side frames.
 a.assembly('InclinedFeedConveyor','Closed linked belt lifts decorative delivered Ore from hopper toward upper jaws.','Twin axle bearings, paired load-carrying Technic beams and pin-connected track links; donor machinery motifs4990, not an entire donor.')
 centre=(-9,3,6.6);angle=-32
 for dx in [-3,3]:a.part('3703',(centre[0]+dx,centre[1],centre[2]),'DarkBluishGray',role='Neutral',tag='InclinedConveyorSideBeam',basis=[[0,-1,0],[math.cos(math.radians(angle)),0,-math.sin(math.radians(angle))],[math.sin(math.radians(angle)),0,math.cos(math.radians(angle))]]);a.parts[-1]['datum']=[0,0,-.6]
 # Conveyor treads are individual actual3711 chain links (pitch1LDU? replaced with verified57518 wide links below); physically meaningful motion handled as a closed path.
 add_belt(a,'Feed',centre,angle,axis='Y',length=20-math.pi*2.55,pitch=2,links=20)
 for x in [-13,-5]:
  a.part('3701',(x,0,4.2),'DarkTurquoise',rot=(0,90,0),tag='FeedLowerBearingTower');a.part('6141',(x,9,3.2),'TransYellow',role='Lamp',tag='IntakeWorkLight')
 a.assembly('JawAndEccentricDrive','Fixed rear jaw, top-hinged moving jaw, eccentric wheel, connecting rod and bolted motor sidecar.','Top shaft supported by both bearing walls; rigid four-bar linkage connects physical crank pin to lower jaw pin. No arbitrary whole-body motion.')
 J=(-9,-4,12);C=(-14,3,7)
 jaw=a.pivot('Pivot_Jaw',J,'X','Only bounded delivered-Ore processing presentation')
 # Geometry rest is the exact circle-intersection pose used by the causal renderer.
 theta0,B=jaw_solution(0);B=(J[0],B[0],B[1]);mid=tuple((J[i]+B[i])/2 for i in range(3));angle0=math.degrees(theta0)-90
 # Native3032 length is X; native32524 length is Y. Their assembly axes are deliberately distinct.
 direction=[0,(B[1]-J[1])/6,(B[2]-J[2])/6];face_basis=[[0,-1,0],[direction[1],0,-direction[2]],[direction[2],0,direction[1]]]
 for xx in [-11,-7]:
  a.part('3032',(xx,mid[1],mid[2]),'LightBluishGray',jaw,role='Tool',tag='RigidCrushingJawPlate',basis=face_basis)
  for k in range(1,6):
   yy=J[1]+(B[1]-J[1])*k/6;zz=J[2]+(B[2]-J[2])*k/6
   a.part('2412b',(xx,yy+.2,zz),'DarkBluishGray',jaw,(angle0,0,0),role='Tool',tag='ReplaceableJawRib')
 for xx in [-12.5,-5.5]:a.part('32524',(xx,mid[1],mid[2]),'DarkBluishGray',jaw,(angle0,0,0),role='Neutral',tag='Actual6StudJawCarrier')
 for xx in [-13,-5]:
  a.part('3701',(xx,-4,12.6),'DarkTurquoise',rot=(0,0,90),tag='JawShaftPinnedBearingBlock')
 a.part('3708',J,'LightBluishGray',rot=(0,0,0),role='Neutral',tag='FullWidthJawShaft')
 for xx in [-11,-7]:a.part('3032',(xx,2,9),'DarkBluishGray',role='Tool',tag='StationaryCrushingJaw',basis=[[0,1,0],[0,0,1],[1,0,0]])
 for yy in [-2,0,2]:
  a.part('3039',(-8,yy,6),'DarkBluishGray',rot=(0,0,90),tag='JawGravityDischarge')
  a.plate(4,2,-7,yy,4.8,'DarkBluishGray',tag='ThroatLoadShelf')
 crank=a.pivot('Pivot_Crank',C,'X','Torque shaft for the same jaw cycle')
 a.part('4185a',(C[0]-1.25,C[1],C[2]),'Yellow',crank,(0,0,90),role='Tool',tag='EccentricFlywheel')
 a.part('4519',(C[0]-.6,C[1]+.5,C[2]),'LightBluishGray',crank,role='Neutral',tag='ActualEccentricCrankAxle')
 D=(C[0],C[1]+.5,C[2]);rod=a.pivot('Pivot_ConnectingRod',D,'X','Rigid closure with the crank pin and jaw lower pin')
 midrod=((D[0]),(D[1]+B[1])/2,(D[2]+B[2])/2);rangle=math.degrees(math.atan2(B[2]-D[2],B[1]-D[1]))
 a.part('32316',midrod,'LightBluishGray',rod,(rangle,0,0),role='Neutral',tag='Rigid4StudCentreDistanceRod')
 a.part('3708',(J[0],B[1],B[2]),'LightBluishGray',jaw,role='Neutral',tag='FullJawAndRodLowerAxle')
 # Drive housing and side shield make the load path and maintenance side legible.
 for yy in [2,4]:
  a.plate(6,4,-14,yy,.4,'DarkBluishGray',tag='MotorFoundation')
  for z in [.8,2,3.2]:a.brick(4,2,-14,yy,z,'DarkTurquoise',tag='MotorCasingBond')
  a.part('3039',(-14,yy,5.6),'DarkTurquoise',tag='MotorSlopedCover')
 for zz in [5.6,6.8]:a.brick(2,2,-12.5,3,zz,'DarkBluishGray',tag='DriveShaftBearingTower')
 a.part('3701',(-12.5,3,7.6),'DarkBluishGray',rot=(0,0,90),tag='CrankShaftBearing')
 a.part('3706',C,'LightBluishGray',role='Neutral',tag='FixedDriveShaft')
 a.assembly('OutputSortingConveyor','Short right-hand discharge carries only inert presentation fragments into the bank-explanation chute.','Closed horizontal linked track, bearing supports and open end chute; does not add resource outputs or truck queues.')
 add_belt(a,'Output',(0,0,3.4),0,axis='X',length=18-math.pi*2.55,pitch=2,links=18)
 for x in [-4,4]:
  for yy in [-3,3]:a.part('3701',(x,yy,2.8),'DarkTurquoise',rot=(0,90,0),tag='OutputRegisteredLeg')
 for y in [-3,3]:a.part('3703',(0,y,3.4),'DarkBluishGray',role='Neutral',tag='OutputSideBeam')
 for y in [-2,0,2]:a.part('3039',(9,y,2.2),'DarkBluishGray',rot=(0,0,-90),tag='OreDischargeChute')
 # A maintenance platform has a specific attachment and purpose, not generic extra noise.
 a.assembly('ServiceWalkway','Raised right-side access to jaw bearings and controls, away from receiving lane.','Bonded columns carry walkway; ladder and rails terminate on platform, never through the machine.')
 for y in [-5,-1]:a.plate(6,4,1,y,8.4,'LightBluishGray',tag='ServiceWalkway')
 for x in [-1,3]:
  for z in [0,1.2,2.4,3.6,4.8,6,7.2]:a.brick(2,2,x,-2,z,'DarkBluishGray',tag='WalkwayLoadPier')
 for y in [-6,-3,0]:a.part('3957a',(4,y,8.8),'LightBluishGray',tag='WalkwayRailPost')
 a.part('3703',(4,-3,11),'LightBluishGray',rot=(0,0,90),role='Neutral',tag='WalkwayGuardrail')
 a.part('3039',(1,-4,10),'DarkTurquoise',tag='OperatorConsole');a.tile(2,1,-4,10.05,'Black',tag='ProcessDisplay')
 a.part('2412b',(1,-4,10.12),'Yellow',role='Signal',tag='ProcessStatusFace')
 for z in [1.2,2.4,3.6,4.8,6,7.2,8.4]:a.part('3023b',(5,0,z),'LightBluishGray',tag='LadderRung')
 for x in [4.5,5.5]:a.part('3702',(x,0,4.2),'LightBluishGray',rot=(0,90,0),role='Neutral',tag='LadderStringer')
 a.sockets.update(Socket_Selection=(0,0,0),Socket_Health=(-9,-4,14),Socket_OreReceive=(-9,10,1.2),Socket_OreOutput=(10,0,2),Socket_ProcessDust=(-9,-5,7),Socket_Lamp=(-13,9,3.2),Socket_AudioCrusher=(-9,-4,9))
 a.notes+=['Industrial adapted LEGO architecture, source4990 industrial grammar + independent jaw-drive design. Original machinery, not an exact official crusher.','No autonomous deliveries invented: this isolated preview supplies explicit presentation-only Ore delivery fixtures; no bank/queue/timer changes.','Jaw coupling is analytically closed in the presentation boundary; the belt is a closed actual LEGO link path, no conveyor strip reciprocation.']
 a.mechanicalScenario={'kind':'ore-delivery','jawRestRadians':theta0,'rodRestRadians':math.radians(rangle),'J':list(J),'C':list(C),'jawLengthStuds':6,'rodLengthStuds':4,'eccentricRadiusStuds':.5,'idle':'Shaft/belts still; work lights indicate readiness.','work':'One delivered-Ore fixture: spin-up, feed, three jaw cycles, output clearing, coast to rest.','disabled':'Drive progress freezes; geometric linkage stays attached; pending Ore remains authority-owned.'}

def jaw_solution(phase):
 # Four-bar closure in the YZ plane, circle-circle intersection. All lengths fixed.
 Jy,Jz=-4,12;Dy=3+.5*math.cos(phase);Dz=7+.5*math.sin(phase);dy=Dy-Jy;dz=Dz-Jz;d=math.hypot(dy,dz);r=6;l=4
 along=(r*r-l*l+d*d)/(2*d);h=math.sqrt(max(0,r*r-along*along));uy=dy/d;uz=dz/d
 # The lower branch remains under the jaw fulcrum throughout the full revolution.
 By=Jy+along*uy+h*uz;Bz=Jz+along*uz-h*uy
 return math.atan2(By-Jy,-(Bz-Jz)),(By,Bz)

def belt_pose(distance,L,R):
 straight=L;arc=math.pi*R;total=2*L+2*arc;s=distance%total
 if s<L:return(-L/2+s,R,0)
 if s<L+arc:
  t=(s-L)/R;return(L/2+R*math.sin(t),R*math.cos(t),-t)
 if s<2*L+arc:return(L/2-(s-L-arc),-R,-math.pi)
 t=(s-2*L-arc)/R;return(-L/2-R*math.sin(t),-R*math.cos(t),-math.pi-t)

def add_belt(a,prefix,centre,tilt,axis,length,pitch,links):
 #57518 genuine articulated5-wide tread has a two-stud centre pitch; radius closes the chain length.
 R=(links*pitch-2*length)/(2*math.pi);tiltR=math.radians(tilt)
 for i in range(links):
  u,v,t=belt_pose(i*pitch,length,R)
  # source57518 length direction Y; rotate to match the belt travel tangent.
  if axis=='Y':p=(centre[0],centre[1]+u*math.cos(tiltR)-v*math.sin(tiltR),centre[2]+u*math.sin(tiltR)+v*math.cos(tiltR));rot=(math.degrees(t)+tilt,0,0)
  else:p=(centre[0]+u,centre[1],centre[2]+v);rot=(math.degrees(t),0,-90)
  name=a.pivot('Pivot_'+prefix+'Link'+str(i),p,'X','Closed track phase from the same Ore processing fixture')
  a.joints[name].update(kind='belt-link',index=i,centre=list(centre),tilt=tilt,axisTravel=axis,length=length,radius=R,pitch=pitch,links=links,restTangent=t)
  a.part('57518',p,'Black',name,rot,role='Rubber',tag='PinnedMovingConveyorLink');a.parts[-1]['datum']=[0,-1,0]
 for end in [-1,1]:
  u=end*length/2
  p=(centre[0],centre[1]+u*math.cos(tiltR),centre[2]+u*math.sin(tiltR)) if axis=='Y' else (centre[0]+u,centre[1],centre[2])
  name=a.pivot('Pivot_'+prefix+'Drum'+str(end),p,'X' if axis=='Y' else 'Y','Drum angular displacement matches closed track travel')
  a.joints[name].update(kind='drum',belt=prefix,radius=R)
  a.part('57519',p,'Yellow',name,(0,0,90) if axis=='Y' else (0,0,0),role='Tool',tag='DrivenConveyorSprocket')
  a.hinge_pin(p,name,'X' if axis=='Y' else 'Y')
 a.pivot('Pivot_'+prefix+'Ore',(centre[0],centre[1],centre[2]+R+1),'Y','Inert decorative Ore travels only after delivery fixture')
 a.part('30213',(centre[0],centre[1],centre[2]+R+1),'DarkBluishGray','Pivot_'+prefix+'Ore',role='Tool',tag='InertOreFragment_NOT_RESOURCE')

def resonance(a):
 a.assembly('RadialRestraintFoundation','Low round layered base with four structural anchoring feet; central planted cassette.','Round LEGO plate plus radial bonded foundations and pinned four-limb clevis mounts. No rectangular human factory deck.')
 a.part('6177',(0,0,1.6),'Black',tag='Round8StudLoadBase')
 for degree in (0,90,180,270):
  a.part('58846',(0,0,1.2),'Black',rot=(0,0,degree),tag='BroadRoundTaperedFoundationQuarter');a.parts[-1]['datum']=[4,4,0]
 for degree in (45,135,225,315):
  t=math.radians(degree);x=8*math.cos(t);y=8*math.sin(t)
  a.plate(6,4,x,y,1.2,'DarkBluishGray',tag='RadialFootFoundation');a.parts[-1]['rotation']=[0,0,degree]
  a.brick(2,2,10*math.cos(t),10*math.sin(t),0,'DarkBluishGray',tag='OuterFootGroundPier')
  a.part('3039',(10*math.cos(t),10*math.sin(t),2.8),'Black',rot=(0,0,degree-90),tag='ArmoredFootSlope')
  a.part('3701',(x,y,2.8),'Black',rot=(0,0,degree),role='Neutral',tag='ActualLowerClawBearingBlock')
 a.assembly('FourContainmentClaws','Four tall inward-curving black load-bearing restraints around the visible crystal cassette; not the crystal slot count.','Paired Technic beams, lower and upper transverse axles, armored wedge panels; all claws are static in operation. Construction unfolding is deferred, not invented idle waving.')
 for degree in (45,135,225,315):
  t=math.radians(degree);u=(math.cos(t),math.sin(t));v=(-u[1],u[0]);lower=(8*u[0],8*u[1],2.2);elbow=(5*u[0],5*u[1],2.2+math.sqrt(40));tip=(2*u[0],2*u[1],6.2+math.sqrt(40))
  for side in [-.65,.65]:
   for start,end,mold in [(lower,elbow,'3702'),(elbow,tip,'3894')]:
    center=tuple((start[i]+end[i])/2 for i in range(3));length=math.dist(start,end);angle=math.degrees(math.atan2(end[2]-start[2],math.hypot(end[0]-start[0],end[1]-start[1])))
    a.part(mold,(center[0]+v[0]*side,center[1]+v[1]*side,center[2]),'Black',rot=(0,-angle,degree+180),role='Neutral',tag='PairedContainmentBone');a.parts[-1]['datum']=[0,0,-.6]
  for p in [lower,elbow,tip]:
   a.part('4519',p,'LightBluishGray',rot=(0,0,degree+90),role='Neutral',tag='RealTransverseClawAxle');a.part('3713',(p[0]+v[0]*1.25,p[1]+v[1]*1.25,p[2]),'Black',rot=(0,0,degree),role='Neutral',tag='ClawAxleRetainer')
  # Angled black armor panels each overlap their specific limb, rather than unrelated fighter wings on a plinth.
  a.part('50950',(6.5*u[0],6.5*u[1],5.36),'Black',rot=(0,-65,degree+180),tag='LowerClawArmor')
  a.part('41748',(3.5*u[0],3.5*u[1],10.52),'Black',rot=(0,-54,degree+180),tag='UpperClawArmor')
  a.part('4873',tip,'Black',rot=(0,0,degree+90),role='Tool',tag='CassetteContactClamp')
  a.tube([(8*u[0]+v[0],8*u[1]+v[1],1.4),(7*u[0]+v[0],7*u[1]+v[1],3),(6*u[0]+v[0],6*u[1]+v[1],6),(5*u[0]+v[0],5*u[1]+v[1],8.3)],'Lime',tag='RestrainedLivingConduit_Adaptation')
 a.assembly('SixSlotCrystalCassette','Six separate sockets (four baseline, two expansion-only), dominant brick-built crystalline centre, individually restrained contents.','Each slot has bonded pedestal, real crystal mould, its own latch; central crystal column is fixed display architecture, never rotated as an energy effect.')
 # Hero crystal is a deliberately brick-built faceted stack, not an oversized scaled1x1 crystal mesh.
 a.plate(4,4,0,0,1.6,'DarkBluishGray',tag='CassetteFixedPlatform')
 for z in [2,3.2,4.4,5.6,6.8]:
  for x in [-1,1]:
   for y in [-1,1]:a.brick(2,2,x,y,z,'Black',tag='BondedBlackContainmentMonolith')
 for x in [-1,1]:
  for y in [-1,1]:a.part('3039',(x,y,9.2),'Black',rot=(0,0,90 if x<0 else -90),tag='ContainmentFacetedShoulder')
 for x in [-1,1]:a.part('3678b',(x,0,11.6),'Black',rot=(0,0,90 if x<0 else -90),tag='BlackMonolithUpperTaper')
 a.part('30213',(0,0,11.6),'Black',tag='BlackFacetedMonolithCrown')
 # One forward cassette rides on a3x2 tray; the other wells are fixed. Slot0 remains the same canonical slot.
 drawer=a.pivot('Pivot_CommitDrawer',(0,4,1.8),'Y','Explicit Commit transition fixture only; fixed home4studY, pickup7studY')
 a.part('3021',(0,4,2.2),'Black',drawer,rot=(0,0,90),tag='ThreeStudCassetteTray')
 a.part('4032a',(0,3.5,2.6),'Black',drawer,tag='Slot0TraySeat')
 for x in [-1.5,1.5]:
  a.part('3034',(x,5,1.8),'DarkBluishGray',rot=(0,0,90),tag='RailFoundation')
  for y in [3,7]:a.part('2653',(x,y,3),'DarkBluishGray',rot=(0,0,90),role='Neutral',tag='RealGroovedGuideRail')
 a.tile(2,0,5.1,2.2,'Lime',drawer,tag='IntakeGrabFace')
 for i in range(6):
  degree=i*60+90;t=math.radians(degree);x=3.5*math.cos(t);y=3.5*math.sin(t)
  carrier=drawer if i==0 else 'fixed';height=2.6 if i==0 else 3
  if i!=0:
   a.part('4032a',(x,y,1.8),'DarkBluishGray',tag='Slot'+str(i)+'Seat');a.part('3941',(x,y,3),'Black',tag='Slot'+str(i)+'CassetteWell')
  name=a.pivot('Pivot_SlotCrystal'+str(i),(x,y,height),'Z','CommittedSlotMask only; slots4/5 expansion-only',parent=carrier)
  a.part('30385',(x,y,height),'TransNeonGreen',name,role='Crystal',tag='CommitSlot'+str(i)+'Crystal')
  hx=5*math.cos(t);hy=5*math.sin(t);hinge_z=3.4 if i==0 else 4
  if i!=0:a.brick(1,1,hx,hy,1.6,'Black',tag='CassetteLatchPedestal')
  a.part('3937',(hx,hy,hinge_z),'Black',carrier,rot=(0,0,degree-90),tag='ActualSlotHingeBase')
  latch=a.pivot('Pivot_SlotLatch'+str(i),(hx,hy,hinge_z-.5),'X','Native3937/3938 shared hinge centreZ-.5; selected slot only',parent=carrier)
  a.joints[latch]['axisSource']=[math.cos(t-math.pi/2),math.sin(t-math.pi/2),0]
  a.part('3938',(hx,hy,hinge_z),'Black',latch,rot=(0,0,degree-90),role='Tool',tag='HingedCassetteRetainingLeaf')
  a.part('6141',(x,y,1.9),'TransNeonGreen',role='Signal',tag='Slot'+str(i)+'ChargeStatus')
 a.assembly('FixedChargeBus','Four joined outer foundation quadrants and separate charge lamps; crystal restraint never rotates.','Four58846 quadrants share their actual native curvature centre; the fixed6177 cassette plate seats above them. Drawer has a clear corridor between diagonal limbs.')
 for degree in (0,90,180,270):
  t=math.radians(degree+45);a.part('6141',(6*math.cos(t),6*math.sin(t),1.6),'TransNeonGreen',role='Lamp',tag='SeparateChargeStatusLamp')
 a.assembly('CommitDrawer','Forward grooved rails carry the selectedCrystal cassette into its home socket; rear retaining leaf opens before insertion and settles afterwards.','Unscaled3x2LEGO tray and genuine2653 grooved rails. Native hinge datum is shared by3937/3938; no duplicate phantom transfer crystal.')
 for side in [-1,1]:a.tube([(side*8,-2,1),(side*6,-2,1),(side*4,-1,1.4)],'Lime',tag='FixedEnergyConduit')
 a.sockets.update(Socket_Selection=(0,0,0),Socket_Health=(0,0,14),Socket_Crystal=(0,8,1.4),Socket_Charge=(0,0,2.4),Socket_Energy=(8,-2,1),Socket_AudioOperations=(0,0,1.6),Socket_Lamp=(0,6,1.4))
 a.notes+=['ORIGINAL_LEGO_CONSTRUCTION: crystal restraint purpose and Alien landed-shell grammar from canon/T082/T085. No unit/blocked donor geometry imported.','Four structural claws do not determine resource slot count;6 sockets display only existing4 baseline +2 expanded capacity. Fixed hero crystal is a containment display architecture, not additional gameplay stock.','Main claws remain still in operating states. Only selected slot latch, bounded intake drawer and separate charge feedback lamps have causal motion.']
 a.mechanicalScenario={'kind':'crystal-commit','drawerHomeSource':[0,4,1.8],'drawerPickupOffsetStuds':3,'selectedSlot':0,'commitAtSeconds':3,'idle':'Containment fixed; separate charge lamps only when committed capacity is nonzero and operational.','work':'Single selected-slot Commit or Withdraw fixture; no mass opening and no random claw oscillation.','disabled':'Transition progress freezes; the structural claws remain closed.'}

def build(record):
 a=Construction(record);{'mb01_eagle_command_base':eagle,'ore_processing_plant':ore,'resonance_core':resonance}[a.name](a);return a

def all_moulds():
 r=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'];return sorted({p['mould'] for record in r if record['identity']['stableId'] in IDS for p in build(record).parts})
