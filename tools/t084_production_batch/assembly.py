"""Production allocations separate from immutable reconciliation accounting.

Resolve MPD parents first. Select accepted unit, register factory replacements,
and install crews using verified LEGO joint origins. No source ownership edits.
"""
from pathlib import Path
import json
import math
import shutil
from prepare import ROOT,OUT,LIBRARY,read,write,sha,authorized
from world_rows import IDENTITY,frame,row,mm,mv,add

def rx(a):return [[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]
def ry(a):return [[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]
def rz(a):return [[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]

def component(sid,ref,cid,file,world,assembly,**extra):
    return dict(sourcePart=f'{sid}:part:{ref}',canonicalIdentity=cid,file=file,row=world,
        semanticAssembly=assembly,assembly=assembly,runtimeVisible=True,
        normalPolicy='BFC_FACE_FOR_OPPOSED_SMOOTH_NORMALS' if file=='47844.dat' else 'PRESERVE_VERIFIED_SMOOTH_NORMALS',**extra)

def prepare_assemblies():
    report=read(OUT/'batch-report.json');recon=read(ROOT/'Artifacts/T084-Reconciliation/reconciliation.json')['models']
    manifests=read(ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json')['manifests']
    references={p['part']:p for p in read(OUT/'dependencies/appearance/references.json') if p['status']==0}
    pattern_files=read(OUT/'dependencies/pinned-pattern-crossrefs.json')
    for entry in report['entries']:
        key=entry['key'];assert authorized(key);sid=entry['set'];folder=OUT/sid
        previous=folder/'component-input.before-complete.json'
        if not previous.exists():shutil.copy2(folder/'input.json',previous)
        source=read(previous);m=manifests[key];model=recon[sid];world=read(folder/'world-rows.json')
        identities={p['source_part']:p for p in model['parts']}
        frozen={p['source_part']:p for p in m['included_source_parts']}
        parts=[];allocation=[];gates=[];donors=[]
        original={p['sourcePart']:p for p in source['parts']}
        composites={p for a in m['research_composite_allocations'] for p in a['source_parts']}
        selected=[]
        for p in m['included_source_parts']:
            pid=p['source_part'];ref=pid.split(':')[-1]
            if sid=='1195' and p['semantic_role']=='SECONDARY_PRODUCTION_UNIT':
                donors.append({'sourcePart':pid,'purpose':'Separate official human rover; not Aero Skiff target','evidence':'1195 official completed-set image; accepted Aero Skiff v3'});continue
            if sid=='7691' and p['semantic_assembly']!='7691:source-assembly:9' and ':figure:' not in p['semantic_assembly']:
                donors.append({'sourcePart':pid,'purpose':'Human rover/pump equipment outside official Alien Mothership','evidence':'Official7691 instructions pp23–26 versus accepted assembled target p68'});continue
            if ':figure:' in p['semantic_assembly']:
                fig=p['semantic_assembly'];keep=(fig.endswith(':1') if sid=='1195' else fig.endswith(':0') if sid in ['7648','7695'] else fig.endswith((':2',':3',':4',':5',':6')) if sid=='7691' else True)
                if not keep or identities[pid]['source_design_id'] in ['30153','30154']:
                    donors.append({'sourcePart':pid,'purpose':'Other set crew / detached equipment outside the operating unit','evidence':'Accepted completed unit target and production-only operator allocation'})
                continue
            if p.get('semantic_role')=='PILOT_OR_CREW' or (sid=='4940' and ref=='194') or (sid=='1277' and ref=='9'):continue
            if sid=='4940' and ref=='197':
                donors.append({'sourcePart':pid,'purpose':'Loose binoculars; functional operator grips controls','evidence':'Production-neutral equipment policy'});continue
            if sid=='4920' and ref in ['0','1','2']:
                donors.append({'sourcePart':pid,'purpose':'Empty default cargo tub; carried ore is gameplay cargo, not permanent unit geometry','evidence':'Director current-hash review2026-10-05; original source accounting retained'});continue
            if pid in composites:continue
            selected.append(pid)
            if len(world[ref])!=1:
                gates.append({'gate':'CANONICAL_FLEX_REQUIRED','sourcePart':pid,'canonical':p['canonical_identity']});continue
            t=world[ref][0]['row'].split();cid=p['canonical_identity']
            if cid in pattern_files:
                t[14]=pattern_files[cid]
                if pid in original:t[1]=original[pid]['row'].split()[1]
            elif pid in original:
                donor=original[pid];t[1]=donor['row'].split()[1];t[14]=donor['file']
            elif cid in references:
                # Exact catalog marking traced onto the verified physical shell;
                # photographs are reference only, never a lit runtime texture.
                t[14]=identities[pid]['source_design_id']+'.dat'
                if t[14]=='3814.dat':t[14]='973.dat'
            elif (LIBRARY/'parts'/f'{cid}.dat').exists() or (Path('/Applications/Studio 2.0/ldraw/UnOfficial/parts')/f'{cid}.dat').exists():t[14]=cid+'.dat'
            else:
                gates.append({'gate':'EXTERNAL_CANONICAL_PART_REQUIRED','sourcePart':pid,'canonical':cid,'file':t[14]});continue
            c=component(sid,ref,cid,t[14],' '.join(t),p['semantic_assembly'],sourceReferences=[pid],mpdParents=world[ref][0]['parents'])
            if cid in references and pid not in original and cid not in pattern_files:c['productionPrint']=references[cid]
            parts.append(c)
        # Operators are production allocations, not new frozen source contributors.
        crew_groups={}
        for p in model['parts']:
            if ':figure:' in p.get('semantic_assembly',''):crew_groups.setdefault(p['semantic_assembly'],[]).append(p)
        if sid=='1195':crew_groups={k:v for k,v in crew_groups.items() if k.endswith(':1')}
        if sid=='7695':crew_groups={k:v for k,v in crew_groups.items() if k.endswith(':0')}
        if sid=='7648':crew_groups={k:v for k,v in crew_groups.items() if k.endswith(':0')}
        if sid=='7691':crew_groups={k:v for k,v in crew_groups.items() if k.endswith((':2',':3',':4',':5',':6'))}
        if sid=='4940':
            crew_groups['4940:figure:0'].append(identities['4940:part:194'])
        if sid=='1277':crew_groups['1277:figure:0'].append(identities['1277:part:9'])
        for assembly,crew in crew_groups.items():
            crew=[p for p in crew if p['source_design_id'] not in ['30153','30154']]
            martian=any(p['source_design_id']=='30529' for p in crew)
            alien=any(p['source_design_id']=='58844' for p in crew)
            if sid=='7691':
                # Official inventory: five fig-006974. Pages51–52 install the
                # turret crews, p57 the reclined cockpit, p67 the two prone crews.
                slot=assembly.split(':')[-1];leg=next(p for p in crew if p['source_design_id']=='30530')
                connector=None
                if slot in ['4','5']:
                    disc_ref,seat_ref,bar_ref=('642','647','639') if slot=='4' else ('691','694','688')
                    _,disc_r=frame(world[disc_ref][0]['row']);gun_p,gun_r=frame(world[seat_ref][0]['row'])
                    # P67 step7 hangs the complete straight figure below the
                    # disc, on the bar through32138. The58844 through-socket
                    # axis is x0/y-24.114, measured from its two12-vertex rings;
                    # rear curved mouth z7.744, inner front ring z-6.399.
                    br=mm(disc_r,mm(ry(-math.pi/2),rx(math.pi/2)));lr=br
                    mouth=[0,-24.114,7.744];inner=[0,-24.114,-6.399]
                    target=add(gun_p,mv(gun_r,[0,0,-9]))
                    offset=mv(br,mouth);hp=[target[i]-offset[i] for i in range(3)]
                    # Seat the existing canonical4L bar inside the curved
                    # rear socket; its opposite end remains within the cap.
                    tip=add(hp,mv(br,inner));bp=[tip[i]-mv(disc_r,[0,80,0])[i] for i in range(3)]
                    bar=next(p for p in parts if p['sourcePart']==sid+':part:'+bar_ref)
                    bar['row']=row(bar['row'].split()[1],bp,disc_r,bar['file'])
                    connector={'bodyLocalRearMouth':mouth,'bodyLocalInnerRing':inner,'worldMouth':target,
                        'barSourcePart':sid+':part:'+bar_ref,'barLocalEnd':[0,80,0],
                        'gunLocalLowerFace':[0,0,-9],'authority':'7691 p67 step7; SHA-locked LDD58844 socket rings and pinned32138/30374 geometry'}
                    station='side disc prone back-socket installation, p67 step7'
                elif slot in ['2','3']:
                    seat_ref='604' if slot=='2' else '621';sp,_=frame(world[seat_ref][0]['row'])
                    # Instruction pp51–52: rear hinge-top seat, not a wing hinge.
                    # Alien feet lie on the canonical horizontal seat; the hip
                    # is the physical58845 socket, shared with58844 body.
                    hp=add(sp,[0,3,20]);br=rx(-math.radians(10));lr=rx(-math.pi/2);station='main turret seat'
                else:
                    seat_ref='433';hp=[272.78183,-132,-507];br=rx(-3*math.pi/8);lr=br;station='main forward reclined cockpit, p57'
                joint=mv(lr,[10,-46.5,3]);lp=[hp[i]-joint[i] for i in range(3)]
                rest=[p['source_part'] for p in crew if p is not leg]
                parts.append(component(sid,'alien-body-'+slot,'58844pat0001','58844.dat',row(21,hp,br,'58844.dat'),assembly,sourceReferences=rest,coMoldReference=references['58844pat0001']))
                parts.append(component(sid,'alien-legs-'+slot,'58845','58845.dat',row(2,lp,lr,'58845.dat'),assembly,sourceReferences=[leg['source_part']]))
                allocation.append({'id':assembly,'kind':'production-only official Alien operator','sourceReferences':[p['source_part'] for p in crew],
                    'canonicalJointAuthority':'LEGO LDD58844 body hip;58845 local hip(10,-46.5,3)','officialInstruction':'7691 completed assembled p68; inventory4333 five fig-006974',
                    'installationSlot':station,'attachmentSourcePart':sid+':part:'+seat_ref,
                    'pose':'instruction-installed factory body/legs at physical seat or back socket',
                    **({'backSocketRegistration':connector} if connector else {'seatSourcePart':sid+':part:'+seat_ref}),
                    'frozenSourceOwnershipChanged':False});continue
            if martian:
                legs=next(p for p in crew if p['source_design_id']=='30530');lp,lr=frame(world[legs['source_part'].split(':')[-1]][0]['row'])
                if sid=='1195':lp=[40,-8,10]
                if sid=='7303':lp=[20,-8,40]
                if sid=='7311':lp=[20,-40,-60]
                control_ref={'1195':'7','7300':'15','7302':'18','7311':'52','7303':'21'}.get(sid)
                handle=None;upper_hip=add(lp,[0,-40,0]);clip=[0,38.202,-12.045];clip_length=math.hypot(clip[1],clip[2])
                default_tilt={'7302':15,'7311':60,'7303':-38}.get(sid,0)
                if control_ref:
                    cp,cr=frame(world[control_ref][0]['row']);handle=add(cp,mv(cr,[0,8,-10] if sid=='7303' else [0,2,-20]))
                    def reach(degrees):
                        at=add(upper_hip,mv(rx(math.radians(degrees)),[0,-32,0]));return math.hypot(handle[1]-at[1],handle[2]-at[2])
                    tilt_degrees=min((-70+i*.01 for i in range(14501)),key=lambda t:(round(abs(reach(t)-clip_length),3),abs(t-default_tilt)))
                    assert abs(reach(tilt_degrees)-clip_length)<.01,'Martian cannot reach the verified control shaft'
                    tilt=math.radians(tilt_degrees)
                else:tilt=0
                upper=rx(tilt);shoulder=add(upper_hip,mv(upper,[0,-32,0]))
                # The official30529c01 shortcut has opposite mould-facing
                # frames: head/feet nativeI; torso nativeRy180. Retain those
                # factory frames and apply only the functional upper-hip tilt.
                joint={'30530':(lp,IDENTITY),'30375':(upper_hip,mm(upper,ry(math.pi))),
                    '30529':(shoulder,IDENTITY)}
                arms=[p for p in crew if p['source_design_id']=='30377']
                for i,p in enumerate(arms):
                    pid=p['source_part'];ref=pid.split(':')[-1];t=world[ref][0]['row'].split()
                    # 7302 third mechanical arm is the installed console support,
                    # not a third limb; retain its complete source parent frame.
                    if sid=='7302' and ref=='19':position,rotation=frame(t)
                    else:
                        angle=-math.pi/4
                        if handle:angle=math.atan2(handle[2]-shoulder[2],handle[1]-shoulder[1])-math.atan2(clip[2],clip[1])
                        position,rotation=add(shoulder,[(-16 if i%2==0 else 16),0,0]),rx(angle)
                    parts.append(component(sid,ref,'30377','30377.dat',row(t[1],position,rotation,'30377.dat'),assembly,sourceReferences=[pid],joint='martian shoulder clip'))
                for p in crew:
                    did=p['source_design_id'];pid=p['source_part'];ref=pid.split(':')[-1]
                    if did not in joint:continue
                    cid=p['canonical_identity'];file='30529p01.dat' if cid=='30529pr0001' else did+'.dat'
                    t=world[ref][0]['row'].split();position,rotation=joint[did]
                    c=component(sid,ref,cid,file,row(t[1],position,rotation,file),assembly,sourceReferences=[pid],joint='canonical30529c01 factory boundary')
                    if did=='30529' and cid!='30529pr0001':
                        assert cid in references,cid;c['productionPrint']=references[cid]
                    parts.append(c)
                allocation.append({'id':assembly,'kind':'production-only operator installation','sourceReferences':[p['source_part'] for p in crew],
                    'canonicalJointAuthority':'Pinned30529c01 complete Martian; 30530 clip y=-40','rootLdraw':lp,'upperHipTiltDegrees':math.degrees(tilt),'controlGrip':{'sourcePart':sid+':part:'+control_ref,'centre':handle,'physicalLocalClip':clip,'clipLength':clip_length,'maximumRadialErrorLdu':abs(math.hypot(handle[1]-shoulder[1],handle[2]-shoulder[2])-clip_length)} if handle else None,'pose':'functional forward operating','frozenSourceOwnershipChanged':False})
            elif alien:
                for p in crew:
                    pid=p['source_part'];ref=pid.split(':')[-1];cid=p['canonical_identity'];did=p['source_design_id']
                    file=did+'.dat';t=world[ref][0]['row'].split();t[14]=file;t[1]='21' if did=='58844' else '2'
                    c=component(sid,ref,cid,file,' '.join(t),assembly,sourceReferences=[pid])
                    if did=='58844':c['coMoldReference']=references['58844pat0001']
                    parts.append(c)
                allocation.append({'id':assembly,'kind':'installed official Alien Jet pilot','sourceReferences':[p['source_part'] for p in crew],'frozenSourceOwnershipChanged':False})
            else:
                head=next(p for p in crew if p['source_design_id']=='3626');hp,hr=frame(world[head['source_part'].split(':')[-1]][0]['row']);original_head=hp.copy()
                # Head position locates the evidenced source seat; canonical joint
                # frames remove random source limb rotations without moving chassis.
                yaw=math.atan2(hr[0][2],hr[2][2]);rotation=ry(yaw)
                if sid in ['1277','4920','4940','7301']:rotation=IDENTITY
                hip=add(hp,mv(rotation,[0,56,0]));torso=add(hip,mv(rotation,[0,-32,0]))
                if sid=='7301':hip=[-40,-16,-50];hp=add(hip,[0,-56,0]);torso=add(hip,[0,-32,0])
                if sid=='4940':hip=[-60,-184,-30];hp=add(hip,[0,-56,0]);torso=add(hip,[0,-32,0])
                if sid=='7695':
                    hpart=next(p for p in crew if p['source_design_id']=='3815')
                    hip,rotation=frame(world[hpart['source_part'].split(':')[-1]][0]['row'])
                    torso=add(hip,mv(rotation,[0,-32,0]));hp=add(hip,mv(rotation,[0,-56,0]))
                arms={};hands={};side=0;arm_angles={}
                if sid in ['1277','4940']:
                    lever_refs={'1277':{-1:'18',1:'23'},'4940':{-1:'206',1:'201'}}[sid]
                    for sign,lref in lever_refs.items():
                        bref={'1277':{-1:'17',1:'22'},'4940':{-1:'205',1:'200'}}[sid][sign]
                        base,_=frame(world[bref][0]['row']);base[1]-=2
                        at=add(torso,[sign*15.552,9,0])
                        def grip_at(angle):
                            ar=mm(rz(math.radians(-sign*9.782)),rx(angle));ht=add(at,mv(ar,[sign*5,18.9,-9.9]));hr=mm(ar,rx(math.pi/4))
                            return add(ht,mv(hr,[0,-.8229,-9.8948]))
                        angle=min((-1.7+i*.0015 for i in range(1050)),key=lambda a:abs(math.dist(grip_at(a),base)-34));grip=grip_at(angle)
                        assert abs(math.dist(grip,base)-34)<.025,'Control grip cannot reach verified ball radius'
                        arm_angles[sign]=angle
                        direction=[(grip[i]-base[i])/math.dist(grip,base) for i in range(3)];mount=[0,1,0]
                        def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
                        def unit(v):return [x/math.sqrt(sum(x*x for x in v)) for x in v]
                        hinge=unit(cross(mount,direction));ly=[-x for x in direction]
                        def columns(a,b,c):return [[a[i],b[i],c[i]] for i in range(3)]
                        lever=next(p for p in parts if p['sourcePart']==sid+':part:'+lref);lever['row']=row(lever['row'].split()[1],base,columns(hinge,ly,cross(hinge,ly)),lever['file'])
                        bref={'1277':{-1:'17',1:'22'},'4940':{-1:'205',1:'200'}}[sid][sign]
                        control=next(p for p in parts if p['sourcePart']==sid+':part:'+bref);control['row']=row(control['row'].split()[1],base,columns(hinge,mount,cross(hinge,mount)),control['file'])
                for p in crew:
                    did=p['source_design_id'];pid=p['source_part'];ref=pid.split(':')[-1];cid=p['canonical_identity'];t=world[ref][0]['row'].split();file=t[14]
                    if did=='3814':position,rot=torso,rotation;file='973pal.dat' if sid=='1277' else '973.dat'
                    elif did=='3815':position,rot=hip,rotation;file='3815b.dat'
                    elif did in ['3816','3817']:position,rot=add(hip,mv(rotation,[0,12,0])),rx(-math.pi/2) if sid=='7695' else mm(rotation,rx(-math.pi/2));file='3816c.dat' if did=='3816' else '3817c.dat'
                    elif did in ['3818','3819']:
                        sign=-1 if did=='3818' else 1;position=add(torso,mv(rotation,[sign*15.552,9,0]));rot=mm(rotation,mm(rz(math.radians(-sign*9.782)),rx(arm_angles.get(sign,-math.pi/4))))
                        arms[sign]=(position,rot);file=did+'.dat'
                    elif did=='3820':
                        sign=-1 if side==0 else 1;side+=1
                        at,ar=arms[sign];position=add(at,mv(ar,[sign*5,18.9,-9.9]));rot=mm(ar,rx(math.pi/4));file='3820.dat'
                        hands[sign]=(position,rot)
                    elif did=='3626':position,rot=hp,rotation;file='3626b.dat'
                    elif did in ['30124','30038','30325']:position,rot=hp,rotation
                    elif did=='2447' and sid=='7301':
                        position,rot=add(hp,[0,8,.7]),rotation;file='71016.dat';t[1]='61'
                    elif did=='2447':
                        oldp,oldr=frame(t);inv=list(map(list,zip(*hr)));position=add(hp,mv(rotation,mv(inv,[oldp[i]-original_head[i] for i in range(3)])));rot=mm(rotation,mm(inv,oldr))
                    else:continue
                    c=component(sid,ref,cid or did,file,row(t[1],position,rot,file),assembly,sourceReferences=[pid],joint='verified hips/shoulders/cuffs')
                    if did in ['3814','3626'] and not(sid=='1277' and did=='3814'):
                        assert cid in references,cid;c['productionPrint']=references[cid]
                    parts.append(c)
                allocation.append({'id':assembly,'kind':'production-only neutral seated operator','sourceReferences':[p['source_part'] for p in crew],
                    'canonicalJointAuthority':'Pinned3816c/3817c +12 hips;3818/3819 HELP shoulders;3820 full wrist','seatAnchorFromSourceHead':hp,'frozenSourceOwnershipChanged':False})
        if sid=='7301':
            a=m['research_composite_allocations'][0];base=world['4'][0]['row'].split();base[14]='3829c01.dat'
            parts.append(component(sid,'factory-steering','3829c01','3829c01.dat',' '.join(base),'7301:source-assembly:0',sourceReferences=a['source_parts']))
            allocation.append({'id':a['id'],'canonical':'3829c01','sourceReferences':a['source_parts'],'registration':'3829a inherited MPD frame; canonical3829c01 wheel/stand relative HELP origin'})
        elif sid=='4940':
            # Factory local attachment planes, not the origins of old proxy pieces.
            registrations={'30299':([-60,-204,-20],IDENTITY,8,'Dark Gray inventory slot; floor y32 → -172, front lip y=-24/z=-120; cage registered through actual hinge'),
                '30298':(add([-60,-272,30],mv(rx(math.radians(-5.8)),[0,-2,-16])),rx(math.radians(-5.8)),6,'actual clh4 pivots local±30,2,16 →76385 clh1 world±30,-272,30; closed front lip, step22'),
                '72040':([-60,-154.5,-310],rx(math.pi/2),383,'rear peg axis y=160 → z=-150; drill projects forward, step21')}
            for a in m['research_composite_allocations']:
                cid=a['canonical_part'];position,rotation,colour,proof=registrations[cid]
                parts.append(component(sid,'factory-'+cid,cid,cid+'.dat',row(colour,position,rotation,cid+'.dat'),'4940:production-cab',sourceReferences=a['source_parts']))
                allocation.append({'id':a['id'],'canonical':cid,'sourceReferences':a['source_parts'],'registration':proof,'officialInstruction':'4940 pp16/22','frozenSourceOwnershipChanged':False})
            cage=next(p for p in parts if p['file']=='30298.dat');cp,cr=frame(cage['row'])
            for ref,offset in [('60',[0,0,0]),('61',[30,-8,0]),('62',[-30,-8,0])]:
                p=next(p for p in parts if p['sourcePart']==sid+':part:'+ref)
                p['row']=row(p['row'].split()[1],add(cp,mv(cr,offset)),cr,p['file'])
            # Outer positive-Z turbine face, not the inner recessed cavity.
            for ref in ['140','141']:
                p=next(p for p in parts if p['sourcePart']==sid+':part:'+ref);at,_=frame(p['row'])
                p['row']=row(p['row'].split()[1],at,rz(-math.pi/2),p['file'])
        elif sid=='7691':
            for a in m['research_composite_allocations']:
                if all(p in {d['sourcePart'] for d in donors} for p in a['source_parts']):continue
                if a['canonical_part']=='57796':
                    base=world['674'][0]['row'].split();base[14]='57796bc01.dat'
                    parts.append(component(sid,'factory-cannon','57796','57796bc01.dat',' '.join(base),'7691:source-assembly:9',sourceReferences=a['source_parts']))
                    allocation.append({'id':a['id'],'canonical':'57796','sourceReferences':a['source_parts'],'registration':'Pinned57796ac02 complete cannon with short61280 trigger; canonical57796 body frame'})
                else:gates.append({'gate':'FACTORY_REGISTRATION_IMPLEMENTATION_PENDING','id':a['id'],'canonical':a['canonical_part'],'sourceParts':a['source_parts']})
        elif m['research_composite_allocations']:
            for a in m['research_composite_allocations']:
                if sid=='7691' and all(p in {d['sourcePart'] for d in donors} for p in a['source_parts']):continue
                gates.append({'gate':'FACTORY_REGISTRATION_IMPLEMENTATION_PENDING','id':a['id'],'canonical':a['canonical_part'],'sourceParts':a['source_parts']})
        if sid=='7648':gates.append({'gate':'EXTERNAL_CANONICAL_GEOMETRY_REQUIRED_57702','canonical':'57702','quantity':6,'configuration':'CRYSTAL_REAPER','evidence':'T084_57702_CORRESPONDENCE: six complete groups proved; canonical shell/connector mesh unavailable. T0837648 requires BOTH CrystalReaper and OreDrill on shared chassis. No proxy/primitive replacement or blocked7645 production manifest used.','reason':'Повна спільна платформа потребує точної геометрії шести57702 для прийнятої конфігурації Crystal Reaper; канонічної mesh немає в уже перевірених джерелах.'})
        if sid=='7695':
            sticker=read(OUT/'dependencies/appearance/7695-sticker-reference.json')
            for ref,region in [('23','wedge-right'),('24','wedge-left'),('29','tile-strip'),('30','fin-both-sides')]:
                part=next(p for p in parts if p['sourcePart']==sid+':part:'+ref)
                part['productionPrint']=dict(sticker,part='7695stk01-'+region,region=region)
            allocation.append({'id':'7695-official-decoration-installation','kind':'production-only official sticker allocation',
                'officialInstruction':'7695 p6 step7:43720/43721; p7 step9:44661 both sides; p7 step10:2431',
                'stickerSheet':'59619/4506049 (7695stk01)','frozenSourceOwnershipChanged':False})
        # Keep fallback data separate from the pinned/protected126-file baseline.
        fallback=source['verifiedFallbackFiles'];expected=source['expectedDependencies']
        studio=Path('/Applications/Studio 2.0/ldraw/UnOfficial/parts')
        additions=OUT/'dependencies/ldraw'
        for p in parts:
            f=p['file'];path=LIBRARY/'parts'/f
            if not path.exists():
                local=additions/f if (additions/f).exists() else studio/f
                if local.exists():fallback['parts/'+f]=str(local);expected[str(local)]=sha(local)
                else:gates.append({'gate':'EXTERNAL_CANONICAL_PART_REQUIRED','canonical':p['canonicalIdentity'],'file':f,'sourcePart':p['sourcePart']})
        source.update(parts=parts,verifiedFallbackFiles=fallback,expectedDependencies=expected,
            productionAssembly={'schema':'t084-production-assembly.v1','allocations':allocation,'donorOnly':donors,'selectedBodySourceParts':selected,
                'frozenManifestSha256':sha(ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json'),
                'completeTarget':not gates,'productionAccepted':False},blockingGeometryGates=gates,
            buildPurpose='COMPLETE_PRODUCTION_CANDIDATE' if not gates else 'INTERNAL_COMPLETE_ASSEMBLY_WORK_IN_PROGRESS')
        for p in [folder/'world-rows.json',folder/'production-tagged.mpd',Path(__file__)]:source['inputHashes'][str(p)]=sha(p)
        source['inputHashes'][str(ROOT/'tools/t084_production_batch/paint.py')]=sha(ROOT/'tools/t084_production_batch/paint.py')
        source['inputHashes'][str(ROOT/'tools/t084_production_batch/ink.py')]=sha(ROOT/'tools/t084_production_batch/ink.py')
        for part in parts:
            for field in ['productionPrint','coMoldReference']:
                if field in part:
                    reference=part[field];assert sha(reference['file'])==reference['sha256']
                    source['inputHashes'][str(ROOT/reference['file'])]=reference['sha256']
        write(folder/'production-assembly.json',source['productionAssembly']);write(folder/'input.json',source)
        entry.update(blockingGeometryGates=gates,canonicalComponentsStaged=len(parts),status='ASSEMBLY_REGISTERED',productionQa='PENDING_BUILD')
        print(sid,'production elements',len(parts),'specific remaining gates',len(gates))
    write(OUT/'batch-report.json',report)

if __name__=='__main__':prepare_assemblies()
