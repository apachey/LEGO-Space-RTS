"""Individually authored LEGO infrastructure assemblies, stud-grid units.

Real part moulds, no donor unit/blocked manifest import. Coordinates are editable
placements rather than an unstructured proxy mesh. x=right, y=forward, z=up.
"""
import math
from dataclasses import dataclass,field
STUD=.32
BRICKS={(1,1):'3005',(2,1):'3004',(4,1):'3010',(6,1):'3009',(8,1):'3008',(2,2):'3003',(3,2):'3002',(4,2):'3001'}
PLATES={(1,1):'3024',(2,1):'3023b',(2,2):'3022',(3,2):'3021',(4,2):'3020',(4,4):'3031',(6,4):'3032',(8,2):'3034',(8,4):'3035',(8,6):'3036',(10,4):'3030'}
PALETTES={'RockRaiders':{'body':'DarkTurquoise','accent':'Yellow','frame':'DarkBluishGray','trim':'LightBluishGray','glass':'TransLightBlue','lamp':'TransYellow'},'Astronauts':{'body':'White','accent':'Orange','frame':'DarkBluishGray','trim':'LightBluishGray','glass':'TransOrange','lamp':'TransLightBlue'},'Aliens':{'body':'Black','accent':'Lime','frame':'Tan','trim':'DarkBluishGray','glass':'TransNeonGreen','lamp':'TransNeonGreen'},'Martians':{'body':'SandRed','accent':'Purple','frame':'DarkBluishGray','trim':'Tan','glass':'TransLightBlue','lamp':'TransNeonGreen'}}
@dataclass
class Assembly:
    record:dict
    parts:list=field(default_factory=list)
    joints:dict=field(default_factory=dict)
    decals:list=field(default_factory=list)
    sockets:dict=field(default_factory=dict)
    socket_parents:dict=field(default_factory=dict)
    notes:list=field(default_factory=list)
    def __post_init__(self):
        self.id=self.record['identity']['stableId'];self.name=self.id.split('.')[-1];self.faction=self.record['identity']['faction'];self.colors=PALETTES[self.faction]
        mask=self.record['contentBuilding']['footprintMask'];self.w=len(mask[0])*6;self.d=len(mask)*6
        self.colors=dict(self.colors)
        if self.faction=='Martians':
            if self.name in ('aero_tube_hangar','settlement_station','pressure_generator','routing_laboratory','aero_tube_link'):self.colors.update(body='LightBluishGray',frame='Black',trim='DarkBluishGray')
            elif self.name in ('mechanical_workshop','excavation_plant','deflector_arm'):self.colors.update(body='Tan',trim='LightBluishGray',accent='SandRed')
            else:self.colors.update(body='DarkBluishGray',trim='LightBluishGray')
    def color(self,c):return self.colors.get(c,c)
    def part(self,mold,pos,color='body',parent='fixed',rot=(0,0,0),role='Body',importance='Hero',datum=(0,0,0),tag=''):
        self.parts.append({'mould':mold,'position':list(pos),'rotation':list(rot),'colour':self.color(color),'parent':parent,'role':role,'importance':importance,'datum':list(datum),'semantic':tag or mold})
    def brick(self,w,d,x,y,z,c='body',parent='fixed',tag='Frame'):
        k=(w,d);rot=(0,0,0)
        if k not in BRICKS:k=(d,w);rot=(0,0,90)
        assert k in BRICKS,k
        self.part(BRICKS[k],(x,y,z+1.2),c,parent,rot,tag=tag)
    def plate(self,w,d,x,y,z,c='frame',parent='fixed',tag='Foot'):
        k=(w,d);rot=(0,0,0)
        if k not in PLATES:k=(d,w);rot=(0,0,90)
        assert k in PLATES,k
        self.part(PLATES[k],(x,y,z+.4),c,parent,rot,tag=tag)
    def deck(self,w,d,x=0,y=0,z=0,c='frame',parent='fixed'):
        if self.faction=='Aliens' and c=='frame':c='trim'
        # Tile modular 4x4 plates with staggered 2x4 reinforcement strips.
        w=max(4,int(w)//4*4);d=max(4,int(d)//4*4)
        for i in range(w//4):
            for j in range(d//4):self.plate(4,4,x-w/2+2+4*i,y-d/2+2+4*j,z,c,parent,'DeckPlate')
    def column(self,x,y,z,h,c='body',parent='fixed',width=2):
        if parent=='fixed' and z<1.3:self.plate(4,4,x,y,0,'frame',tag='RegisteredFoundation');self.part('3039',(x,y,1.6),c,tag='ButtressFoot')
        for j in range(h):self.brick(width,2,x,y,z+1.2*j,c,parent,'LoadColumn')
        self.plate(4,4,x,y,z+1.2*h,'trim',parent,'ColumnCap')
    def beam(self,x,y,z,length=8,c='frame',parent='fixed',rot=(0,0,0),tag='PinBeam'):
        mold={2:'3700',4:'3701',6:'3894',8:'3702',16:'3703'}[length]
        self.part(mold,(x,y,z),c,parent,rot,role='Neutral',datum=(0,0,-.5),tag=tag)
    def joint(self,name,pos,axis='Y',mode='oscillate',amplitude=12,period=5,parent='fixed'):
        assert name not in self.joints,name
        self.joints[name]={'position':list(pos),'axis':axis,'mode':mode,'amplitude':amplitude,'period':period,'parent':parent}
        return name
    def pin(self,x,y,z,parent='fixed',axis='Y'):
        self.part('32062',(x,y,z),'Black',parent,(90,0,0) if axis=='Y' else (0,90,0) if axis=='X' else (0,0,0),role='Neutral',importance='Support',tag='Axle')
        self.part('3713',(x,y+.65 if axis=='Y' else y,z),'LightBluishGray',parent,(90,0,0) if axis=='Y' else (0,90,0),role='Neutral',importance='Micro',tag='Retainer')
    def round(self,x,y,z,h=3,c='frame',parent='fixed'):
        for j in range(h):self.part('3941',(x,y,z+1.2*(j+1)),c,parent,tag='CylinderChamber')
        self.part('4032a',(x,y,z+1.2*h+.4),'trim',parent,tag='ChamberRim')
    def lamp(self,x,y,z,parent='fixed'):
        self.part('4070',(x,y,z),'frame',parent,role='Neutral',importance='Support',tag='LampMount')
        self.part('6141',(x,y+.62,z-.3),'lamp',parent,(90,0,0),role='Lamp',importance='Support',tag='WorkLamp')
        self.sockets.setdefault('Socket_Lamp',(x,y+.75,z-.3))
    def console(self,x,y,z,parent='fixed'):
        self.part('3039',(x,y,z+1.2),'body',parent,role='Body',tag='ControlConsole')
        self.part('3068b',(x,y-.3,z+1.22),'Black',parent,role='Neutral',importance='Support',tag='ConsoleFace')
        for dx in (-.5,.5):self.part('3070b',(x+dx,y-.3,z+1.3),'accent',parent,role='Signal',importance='Micro',tag='ConsoleKey')
    def rack(self,x,y,z=0,c='body'):
        self.column(x-3,y,z,3,c);self.column(x+3,y,z,3,c)
        for level in (1.2,3.6):self.plate(8,2,x,y,z+level,'trim',tag='ModuleShelf')
        for dx in (-2,0,2):self.part('3960',(x+dx,y,z+1.65),'frame',rot=(90,0,0),role='Tool',importance='Support',tag='StoredModule')
    def foundation(self):
        pass  # Registered foundation belongs under each actual authored module.
    def rail(self,x,y,z,length=16,parent='fixed',c='frame'):
        for i in range(max(1,int(length)//8)):self.beam(x,y-length/2+4+8*i,z,8,c,parent,(0,0,90),'GuideRail')
    def arm(self,prefix,x,y,z,length=8,c='accent',yaw=False):
        self.round(x,y,max(.4,z-2.8),2,'frame')
        shoulder=self.joint(prefix,(x,y,z),'Z' if yaw else 'Y',amplitude=18,period=6)
        self.beam(x,y,z,2,'frame',rot=(0,0,90),tag='ShoulderClevis');self.pin(x,y,z)
        span=length-1;theta=math.radians(10)
        self.beam(x+span/2*math.cos(theta),y,z+span/2*math.sin(theta),length,c,shoulder,(0,-10,0),'ArmUpper')
        ex=x+span*math.cos(theta);ez=z+span*math.sin(theta)
        elbow=self.joint(prefix+'Elbow',(ex,y,ez),'Y',amplitude=15,period=6,parent=shoulder)
        self.pin(ex,y,ez,shoulder)
        self.beam(ex,y,ez-2.5,6,'frame',elbow,(0,90,0),'ArmFore')
        self.part('3937',(ex,y,ez-5),'trim',elbow,role='Tool',tag='ToolHinge')
        self.part('3938',(ex,y,ez-5),'accent',elbow,role='Tool',tag='ToolHingeTop')
        self.part('4589',(ex,y,ez-5.5),'trim',elbow,(180,0,0),role='Tool',tag='ServiceTip')
        return elbow
    def crane(self,x,y,h=12,length=16):
        self.column(x,y,.4,int((h-2)/1.2),'body')
        yaw=self.joint('Pivot_CraneYaw',(x,y,h),'Z',amplitude=22,period=8)
        self.part('61485',(x,y,h-.4),'frame',yaw,role='Neutral',tag='YawBearing')
        boom=self.joint('Pivot_CraneBoom',(x,y,h+1),'Y',amplitude=7,period=8,parent=yaw)
        for yy in (-.65,.65):self.beam(x+length/2-.5,y+yy,h+2,length,'accent',boom,(0,-8,0),'CraneBoom')
        self.pin(x,y,h+1,yaw)
        hook=self.joint('Pivot_CraneHook',(x+length-1,y,h+3),'Z','translate',amplitude=.8,period=8,parent=boom)
        # Real shaft stack hangs from the boom tip; no unattached cargo proxy.
        for k in range(5):self.part('3062b',(x+length-1,y,h+2.4-1.2*k),'Black',hook,role='Tool',tag='HoistSegment')
        self.part('3937',(x+length-1,y,h-3.8),'trim',hook,role='Tool',tag='HoistHook')
    def portal(self,width,depth,height,c='body',rear=0):
        for x in (-width/2,width/2):
            for y in (rear-depth/2,rear+depth/2):
                self.deck(8,8,x,y,0,'frame')
                levels=max(1,int(height//6))
                for k in range(levels):
                    # Stanchion carries studs at its head and a four-stud foot.
                    # Alternate inclination faces keep the open lane unobstructed.
                    self.part('4476',(x,y+2,.4+6*(k+1)),c,tag='InclinedSourceStanchion')
                    if k<levels-1:self.plate(4,4,x,y,.4+6*(k+1),'trim',tag='StanchionTie')
                for k in range(max(0,round((height-6*levels)/1.2))):self.brick(2,2,x,y,.4+6*levels+1.2*k,c,tag='UpperSupport')
                self.plate(4,4,x,y,.4+height,'trim',tag='GantryHeadPlate')
            self.rail(x,rear,height+1.5,length=depth,c='trim')
        for xx in range(-int(width)//2+4,int(width)//2,8):self.beam(xx,rear-depth/2,height+1.5,8,'accent',tag='HeaderTie')
    def shell(self,x,y,z,length=8,height=3,parent='fixed',facing=0,c='body'):
        # Stepped curved LEGO armour: continuous plate backing carries curved caps.
        for j in range(length//2):
            self.brick(2,2,x,y+2*j,z,c,parent,'HullBacking')
            for xx in (-.5,.5):self.part('61678',(x+xx,y+2*j,z+2.4),c,parent,(0,0,facing),tag='CurvedHull')
            self.plate(2,2,x,y+2*j,z+1.2,'accent',parent,'HullSeam')
    def tube(self,x,y,z,length=8,parent='fixed',axis='Y',tag='TubeSpan'):
        # Independently built clear 4x4 corner panels, not blocked3750/7317 assets.
        length=max(1,round(length/7.2))*7.2
        for index in range(round(length/7.2)):
            offset=index*7.2
            pos=(x,y+offset,z) if axis=='Y' else (x+offset,y,z)
            for angle in (0,90,180,270):
                # Rx(quarter) @ Ry(-90) for an X span: composing Euler axes
                # in the opposite order would turn two panels across the bore.
                x_rot={0:(0,-90,0),90:(90,0,-90),180:(0,90,180),270:(-90,0,90)}[angle]
                self.part('6059',pos,'glass',parent,(90,angle,0) if axis=='Y' else x_rot,role='Glass',tag=tag)
        for offset in (0,length):
            xx,yy=(x,y+offset) if axis=='Y' else (x+offset,y)
            self.deck(8,4,xx,yy,.4,c='frame')
            self.column(xx-3,yy,.8,max(1,int((z-2)/1.2)),'trim');self.column(xx+3,yy,.8,max(1,int((z-2)/1.2)),'trim')
            self.beam(xx,yy,z+3.4,8,'accent',tag='TubeCollar');self.beam(xx,yy,z-2.8,8,'frame',tag='TubeCollarLower')
    def socket(self,name,x,y,z):self.sockets[name]=(x,y,z)
    def finish(self):
        # Named ports are at the actual authored consoles, heads and transfer
        # mechanisms. Moving tool ports follow their rigid mechanism hierarchy.
        specific={
          'hq':{'Socket_Interaction':(-14,12,2)},
          'power_station':{'Socket_Interaction':(-5,8,2),'Socket_ExhaustLeft':(-7,-7,10.8),'Socket_ExhaustRight':(7,-7,8.4)},
          'vehicle_service_bay':{'Socket_Interaction':(-15,8,2),'Socket_RepairVfxLeft':(0,-10,7),'Socket_RepairVfxRight':(-5.1,0,3.7)},
          'engineering_workshop':{'Socket_Interaction':(-19,8,2),'Socket_LiftVfx':(0,-10,13)},
          'crystal_vault':{'Socket_TransferVfx':(0,5,2)},
          'crusher_barrier':{'Socket_ImpactVfx':(0,4.5,2),'Socket_Service':(0,-2,2)},
          'cutter_mast':{'Socket_TrackingSignal':(0,3.3,12),'Socket_Service':(0,-2,2)},
          'service_refit_hub':{'Socket_Service':(0,-2,1)},
          'frontier_extraction_station':{'Socket_TransferVfx':(15,-7,4)}
        }
        self.sockets.update(specific.get(self.name,{}))
        moving={
          'vehicle_service_bay':{'Socket_RepairVfxLeft':'Pivot_RepairArmLeft','Socket_RepairVfxRight':'Pivot_RepairArmRightElbow'},
          'engineering_workshop':{'Socket_LiftVfx':'Pivot_LiftRig'},
          'crystal_vault':{'Socket_TransferVfx':'Pivot_TransferHatch'},
          'crusher_barrier':{'Socket_RamContact':'Pivot_CrusherFace','Socket_ImpactVfx':'Pivot_CrusherFace'},
          'cutter_mast':{'Socket_CutterBeam':'Pivot_CutterPitch','Socket_TrackingSignal':'Pivot_CutterPitch'},
          'modular_sentinel_defense':{'Socket_Muzzle':'Pivot_SentinelPitch'},
          'frontier_extraction_station':{'Socket_TransferVfx':'Pivot_HandlingArmElbow'},
          'etx_defense_node':{'Socket_Muzzle':'Pivot_NodePitch'},
          'resonance_core':{'Socket_Charge':'Pivot_ChargeRing'},
          'deflector_arm':{'Socket_DeflectContact':'Pivot_DeflectorPaddle'},
          'aero_guard_tower':{'Socket_MuzzleLeft':'Pivot_AeroTrackerPitch','Socket_MuzzleRight':'Pivot_AeroTrackerPitch','Socket_Detector':'Pivot_SensorDish'}
        }
        self.socket_parents.update(moving.get(self.name,{}))
        # Helpers may meet at a shared plate/cap. Keep a single real placed part
        # there, rather than exporting coincident copies hidden by face merging.
        unique=[];seen=set();removed=0
        for p in self.parts:
            key=(p['mould'],tuple(p['position']),tuple(p['rotation']),tuple(p['datum']),p['parent'])
            if key in seen:removed+=1;continue
            seen.add(key);unique.append(p)
        self.parts=unique
        if removed:self.notes.append(f'{removed} exact coincident helper placements consolidated into single physical parts before export.')
        height=max((p['position'][2] for p in self.parts),default=1)
        self.sockets['Socket_Selection']=(0,0,0);self.sockets['Socket_Health']=(0,0,height+2)
        exit=self.record['contentBuilding'].get('productionExit')
        if exit:
            mask=self.record['contentBuilding']['footprintMask'];width=len(mask[0]);depth=len(mask)
            # Match ConstructionPlacement's integer-centred exit rectangle.
            # This anchor is its near edge, in source +Y (Godot -Z).
            offset=((width-exit['width'])//2+exit['width']/2-width/2)*2/STUD
            self.sockets['Socket_ProductionExit']=(offset,depth/STUD,0)
        # Socket positions use actual authored ports or visible associated mechanism.
        # Audio anchors follow machinery; unspecified shared interaction at front panel.
        for s in self.record['sockets']:
            n=s['name'] if isinstance(s,dict) else s
            if n not in self.sockets:
                if 'Audio' in n:self.sockets[n]=next(iter(self.joints.values()),{'position':[0,-self.d/4,2]})['position']
                elif 'Lamp' in n:self.sockets[n]=self.sockets.get('Socket_Lamp',(0,-self.d/4,2))
                else:raise ValueError('Unauthored interaction port '+self.id+': '+n)
        self.notes.append('Editable stud-grid reconstruction; all hard pieces retain canonical mould dimensions. Final physical clutch tolerances are unverified; no exact official build claim.')
        return self

def build(record):
    a=Assembly(record);n=a.name;w,d=a.w,a.d
    if n!='aero_tube_link':a.foundation()
    if n=='hq':
        a.portal(20,16,9,'frame',rear=-5);a.column(-16,-14,.4,16,'body');a.deck(8,8,-16,-14,19.6,'body')
        for x in (-18,-14):a.lamp(x,-11,22)
        a.console(-16,-14,20);a.crane(7,-12,11,16);a.deck(8,8,-14,12,.4,'body');a.console(-14,12,.8)
        a.socket('Socket_CrewExit',0,d/2,0);a.socket('Socket_OreReceive',-14,16,1);a.socket('Socket_Service',0,3,1);a.socket('Socket_Worksite',0,-20,1)
    elif n=='ore_processing_plant':
        a.deck(12,12,-8,4,.4,'body');a.portal(10,10,10,'frame',rear=-6)
        for x in (-12,-4):
            for y in (0,4,8):a.part('3298',(x,y,4),'accent',rot=(0,0,90 if x<0 else -90),tag='HopperCheek')
        jaw=a.joint('Pivot_Crusher',(-8,0,9),'X',amplitude=8,period=1.4)
        for z in (2,3.2,4.4,5.6,6.8):a.brick(8,1,-8,-1,z,'trim',jaw,'CrusherJaw')
        gate=a.joint('Pivot_IntakeGate',(-8,10,2),'X',amplitude=20,period=7)
        a.plate(8,2,-8,10,2,'accent',gate,'IntakeGate')
        for y in (-3,3):a.rail(9,y,2,16,c='trim')
        conveyor=a.joint('Pivot_Conveyor',(9,2,1.6),'X','spin',amplitude=180,period=2)
        a.part('3941',(9,2,1.6),'Black',conveyor,(90,0,0),role='Rubber',tag='DriveRoller')
        for x in range(2,18,2):a.plate(2,4,x,2,2.2,'Black',tag='BeltSlat')
        a.console(12,-10,1);a.socket('Socket_OreReceive',-8,12,1.6);a.socket('Socket_OreOutput',17,2,2.4);a.socket('Socket_ProcessDust',-8,-1,5)
    elif n=='power_station':
        a.deck(16,12,0,0,.4,'body');a.portal(12,8,5,'frame')
        rotor=a.joint('Pivot_Generator',(0,1,4),'X','spin',amplitude=360,period=3)
        a.part('3648b',(0,1,4),'trim',rotor,(0,90,0),role='Tool',tag='Flywheel')
        for x in (-7,7):
            a.round(x,-7,.4,7 if x<0 else 5,'frame');a.brick(2,2,x,-7,1.6,'accent')
            fan=a.joint('Pivot_CoolingFanLeft' if x<0 else 'Pivot_CoolingFanRight',(x,-7,10 if x<0 else 7.6),'Z','spin',amplitude=300,period=2.5)
            for angle in (0,90):a.part('4873',(x,-7,10 if x<0 else 7.6),'trim',fan,(0,0,angle),role='Tool',tag='FanBlade')
            a.part('3960',(x,-7,10.5 if x<0 else 8.1),'frame',tag='CoolingGuard')
        a.console(-5,8,1);a.lamp(6,8,3);a.socket('Socket_PowerVfx',0,1,4)
    elif n in ('vehicle_service_bay','engineering_workshop'):
        heavy=n=='engineering_workshop';clear=32 if heavy else 24;high=18 if heavy else 12
        a.portal(clear,20,high,'body',rear=-6)
        travel=a.joint('Pivot_HeavyGantry' if heavy else 'Pivot_GantryTravel',(0,-10,high+1),'Y','translate',amplitude=2,period=7)
        for x in range(-clear//2+4,clear//2,8):a.beam(x,-10,high+1,8,'accent',travel,tag='TravelBridge')
        rig=a.joint('Pivot_LiftRig' if heavy else 'Pivot_RepairArmLeft',(0,-10,high),'Z','translate',amplitude=1.2,period=7,parent=travel)
        for x in (-4,4):
            for z in range(4):a.part('3062b',(x,-10,high-1.2*z),'Black',rig,role='Tool',tag='LiftCable')
        a.beam(0,-10,high-5,8,'trim',rig,tag='LiftTraverse')
        a.arm('Pivot_ToolRig' if heavy else 'Pivot_RepairArmRight',-clear/2,0,8,8,'accent')
        a.rack(clear/2+4,-9);a.console(-clear/2-3,8,1);a.lamp(clear/2,5,high+1)
        a.socket('Socket_HeavyAssembly' if heavy else 'Socket_ServiceTarget',0,-4,2);a.socket('Socket_Worksite',0,-d/2,1)
    elif n=='crystal_vault':
        a.deck(12,12,0,0,.4,'body')
        for x in (-5,5):
            for y in (-5,5):a.column(x,y,.8,6,'frame')
        for y in (-5,5):a.beam(0,y,8.4,8,'accent');a.beam(0,y,9.6,8,'frame')
        for x in (-4,-2,0,2,4):a.part('4864b',(x,-4,5.6),'glass',role='Glass',tag='ShieldWindow')
        drawer=a.joint('Pivot_TransferHatch',(0,5,1.6),'Y','translate',amplitude=1.3,period=6);a.deck(8,4,0,5,1.6,'trim',drawer)
        clamp=a.joint('Pivot_ClampSet',(0,0,4),'Z',amplitude=9,period=6)
        for x in (-3,3):a.beam(x,0,4,6,'accent',clamp,(0,0,90),'CassetteClamp')
        for x in (-2,0,2):a.part('4589',(x,0,3.4),'TransNeonGreen',role='Glass',tag='CrystalSample')
        a.console(7,7,1);a.socket('Socket_CrystalReceive',0,8,2);a.socket('Socket_CrystalChamber',0,0,3)
    elif n=='crusher_barrier':
        a.deck(16,4,0,-1,.4,'frame')
        for x in (-6,6):a.brick(2,2,x,0,.8,'body');a.rail(x,1,2.8,8,c='trim')
        face=a.joint('Pivot_CrusherFace',(0,2,2),'Y','translate',amplitude=.65,period=4)
        for x in range(-6,7,2):a.part('3039',(x,3,3.6),'accent',face,(0,0,180),role='Tool',tag='RamBlade')
        for x in (-6,6):
            j=a.joint('Pivot_BraceLeft' if x<0 else 'Pivot_BraceRight',(x,0,2.2),'Y','translate',amplitude=.3,period=4)
            a.part('3706',(x,1,2.2),'trim',j,(90,0,0),role='Tool',tag='HydraulicRod')
            a.part('3941',(x,-1,2.2),'body',rot=(90,0,0),role='Tool',tag='CylinderSleeve')
        a.socket('Socket_RamContact',0,4.5,2);a.console(0,-2,1)
    elif n=='cutter_mast':
        a.column(0,0,.4,8,'body');a.part('61485',(0,0,10.4),'frame',tag='SlipRingBearing')
        yaw=a.joint('Pivot_CutterYaw',(0,0,10.5),'Z',amplitude=35,period=7)
        for x in (-2,2):a.beam(x,0,11.6,4,'accent',yaw,(0,90,0),'PitchFork')
        pitch=a.joint('Pivot_CutterPitch',(0,0,12),'X',amplitude=15,period=7,parent=yaw)
        a.brick(4,2,0,1,11.4,'body',pitch,'CutterHousing');a.part('3960',(0,3,12),'trim',pitch,(90,0,0),role='Tool',tag='CutterFace')
        a.part('6141',(0,3.3,12),'lamp',pitch,(90,0,0),role='Signal',tag='CutterAperture');a.lamp(-2,1,6);a.socket('Socket_CutterBeam',0,3.4,12)
    elif n=='mb01_eagle_command_base':
        a.portal(24,16,15,'White',rear=-8)
        for x in (-12,12):
            for z in (2.8,7.6,12.4):a.brick(4,2,x,-8,z,'Orange')
        a.deck(28,8,0,-16,16,'White');a.console(2,-16,16.4)
        array=a.joint('Pivot_CommandArray',(-6,-16,19),'Z',amplitude=35,period=10);a.part('3960',(-6,-16,19),'trim',array,(55,0,0),role='Tool',tag='CommandDish')
        a.arm('Pivot_TransferArm',16,1,7,8,'Orange');a.round(16,-8,.4,4,'White');a.deck(12,8,-12,13,.4,'White');a.lamp(-12,0,17)
        a.socket('Socket_ResourceReceive',17,12,1);a.socket('Socket_Command',2,-16,17)
    elif n=='field_systems_garage':
        a.portal(30,16,8,'LightBluishGray',rear=-5)
        for x in (-13,13):a.brick(4,2,x,-5,2.8,'Blue');a.brick(4,2,x,-5,7.6,'Blue')
        a.arm('Pivot_FieldArmLeft',-15,3,8,8,'Blue');a.arm('Pivot_FieldArmRight',14,-4,7,6,'LightBluishGray')
        a.rack(-17,-13,c='Blue');a.rack(17,-11,c='LightBluishGray');a.console(-17,12,1);a.lamp(13,3,9);a.socket('Socket_Service',0,-2,1)
    elif n=='mission_vehicle_bay':
        a.portal(36,20,14,'White',rear=-8)
        for x in (-17,17):a.rail(x,-3,1.8,24,c='Orange')
        lift=a.joint('Pivot_AssemblyLift',(0,-17,14),'Z','translate',amplitude=1.2,period=6)
        for xx in (-8,0,8):a.beam(xx,-17,14,8,'Orange',lift,tag='LiftHeader')
        for x in (-6,6):a.beam(x,-17,9,8,'trim',lift,(0,90,0),'LiftStrut')
        a.arm('Pivot_ModuleArm',-18,1,8,8,'Orange');a.rack(18,-10,c='White');a.console(18,12,1);a.lamp(-17,2,16);a.socket('Socket_ModuleStage',18,-10,3)
    elif n=='flight_operations_pad':
        a.deck(44,32,0,0,.4,'White')
        for x in (-19,19):
            for y in range(-12,13,4):a.plate(2,4,x,y,.8,'Orange',tag='DeckEdge')
            a.arm('Pivot_ServiceArmLeft' if x<0 else 'Pivot_ServiceArmRight',x,-3,3,6,'White')
        for y in range(-12,13,4):a.part('3068b',(0,y,.83),'Orange',importance='Support',tag='LaunchStripe')
        a.column(-18,-14,.8,5,'White');beacon=a.joint('Pivot_Beacon',(-18,-14,7.6),'Z','spin',amplitude=180,period=8)
        a.part('3960',(-18,-14,7.6),'Orange',beacon,role='Lamp',tag='FlightBeacon');a.console(21,-13,1);a.socket('Socket_Landing',0,0,1);a.socket('Socket_Service',-19,-3,3)
    elif n=='service_refit_hub':
        for x in (-12,12):a.deck(8,24,x,0,.4,'White')
        a.deck(24,8,0,-12,.4,'White');a.rack(0,-15,c='Orange')
        jig=a.joint('Pivot_RefitTable',(0,0,1.2),'Z',amplitude=18,period=8);a.deck(12,12,0,0,1.2,'trim',jig)
        a.arm('Pivot_RefitArmLeft',-14,0,8,8,'Blue');a.arm('Pivot_RefitArmRight',14,-5,9,8,'Orange')
        a.console(-15,13,1);a.lamp(15,6,4);a.socket('Socket_Refit',0,0,2);a.socket('Socket_ModuleStage',0,-15,4)
    elif n=='solar_energy_array':
        a.deck(28,16,0,0,.4,'LightBluishGray')
        for row,y in enumerate((-5,5)):
            j=a.joint('Pivot_PanelLeft' if row==0 else 'Pivot_PanelRight',(0,y,3),'X',amplitude=5,period=16)
            for x in (-8,0,8):
                for dx in (-3,3):a.column(x+dx,y,.8,1,'frame')
                a.plate(8,6,x,y,3,'Blue',j,'SolarPanelBacking')
                for xx in range(-3,4,2):
                    for yy in (-2,0,2):a.part('3068b',(x+xx,y+yy,3.43),'DarkBlue',j,role='Body',importance='Support',tag='PhotovoltaicCell')
                a.part('3937',(x,y,3),'frame',role='Neutral',tag='SolarHingeBase');a.part('3938',(x,y,3),'trim',j,role='Neutral',tag='SolarHingeTop')
        a.console(14,0,1);a.socket('Socket_Energy',14,0,1);a.socket('Socket_PanelLeft',0,-5,3);a.socket('Socket_PanelRight',0,5,3)
    elif n=='frontier_extraction_station':
        a.deck(8,24,-7,0,.4,'White');a.rail(-11,0,1.8,24,c='Orange');a.rail(-3,0,1.8,24,c='Orange')
        a.deck(8,8,-7,-10,5.2,'White');a.column(-10,-12,.8,4,'White');a.column(-4,-12,.8,4,'White');a.console(-7,-10,5.6)
        a.arm('Pivot_HandlingArm',8,-7,9,8,'Orange');a.deck(8,8,-7,9,1.6,'White')
        gate=a.joint('Pivot_ReceiverGate',(-7,10,2),'X',amplitude=22,period=6);a.plate(8,2,-7,10,2,'Orange',gate,'ReceivingLip')
        pump=a.joint('Pivot_BellowsPump',(8,4,3),'Z','translate',amplitude=.25,period=3)
        for z in (1.6,2.8,4):a.part('3960',(8,4,z),'Black',pump,role='Tool',tag='BellowsDisc')
        for yy in (-2,8):a.round(13,yy,.4,3,'White');a.part('3960',(13,yy,4.4),'Orange',tag='SealedContainer')
        a.lamp(-7,-9,8);a.socket('Socket_ResourceReceive',-7,13,2);a.socket('Socket_ResourceOutput',13,8,2)
    elif n=='modular_sentinel_defense':
        a.column(0,0,.4,3,'White');yaw=a.joint('Pivot_SentinelYaw',(0,0,4.4),'Z',amplitude=35,period=8)
        a.part('61485',(0,0,4),'frame',yaw,role='Neutral',tag='HeadBearing')
        pitch=a.joint('Pivot_SentinelPitch',(0,0,5.2),'X',amplitude=12,period=8,parent=yaw)
        for x in (-2,2):
            a.brick(2,2,x,1,4.6,'White',pitch,'GroundHousing');a.part('3941',(x,3,5.4),'Orange',pitch,(90,0,0),role='Tool',tag='GroundEmitter')
        a.socket('Socket_Muzzle',-2,4,5.4);a.socket('Socket_Module',0,0,4.4);a.socket('Socket_Sensor',0,0,6)
        a.notes.append('Ground Interdiction candidate. Air Interception head built as separate mutually exclusive presentation configuration.')
    elif n=='etx_command_core':
        a.deck(24,20,0,-4,.4,'frame')
        for x,y,rot in [(-14,-8,0),(14,-8,180),(0,-16,90)]:
            a.column(x,y,.8,2,'frame');j=a.joint('Pivot_Hull'+str(len(a.joints)),(x,y,3.2),'X',amplitude=5,period=10);a.shell(x,y,2.4,10,parent=j,facing=rot)
        a.column(0,-8,.8,7,'frame');a.shell(-1,-10,7,6);a.part('2418a',(0,-8,11),'glass',role='Glass',tag='CommandCanopy')
        hatch=a.joint('Pivot_ServitorGate',(0,7,2),'X',amplitude=20,period=7);a.plate(8,4,0,7,2,'body',hatch,'FrontValve')
        a.console(-11,8,1);a.socket('Socket_Command',0,-8,10);a.socket('Socket_ResourceReceive',-12,10,1)
    elif n=='resonance_core':
        a.deck(12,12,0,0,.4,'frame');a.round(0,0,.8,2,'body')
        for angle in (0,120,240):
            x,y=6*math.cos(math.radians(angle)),6*math.sin(math.radians(angle));a.column(x,y,.8,4,'frame')
            a.part('61678',(x,y,7),'Black',rot=(0,0,angle),tag='ContainmentClaw')
        ring=a.joint('Pivot_ChargeRing',(0,0,4.6),'Z',amplitude=22,period=9)
        for x in (-3,3):a.shell(x,-2,3.6,6,parent=ring)
        drawer=a.joint('Pivot_CrystalDrawer',(0,4,1.6),'Y','translate',amplitude=.8,period=7);a.plate(8,4,0,4,1.6,'trim',drawer,'CrystalTray')
        for x in (-2,0,2):
            for y in (-1,1):a.part('4589',(x,y,3.7),'glass',role='Glass',tag='SixSlotCassette');a.part('4032a',(x,y,2.9),'Lime',role='Signal',tag='SlotLock')
        a.socket('Socket_Crystal',0,7,2);a.socket('Socket_Charge',0,0,6);a.socket('Socket_Energy',0,-5,1)
    elif n=='etx_fabricator':
        for x in (-10,10):a.deck(8,20,x,-2,.4,'frame');a.shell(x,-10,1.2,16)
        a.deck(20,8,0,-12,.4,'body')
        a.arm('Pivot_FeedArmLeft',-11,-4,7,8,'Lime');a.arm('Pivot_FeedArmRight',11,-8,8,6,'Black')
        a.console(-12,11,1);a.socket('Socket_Assembly',0,-2,1);a.socket('Socket_ResourceReceive',0,-15,1)
    elif n=='reconfiguration_dock':
        for x in (-16,16):
            a.deck(8,20,x,-4,.4,'frame');a.column(x,-8,.8,10,'frame')
            j=a.joint('Pivot_DockShellLeft' if x<0 else 'Pivot_DockShellRight',(x,-8,2),'Y',amplitude=7,period=8)
            for z in (1.2,4.8,8.4,12):a.shell(x,-10,z,8,parent=j)
            a.beam(x+(-2 if x<0 else 2),-8,9,16,'trim',rot=(0,90,0),tag='CradleGuide')
        cradle=a.joint('Pivot_Cradle',(0,-8,7),'Z','translate',amplitude=1,period=8)
        for xx in (-8,0,8):a.beam(xx,-8,7,8,'frame',cradle,tag='SuspensionTraverse')
        a.arm('Pivot_TransformArm',-16,2,10,8,'Lime');a.console(18,11,1);a.socket('Socket_Cradle',0,-8,7);a.socket('Socket_Service',0,2,1)
    elif n=='power_coupler':
        a.deck(16,12,0,0,.4,'frame');a.column(0,0,.8,3,'frame')
        for x in (-5,5):
            a.column(x,0,.8,2,'frame');j=a.joint('Pivot_CouplerLeft' if x<0 else 'Pivot_CouplerRight',(x,0,3.2),'Y',amplitude=7,period=10)
            a.shell(x,-3,3.2,8,parent=j);a.beam(x,0,6,6,'Black',j,(0,90,0),'VaneSpine')
        a.round(0,0,1.6,3,'Lime');a.part('6141',(0,0,5.7),'lamp',role='Signal',tag='CouplingSignal')
        a.socket('Socket_Energy',0,0,2);a.socket('Socket_CouplerLeft',-5,0,3.2);a.socket('Socket_CouplerRight',5,0,3.2)
    elif n=='etx_defense_node':
        a.column(0,0,.4,3,'Black');yaw=a.joint('Pivot_NodeYaw',(0,0,4.4),'Z',amplitude=30,period=8)
        a.part('61485',(0,0,4),'frame',yaw,role='Neutral',tag='CommonHeadMount')
        pitch=a.joint('Pivot_NodePitch',(0,0,5),'X',amplitude=8,period=8,parent=yaw)
        for angle in (0,120,240):
            x,y=3*math.cos(math.radians(angle)),3*math.sin(math.radians(angle))
            a.part('30565',(x,y,5.4),'Black',pitch,(0,0,angle),tag='BrokenRingSegment')
            a.part('6091',(x,y,6.6),'Black',pitch,(0,0,angle),tag='CrownArmour')
            a.part('6141',(x,y+1,5.8),'glass',pitch,(90,0,angle),role='Tool',tag='GroundPulseAperture')
        a.socket('Socket_Muzzle',0,4,5.8);a.socket('Socket_Sensor',0,0,6.8);a.socket('Socket_Surge',0,0,4)
        a.notes.append('Ground Pulse shown by default; separate Air Lance configuration shares this planted foundation.')
    elif n=='aero_tube_hangar':
        a.portal(28,22,12,'body',rear=-6);a.tube(-5,-16,5,28)
        a.deck(20,16,14,2,13.6,'accent');a.column(20,-8,.8,13,'Tan');a.column(20,9,.8,11,'Tan');a.console(18,-6,16.4)
        a.crane(-18,-14,17,16);a.round(-17,8,.4,5,'Black');a.part('3960',(-17,8,7),'Purple',tag='PressureChamber')
        for x,y in [(-20,0),(16,-15)]:a.tube(x,y,5,8,axis='X')
        gate=a.joint('Pivot_TubeGate',(-5,12.8,5),'Z','translate',amplitude=.6,period=6);a.beam(-5,12.8,7,8,'accent',gate,tag='ThroatGate')
        a.lamp(20,-8,18);a.socket('Socket_TubeExit',-5,12.8,5);a.socket('Socket_ResourceReceive',-17,12,1);a.socket('Socket_ProductionExit',0,d/2,0)
        for i in range(1,7):a.socket('Socket_Link%02d'%i,-20 if i%2 else 23.2,0 if i%2 else -15,5)
    elif n=='settlement_station':
        a.portal(24,16,8,'Tan',rear=-4);a.deck(28,20,0,-4,9.6,'body');a.tube(0,-15,4.4,24)
        a.console(-7,-6,10);a.part('2418a',(-7,-6,14),'Purple',tag='ControlCanopy');a.deck(8,8,-15,10,.4,'body')
        drum=a.joint('Pivot_JunctionVane',(0,-1,7),'Z',amplitude=40,period=8);a.part('3960',(0,-1,7),'Purple',drum,role='Tool',tag='JunctionVane')
        gate=a.joint('Pivot_WorkerGate',(-6,13,2),'X',amplitude=20,period=8);a.plate(4,2,-6,13,2,'Tan',gate,'WorkerGate')
        a.socket('Socket_TubeExit',0,6.6,4.4);a.socket('Socket_ResourceReceive',-15,13,1)
        for i in range(1,5):a.socket('Socket_Link%02d'%i,-12 if i%2 else 12,-6 if i<3 else 6,4.4)
    elif n=='mechanical_workshop':
        a.portal(34,18,11,'Tan',rear=-6);a.rack(-17,-10,c='body');a.rack(17,-11,c='body')
        a.arm('Pivot_WorkshopArmLeft',-15,2,10,8,'Purple');a.arm('Pivot_WorkshopArmRight',15,-5,12,8,'body')
        a.column(8,-14,.8,12,'Tan');lift=a.joint('Pivot_WorkshopCrane',(8,-14,16),'Z','translate',amplitude=.8,period=7)
        a.beam(0,-14,16,16,'Purple',lift,tag='RearCrane');a.console(-16,10,1);a.lamp(14,3,13);a.socket('Socket_ModuleStage',-17,-10,4);a.socket('Socket_Service',0,-2,1)
    elif n=='pressure_generator':
        a.deck(16,16,0,0,.4,'Tan')
        for z in (1.6,4,6.4):
            for x in (-2,0,2):a.round(x,0,z,1,'Black')
            a.deck(8,4,0,0,z+1.2,'Black')
        for x in (-5,5):a.column(x,0,.8,7,'Tan')
        crank=a.joint('Pivot_PumpCrank',(0,5,3),'Y','spin',amplitude=360,period=3)
        a.part('3648b',(0,5,3),'Purple',crank,(90,0,0),role='Tool',tag='CrankWheel')
        piston=a.joint('Pivot_Piston',(4,5,3),'X','translate',amplitude=.4,period=3);a.beam(4,5,3,4,'trim',piston,tag='PistonRod')
        valve=a.joint('Pivot_Valve',(5,0,7),'Y',amplitude=18,period=6);a.part('4593',(5,0,7),'Purple',valve,role='Tool',tag='ValveLever')
        a.tube(-4,-6,3.2,8,axis='X');a.socket('Socket_TubePressure',4,-6,3.2);a.socket('Socket_Energy',5,0,1)
    elif n=='routing_laboratory':
        a.portal(16,12,8,'Tan',rear=-8);a.deck(20,16,6,-8,9.6,'body');a.console(7,-8,10)
        a.deck(12,12,-10,5,.4,'frame');drum=a.joint('Pivot_RouteDrum',(-10,5,3),'Z',amplitude=60,period=8)
        a.part('3960',(-10,5,3),'Purple',drum,role='Tool',tag='RouteDrum');a.beam(-10,5,3.5,4,'Tan',drum,tag='RoutePointer')
        for x in (-12,0,12):a.tube(x,10,3.2,4)
        a.lamp(12,-3,11);a.socket('Socket_Research',7,-8,10);a.socket('Socket_RouteSwitch',-10,5,3);a.socket('Socket_Network',0,14,3.2)
        a.notes.append('Three local demonstration throats; not additional SimCore Station endpoints.')
    elif n=='excavation_plant':
        a.deck(20,12,0,-7,.4,'body');a.portal(12,8,10,'Tan',rear=-8);a.crane(-12,-9,11,16)
        for x in (-6,6):
            for y in (-12,-8,-4):a.part('3298',(x,y,10),'Purple',rot=(0,0,90 if x<0 else -90),role='Tool',tag='HopperWall')
        gate=a.joint('Pivot_HopperGate',(0,-3,5),'X',amplitude=20,period=6);a.plate(8,2,0,-3,5,'Tan',gate,'HopperOutlet')
        a.deck(12,8,10,10,.4,'Tan');a.tube(10,2,3.2,8);sled=a.joint('Pivot_OutputSled',(10,7,3.2),'Y','translate',amplitude=1,period=6)
        a.plate(4,2,10,7,3.2,'Purple',sled,'Sled');a.console(-13,12,1);a.socket('Socket_ResourceReceive',-12,12,1);a.socket('Socket_ResourceOutput',10,14,3.2);a.socket('Socket_TubeTransfer',10,10,3.2)
    elif n=='deflector_arm':
        a.deck(12,12,0,0,.4,'Tan');a.column(-2,-2,.8,4,'body')
        upper=a.arm('Pivot_DeflectorShoulder',-2,-2,6,8,'Purple',yaw=True)
        paddle=a.joint('Pivot_DeflectorPaddle',(5,-2,2),'X',amplitude=8,period=6,parent=upper)
        for x in (3,5,7):a.brick(2,2,x,-2,.8,'Tan',paddle,'PushPaddle');a.part('3039',(x,-1,3.2),'Purple',paddle,role='Tool',tag='PaddleCap')
        a.round(-5,-5,.8,2,'frame');a.socket('Socket_DeflectContact',5,0,2);a.socket('Socket_Stability',0,0,0);a.socket('Socket_Energy',-5,-5,1)
    elif n=='aero_guard_tower':
        for x in (-2,2):a.column(x,0,.4,9,'Tan')
        a.beam(0,0,12,8,'Purple');yaw=a.joint('Pivot_AeroTrackerYaw',(0,0,12),'Z',amplitude=35,period=8)
        pitch=a.joint('Pivot_AeroTrackerPitch',(0,0,13),'X',amplitude=15,period=8,parent=yaw)
        for x in (-2,2):a.beam(x,1,13,6,'SandRed',pitch,(0,0,90),'TrackerArm');a.part('3941',(x,4,13),'Purple',pitch,(90,0,0),role='Tool',tag='TrackerEmitter')
        dish=a.joint('Pivot_SensorDish',(-3,0,8),'Z',amplitude=35,period=10);a.part('3960',(-3,0,8),'Tan',dish,(65,0,0),role='Tool',tag='OffsetSensor')
        a.socket('Socket_MuzzleLeft',-2,5,13);a.socket('Socket_MuzzleRight',2,5,13);a.socket('Socket_Detector',-3,0,8);a.socket('Socket_Network',0,-3,1)
    elif n=='aero_tube_link':
        a.tube(0,-14.4,4,28.8)
        for x,y,nm in [(0,-14.4,'Pivot_CouplerStart'),(0,14.4,'Pivot_CouplerEnd')]:
            j=a.joint(nm,(x,y,4),'Y',amplitude=7,period=8);a.beam(x,y,6,8,'Purple',j,tag='CollarClamp')
        sled=a.joint('Pivot_SledGuide',(0,0,4),'Y','translate',amplitude=6,period=8);a.plate(4,2,0,0,3.4,'SandRed',sled,'PassengerSled')
        a.socket('Socket_LinkStart',0,-14.4,4);a.socket('Socket_LinkEnd',0,14.4,4);a.socket('Socket_TubePath',0,0,4);a.socket('Socket_DamageVfx',0,0,4)
        a.notes.append('Isolated straight 28.8-stud route fixture with collars registered to actual tube ends. Definition mask 1x1 is preserved and does not determine route length; no new route solver.')
    else:raise ValueError('Unauthored infrastructure '+n)
    enrich(a)
    if record.get("_variant")=="air":air_head(a)
    source_character(a)
    markings(a)
    return a.finish()

# Completion pass: fitted operator/service spaces, housings and connected load paths.
# These are individually selected modules, not a uniform reskinned building shell.
def casing(a,x,y,z,w=8,d=6,h=3,c='body',open_front=False):
    a.deck(w,d,x,y,z,'frame')
    for k in range(h):
        for xx in range(-w//2+2,w//2,4):
            a.brick(4,2,x+xx,y-d/2+1,z+.4+1.2*k,c,tag='MachineRearWall')
            if not open_front:a.brick(4,2,x+xx,y+d/2-1,z+.4+1.2*k,c,tag='MachineFrontWall')
        for yy in range(-d//2+3,d//2-1,2):
            for sign in (-1,1):a.brick(2,2,x+sign*(w/2-1),y+yy,z+.4+1.2*k,c,tag='MachineSideWall')
    for xx in range(-w//2+2,w//2,4):
        a.plate(4,2,x+xx,y-d/2+1,z+.4+1.2*h,'accent',tag='HousingTrim')
    for sign in (-1,1):
        a.part('2412b',(x+sign*(w/2-1),y,z+.4+1.2*h+.02),'trim',role='Neutral',importance='Support',tag='CoolingGrille')

def cab(a,x,y,z,c='body',glass='glass'):
    a.deck(8,8,x,y,z,c)
    for dx in (-3,3):
        for dy in (-3,3):a.brick(1,1,x+dx,y+dy,z+.4,c,tag='CabCorner');a.brick(1,1,x+dx,y+dy,z+1.6,c,tag='CabCorner')
    for sign in (-1,1):
        for offset in (-1,1):
            a.part('4864b',(x+offset,y+sign*3,z+2.8),glass,role='Glass',tag='CabWindow')
            a.part('4864b',(x+sign*3,y+offset,z+2.8),glass,rot=(0,0,90),role='Glass',tag='CabWindow')
    a.deck(8,8,x,y,z+2.8,c)
    a.part('3957a',(x-2,y-2,z+3.2),'frame',role='Neutral',importance='Support',tag='RadioAntenna')
    a.console(x,y,z+.4)

def walkway(a,x,y,z,length=16,width=4,c='frame'):
    a.deck(width,length,x,y,z,c)
    for yy in range(-length//2+2,length//2,4):
        for sign in (-1,1):
            a.part('3062b',(x+sign*width/2,y+yy,z+1.6),'trim',role='Neutral',importance='Support',tag='SafetyPost')
            a.part('4873',(x+sign*width/2,y+yy,z+2.2),'trim',rot=(0,0,90),role='Neutral',importance='Support',tag='SafetyRail')

def stairs(a,x,y,z=0,steps=5,c='frame'):
    # Compact access ladder with real 1x1 round posts, horizontal 1x6 bar rungs,
    # and visible upper clips; individual hard pieces are never stretched.
    target={'hq':9.6,'vehicle_service_bay':13.2,'engineering_workshop':19.2,'mb01_eagle_command_base':16,'aero_tube_hangar':13,'settlement_station':10,'mechanical_workshop':12,'routing_laboratory':10}.get(a.name,steps*1.2)
    for k in range(math.ceil(target/1.2)):
        for sign in (-1,1):a.part('3062b',(x+sign*2,y,z+1.2*(k+1)),c,role='Neutral',importance='Support',tag='LadderUpright')
        a.part('4873',(x,y,z+1.2*k+.6),'trim',role='Neutral',importance='Support',tag='LadderRung')
    for sign in (-1,1):a.part('6019',(x+sign*2,y,z+target),'trim',role='Neutral',importance='Support',tag='LadderUpperClip')
    a.plate(8,4,x,y,z,'frame',tag='LadderFoot')

def hose(a,points,c='Black'):
    # Original connected ball/socket conduit assembled from moulded round elements.
    # No blocked source flexible geometry and no invented canonical hose claim.
    for start,end in zip(points,points[1:]):
        delta=[end[i]-start[i] for i in range(3)];length=math.sqrt(sum(v*v for v in delta));steps=max(1,math.ceil(length/.9))
        for k in range(steps):
            t=(k+.5)/steps;pos=tuple(start[i]+delta[i]*t for i in range(3));angle=math.degrees(math.atan2(delta[1],delta[0]));tilt=math.degrees(math.atan2(math.hypot(delta[0],delta[1]),delta[2]))
            a.part('3062b',pos,c,rot=(0,tilt,angle),role='Neutral',importance='Support',datum=(0,0,-.6),tag='ArticulatedConduit')

def claw(a,x,y,z,parent):
    for sign in (-1,1):
        a.part('3937',(x+sign,y,z),'frame',parent,rot=(0,0,90 if sign<0 else -90),role='Tool',tag='GrabHingeBase')
        a.part('3938',(x+sign,y,z),'accent',parent,rot=(0,0,90 if sign<0 else -90),role='Tool',tag='GrabHingeTop')
        a.part('3040b',(x+sign,y,z-1.2),'trim',parent,(180,0,90 if sign<0 else -90),role='Tool',tag='ClawJaw')

def enrich(a):
    n=a.name;w,d=a.w,a.d
    if n=='hq':
        a.parts=[p for p in a.parts if not (abs(p['position'][0]+16)<4.1 and abs(p['position'][1]+14)<4.1 and p['position'][2]>17.9)]
        # 4990 skyline: open mine gantry, enclosed command cab, working crane,
        # connected elevated galleries and a distinct receiving workstation.
        a.deck(28,20,0,-5,.0,'frame');a.deck(12,12,-16,-14,0,'frame');a.deck(8,8,7,-12,0,'frame')
        for x in (-19,-13):
            for y in (-17,-11):a.column(x,y,.4,15,'body')
        cab(a,-16,-14,18.4);a.deck(8,8,7,-12,8,'body')
        walkway(a,-10,-6,9.6,20);walkway(a,10,-6,9.6,20);stairs(a,-10,7,steps=7)
        a.deck(20,8,-4,-17,9.6,'frame');a.column(-4,-17,.4,8,'body')
        casing(a,-14,12,.4,8,8,3,'body',True);a.part('3298',(-14,16,2.8),'Yellow',role='Tool',tag='ReceiverRamp')
        casing(a,7,-14,.4,8,8,4,'body');claw(a,22,-12,7,'Pivot_CraneHook')
        hose(a,[(-13,12,4),(-10,7,4),(-10,0,9),(-10,-4,10)])
        a.lamp(-19,-10,23);a.lamp(-13,-10,23)
    elif n=='ore_processing_plant':
        a.deck(28,20,0,0,0,'frame');casing(a,-8,-6,.4,12,12,5,'body',True)
        for x in (-13,-3):
            for y in (2,6,10):a.brick(2,2,x,y,.4,'frame');a.brick(2,2,x,y,1.6,'frame')
        for x in (-13,-3):a.rail(x,5,4,16,c='accent')
        # Fixed jaw and eccentric cheek guards surround the moving jaw.
        for z in (1.6,2.8,4,5.2):a.brick(8,1,-8,-4,z,'frame',tag='FixedCrusherJaw')
        for x in (-14,-2):a.round(x,-5,.4,3,'trim');a.part('3960',(x,-4,4),'frame',rot=(90,0,0),role='Tool',tag='EccentricGuard')
        a.deck(16,8,9,2,.4,'body')
        for y in (-1,5):a.rail(9,y,1.8,16,c='accent')
        a.lamp(-2,-6,8);hose(a,[(-14,-5,4),(-16,-4,3),(-16,3,3),(-13,4,4)])
    elif n=='power_station':
        casing(a,0,1,.4,12,10,3,'body',True)
        for x in (-7,7):
            casing(a,x,-7,.4,6,6,4,'frame');a.part('3960',(x,-7,7.1),'accent',tag='CoolingCowl')
            hose(a,[(x,0,4),(x,-3,4),(x,-5,5)])
        for x in (-4,0,4):a.part('2412b',(x,1,5),'trim',role='Neutral',tag='GeneratorVent')
        a.part('3960',(0,5,3.4),'Black',rot=(90,0,0),role='Tool',tag='FlywheelGuard')
        a.beam(0,4,3.4,8,'trim',tag='GeneratorShaftMount');a.beam(1,4,4.6,4,'accent','Pivot_Generator',tag='CrankLink')
        a.deck(8,4,-5,8,.4,'body')
    elif n in ('vehicle_service_bay','engineering_workshop'):
        heavy=n=='engineering_workshop';clear=32 if heavy else 24;high=18 if heavy else 12
        for x in (-clear/2,clear/2):
            a.deck(8,28,x,-5,0,'frame');walkway(a,x,-6,high+1.2,24,4,'body')
            for y in (-16,4):casing(a,x,y,.4,4,4,3,'body');a.part('2449',(x,y,5.2),'accent',tag='GantryButtress')
        a.deck(clear+8,8,0,-16,0,'frame');stairs(a,-clear/2,7,steps=6)
        casing(a,clear/2+4,8,.4,8,8,4,'body');a.rack(-clear/2-4,-10,c='body');a.lamp(-clear/2,-15,high+4)
        hose(a,[(-clear/2,2,8),(-clear/2-2,2,10),(-clear/2-2,-10,high+2),(-clear/2,-10,high+2)])
        if heavy:
            for xx in (-8,8):a.part('3648b',(xx,-18,3),'trim',rot=(90,0,0),role='Tool',tag='StoredDrillGear')
        else:claw(a,0,-10,high-5,'Pivot_RepairArmLeft')
    elif n=='crystal_vault':
        casing(a,0,0,.4,16,12,2,'body',True)
        for x in (-7,7):
            for y in (-5,5):a.part('2449',(x,y,4),'accent',tag='BlastButtress')
        walkway(a,8,0,3.2,12,4,'frame');a.deck(12,4,0,-5,8.8,'body');a.deck(8,8,0,8,.4,'frame')
        hose(a,[(7,7,2),(7,4,3),(5,4,5),(5,0,5)])
    elif n=='crusher_barrier':
        a.deck(16,4,0,-1,0,'frame');casing(a,0,-1,.4,12,4,2,'body')
        for x in (-6,-2,2,6):a.part('2412b',(x,-2,3.6),'accent',role='Accent',tag='HazardPanel')
        for x in (-8,8):a.part('3039',(x,-1,2.8),'frame',rot=(0,0,90 if x<0 else -90),tag='SideBrace')
        hose(a,[(-6,-2,2),(-4,-2,3),(4,-2,3),(6,-2,2)])
    elif n=='cutter_mast':
        a.deck(8,8,0,0,0,'frame');casing(a,0,-2,.4,8,4,2,'body')
        for x in (-2,2):a.beam(x,-1,6,8,'frame',rot=(0,90,0),tag='MastReinforcement');a.part('2449',(x,0,3.6),'accent',tag='MastFoot')
        hose(a,[(-2,-2,2),(-3,-2,4),(-3,-2,8),(-1,-1,10)])
        a.pin(0,0,12,axis='X');a.lamp(3,-2,4)
    elif n=='mb01_eagle_command_base':
        a.deck(32,24,0,-8,0,'frame');a.deck(12,16,17,2,0,'White');a.deck(12,12,-12,13,0,'frame')
        for x in (-12,12):
            for y in (-16,0):casing(a,x,y,.4,4,4,3,'White');a.part('2449',(x,y,5.2),'Orange',tag='EagleStrutFoot')
            walkway(a,x,-8,15.6,16,4,'White')
        cab(a,0,-16,16.4,'White','TransOrange');casing(a,17,-8,.4,8,8,3,'White')
        hose(a,[(17,-8,4),(19,-4,6),(19,4,6),(17,8,3)],'Orange');stairs(a,-12,4,steps=6)
        a.round(17,6,.4,3,'Orange');a.part('3960',(17,6,4.4),'White',role='Tool',tag='TransferPumpCowl')
    elif n in ('field_systems_garage','mission_vehicle_bay','service_refit_hub'):
        field=n=='field_systems_garage';refit=n=='service_refit_hub';clear=30 if field else 36 if not refit else 24;high=8 if field else 14 if not refit else 5
        c='LightBluishGray' if field else 'White';accent='Blue' if field else 'Orange'
        for x in (-clear/2,clear/2):a.deck(8,28,x,-3,0,c);casing(a,x,-12,.4,8,8,3,c);a.part('2449',(x,-12,5.2),accent,tag='AssemblyBrace')
        a.deck(clear+8,8,0,-14,0,c)
        if not refit:
            for x in (-clear/2,clear/2):walkway(a,x,-5,high+1.2,16,4,c)
        casing(a,clear/2+2,10,.4,8,8,3,c);cab(a,-clear/2-1,-13,4.4,c,'TransLightBlue' if field else 'TransOrange')
        hose(a,[(-clear/2,3,6),(-clear/2-3,3,6),(-clear/2-3,-5,6),(-clear/2,-5,high)])
        if refit:
            for x in (-5,5):a.part('3960',(x,-14,5.2),'Orange',rot=(90,0,0),role='Tool',tag='RefitModule')
    elif n=='flight_operations_pad':
        for x in (-20,20):
            for y in (-12,0,12):a.column(x,y,0,1,'White');a.part('3068b',(x,y,2),'Orange',role='Accent',tag='TieDownPad')
        casing(a,20,-13,.4,8,8,3,'White');a.console(20,-13,4.4);a.deck(12,8,-18,-14,0,'frame')
        # Direction stripe and asymmetric service islands preserve clear air deck.
        for y in (-10,-6,-2,2,6,10):a.part('2412b',(1,y,.85),'Black',role='Accent',tag='DeckDirectionMark')
        for sign in (-1,1):hose(a,[(sign*20,-3,3),(sign*23,-3,3),(sign*23,-10,3),(sign*20,-10,2)],'Orange')
    elif n=='solar_energy_array':
        casing(a,14,0,.4,4,4,2,'LightBluishGray');a.plate(4,4,14,0,3.2,'White',tag='SolarControlCover')
        for y in (-5,5):
            for x in (-8,0,8):a.beam(x,y,2,8,'trim',tag='PanelHingeRail');a.part('2449',(x,y,2),'LightBluishGray',tag='PanelStrut')
        hose(a,[(-12,-5,1.6),(-12,0,1.6),(14,0,1.6)],'Black')
    elif n=='frontier_extraction_station':
        casing(a,-7,9,.4,12,8,2,'White',True);a.deck(12,28,-7,0,0,'frame');a.deck(12,24,10,0,0,'frame')
        cab(a,-7,-10,5.2,'White','TransOrange');casing(a,8,4,.4,8,8,2,'White')
        a.part('3960',(8,4,5.2),'Orange',tag='BellowsMount');hose(a,[(-7,9,3),(-1,9,3),(4,9,4),(8,4,4)],'Black');a.deck(8,4,13,11,.4,'Orange')
        claw(a,15,-7,4,'Pivot_HandlingArmElbow')
    elif n=='modular_sentinel_defense':
        a.deck(8,8,0,0,0,'frame')
        for x,y,rot in [(-4,0,90),(4,0,-90),(0,-4,0),(0,4,180)]:a.part('3298',(x,y,2.4),'White',rot=(0,0,rot),tag='PlantedStabilizer')
        a.part('4032a',(0,0,3.6),'Orange',role='Neutral',tag='MountLock');a.part('3957a',(0,-1,6),'frame',role='Tool',tag='SentinelSensor')
    elif n=='etx_command_core':
        # Landed central spacecraft shell, three grounded folded bays, pale load
        # paths remain behind armour. No generic factory tower or crystal core.
        casing(a,0,-7,.4,16,12,3,'Black',True)
        for x in (-7,7):a.shell(x,-14,2.4,12);a.shell(x,-6,4.8,8)
        a.shell(-1,-14,5.2,8);a.deck(16,8,0,5,.4,'Black')
        for x,y in [(-14,-8),(14,-8),(0,-16)]:a.deck(8,8,x,y,0,'frame');a.part('3298',(x,y,3.6),'Black',tag='LandingShoulder')
        hose(a,[(-10,7,2),(-10,0,3),(-6,-5,4),(0,-8,5)],'Lime')
        a.lamp(-7,7,3);a.lamp(7,7,3)
    elif n=='resonance_core':
        for x in (-6,6):a.deck(4,12,x,0,0,'frame');a.shell(x,-4,1.2,8)
        a.deck(12,4,0,-6,0,'frame');a.deck(8,8,0,6,.4,'Black')
        for angle in (0,120,240):
            x,y=6*math.cos(math.radians(angle)),6*math.sin(math.radians(angle));a.part('3298',(x,y,3.2),'Black',rot=(0,0,angle),tag='ClawRoot')
        hose(a,[(-6,4,2),(-4,2,3),(0,0,4)],'Lime');a.part('6141',(0,-5,5),'lamp',role='Signal',tag='ChargeIndicator')
    elif n=='etx_fabricator':
        casing(a,0,-12,.4,24,8,2,'Black')
        for x in (-10,10):a.shell(x,-10,3.6,16);a.shell(x,-7,6,8);a.part('3298',(x,7,3.2),'Black',tag='ShellFoot')
        for x in (-7,7):hose(a,[(x,5,2),(x,-1,4),(x,-6,6)],'Lime')
        a.deck(16,12,0,-2,0,'frame');a.part('61485',(0,-2,1),'Black',role='Tool',tag='AssemblyCradle')
        claw(a,-4,-4,3,'Pivot_FeedArmLeftElbow')
    elif n=='reconfiguration_dock':
        a.deck(40,8,0,-14,0,'frame')
        for x in (-16,16):
            casing(a,x,-8,.4,8,8,3,'Black');a.shell(x-1,-12,4.8,12);a.shell(x+1,-12,4.8,12)
            hose(a,[(x,5,2),(x+2,1,5),(x+2,-5,10),(x,-8,13)],'Lime')
        for x in (-10,10):a.deck(8,8,x,6,0,'frame');a.part('3298',(x,6,3.2),'Black',tag='DockLandingFoot')
        a.part('61485',(0,-8,7),'Black','Pivot_Cradle',role='Tool',tag='CradleMount')
    elif n=='power_coupler':
        for x in (-5,5):a.deck(8,12,x,0,0,'frame');a.part('3298',(x,0,3.2),'Black',tag='VaneRoot')
        for x in (-2,2):hose(a,[(x,0,2),(x,0,4),(0,0,5)],'Lime')
        a.part('3960',(0,0,2.1),'Black',role='Tool',tag='ConductorPedestal');a.console(0,6,.4)
    elif n=='etx_defense_node':
        a.deck(8,8,0,0,0,'frame')
        for x,y,rot in [(-4,0,90),(4,0,-90),(0,-4,0),(0,4,180)]:
            a.part('3298',(x,y,2.4),'Black',rot=(0,0,rot),tag='FixedContact');a.part('2412b',(x,y,1.7),'Lime',role='Accent',tag='ContactInset')
        for angle in (0,120,240):
            x,y=3*math.cos(math.radians(angle)),3*math.sin(math.radians(angle));a.beam(x/2,y/2,5,4,'frame','Pivot_NodePitch',(0,0,angle),'RadialCrownSupport')
        hose(a,[(-3,-1,1.5),(-2,-1,3),(0,0,4)],'Lime')
    elif n=='aero_tube_hangar':
        for x in (-14,14):a.deck(8,32,x,-4,0,'frame');walkway(a,x,-6,12.4,24,4,'body')
        a.deck(36,8,0,-17,0,'frame');cab(a,18,-6,16.4,'body','TransLightBlue');a.deck(12,12,-18,-14,0,'frame')
        for x in (-14,14):a.part('2449',(x,3,6),'Tan',tag='TowerInclinedFoot')
        a.round(-17,8,2.8,2,'Black');a.part('3960',(-17,8,8),'Purple',tag='PumpGuard')
        hose(a,[(-17,8,3),(-17,3,3),(-10,-1,4),(-5,0,5)],'Black');claw(a,-3,-14,13,'Pivot_CraneHook');stairs(a,14,9,steps=6)
        a.notes.append('7317 Tube silhouette adapted with rigid clear corner panels. Exact ribbed vacuum tube morphology is not claimed.')
    elif n=='settlement_station':
        for x in (-12,12):a.deck(8,24,x,-4,0,'frame');walkway(a,x,-4,9.6,16,4,'body')
        cab(a,-7,-6,10,'body','TransLightBlue');casing(a,-15,10,.4,8,8,2,'Tan',True)
        hose(a,[(-15,10,2),(-12,5,3),(-7,-1,5)],'Black');stairs(a,12,8,steps=5)
    elif n=='mechanical_workshop':
        for x in (-17,17):a.deck(8,28,x,-4,0,'frame');walkway(a,x,-6,11.2,20,4,'body')
        a.deck(36,8,0,-14,0,'frame');cab(a,15,-10,5,'body','TransLightBlue');a.rack(0,-16,c='Tan');stairs(a,-14,7,steps=5)
        hose(a,[(-15,2,8),(-18,2,9),(-18,-6,9),(-14,-6,10)],'Black');claw(a,7,2,5,'Pivot_WorkshopArmLeftElbow')
    elif n=='pressure_generator':
        casing(a,0,0,.4,12,8,2,'Tan')
        for z in (3.2,5.6,8):
            a.part('3960',(0,0,z),'Black',role='Tool',tag='PressureDrumRim')
            for x in (-2,2):a.part('3960',(x,0,z),'Black',role='Tool',tag='PressureDrumRim')
        a.part('2412b',(0,3,4.5),'Purple',role='Accent',tag='PumpPressurePanel');hose(a,[(5,0,3),(7,0,3),(7,-6,3),(-4,-6,3)],'Black')
    elif n=='routing_laboratory':
        a.deck(32,20,0,-3,0,'frame');walkway(a,13,-8,9.6,16,4,'body');cab(a,7,-8,10,'body','TransLightBlue')
        casing(a,-10,5,.4,12,8,2,'Tan');a.part('3960',(-10,5,4.5),'Purple','Pivot_RouteDrum',role='Tool',tag='RouteIndexFace')
        hose(a,[(-10,5,2),(-4,5,3),(0,10,3)],'Black');stairs(a,13,4,steps=5)
    elif n=='excavation_plant':
        casing(a,0,-8,.4,16,12,4,'SandRed',True);a.deck(12,12,-12,-9,0,'frame');a.deck(12,20,10,7,0,'frame')
        for x in (-6,6):walkway(a,x,-8,10.4,12,4,'Tan')
        claw(a,3,-9,7,'Pivot_CraneHook');hose(a,[(-12,-9,5),(-10,-4,6),(0,-3,5),(10,2,3)],'Black')
        a.notes.append('Local tube throat is processing equipment; it does not add a TubeStation endpoint.')
    elif n=='deflector_arm':
        for x,y in [(-6,-6),(-6,6),(6,-6),(6,6)]:a.plate(4,4,x,y,0,'frame');a.part('3298',(x,y,2.4),'SandRed',tag='DeflectorContact')
        casing(a,-3,-3,.4,8,8,2,'body');hose(a,[(-5,-5,2),(-3,-3,4),(-1,-2,6)],'Black')
        a.beam(1,-1,6,8,'Tan','Pivot_DeflectorShoulder',(0,-10,0),'ParallelUpperLink');a.part('3960',(-5,-5,3.6),'Purple',role='Tool',tag='CounterweightFace')
    elif n=='aero_guard_tower':
        a.deck(8,8,0,0,0,'frame');casing(a,0,0,.4,8,4,2,'body')
        for x in (-3,3):a.beam(x,0,7,8,'frame',rot=(0,90,0),tag='MastBrace');a.part('2449',(x,0,4.8),'Tan',tag='MastButtress')
        hose(a,[(-3,-1,3),(-3,-1,7),(-1,-1,10),(0,0,12)],'Black');a.lamp(3,0,8)
    elif n=='aero_tube_link':
        for y in (-14.4,0,14.4):
            a.deck(8,4,0,y,0,'frame');a.column(-3,y,.4,2,'Tan');a.column(3,y,.4,2,'Tan')
        for y in (-14.4,14.4):
            for x in (-3,3):a.part('2449',(x,y,3.2),'SandRed',tag='TubeSupportButtress')
        a.notes.append('Clear straight route built from canonical corner-panel moulds and independently authored collars. Exact historic flexible ribbed tube is an optional fidelity limitation, not a blocked-unit dependency.')
    else:raise ValueError(n)


def air_head(a):
    if a.name=='modular_sentinel_defense':
        parent='Pivot_SentinelPitch';a.parts=[p for p in a.parts if p['parent']!=parent]
        for x in (-2,2):
            a.beam(x,0,7,6,'White',parent,(0,90,0),'AirFork');a.part('61678',(x,0,10),'White',parent,role='Body',tag='AirBlade')
            a.part('3941',(x,1,8),'Orange',parent,(45,0,0),role='Tool',tag='AirEmitter')
        a.part('3960',(0,0,9),'trim',parent,role='Tool',tag='AirSensor');a.socket('Socket_Muzzle',-2,2,9)
    elif a.name=='etx_defense_node':
        parent='Pivot_NodePitch';a.parts=[p for p in a.parts if p['parent']!=parent]
        for x in (-2,2):
            a.beam(x,0,7,6,'frame',parent,(0,90,0),'BladeLoadPath')
            for z in (4.8,6,7.2):a.part('6091',(x,0,z+1.6),'Black',parent,role='Body',tag='AirLanceBlade')
            a.part('61678',(x,0,9),'Black',parent,role='Body',tag='BladeCrown')
        for x in (-1,0,1):a.part('3062b',(x,1,8),'Lime',parent,role='Tool',tag='UpwardEmitter');a.part('6141',(x,1,8.2),'TransNeonGreen',parent,role='Tool',tag='AirLanceAperture')
        a.socket('Socket_Muzzle',0,1,8.4)
    else:raise ValueError('No alternate head '+a.id)


def markings(a):
    # Project-authored surface ink, never official print evidence or structural art.
    for p in a.parts:
        if p['semantic'] not in ('ConsoleFace','PhotovoltaicCell'):continue
        x,y,z=p['position'];z+=.008
        shapes=[]
        def rect(cx,cy,w,h,color):
            shapes.append({'points':[(cx-w/2,cy-h/2,z),(cx+w/2,cy-h/2,z),(cx+w/2,cy+h/2,z),(cx-w/2,cy+h/2,z)],'colour':color})
        if p['semantic']=='PhotovoltaicCell':
            for offset in (-.45,0,.45):rect(x+offset,y,.015,1.8,'LightBluishGray');rect(x,y+offset,1.8,.015,'LightBluishGray')
        else:
            rect(x,y-.55,1.65,.1,a.colors['accent']);rect(x-.5,y,.4,.7,a.colors['glass']);rect(x+.25,y+.15,.7,.08,'LightBluishGray');rect(x+.25,y-.1,.7,.08,'LightBluishGray')
        for shape in shapes:a.decals.append({**shape,'parent':p['parent'],'purpose':'PROJECT_AUTHORED_SOLAR_GRID' if p['semantic']=='PhotovoltaicCell' else 'PROJECT_AUTHORED_MACHINE_CONSOLE','role':'Accent'})


def source_character(a):
    n=a.name
    if a.faction=='Martians':
        for p in a.parts:
            if p['colour']=='SandRed' and n in ('aero_tube_hangar','settlement_station','pressure_generator','routing_laboratory','aero_tube_link'):p['colour']='LightBluishGray'
    if n=='aero_guard_tower':
        a.parts=[p for p in a.parts if not (p['semantic'] in ('LoadColumn','ColumnCap','MastBrace') and abs(p['position'][0])<=3 and abs(p['position'][1])<.1)]
        for x in (-2,2):a.part('30517',(x,0,12.4),'frame',role='Neutral',tag='OpenTrackingMast')
    elif n=='cutter_mast':
        a.parts=[p for p in a.parts if not (p['semantic']=='LoadColumn' and abs(p['position'][0])<.1 and abs(p['position'][1])<.1 and p['position'][2]<7)]
        a.part('4476',(0,2,6.4),'body',tag='CutterStanchion')
    elif n in ('etx_command_core','etx_fabricator'):
        for x in (-7,7) if n=='etx_command_core' else (-10,10):
            a.part('47974',(x,-7,4.4),'Black',rot=(0,0,90 if x<0 else -90),tag='SpacecraftCradleShell')
            a.part('47974',(x,-7,2),'Lime',rot=(0,0,90 if x<0 else -90),tag='CradleConduitSeam')
    elif n=='reconfiguration_dock':
        for x in (-16,16):
            for z in (4.4,6.8,9.2):a.part('47974',(x,-8,z),'Black',rot=(0,0,90 if x<0 else -90),tag='DockArmouredValve')
    elif n=='power_coupler':
        for x in (-5,5):a.part('30382',(x,0,8.2),'Black','Pivot_CouplerLeft' if x<0 else 'Pivot_CouplerRight',rot=(0,65 if x<0 else -65,90),tag='CouplerBlade')
    elif n=='etx_defense_node' and a.record.get('_variant')!='air':
        for angle in (0,120,240):
            x,y=3*math.cos(math.radians(angle)),3*math.sin(math.radians(angle))
            a.part('48092',(x,y,6.6),'Black','Pivot_NodePitch',rot=(0,0,angle),tag='GroundPulseCurvedCrown')
    elif n=='resonance_core':
        a.parts=[p for p in a.parts if p['semantic']!='SixSlotCassette']
        for x in (-2,0,2):
            for y in (-1,1):a.part('30385',(x,y,4.1),'glass',role='Glass',tag='SixSlotCrystal')
    elif n=='crystal_vault':
        a.parts=[p for p in a.parts if p['semantic']!='CrystalSample']
        for x in (-2,0,2):a.part('30385',(x,0,4.6),'TransNeonGreen',role='Glass',tag='StoredCrystal')
