"""7694-only production allocations; frozen source ownership is read-only."""
from pathlib import Path
import json,sys,math,hashlib,gzip,csv
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import read,write,sha,colour_table,LIBRARY
from world_rows import frame,row,mm,mv,add,IDENTITY
from assembly import component,rx,ry,rz
OUT=ROOT/'Artifacts/T084-Production-7694'
KEY='7694:unit.astronauts.t3_trike'
MANIFEST=ROOT/'Artifacts/T084-Technical-Flex-Pass-2026-10-06/reconciliation-snapshot/reviewed-production-manifest-candidates.json'
def normalize(r):
    # Native rotations have float32 drift. Preserve axes, orthonormalize only.
    def unit(v):return [x/math.sqrt(sum(y*y for y in v)) for x in v]
    x=unit([r[i][0] for i in range(3)]);y=[r[i][1] for i in range(3)]
    d=sum(a*b for a,b in zip(x,y));y=unit([y[i]-d*x[i] for i in range(3)])
    z=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]]
    assert sum(z[i]*r[i][2] for i in range(3))>0,'Unexpected reflected source frame'
    return [[x[i],y[i],z[i]] for i in range(3)]
def main():
    auth=read(OUT/'authorization.json');ready=read(auth['readiness'])['manifests'][KEY]
    assert auth['key']==KEY and sha(auth['readiness'])==auth['readinessSha256']
    assert ready['ready_for_production_geometry_work'] and ready['reconciliation_stage']=='RECONCILIATION_COMPLETE'
    m=read(MANIFEST)['manifests'][KEY];world=read(OUT/'world-rows.json');colours=colour_table()
    template=read(ROOT/'Artifacts/T084-Production-Batch/7301/input.json')
    references={x['part']:x for x in read(ROOT/'Artifacts/T084-Production-Batch/dependencies/appearance/references.json') if x['status']==0}
    patterns=read(ROOT/'Artifacts/T084-Production-Batch/dependencies/pinned-pattern-crossrefs.json')
    with gzip.open(ROOT/'Artifacts/T084-Reconciliation/source-data/inventory_parts.csv.gz','rt') as f:
        inventory=[r for r in csv.DictReader(f) if r['inventory_id']=='13046' and r['is_spare']=='False']
    inventory_colours={}
    for item in inventory:inventory_colours.setdefault(item['part_num'],set()).add(item['color_id'])
    parts=[];alloc=[];rotors=[];composite={x for a in m['research_composite_allocations'] for x in a['source_parts']}
    def get(ref):
        p,r=frame(world[str(ref)][0]['row']);return p,normalize(r)
    def put(ref,cid,file,p,r,c,refs=None,**extra):
        part=component('7694',str(ref),cid,file,row(c,p,r,file),'7694:production-whole-unit',sourceReferences=refs or ['7694:part:'+str(ref)],**extra);parts.append(part);return part
    for entry in m['included_source_parts']:
        pid=entry['source_part'];ref=pid.split(':')[-1];cid=entry['canonical_identity']
        if pid in composite or ref in ['39','61','62']:continue
        p,r=get(ref);c=world[ref][0]['row'].split()[1]
        budget=inventory_colours.get(cid,inventory_colours.get('32123b') if cid=='32123' else set())
        if len(budget)==1 and cid!='298c02':c=colours[next(iter(budget))]
        if entry.get('canonical_color_id') is not None:c=colours[str(entry['canonical_color_id'])]
        f=patterns.get(cid,cid+'.dat')
        if cid=='2515':f='2515b.dat'
        if cid=='298c02':f='4592.dat' if ref=='88' else '4593.dat'
        assert (LIBRARY/'parts'/f).exists() or (Path('/Applications/Studio 2.0/ldraw/UnOfficial/parts')/f).exists(),('Canonical physical root missing',ref,cid,f)
        put(ref,cid,f,p,r,c)
    # Pulley root axle is Z (3736c Y -> root -Z). Disc root axle is Y.
    # Register each to its OWN wheel axis. Source10LDU wheel-to-proxy datum
    # corresponds to pulley centre (±10LDU hub); disc is edge-origin0..10.
    for ref,axle,wheel,cid,colour in [('39','32','40','2723',0),('61','54','64','3736',15),('62','46','63','3736',15)]:
        wp,wr=get(wheel);ap,ar=get(axle);sp,sr=get(ref)
        offset=10 if cid=='3736' else 20
        rp=add(wp,mv(wr,[0,0,offset]));rr=wr if cid=='3736' else mm(wr,rx(-math.pi/2))
        # Disc bore spans wheelZ10..20; pulley bore spans wheelZ0..20.
        # Both enter the exposed3L/6L axle; no foreign pin/friction substitution.
        put(ref,cid,cid+'.dat',rp,rr,colour,replacementRegistration='CANONICAL_WHEEL_AXLE_INTERFACE')
        rotors.append(dict(sourcePart='7694:part:'+ref,canonical=cid,colour=colour,axleSourcePart='7694:part:'+axle,wheelSourcePart='7694:part:'+wheel,
            canonicalAxis=[0,1,0] if cid=='2723' else [0,0,1],wheelLocalDatum=[0,0,offset],printedFace='2723y3 faces outward wheel+Z' if cid=='2723' else 'symmetric3736',worldDatum=rp,
            wheelLocalBoreRange=[10,20] if cid=='2723' else [0,20],wheelHubBoreRange=[-18,-2],
            sourceProxyAxialOffsetLdu=10,officialStep='p13/main14' if cid=='2723' else 'pp14–15/main15/sub1–5',
            authority='SHA-locked2723s02 axlehole0..10;3736c axlehol5 transformed toZ±10;2515b hub endsZ=-2 and open cavityZ40; proven source wheel datum+10'))
    for a in m['research_composite_allocations']:
        ends=[get(p.split(':')[-1]) for p in a['source_parts']];p=[sum(e[0][i] for e in ends)/2 for i in range(3)]
        r=ends[0][1];put(a['id'].split(':')[-1]+'-hose','78c04','71952.dat',p,r,0,refs=a['source_parts'])
        alloc.append(dict(id=a['id'],canonical='78c04',sourceReferences=a['source_parts'],lengthLdu=80,profile='PINNED71952_13_RIBS_4L',registration='Midpoint of two proven coaxial2L sleeves; same longitudinalX axis;4L canonical sleeve on axle44/50',frozenSourceOwnershipChanged=False))
    # Two physical roots form ONE canonical factory lever, not two inventory slots.
    alloc.append(dict(id='7694:factory:298c02',canonical='298c02',sourceReferences=['7694:part:88','7694:part:89'],registration='4592 base hinge /4593 ball using independent MPD parent frames; one physical factory assembly',frozenSourceOwnershipChanged=False))
    # Official p11 step5 installs seated astronaut on the tilted2419 cockpit.
    # Native installed leg datum in2419 frame is(0,-9,18), both independent
    # source legs agree within.002LDU. Canonical hip pivot is y+12.
    seat,sr=get('80');leg=add(seat,mv(sr,[0,-9,18]))
    console,console_r=get('87')
    base=add(console,mv(console_r,[0,-8,0]));stick=add(base,mv(console_r,[0,-2,0]));stick_r=mm(console_r,rx(math.pi/4))
    for ref,p,r in [('88',base,console_r),('89',stick,stick_r)]:
        part=next(x for x in parts if x['sourcePart']=='7694:part:'+ref);part['row']=row(part['row'].split()[1],p,r,part['file'])
    grip=add(stick,mv(stick_r,[0,-34,0]))
    def body(angle):
        up=mm(sr,rx(math.radians(angle)));hp=[leg[i]-mv(up,[0,12,0])[i] for i in range(3)]
        tp=add(hp,mv(up,[0,-32,0]));return up,hp,tp
    # Solve permitted hip rotation against the real knob, with a seated leg
    # pivot kept fixed. Controls retain their stud and hinge attachment.
    limb_radius=math.sqrt(5**2+(18.9+(-.8229+9.8948)/math.sqrt(2))**2+(-9.9+(-.8229-9.8948)/math.sqrt(2))**2)
    def reach(angle):
        up,hp,tp=body(angle);at=add(tp,mv(up,[-15.552,9,0]));target=add(grip,mv(sr,[-3,0,0]));return abs(math.dist(at,target)-limb_radius)
    hip_angle=min((-35+i*.001 for i in range(35001)),key=lambda a:(reach(a),abs(a+25.286)))
    upper,hip,torso=body(hip_angle);head=add(hip,mv(upper,[0,-56,0]));lr=mm(sr,rx(-math.pi/2))
    assert reach(hip_angle)<.002,'Physical control cannot be reached from seated hip'
    put('79','970c27','3815b.dat',hip,upper,71)
    put('78','970c27','3816c.dat',leg,lr,15);put('77','970c27','3817c.dat',leg,lr,15)
    put('90','973c27h27pr1317','973.dat',torso,upper,15,productionPrint=references['973c27h27pr1317'])
    arm_records=[]
    for sign,armref,handref in [(-1,'93','94'),(1,'91','92')]:
        at=add(torso,mv(upper,[sign*15.552,9,0]))
        def pose(pitch,yaw):
            ar=mm(upper,mm(rz(math.radians(-sign*9.782)),mm(ry(yaw),rx(pitch))))
            ht=add(at,mv(ar,[sign*5,18.9,-9.9]));hr=mm(ar,rx(math.pi/4));return ar,ht,hr,add(ht,mv(hr,[0,-.8229,-9.8948]))
        # Hands share the control knob; target their opposing grip rims.
        target=add(grip,mv(sr,[sign*3,0,0]));best=(1e9,0,0)
        for pi in range(-110,61,2):
            for ya in range(-70,71,2):
                ar,ht,hr,g=pose(math.radians(pi),math.radians(ya));err=math.dist(g,target)
                if err<best[0]:best=err,math.radians(pi),math.radians(ya)
        for step in [.01,.002,.0004]:
            best=min((math.dist(pose(best[1]+i*step,best[2]+j*step)[3],target),best[1]+i*step,best[2]+j*step) for i in range(-5,6) for j in range(-5,6))
        assert best[0]<.02,('Control grip registration failed',sign,best)
        ar,ht,hr,g=pose(best[1],best[2]);put(armref,'973c27h27pr1317','3818.dat' if sign==-1 else '3819.dat',at,ar,15);put(handref,'973c27h27pr1317','3820.dat',ht,hr,15)
        arm_records.append(dict(side=sign,pitchDegrees=math.degrees(best[1]),yawDegrees=math.degrees(best[2]),controlGrip=target,handGrip=g,controlGripErrorLdu=best[0]))
    # Full official operator inventory fig-006982; source proxy head/helmet
    # are donors only in frozen accounting. Production-only correct appearance.
    face=read(OUT/'head-reference.json')
    put('96','3626bpr0443','3626b.dat',head,upper,71,productionPrint=face)
    put('95','2446','2446.dat',head,upper,15)
    #2447b factory visor pivots local(0,8,0), registered to helmet pins.
    put('97','2447','2447b.dat',add(head,mv(upper,[0,8,0])),upper,297)
    crew=['7694:part:'+str(i) for i in [77,78,79,90,91,92,93,94,95,96,97]]
    alloc.append(dict(id='7694:figure:0',kind='production-only seated operator',sourceReferences=crew,
        officialInventory='fig-006982/inventory59832',officialInstruction='7694p11/sub5;p12/main13',seatSourcePart='7694:part:80',seatLocalLegDatum=[0,-9,18],canonicalHipPivotOffset=[0,12,0],upperHipRelativeDegrees=hip_angle,armRegistration=arm_records,frozenSourceOwnershipChanged=False))
    # Front=the paired strut wheels/cockpit facing +Z in source. One rigid
    # production presentation yaw maps it to canonical Godot -Z, no redesign.
    presentation=ry(math.pi)
    for p in parts:
        pos,rot=frame(p['row']);p['row']=row(p['row'].split()[1],mv(presentation,pos),mm(presentation,rot),p['file'])
    assembly=dict(schema='t084-production-assembly.v1',allocations=alloc,rotorRegistrations=rotors,donorOnly=[],selectedBodySourceParts=[p['source_part'] for p in m['included_source_parts']],completeTarget=True,productionAccepted=False,frozenSourceOwnershipChanged=False,presentationYawDegrees=180,forwardAuthority='Official main13 cockpit /main15 two front strut wheels; source+Z toGodot-Z; rigid yaw only')
    frozen=[MANIFEST,OUT/'authorization.json',Path(auth['readiness']),OUT/'world-rows.json',OUT/'production-tagged.mpd',ROOT/'tools/t084_production_batch/paint.py',ROOT/'tools/t084_production_batch/ink.py',Path(__file__),ROOT/'Artifacts/T084-Library-QA/catalog.json',ROOT/'Artifacts/T084-Reconciliation/source-data/inventory_parts.csv.gz']
    # Hash-lock Studio dependency tree separately; never alter protected library.
    expected=template['expectedDependencies'].copy();fallback=template['verifiedFallbackFiles'].copy()
    def dependency(f):
        f=f.replace('\\','/');q=LIBRARY/'parts'/f
        if q.exists():return
        q=Path('/Applications/Studio 2.0/ldraw/UnOfficial/parts')/f
        assert q.exists(),('Studio dependency missing',f)
        if 'parts/'+f in fallback and str(q) in expected:return
        fallback['parts/'+f]=str(q);expected[str(q)]=sha(q)
        for line in q.read_text().splitlines():
            if line.startswith('1 '):
                child=line.split()[14].replace('\\','/')
                if not(LIBRARY/'p'/child).exists():dependency(child)
    for part in parts:dependency(part['file'])
    frozen += [ROOT/'tools/t084_production_7694/geometry.mjs',ROOT/'tools/t084_production_7694/paint.py',ROOT/'tools/t084_production_7694/decals.py',OUT/'sticker-reference.json',OUT/'7694stk01.png',ROOT/'tools/blender/generate_t084_7694.py',ROOT/'tools/blender/generate_t084_batch.py',ROOT/'tools/t084_production_pilot/bake_surface.mjs']
    source=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Mars_Mission/7694 - MT-31 Trike/7694.lxf');assert sha(source)==m['source_file_sha256'];frozen.append(source)
    for p in parts:
        if p.get('productionPrint'):frozen.append(Path(p['productionPrint']['file']))
    payload=dict(schema='t084-production-batch-input.v1',key=KEY,geometryWorkAuthorized=True,globalProductionAuthorized=False,productionAccepted=False,official=str(LIBRARY),expectedDependencies=expected,verifiedFallbackFiles=fallback,parts=parts,inputHashes={str(p):sha(p) for p in frozen},includedSourceParts=assembly['selectedBodySourceParts'],excludedSourceParts=[p['source_part'] for p in m['excluded_or_pending_source_parts']],omittedUnverifiedSourceParts=[],blockingGeometryGates=[],buildPurpose='COMPLETE_PRODUCTION_CANDIDATE',productionAssembly=assembly)
    write(OUT/'input.json',payload);write(OUT/'production-assembly.json',assembly);print('7694 FULL TARGET',len(parts),'components; operator grips',arm_records)
if __name__=='__main__':main()
