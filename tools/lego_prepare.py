#!/usr/bin/env python3
"""Single-source, private LEGO preparation compiler. Standard library only."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import hashlib
import html
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

VERSION = 'lego-preparation.v1'

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)

def matrix(values, lxf=False):
    v = [float(x) for x in values]
    if len(v) != 12 or not all(math.isfinite(x) for x in v):
        raise ValueError('invalid/nonfinite source transform')
    if lxf:
        return [[v[0],v[3],v[6],v[9]], [v[1],v[4],v[7],v[10]],
                [v[2],v[5],v[8],v[11]], [0,0,0,1]]
    return [[v[3],v[4],v[5],v[0]], [v[6],v[7],v[8],v[1]],
            [v[9],v[10],v[11],v[2]], [0,0,0,1]]

def multiply(a,b):
    return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

IDENTITY = [[int(i==j) for j in range(4)] for i in range(4)]

def components(parts, links):
    parent = {p:p for p in parts}
    def root(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p
    for refs in links:
        if any(p not in parent for p in refs):
            raise ValueError('dangling part relationship')
        for p in refs[1:]:
            parent[root(p)] = root(refs[0])
    groups = defaultdict(list)
    for p in parts:
        groups[root(p)].append(p)
    return list(groups.values())

def read_lxf(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.upper().endswith('.LXFML')]
        if len(names)!=1: raise ValueError('expected one LXFML document')
        root = ET.fromstring(z.read(names[0]))
        thumbnail = z.read('IMAGE100.PNG') if 'IMAGE100.PNG' in z.namelist() else None
    parts, bones, rigids, joints, links = {}, {}, {}, [], []
    for brick in root.iter('Brick'):
        for p in brick.findall('Part'):
            pid = 'part:' + p.attrib['refID']
            if pid in parts: raise ValueError('duplicate source part ID')
            bs = []
            for b in p.findall('Bone'):
                bid = b.attrib['refID']
                if bid in bones: raise ValueError('duplicate bone ID')
                bones[bid] = pid
                bs.append({'id':bid, 'raw_transform':b.attrib['transformation'],
                           'matrix':matrix(b.attrib['transformation'].split(','),True)})
            if not bs: raise ValueError('part has no transform')
            parts[pid] = {'id':pid, 'design_id':p.attrib['designID'],
                          'brick_id':brick.get('refID'), 'materials_raw':p.get('materials',''),
                          'decoration_raw':p.get('decoration'), 'bones':bs,
                          'matrix':bs[0]['matrix'], 'source_units':'LDD unit (0.8 per stud)'}
    for n in root.iter('Rigid'):
        rid = n.attrib['refID']
        if rid in rigids: raise ValueError('duplicate rigid ID')
        ids = n.get('boneRefs','').split(',')
        if any(x not in bones for x in ids): raise ValueError('dangling rigid bone')
        refs = list(dict.fromkeys(bones[x] for x in ids))
        rigids[rid] = {'id':rid, 'members':refs, 'bone_refs':ids,
                      'raw_transform':n.attrib['transformation'],
                      'matrix':matrix(n.attrib['transformation'].split(','),True)}
        links.append(refs)
    for i,n in enumerate(root.iter('Joint')):
        endpoints = [dict(x.attrib) for x in n.findall('RigidRef')]
        if len(endpoints)!=2 or any(x['rigidRef'] not in rigids for x in endpoints):
            raise ValueError('invalid joint endpoints')
        refs = list(dict.fromkeys(p for e in endpoints for p in rigids[e['rigidRef']]['members']))
        links.append(refs)
        points=[];axes=[]
        for endpoint in endpoints:
            vectors={key:[float(x) for x in endpoint[key].split(',')] for key in ('a','z','t')}
            if any(len(v)!=3 or not all(math.isfinite(x) for x in v) for v in vectors.values()): raise ValueError('invalid joint vector')
            m=rigids[endpoint['rigidRef']]['matrix'];t=vectors['t'];a=vectors['a']
            points.append([sum(m[row][k]*t[k] for k in range(3))+m[row][3] for row in range(3)])
            axes.append([sum(m[row][k]*a[k] for k in range(3)) for row in range(3)])
        joints.append({'id':f'joint:{i}', 'motion':n.get('type'), 'endpoints_source_local':endpoints,
                       'members':refs, 'connection_points_source':points, 'axes_source_candidate':axes,
                       'axis_semantics':'LXF a vector; verify connector semantics before production pivot',
                       'source_units':'LDD unit (0.8 per stud)', 'future_pivot':f'Pivot_SourceJoint_{i}', 'future_sockets':[],
                       'physical_evidence':'source_joint_candidate',
                       'official_motion':None, 'approved_game_motion':None,
                       'proposal':None, 'limits':None, 'pivot':None, 'sockets':[],
                       'status':'REVIEW_REQUIRED', 'animation_enabled':False})
    groups = []
    def walk(n,path_id):
        for i,g in enumerate(n.findall('Group')):
            gid=f'{path_id}/{i}'
            refs=['part:'+x for x in g.get('partRefs','').split(',') if x]
            if any(x not in parts for x in refs): raise ValueError('dangling authored group')
            groups.append({'id':gid,'members':refs,'attributes':dict(g.attrib),'relationship':'unknown'})
            walk(g,gid)
    for i,n in enumerate(root.iter('GroupSystem')): walk(n,f'group:{i}')
    return {'format':'LXF','parts':list(parts.values()), 'authored_groups':groups,
            'rigids':list(rigids.values()), 'mechanical_candidates':joints,
            'connected_candidates':components(parts,links), 'submodels':[]},thumbnail

def read_mpd(path):
    if path.suffix.lower()=='.io':
        with zipfile.ZipFile(path) as z: text=z.read('model.ldr').decode('utf-8-sig')
    else: text=path.read_text(encoding='utf-8-sig')
    files, current = {}, '(implicit)'
    for raw in text.splitlines():
        if raw.upper().startswith('0 FILE '):
            current=raw[7:].strip().replace('\\','/').lower()
            if current in files: raise ValueError('duplicate MPD subfile')
            files[current]=[]
        elif raw.upper().startswith('0 NOFILE'): current='(implicit)'
        else: files.setdefault(current,[]).append(raw)
    files={k:v for k,v in files.items() if v}
    if not files: raise ValueError('empty MPD')
    main=next(iter(files));parts=[];groups=[]
    def walk(name,parent,color,trail,stack):
        if name in stack or len(stack)>32: raise ValueError('cyclic/deep MPD submodel')
        ordinal=0;members=[]
        for raw in files[name]:
            f=raw.split(maxsplit=14)
            if not f or f[0]!='1': continue
            if len(f)!=15: raise ValueError('malformed type-1 placement')
            ref=f[14].replace('\\','/').lower();pid=f'{trail}/{ordinal}';ordinal+=1
            col=color if f[1] in ('16','-1') else f[1]
            mat=multiply(parent,matrix(f[2:14]))
            if ref in files:
                child=walk(ref,mat,col,pid,stack+[name]);members+=child
                groups.append({'id':pid,'name':ref,'members':child,'relationship':'unknown',
                               'source_placement_row':raw,'matrix_world':mat,'matrix_local':matrix(f[2:14]),'parent_submodel':name})
            else:
                parts.append({'id':pid,'design_id':ref,'color':col,'matrix':mat,
                              'source_row':raw,'source_units':'LDU (20 per stud)','submodel':name})
                members.append(pid)
        return members
    walk(main,IDENTITY,'16','placement',[])
    return {'format':'MPD','parts':parts,'authored_groups':groups,'submodels':list(files),
            'rigids':[],'mechanical_candidates':[], 'connected_candidates':[]},None

def load(path):
    return read_lxf(path) if path.suffix.lower()=='.lxf' else read_mpd(path)

def validate(data, override):
    parts={p['id']:p for p in data['parts']}
    coordinate=override.get('coordinate',{})
    scale=coordinate.get('world_units_per_stud_candidate',0.32)
    if not math.isfinite(scale) or scale<=0: raise ValueError('invalid scale candidate')
    if len(parts)!=len(data['parts']) or not parts: raise ValueError('empty/duplicate inventory')
    expected=override.get('part_identity',{})
    actual={k:[p['design_id'],p.get('materials_raw',p.get('color'))] for k,p in parts.items()}
    if expected and expected!=actual: raise ValueError('part IDs/designs/colours changed: review sidecar; no silent rebinding')
    groups=override.get('assemblies',[])
    seen=[]; containers=override.get('containers',[])
    all_groups=groups+containers
    gids={g['id'] for g in all_groups}
    if len(gids)!=len(all_groups): raise ValueError('duplicate assembly ID')
    for g in all_groups:
        if g['relationship'] not in ('independent','module','figure','accessory','unknown'):
            raise ValueError('invalid assembly relationship')
        if g.get('parent') is not None and g['parent'] not in gids: raise ValueError('dangling assembly parent')
        if g['relationship'] in ('module','accessory') and not g.get('parent'): raise ValueError('module/accessory requires parent')
        visited={g['id']};parent=g.get('parent')
        while parent:
            if parent in visited: raise ValueError('cyclic assembly relationship')
            visited.add(parent); parent=next(x for x in all_groups if x['id']==parent).get('parent')
        if g in containers: continue
        if not g['members'] or any(p not in parts for p in g['members']): raise ValueError('empty/dangling assembly member')
        seen+=g['members']
    if groups and (len(seen)!=len(set(seen)) or set(seen)!=set(parts)):
        raise ValueError('assemblies must partition every source part exactly once')
    poses=override.get('poses',[])
    mechanisms=override.get('mechanisms',[])
    for records in (poses,mechanisms):
        if len({r['id'] for r in records})!=len(records): raise ValueError('duplicate pose/mechanism ID')
    for pose in poses:
        if pose.get('status') not in ('CONFIRMED','REVIEW_REQUIRED'): raise ValueError('invalid pose status')
        if any(p not in parts for p in pose['members']): raise ValueError('dangling pose member')
        for p,m in pose.get('transforms',{}).items():
            if p not in pose['members'] or len(m)!=4 or any(len(r)!=4 for r in m) or not all(math.isfinite(v) for r in m for v in r):
                raise ValueError('invalid pose transform')
        if any(m[3]!=[0,0,0,1] for m in pose.get('transforms',{}).values()): raise ValueError('pose must use homogeneous matrix')
        if pose.get('transforms') and (pose.get('status')!='CONFIRMED' or not pose.get('evidence')):
            raise ValueError('unconfirmed pose transformation')
    for node in mechanisms:
        if not node['members'] or any(p not in parts for p in node['members']): raise ValueError('dangling mechanical member')
        if node.get('fixed_members') is not None and any(p not in parts for p in node['fixed_members']): raise ValueError('dangling fixed member')
        if set(node['members']) & set(node.get('fixed_members',[])): raise ValueError('fixed/moving overlap')
        if node.get('animation_enabled'): raise ValueError('T087 animation is out of scope')
        for key in ('pivot_source','axis_source'):
            v=node.get(key)
            if v is not None and (len(v)!=3 or not all(math.isfinite(x) for x in v)): raise ValueError('invalid mechanical vector')
        axis=node.get('axis_source')
        if axis is not None and abs(sum(x*x for x in axis)-1)>1e-5: raise ValueError('axis must be normalized')
    return {'part_count':len(parts), 'part_identity':True, 'partition':True,
            'references':True, 'finite_transforms':True, 'source_pose_preserved':True}

def diagnostic_assemblies(data):
    """Build a review-only partition from authored MPD submodels.

    A single whole-model group is used when Studio exported a flat MPD. This
    is only a scene organization aid; it makes no semantic/independence claim.
    """
    by_submodel=defaultdict(list)
    for part in data['parts']:
        by_submodel[part.get('submodel') or 'whole-source'].append(part['id'])
    return [{'id':f'diagnostic-{i:02d}', 'name':name,
             'members':members, 'relationship':'unknown', 'parent':None,
             'status':'REVIEW_REQUIRED',
             'evidence':'Diagnostic grouping from authored Studio MPD submodel; not designer-confirmed.'}
            for i,(name,members) in enumerate(sorted(by_submodel.items()))]

def validate_blender_mode(data, diagnostic_preview=False):
    if data['format']!='MPD':
        raise ValueError('Blender needs Studio MPD/io input')
    if data['status']!='SPLIT_CONFIRMED':
        if not (diagnostic_preview and data['status']=='DIAGNOSTIC_ONLY_REVIEW_REQUIRED'):
            raise ValueError('Blender needs confirmed partition; diagnostic preview is a separate mode')
    pair=data.get('source_pair')
    if pair and pair['audit_status']!='CONTROL_MATCH' and not diagnostic_preview:
        raise ValueError('LXF/MPD unresolved geometry audit; production Blender import blocked')
    if not pair and any(p['design_id'] in ('76260.dat','76270.dat') for p in data['parts']):
        raise ValueError('flexible MPD hose requires --lxf-source; rigid Studio export loses Bone pose')

def validate_lod_membership(data, meshes):
    """Accept omission at lower LOD; prohibit merging across semantic owners."""
    owner={p:g['id'] for g in data['manual']['assemblies'] for p in g['members']}
    nodes={p:tuple(sorted(n['id'] for n in data['manual'].get('mechanisms',[]) if p in n['members'])) for p in owner}
    seen=[]
    for mesh in meshes:
        members=mesh['source_members']
        if not members or any(p not in owner for p in members): raise ValueError('LOD has unknown membership')
        keys={(owner[p],nodes[p]) for p in members}
        if len(keys)!=1: raise ValueError('LOD merges across assembly/mechanical boundary')
        if tuple(mesh.get('mechanical_nodes',[]))!=next(iter(keys))[1]: raise ValueError('LOD loses mechanical ownership')
        seen+=members
    if len(seen)!=len(set(seen)): raise ValueError('LOD assigns source part twice')
    return True

def report(data,out,thumbnail):
    if thumbnail: (out/'source-thumbnail.png').write_bytes(thumbnail)
    parts={p['id']:p for p in data['parts']}
    pts=[(p['matrix'][0][3],p['matrix'][2][3]) for p in parts.values()]
    lo=[min(p[i] for p in pts) for i in (0,1)];span=max(max(p[i] for p in pts)-lo[i] for i in (0,1)) or 1
    groups=data['manual'].get('assemblies') or [{'id':f'candidate:{i}', 'members':v, 'relationship':'unknown'} for i,v in enumerate(data['connected_candidates'])]
    owners={p:i for i,g in enumerate(groups) for p in g['members']}
    dots=[]
    for p,(x,y) in zip(parts.values(),pts):
        color=f'hsl({owners.get(p["id"],0)*71%360} 65% 40%)'
        dots.append(f'<circle cx="{30+(x-lo[0])/span*700:.2f}" cy="{30+(y-lo[1])/span*500:.2f}" r="4" fill="{color}"><title>{html.escape(p["id"]+" "+p["design_id"])}</title></circle>')
    rows=''.join(f'<tr><td>{html.escape(g["id"])}</td><td>{len(g["members"])}</td><td>{html.escape(g["relationship"])}</td><td>{html.escape(str(g.get("faction","unknown")))}</td></tr>' for g in groups)
    notes=''.join('<li>'+html.escape(n)+'</li>' for n in data['manual'].get('review_notes',[]))
    content=f'''<!doctype html><meta charset="utf-8"><title>LEGO source review</title><style>body{{font:17px system-ui;max-width:1000px;margin:32px auto;background:#eee;color:#222}}td,th{{padding:8px;text-align:left}}svg{{background:white}}img{{width:256px;image-rendering:auto}}</style><h1>{html.escape(data['source']['name'])}</h1><p>{len(parts)} деталей · {len(data['authored_groups'])} авторських груп · {len(data['mechanical_candidates'])} зв’язків. {data['status']}</p><p>Кольори на схемі позначають групи, не LEGO-кольори. Це карта центрів деталей згори, не рендер геометрії.</p>{'<img src="source-thumbnail.png" alt="Прев’ю вихідного LXF">' if thumbnail else ''}<svg viewBox="0 0 760 560">{''.join(dots)}</svg><table><tr><th>Група</th><th>Деталі</th><th>Зв’язок</th><th>Фракція-кандидат</th></tr>{rows}</table><ul>{notes}</ul><p>Нейтральні пози, точні осі та межі руху потребують підтвердження. Анімації вимкнено. Повний опис деталей: prepared.json; ручні зміни: overrides.json.</p>'''
    (out/'review.html').write_text(content)

def bounded_run(command,seconds,log):
    start=time.monotonic()
    log=Path(log)
    stage_path=log.with_suffix('.stage.json')
    write(stage_path,{'status':'RUNNING','timeout_seconds':seconds})
    with open(log,'w') as f:
        process=subprocess.Popen(command,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        try: code=process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            import signal
            os.killpg(process.pid,signal.SIGKILL);process.wait()
            write(stage_path,{'status':'TIMEOUT','seconds':round(time.monotonic()-start,3),'timeout_seconds':seconds})
            raise RuntimeError(f'Blender timeout after {seconds}s; no retry; see {log}')
    write(stage_path,{'status':'PASS' if code==0 else 'FAIL','seconds':round(time.monotonic()-start,3),'exit_code':code})
    if code: raise RuntimeError(f'Blender exit {code}; no retry; see {log}')
    return round(time.monotonic()-start,3)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('--output',required=True,type=Path)
    ap.add_argument('--overrides',type=Path);ap.add_argument('--blender',type=Path)
    ap.add_argument('--ldraw',type=Path,default=Path('/Applications/Studio 2.0/ldraw'))
    ap.add_argument('--preview',action='store_true',help='bounded CPU Cycles render of preparation only')
    ap.add_argument('--diagnostic-preview',action='store_true',help='allow a review-only Blender preview with unconfirmed MPD grouping; never authorizes production export')
    ap.add_argument('--timeout',type=int,default=180);ap.add_argument('--force',action='store_true')
    ap.add_argument('--lxf-source',type=Path,help='Original LXF Bone source paired to this Stud.io MPD by verified root order')
    args=ap.parse_args()
    if args.preview and not args.blender: ap.error('--preview requires --blender')
    if args.diagnostic_preview and (not args.blender or not args.preview): ap.error('--diagnostic-preview requires both --blender and --preview')
    if args.timeout<=0: ap.error('--timeout must be positive')
    source=args.source.resolve();out=args.output.resolve()
    if source==out or source in [out/name for name in ('prepared.json','overrides.json','review.html','source-thumbnail.png','prepared.blend','blender-result.json','timings.json','blender.log')]:
        raise ValueError('output would overwrite the source')
    out.mkdir(parents=True,exist_ok=True);manual_path=args.overrides or out/'overrides.json'
    start=time.monotonic();stage=[];source_hash=digest(source)
    data,thumbnail=load(source)
    stage.append({'stage':'parse','seconds':round(time.monotonic()-start,3)})
    if not manual_path.exists():
        write(manual_path,{'schema':VERSION,'source_sha256':source_hash,'part_identity':{p['id']:[p['design_id'],p.get('materials_raw',p.get('color'))] for p in data['parts']},
                           'assemblies':[], 'poses':[], 'mechanisms':[], 'review_notes':[],
                           'coordinate':{'forward_source':None,'world_units_per_stud_candidate':0.32}})
    manual=json.loads(manual_path.read_text())
    diagnostic_mode=args.diagnostic_preview and data['format']=='MPD'
    if diagnostic_mode and (not manual.get('assemblies') or any(g.get('status')!='CONFIRMED' for g in manual['assemblies'])):
        manual=dict(manual)
        manual['assemblies']=manual.get('assemblies') or diagnostic_assemblies(data)
        manual['diagnostic_only']=True
    checks=validate(data,manual)
    source_pair=None
    if args.lxf_source:
        if data['format']!='MPD':raise ValueError('--lxf-source requires Studio MPD input')
        from lego_geometry_diagnostic import run as geometry_audit, mpd_root_rows
        lxf_path=args.lxf_source.resolve();lxf_data,_=read_lxf(lxf_path)
        roots,_=mpd_root_rows(source)
        if len(roots)!=len(data['parts']) or len(roots)!=len(lxf_data['parts']):
            raise ValueError('LXF/MPD root-part count mismatch; pairing blocked')
        audit=geometry_audit(lxf_path,Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json'),source)
        if not audit['studio_mpd']['paired_by_order']:raise ValueError('LXF/MPD order not corroborated by transforms')
        source_pair={'path':str(lxf_path),'sha256':digest(lxf_path),
                     'mpd_to_lxf':{p['id']:lxf_data['parts'][i]['id'] for i,p in enumerate(data['parts'])},
                     'audit_status':'REVIEW_REQUIRED' if audit['studio_mpd']['outlier_transforms'] or audit['studio_mpd']['mapping_not_comparable'] else 'CONTROL_MATCH',
                     'transform_outliers':len(audit['studio_mpd']['outlier_transforms']),
                     'unverified_variants':len(audit['studio_mpd']['mapping_not_comparable'])}
        if len(source_pair['mpd_to_lxf'])!=len(data['parts']):raise ValueError('nonunique MPD part identities')
    if data['format']=='MPD' and manual.get('source_sha256')!=source_hash:
        raise ValueError('MPD revision changed: review placement identities and update source_sha256 in overrides')
    if manual.get('schema')!=VERSION: raise ValueError('unsupported override schema')
    status='REVIEW_REQUIRED' if not manual.get('assemblies') or any(g.get('status')!='CONFIRMED' for g in manual['assemblies']) else 'SPLIT_CONFIRMED'
    if diagnostic_mode and status!='SPLIT_CONFIRMED':status='DIAGNOSTIC_ONLY_REVIEW_REQUIRED'
    data.update({'schema':VERSION,'source':{'name':source.name,'path':str(source),'sha256':source_hash},
                 'manual':manual, 'checks':checks,'status':status,
                 'diagnostic_only':bool(manual.get('diagnostic_only',False))})
    if source_pair:data['source_pair']=source_pair
    write(out/'prepared.json',data);report(data,out,thumbnail)
    stage.append({'stage':'classify_validate_report','seconds':round(time.monotonic()-start-stage[0]['seconds'],3)})
    if args.blender:
        validate_blender_mode(data,args.diagnostic_preview)
        script=Path(__file__).parent/'blender/import_lego_prepared.py'
        paired_rules=''.join(digest(Path(__file__).with_name(name)) for name in
                             ('lego-geometry-corrections.json','lego-variant-evidence.json')) if source_pair else ''
        fingerprint=hashlib.sha256((source_hash+digest(manual_path)+digest(script)+digest(__file__)+digest(Path(__file__).with_name('lego_flex_geometry.py'))+
                                   ('diagnostic-preview' if args.diagnostic_preview else 'production')+
                                   (source_pair['sha256'] if source_pair else '')+paired_rules+
                                   str(args.ldraw.resolve())+digest(args.blender)).encode()).hexdigest()
        cached=out/'blender-result.json';blend=out/'prepared.blend'
        previous=json.loads(cached.read_text()) if cached.exists() else {}
        if not args.force and previous.get('fingerprint')==fingerprint and blend.exists() and previous.get('blend_sha256')==digest(blend) and all(Path(p).is_file() and digest(p)==h for p,h in previous.get('library_parts_sha256',{}).items()):
            stage.append({'stage':'blender','seconds':0,'status':'CACHE_HIT'})
        else:
            seconds=bounded_run([str(args.blender),'--background','--factory-startup','--python-exit-code','1','--python',str(script),'--',str(out/'prepared.json'),str(args.ldraw),str(blend)],args.timeout,out/'blender.log')
            result=json.loads(cached.read_text())
            if result.get('part_count')!=len(data['parts']) or not all(result['checks'].values()): raise ValueError('Blender integrity failed')
            result.update({'fingerprint':fingerprint,'blend_sha256':digest(blend)});write(cached,result)
            stage.append({'stage':'blender','seconds':seconds,'status':'PASS'})
    if args.preview:
        render_script=Path(__file__).parent/'blender/render_lego_prepared.py'
        seconds=bounded_run([str(args.blender),'--background',str(out/'prepared.blend'),'--python-exit-code','1','--python',str(render_script),'--',str(out/'preview.png')],args.timeout,out/'preview.log')
        stage.append({'stage':'cpu_preview','seconds':seconds,'status':'PASS'})
    if digest(source)!=source_hash: raise ValueError('source changed during run')
    timing={'stages':stage,'total_seconds':round(time.monotonic()-start,3),'source_sha256':source_hash}
    write(out/'timings.json',timing)
    with (out/'runs.jsonl').open('a') as history: history.write(json.dumps(timing)+'\n')
    print(json.dumps({'status':data['status'],'diagnostic_only':data['diagnostic_only'],'parts':len(data['parts']),'components':[len(g) for g in data['connected_candidates']], 'stages':stage},ensure_ascii=False))

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print(f'LEGO PREPARATION FAIL: {exc}',file=sys.stderr);sys.exit(1)
