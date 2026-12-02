"""Evidence-led retail4990 corrections in a new quarantine; no source edits.

Native sections, not cylindrical approximations, form flexible elements.
The official instruction controls every replacement; unresolved decor stays open.
"""
import copy, json, math, re, shutil, sys
from pathlib import Path
from rru_inventory import ROOT, LIBRARIES, flatten, mm, mv, IDENTITY
from rru_batch_prepare import sha, save

ART=ROOT/'Artifacts/T086-4990-Reconstruction-2026-10-18'
OLD=ROOT/'Artifacts/T086-HQ-Selection-2026-10-18'
SID='building.rock_raiders.hq'
LIB=LIBRARIES[0]

def parse(line):
    b=line.split(maxsplit=14);v=list(map(float,b[2:14]))
    return dict(mould=b[14].lower(),colourCode=int(b[1]),positionLdu=v[:3],basis=[v[3+i*3:6+i*3] for i in range(3)],sourceRow=line,sourceHierarchy=[])
def row(name,colour,position,basis=IDENTITY,source='official instruction'):
    return dict(mould=name,colourCode=colour,positionLdu=list(position),basis=copy.deepcopy(basis),sourceRow=source,sourceHierarchy=[{'section':source,'row':0}])
def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def mul(a,n):return [x*n for x in a]
def unit(a):return mul(a,1/math.sqrt(sum(x*x for x in a)))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def frame(tangent,normal=(1,0,0)):
    y=unit(tangent);z=unit(cross(normal,y));x=cross(y,z)
    return [[x[i],y[i],z[i]] for i in range(3)]
def sample(points,s):
    ds=[0.]
    for a,b in zip(points,points[1:]):ds.append(ds[-1]+math.dist(a,b))
    s=max(0,min(s,ds[-1]))
    for i in range(len(ds)-1):
        if ds[i+1]>=s:
            t=(s-ds[i])/(ds[i+1]-ds[i]);return add(points[i],mul(sub(points[i+1],points[i]),t)),unit(sub(points[i+1],points[i]))
    raise AssertionError(s)
def bezier(p0,p3,h,up):
    p1=add(p0,mul(up,h));p2=add(p3,mul(up,h));result=[]
    for i in range(1001):
        t=i/1000;result.append([p0[j]*(1-t)**3+3*p1[j]*t*(1-t)**2+3*p2[j]*t*t*(1-t)+p3[j]*t**3 for j in range(3)])
    return result
def fitted_curve(p0,p3,length,up):
    assert math.dist(p0,p3)<length
    lo=0.;hi=length
    for _ in range(45):
        h=(lo+hi)/2;pts=bezier(p0,p3,h,up);n=sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))
        if n<length:lo=h
        else:hi=h
    return pts

