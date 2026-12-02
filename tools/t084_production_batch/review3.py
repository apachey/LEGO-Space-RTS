"""Final three-model correction: explicit physical connection registrations.

No frozen source or accepted model is regenerated. Each registration records the
actual parent point and child point, rather than inheriting a proxy shell origin.
"""
import math
from pathlib import Path
from prepare import ROOT,OUT,read,write,sha,authorized
from world_rows import frame,row,mv,add,mm,IDENTITY
from assembly import rx,ry
SETS=('4940','7303','7695')
LOCKED=('1195','1277','4920','7300','7301','5617','7302','7311','7691')

def subtract(a,b):return [a[i]-b[i] for i in range(3)]
def determinant(m):return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
def apply():
 for file,h in read(OUT/'review3/accepted-and-7648-protection.json').items():assert sha(file)==h,file
 report=read(OUT/'batch-report.json');report['secondReviewSets']=list(SETS);report['acceptedLockedSets']=list(LOCKED);report['directorCorrectionRound']=3
 for sid in SETS:
  folder=OUT/sid;d=read(OUT/'review3'/sid/'input.json');assert authorized(d['key']);parts={p['sourcePart'].split(':')[-1]:p for p in d['parts']};chain=[]
  def connect(child,parent,parent_point,child_point,rotation,authority):
   p=parts[parent];at,pr=frame(p['row']);world=add(at,mv(pr,parent_point));origin=subtract(world,mv(rotation,child_point));c=parts[child]
   c['row']=row(c['row'].split()[1],origin,rotation,c['file'])
   local_rotation=mm(list(map(list,zip(*pr))),rotation);local_origin=mv(list(map(list,zip(*pr))),subtract(origin,at))
   chain.append(dict(child=c['sourcePart'],parent=p['sourcePart'],parentWorld=p['row'],parentConnectionPoint=parent_point,childConnectionPoint=child_point,childLocalFrame=dict(origin=local_origin,rotation=local_rotation),resultWorld=c['row'],worldConnectionPoint=world,authority=authority))
   assert math.dist(add(origin,mv(rotation,child_point)),world)<1e-6 and abs(determinant(rotation)-1)<1e-5
  if sid=='4940':
   # Native30299 has inside stud plane y24 and outside bottom y32.
   # The underside rests on3700; independently, rear y24 rests on3032.
   connect('factory-30299','18',[0,0,0],[0,32,-30],IDENTITY,'4940 p15 step9;30299 underside32 on3700 top0')
   base,br=frame(parts['factory-30299']['row']);plate,_=frame(parts['41']['row']);beam,_=frame(parts['38']['row'])
   assert math.dist(add(base,[0,24,80]),plate)<.0001,'Rear underside must seat on3032 too'
   assert math.dist(add(base,[0,0,30]),add(beam,[0,24,0]))<.0001,'Back beam must seat on30299 rear top'
   connect('factory-30298','75',[10,-14,0],[-30,2,20],IDENTITY,'4940 p22 step22;76385/30345/clh1 pin centre;30298/clh4 twin bearing centre')
   cage,_=frame(parts['factory-30298']['row']);h,r=frame(parts['76']['row'])
   assert math.dist(add(cage,[30,2,20]),add(h,mv(r,[10,-14,0])))<.0001
   assert math.dist(add(cage,[0,64,-150]),add(base,[0,-24,-120]))<.0001,'Closed cage underside must seat on front rim'
   for ref,x in [('36',90),('72',-90)]:
    _,r=frame(parts[ref]['row']);connect(ref,'factory-30299',[x,-16,20],[0,8,0],r,'4940 p18 step14;30299 side sockets ±90,-16,z10/30;2412 bottom8')
   for ref,x in [('128',90),('191',-90)]:
    connect(ref,'factory-30299',[x,-16,-10],[0,8,0],IDENTITY,'4940 p18 step14;30299 side stud ±90,-16,-10;6141 bottom8')
   for ref,parent in [('56','51'),('57','49')]:
    _,r=frame(parts[ref]['row']);connect(ref,parent,[0,0,0],[0,8,0],r,'4940 p20 step18;3747a stud plane0;2412 bottom8;no extra plate')
   for ref,x in [('61',30),('62',-30)]:connect(ref,'58',[x,0,0],[0,24,0],IDENTITY,'4940 p20/22 steps19/21;3710 stud plane0;4589 base24')
   connect('60','59',[0,0,-10],[0,8,0],IDENTITY,'4940 p22 step21;3023 top0;3068 bottom8;beam-mounted logo')
   # Headlight side plane at z=-6, not the end of its stud. The round tile
   # underside seats on that plane; source .2965LDU offsets are not authority.
   for ref,parent in [('87','85'),('88','86'),('110','108'),('111','109')]:
    _,r=frame(parts[ref]['row']);connect(ref,parent,[0,10,-6],[0,8,0],r,'4940 leg/front-chin lamps;4070 side base plane(0,10,-6);6141 underside8')
   #6249 pin has a2LDU collar;72040 socket mouth y160 seats against collar.
   connect('factory-72040','20',[42,10,0],[0,160,0],rx(math.pi/2),'4940 p22 step21;6249+X connect collar at42;72040 mouth160,depth20')
   for allocation in d['productionAssembly']['allocations']:
    if allocation.get('canonical') in ['30298','30299','72040']:
     record=next(c for c in chain if c['child']==sid+':part:factory-'+allocation['canonical'])
     allocation['registration']=record['authority'];allocation['physicalConnectionRegistration']=record
   proof={'rootCause':'30299 outside-bottom32 had been treated as the inside stud plane24;rear grilles retained an extra8LDU proxy offset;headlight tiles retained noncanonical source seating offsets','chain':chain,'independentWitnesses':['30299 rear underside24 on3032','3008 bottom24 on30299 rear top0','both cage hinge axes','cage underside64 on30299 rim-24'],'driverAndControlsChanged':False,'cameraChanged':False}
  elif sid=='7303':
   # First free row behind the30236 is row3 of the2x8 plate, z50.
   #30530 two foot sockets are±10,z0, underside0; actual hip clip is y-40.
   #3034 is Ry(-90): localx=-50 selects the correct worldz50 stud row.
   connect('4','5',[-50,0,0],[0,0,0],IDENTITY,'7303 step7;3034 localx=-50 pair localz±10 -> worldx10/30,z50')
   foot,lr=frame(parts['4']['row']);hip=add(foot,[0,-40,0]);shoulder=add(hip,[0,-32,0]);length=math.hypot(38.202,12.045)
   #6019 plate swivels on30236 X-axis.2516 underside socket at(0,0,0)
   #mates6019 top stud; its mould facing reverses Y/Z, not an extra90°.
   bp,rr=frame(parts['10']['row']);bar=add(bp,mv(rr,[0,10,-20]));D=subtract(bar,shoulder);v=[0,-10,30]
   aa=D[1]*v[1]+D[2]*v[2];bb=-D[1]*v[2]+D[2]*v[1];k=(length*length-sum(x*x for x in D)-sum(x*x for x in v))/2
   alpha=math.acos(k/math.hypot(aa,bb));phi=math.atan2(bb,aa);angles=[(phi+s*alpha)%(2*math.pi) for s in (-1,1)];angle=next(a for a in angles if math.radians(45)<a<math.radians(90))
   cr=rx(angle)
   connect('20','10',[0,10,-20],[0,2,-20],cr,'7303 step6;30236 bar(0,10,-20);6019/clip3 bore(0,2,-20)')
   tr=mm(cr,rx(math.pi));connect('21','20',[0,0,0],[0,0,0],tr,'7303 step6/sub1;2516 underside0 central stud socket between two stud3 posts;6019 top stud0')
   connect('22','21',[0,16,-10],[0,8,0],mm(tr,rx(math.pi)),'7303 step6/sub2;2516 inverted stud(0,16,-10);3070 bottom8')
   tp,_=frame(parts['21']['row']);grip=add(tp,mv(tr,[0,8,-10]));armangle=math.atan2(grip[2]-shoulder[2],grip[1]-shoulder[1])-math.atan2(-12.045,38.202)
   for ref,file,at,r in [('1','30375.dat',hip,ry(math.pi)),('0','30529.dat',shoulder,IDENTITY),('2','30377.dat',add(shoulder,[-16,0,0]),rx(armangle)),('3','30377.dat',add(shoulder,[16,0,0]),rx(armangle))]:
    p=parts[ref];assert p['file']==file;p['row']=row(p['row'].split()[1],at,r,file)
   for ref in ['2','3']:
    at,r=frame(parts[ref]['row']);assert math.hypot(*(subtract(add(at,mv(r,[0,38.202,-12.045])),grip)[1:]))<1e-6
   a=next(a for a in d['productionAssembly']['allocations'] if a.get('controlGrip'));a['rootLdraw']=foot;a['upperHipTiltDegrees']=0;a['pose']='step7 upright, stud-seated first free platform row; physical clip-supported controls'
   a['controlGrip']={'sourcePart':'7303:part:21','centre':grip,'physicalLocalClip':[0,38.202,-12.045],'clipLength':length,'maximumRadialErrorLdu':0}
   proof={'rootCause':'Feet placed between stud rows;torso tilt compensated for incorrect6019->2516 parent/socket frame;head did not share body frame','chain':chain,'footSocketsLocal':[[-10,0,0],[10,0,0]],'feet':foot,'hip':hip,'shoulder':shoulder,'controlAngleDegrees':math.degrees(angle),'grip':grip,'armsAngleDegrees':math.degrees(armangle),'facePrintPipelineChanged':False,'fixedChassisPartsChanged':False}
  else:
   d['appearancePipeline']='tools/t084_production_batch/sticker_ink_review3.py'
   d['inputHashes'][str(ROOT/d['appearancePipeline'])]=sha(ROOT/d['appearancePipeline'])
   proof={'authority':'Director third review: mirror rear turbine decals on43720/43721;previous verified physical endcap z40 remains','mirrorAxis':'decal local horizontal U','geometryAndOperatorChanged':False,'otherDecalsChanged':False}
  if chain:d['productionAssembly']['thirdReviewConnectionLedger']=chain
  d['thirdDirectorReviewCorrection']=proof;d['inputHashes'][str(Path(__file__).resolve())]=sha(Path(__file__))
  if sid in ['4940','7303']:
   from prepare import LIBRARY
   for physical in ('30298','30299','72040','76385','30345','6249','4070','2412b','6141') if sid=='4940' else ('3034','30530','30375','30529c01','30377','6019','2516','30236'):
    path=LIBRARY/'parts'/(physical+'.dat');d['inputHashes'][str(path)]=sha(path)
   pdf=ROOT/('Artifacts/T084-Reconciliation/workbench/cockpit-frame-pass/references/4940.pdf' if sid=='4940' else 'Artifacts/T084-Reconciliation/workbench/pins-ownership-pass/references/7303.pdf')
   d['inputHashes'][str(pdf)]=sha(pdf)
  write(folder/'input.json',d);write(folder/'production-assembly.json',d['productionAssembly']);write(OUT/'review3'/sid/'correction-proof.json',proof)
 write(OUT/'batch-report.json',report)
if __name__=='__main__':apply()
