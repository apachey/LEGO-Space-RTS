"""Finite second-director-review registrations; accepted inputs remain sealed.

Physical connector frames, not camera compensation. Reuses the accepted exporter.
"""
import math
from pathlib import Path
from prepare import ROOT,OUT,read,write,sha,authorized
from world_rows import frame,row,mv,add,mm,IDENTITY
SETS=('4940','5617','7302','7303','7311','7691','7695')
def rx(a):
 c,s=math.cos(a),math.sin(a);return [[1,0,0],[0,c,-s],[0,s,c]]
def apply():
 for sid in SETS:
  folder=OUT/sid;source=read(OUT/'review2'/sid/'input.json');assert authorized(source['key'])
  parts=source['parts'];proof=[]
  if sid=='4940':
   cage=next(p for p in parts if p['file']=='30298.dat');cage['row']=row(6,[-60,-284,10],IDENTITY,cage['file'])
   world=read(folder/'world-rows.json')
   for ref in ('60','61','62'):
    p=next(p for p in parts if p['sourcePart']==sid+':part:'+ref);t=world[ref][0]['row'].split();t[14]=p['file'];p['row']=' '.join(t)
   proof=[{'authority':'Pinned30298s01/clh4 axis(+-30,2,20);76385/30345/clh1 axis(10,-14,0); official4940 p22 steps21/22',
    'cageLocalAxis':[-30,2,20],'hingeWorldAxis':[-90,-282,30],'cageOrigin':[-60,-284,10],
    'frontLipWorldZ':-140,'frame30299FrontLipWorldZ':-140,
    'lampsParent':'3710 rear beam top y=-260;4589 base y=24',
    'logoParent':'3023 top y=-268;3068b bottom y=8','sourceRefs':['60','61','62'],'cameraChanged':False}]
  if sid in ('5617','7691'):
   for p in parts:
    if p['file'] in ('58844.dat','58845.dat'):
     t=p['row'].split();t[1]='34';p['row']=' '.join(t);p['productionMaterialPolicy']='DIRECTOR_CONFIRMED_TRANS_GREEN_34_ALL_VISIBLE_BODY_REGIONS'
   proof=[{'authority':'Director second review2026-10-06; pinned LDConfig Trans_Green34','physicalParts':['58844','58845'],'poseChanged':False,'noPhotoCoMoldSegmentation':True}]
  if sid=='7311':
   seat=next(p for p in parts if p['sourcePart']=='7311:part:4');sp,sr=frame(seat['row'])
   control=next(p for p in parts if p['sourcePart']=='7311:part:52');cp,cr=frame(control['row']);handle=add(cp,mv(cr,[0,2,-20]))
   # Seat/hip frame on the cockpit4871 upper rim. The rigid Martian lower
   # body rotates at its documented y=-40 clip; the control remains untouched.
   hip=[sp[0],sp[1],sp[2]];clip=[0,38.202,-12.045];length=math.hypot(clip[1],clip[2])
   def reach(a):
    shoulder=add(hip,mv(rx(math.radians(a)),[0,-32,0]));return math.hypot(handle[1]-shoulder[1],handle[2]-shoulder[2])
   tilt=min((-20+i*.001 for i in range(40001)),key=lambda a:abs(reach(a)-length));assert abs(reach(tilt)-length)<.001
   upper=rx(math.radians(tilt));shoulder=add(hip,mv(upper,[0,-32,0]));lr=rx(-math.pi/2);lp=[hip[i]-mv(lr,[0,-40,0])[i] for i in range(3)]
   armangle=math.atan2(handle[2]-shoulder[2],handle[1]-shoulder[1])-math.atan2(clip[2],clip[1])
   ry180=[[-1,0,0],[0,1,0],[0,0,-1]]
   arms=0
   for p in parts:
    if p.get('semanticAssembly')!='7311:figure:0':continue
    colour=p['row'].split()[1]
    if p['file']=='30530.dat':at,r=lp,lr
    elif p['file']=='30375.dat':at,r=hip,mm(upper,ry180)
    elif p['file']=='30529.dat':at,r=shoulder,upper
    elif p['file']=='30377.dat':at,r=add(shoulder,[(-16 if arms==0 else 16),0,0]),rx(armangle);arms+=1
    else:raise AssertionError(p['file'])
    p['row']=row(colour,at,r,p['file'])
   proof=[{'authority':'Official7311 step17 operator cockpit;4871 seat upper rim;30530 documented clip y=-40;30529c01 shoulder y=-32;2540 physical shaft(0,2,-20)',
    'seatSourcePart':seat['sourcePart'],'hip':hip,'legsRoot':lp,'upperHipTiltDegrees':tilt,'shoulder':shoulder,
    'controlUnchanged':control['row'],'grip':handle,'radialGripErrorLdu':abs(reach(tilt)-length),'sourcePoseNotAuthority':True}]
  source['appearancePipeline']='tools/t084_production_batch/paint_review2.py'
  source['secondDirectorReviewCorrection']={'scope':sid,'proof':proof,'acceptedBaselinesModified':False}
  for file in (Path(__file__),ROOT/source['appearancePipeline']):source['inputHashes'][str(file)]=sha(file)
  write(folder/'input.json',source);write(OUT/'review2'/sid/'correction-proof.json',source['secondDirectorReviewCorrection'])
if __name__=='__main__':apply()