def main():
    q=ART/'Quarantine';q.mkdir(exist_ok=True)
    for n in ['4990.lxf','4990.mpd','4990-provenance.json','4990-cache.json']:shutil.copy2(OLD/'Quarantine'/n,q/n)
    native=json.loads((ROOT/'Artifacts/T084-Reconciliation/workbench/remaining-closure-pass/4990-native.json').read_text())
    parts={p['id'][5:]:p for p in native['parts']}
    world=json.loads((ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/Sources/4990-world-rows.json').read_text())
    byref={ref:[dict(parse(a['row']),sourceHierarchy=a['parents'],sourceRef=ref) for a in rows] for ref,rows in world.items()}
    ledger=[];excluded={};prints=[];flex=[];rows=[]
    # Official pp35-40: the native48x32 terrain replaces the LDD brick-built proxy.
    # The part's pit floor is -120LDU; the source4201 bases bottom at -146.79177.
    # Therefore the terrain datum is -26.79177, not the LXF3811 proxy datum.
    keep_low={'134','143','391','412','544'}
    for ref,rs in byref.items():
        r=rs[0];x,y,z=r['positionLdu']
        if r['colourCode']==8 and -170.80<=y<=-18.78 and -420.1<x<540.1 and -340.1<z<300.1 and ref not in keep_low:
            excluded[ref]='LDD terrain proxy replaced by native30271; officialpp35-40'
    terrain_y=-26.7917709351
    rows.append(row('30271.dat',7,[60,terrain_y,-20],source='official4990pp35-40/native30271'))
    ledger.append(dict(issue='terrain proxy',removedSourceRefs=sorted(excluded,key=int),replacement='30271.dat',colour=7,positionLdu=[60,terrain_y,-20],registration='4201 brick bottom = base pit floor -120; 48x32 stud grid and all four pit centres match',decoration='30271pr0004 UNAVAILABLE; geometry is complete, rock pattern is not claimed'))
    # The LDD laser body is an invented collection of slopes and brackets.
    # Real71613 (authoritative moved-to target of30346c01) uses a56LDU bottom plane.
    laser_proxy={str(i) for i in range(706,727)}|{str(i) for i in range(749,764)}
    excluded.update({r:'LDD laser proxy replaced by native71613 / officialp12-13' for r in laser_proxy})
    # Its inverted clutch tubes reachY52; the seating plane isY56. Register on3034.
    laser=row('71613.dat',8,[390,-634.791725159,140],[[0,0,1],[0,1,0],[-1,0,0]],'official4990p12-13/native71613')
    rows.append(laser)
    ledger.append(dict(issue='laser proxy',removedSourceRefs=sorted(laser_proxy,key=int),replacement=laser,seat='native bottom Y56 -> yellow3034 top -578.791725159; inverted clutch tubes Y52',nativeLimit='30346/30348 are labelled Needs Work by LDraw; lamp/electronic interior is not certified'))
    # Separate retail vehicles/monster and their crew are retained in the untouched
    # source and old diagnostic, not embedded as a new HQ production function.
    loose={str(i) for i in range(843,847)}|{str(i) for i in range(892,922)}
    # Identity matching uses exact keywords, never similar-looking LDraw IDs.
    exact_print={'688':'3068bpa2.dat','413':'3068bp00.dat',
                 '730':'3039pa0.dat','862':'3039p04.dat','894':'3298pa0.dat',
                 '780':'3069bpc1.dat','812':'3069bpc1.dat','829':'973paj.dat'}
    for ref,rs in byref.items():
        if ref in excluded or ref in loose or ref in {'3','350','351','777','778'}:continue
        for r in rs:
            original=copy.deepcopy(r)
            if r['mould']=='2431.dat' and r['colourCode']==14:r['mould']='2431p04.dat'
            if r['mould']=='30258.dat':r['mould']='30258p01.dat'
            if r['mould']=='3069b.dat' and r['colourCode']==14:r['mould']='3069bp12.dat'
            if ref in exact_print:r['mould']=exact_print[ref]
            if r['mould']=='3678b.dat' and r['colourCode']==0:r['mould']='3678a.dat'
            if r['mould']=='4460b.dat' and r['colourCode']==0:r['mould']='4460a.dat'
            if r['mould']=='6143.dat' and r['colourCode']==42:r['mould']='3941.dat'
            if r['mould']=='44237.dat':r['mould']='2456.dat'
            # LXF uses unrelated later faces. Preserve the retail blocked-stud
            # mould while explicitly leaving unavailable face artwork blank.
            if ref in {'10','745','769','827'}:r['mould']='3626b.dat'
            if r['mould']!=original['mould']:
                item=dict(sourceRef=ref,before=original['mould'],after=r['mould'],colour=r['colourCode'],basis=r['basis'],positionLdu=r['positionLdu'])
                (prints if 'p' in r['mould'].split('.')[0] else ledger).append(item)
            rows.append(r)
    # Four authentic8.5L tabbed, black-ended hoses. Cap bottom Y7 is seated on
    # the exact LXF endpoint stud; body751 has140LDU of native corrugated sections.
    body=[parse(l) for l in (LIB/'parts/751.dat').read_text().splitlines() if l.startswith('1 ')]
    for ref in ['350','351','777','778']:
        p=parts[ref];anchors=[[b['matrix'][j][3]*[25,-25,-25][j] for j in range(3)] for b in [p['bones'][0],p['bones'][-1]]]
        ends=[add(a,[0,-7,0]) for a in anchors];curve=fitted_curve(*ends,140,[0,-1,0])
        for end,old in zip(ends,[byref[ref][0],byref[ref][-1]]):rows.append(dict(row('750.dat',0,end,old['basis'],'4990:'+ref+':authentic-tabbed-cap'),sourceRef=ref))
        for i,section in enumerate(body):
            position,tangent=sample(curve,section['positionLdu'][1]+70);basis=mm(frame(tangent),section['basis'])
            rows.append(dict(row(section['mould'],14,position,basis,'4990:'+ref+':native751-section:'+str(i)),sourceRef=ref))
        bone_points=[[b['matrix'][j][3]*[25,-25,-25][j] for j in range(3)] for b in p['bones']]
        flex.append(dict(sourceRef=ref,sourceDesignID='64230',retailPart='73590c02b',nativePart='73590bp01.dat',sourceBonePathLdu=sum(math.dist(a,b) for a,b in zip(bone_points,bone_points[1:])),anchorsLdu=anchors,capSeatLocal=[0,7,0],caps='750.dat x2 black with tabs',bodySections=len(body),bodyLengthLdu=140,pose='Native751 section spacing transported along an arch fitted to140LDU, with exact source stud anchors and vertical cap axes; no part scaling',instruction='pp31,34,39-40'))
    # Re-seat the17L retail chain on the two boom2432 handle centres. The LXF
    # chain floats~96LDU below the boom and is the wrong16L mould. Native21links.
    handle_refs=['821','823'];anchors=[]
    for ref in handle_refs:
        r=byref[ref][0];anchors.append(add(r['positionLdu'],mv(r['basis'],[0,4,6])))
    eyes=[]
    for end in range(2):
        host=byref[handle_refs[end]][0];axis=mv(host['basis'],[1,0,0])
        # Both2432 bars are vertical. Their local+Z places the bar at the outer
        # -X face. Turn each freely swivelling ring's connector outward(-X): an
        # inward connector buries the first links in the handle's backing plate.
        z=[-1,0,0];x=cross(axis,z)
        basis=[[x[j],axis[j],z[j]] for j in range(3)];position=sub(anchors[end],mul(axis,2))
        cap=dict(row('30104k01.dat',6,position,basis,'official4990p16-19/native30104-end:'+str(end)),sourceRef='3');rows.append(cap)
        eyes.append(add(position,mv(basis,[0,1.5,14.5])))
    #30104k01's connector-loop centre isZ14.5. In the straight shortcut the
    # ring centres span320; the two loop centres span291. Bend only that span.
    curve=fitted_curve(*eyes,291,[0,1,0])
    shortcut=[parse(l) for l in (LIB/'parts/30104.dat').read_text().splitlines() if l.startswith('1 ')]
    for i,s in enumerate(shortcut):
        if s['mould']=='30104k01.dat':continue
        position,tangent=sample(curve,305.5-s['positionLdu'][2]);f=frame(tangent)
        # Canonical chain extends along-Z; map that axis onto the installed path.
        rot=[[f[j][0],f[j][2],-f[j][1]] for j in range(3)]
        position=add(position,mv(rot,[s['positionLdu'][0],s['positionLdu'][1]-1.5,0]))
        basis=mm(rot,s['basis'])
        rows.append(dict(row(s['mould'],6,position,basis,'official4990p16-19/native30104-link:'+str(i)),sourceRef='3'))
    # The hanging grabber's6541 hole is threaded at the centre of the chain.
    #6541's authoritative peghole centre isY10 (not the genericY12 brick centre).
    middle,_=sample(curve,145.5);oldhole=add(byref['4'][0]['positionLdu'],mv(byref['4'][0]['basis'],[0,10,0]));offset=sub(middle,oldhole)
    for r in rows:
        if r.get('sourceRef') in {'4','5','6','7','8'}:r['positionLdu']=add(r['positionLdu'],offset)
    flex.append(dict(sourceRef='3',retailPart='30104',oldPart='60169 16L',nativeLinks=21,nativeEnds=2,anchorsLdu=anchors,connectorLoopCentresLdu=eyes,bodyPathLengthLdu=291,hostSourceRefs=handle_refs,hostDatum=[0,4,6],pathLengthLdu=320,grabberOffsetLdu=offset,grabberHoleDatum=[0,10,0],instruction='pp16-19; chain midpoint at6541 hole centre; endpoints on2432 handles',physicalInterlock='Complete surfaces and exact datums; articulation/physical threading remains unverified, not inferred from export PASS'))
    # The source main gantry is offset0.075056LDU from the terrain/pillar grid.
    # Register that instructed module rigidly, preserving every internal relation.
    gantry={str(i) for i in range(9,133)}-{'34','35','36','37','43','44','45','46'}
    gantry|={'134','135','136','137','138','139','144','145','147','148','149','150','155','156'}
    gantry|={str(i) for i in range(350,356)}|{str(i) for i in range(682,689)}|{str(i) for i in range(765,777)}
    dy=(terrain_y-120)-(byref['134'][0]['positionLdu'][1]+24)
    for r in rows:
        if r.get('sourceRef') in gantry:r['positionLdu'][1]+=dy
    for f in flex[:2]:
        for anchor in f['anchorsLdu']:anchor[1]+=dy
    ledger.append(dict(issue='gantry/base seating',sourceRefs=sorted(gantry,key=int),rigidOffsetLdu=[0,dy,0],basis='30072 underside Y24 registered to native30271 pit support planeY-120; source0.075056LDU offset removed',internalRelationsUnchanged=True))
    save(q/'corrected-world-rows.json',rows);save(ART/'Evidence/reconstruction-ledger.json',dict(replacements=ledger,printedParts=prints,flexibleParts=flex,excludedSeparateRetailObjects=sorted(loose,key=int),unavailableDecorations=['30271pr0004 dark-gray rock pattern','973c08h01pr0070 Docs torso','973c22h01pr0025 Bandit torso','973c34h01pr0090 Sparks torso','3626bpr0104 Jet face','3626bpr0312 Bandit face','3626bpr0330 Docs face','3626bpr0345 Sparks face'],originalsUnchanged=True,sourceSelectionClosed=True))
    names=sorted({r['mould'] for r in rows});expected={};evidence={};closure=q/'LDraw'
    def locate(key):
        for lib in LIBRARIES:
            for prefix in ['', 'UnOfficial/', 'Unofficial/']:
                p=lib/(prefix+key)
                if p.is_file():return p
        raise FileNotFoundError(key)
    def collect(key):
        key=key.replace('\\','/').lower()
        if key in expected:return
        p=locate(key);data=p.read_bytes();t=data.decode('utf-8-sig');d=closure/key;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(data)
        expected[key]=sha(p);evidence[key]=dict(source=str(p),sha256=sha(p),author=[l for l in t.splitlines() if l.startswith('0 Author:')],license=[l for l in t.splitlines() if l.startswith('0 !LICENSE')])
        for line in t.splitlines():
            if not line.startswith('1 '):continue
            ref=line.split(maxsplit=14)[14].replace('\\','/').lower()
            for candidate in [ref,'parts/'+ref,'p/'+ref]:
                try:locate(candidate)
                except FileNotFoundError:continue
                collect(candidate);break
            else:raise FileNotFoundError((key,ref))
    collect('LDConfig.ldr')
    for name in names:collect('parts/'+name)
    cfg=json.loads((OLD/'catalog-input.json').read_text());cfg.update(official=str(closure),sourceOverrides={},expected=expected,moulds=[n[:-4] for n in names]);save(ART/'catalog-input.json',cfg);save(ART/'Evidence/native-dependencies.json',evidence)
    print('Native rows',len(rows),'moulds',len(names),'dependencies',len(evidence),'recovered flexible parts',len(flex),'printed replacements',len(prints))
if __name__=='__main__':main()
