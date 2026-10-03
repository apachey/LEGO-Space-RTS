"""Private MPD preparation: one source placement per mesh, no render/animation."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_prepare import read_mpd, read_lxf, digest
from lego_flex_geometry import profile_for, sweep


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    prepared,library,blend=map(Path,args)
    data=json.loads(prepared.read_text());manual=data['manual']
    pair=data.get('source_pair');lxf_parts={}
    if pair:
        if digest(pair['path'])!=pair['sha256']:raise ValueError('paired LXF source changed')
        lxf_data,_=read_lxf(pair['path'])
        lxf_parts={p['id']:p for p in lxf_data['parts']}
        if set(pair['mpd_to_lxf'].values())!=set(lxf_parts):raise ValueError('paired LXF part identities changed')
    forward=manual['coordinate']['forward_source']
    axes={'-Z':Vector((0,0,-1)),'+Z':Vector((0,0,1)),'-X':Vector((-1,0,0)),'+X':Vector((1,0,0))}
    if forward not in axes: raise ValueError('forward axis requires explicit source review')
    f=axes[forward];up=Vector((0,-1,0));right=f.cross(up)
    scale=manual['coordinate']['world_units_per_stud_candidate']/20
    def convert(p): return Vector((p.dot(right),p.dot(f),p.dot(up)))*scale
    assert right.cross(f).dot(up)>0.999
    fmap={};colors={'16':(0.72,0.72,0.72,1)}
    for folder in ('parts','p','UnOfficial/parts','UnOfficial/p'):
        directory=library/folder
        for path in sorted(directory.rglob('*.dat')):
            fmap.setdefault(path.relative_to(directory).as_posix().lower(),path)
    for line in (library/'LDConfig.ldr').read_text(errors='replace').splitlines():
        w=line.split()
        if w[:2]==['0','!COLOUR'] and 'CODE' in w and 'VALUE' in w:
            value=w[w.index('VALUE')+1].lstrip('#');code=w[w.index('CODE')+1]
            colors[code]=tuple(int(value[i:i+2],16)/255 for i in (0,2,4))+(int(w[w.index('ALPHA')+1])/255 if 'ALPHA' in w else 1,)
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    source_collection=bpy.data.collections.new('SourcePose_UNCHANGED');bpy.context.scene.collection.children.link(source_collection)
    all_groups=manual['assemblies']+manual.get('containers',[])
    group_map={g['id']:g for g in all_groups};owner={p:g['id'] for g in manual['assemblies'] for p in g['members']}
    roots={}
    for g in all_groups:
        obj=bpy.data.objects.new('Assembly_'+g['id'],None);source_collection.objects.link(obj);roots[g['id']]=obj
        obj['relationship']=g['relationship'];obj['approval_status']=g.get('status','REVIEW_REQUIRED')
        obj['diagnostic_only']=bool(manual.get('diagnostic_only',False))
        obj['source_pose']='unchanged';obj['scale_status']='candidate'
    for g in all_groups:
        if g.get('parent'): roots[g['id']].parent=roots[g['parent']]
    def top(g):
        while group_map[g].get('parent'): g=group_map[g]['parent']
        return g
    asset_collections={}
    for gid in roots:
        if top(gid)==gid:
            col=bpy.data.collections.new('Source_'+gid);source_collection.children.link(col);asset_collections[gid]=col
    for gid,obj in roots.items():
        source_collection.objects.unlink(obj);asset_collections[top(gid)].objects.link(obj)
    materials={};cache={};objects=[];missing=set();library_used={}
    from lego_prepare import matrix,digest
    def rows(ref):
        if ref not in fmap:
            missing.add(ref);raise ValueError('missing LDraw reference '+ref)
        if ref not in cache:
            library_used[str(fmap[ref])]=digest(fmap[ref])
            cache[ref]=fmap[ref].read_text(encoding='utf-8-sig',errors='replace').splitlines()
        return cache[ref]
    def geometry(records,parent,inherited,stack,vertices,faces,face_colors):
        if len(stack)>32: raise ValueError('LDraw recursion limit')
        for raw in records:
            w=raw.split(maxsplit=14)
            if not w: continue
            if w[0]=='1':
                if len(w)!=15: raise ValueError('malformed library placement')
                ref=w[14].replace('\\','/').lower()
                if ref in stack: raise ValueError('cyclic part reference')
                c=inherited if w[1] in ('16','-1') else w[1]
                geometry(rows(ref),parent@Matrix(matrix(w[2:14])),c,stack+[ref],vertices,faces,face_colors)
            elif w[0] in ('3','4'):
                w=raw.split();n=3 if w[0]=='3' else 4
                nums=list(map(float,w[2:]));off=len(vertices)
                c=inherited if w[1] in ('16','-1') else w[1]
                vertices.extend(tuple(convert((parent@Vector((*nums[i:i+3],1))).to_3d())) for i in range(0,n*3,3))
                tris=[(0,1,2)] if n==3 else [(0,1,2),(0,2,3)]
                # Reflections reverse winding; recalc normals after assembly as well.
                if parent.to_3x3().determinant()<0: tris=[tuple(reversed(t)) for t in tris]
                faces.extend(tuple(off+x for x in t) for t in tris);face_colors.extend([c]*len(tris))
    for p in data['parts']:
        vertices=[];faces=[];fc=[];ref=p['design_id']
        lxf_part=lxf_parts.get(pair['mpd_to_lxf'][p['id']]) if pair else None
        if lxf_part and len(lxf_part['bones'])>1:
            surface=sweep(lxf_part,profile_for(lxf_part,ref,library))
            vertices=[tuple(convert(Vector((point[0]*25,-point[1]*25,-point[2]*25)))) for point in surface['vertices']]
            faces=surface['faces'];fc=[p['color']]*len(faces)
        else:
            geometry(rows(ref),Matrix(p['matrix']),p['color'],[ref],vertices,faces,fc)
        if not vertices: raise ValueError('placement has no geometry '+p['id'])
        mesh=bpy.data.meshes.new(p['id']);mesh.from_pydata(vertices,[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
        codes=list(dict.fromkeys(fc))
        for code in codes:
            if code not in colors: raise ValueError('unresolved LEGO colour '+code)
            if code not in materials:
                mat=bpy.data.materials.new('LDraw_'+code);mat.diffuse_color=colors[code];materials[code]=mat
            mesh.materials.append(materials[code])
        for poly,c in zip(mesh.polygons,fc):poly.material_index=codes.index(c)
        obj=bpy.data.objects.new('Part_'+p['id'].replace('/','_'),mesh);asset_collections[top(owner[p['id']])].objects.link(obj)
        obj.parent=roots[owner[p['id']]];obj['source_id']=p['id'];obj['source_part']=ref;obj['source_color']=p['color']
        if lxf_part:
            obj['lxf_source_id']=lxf_part['id'];obj['lxf_design_id']=lxf_part['design_id']
            obj['geometry_source']='LXF_BONE_SWEEP' if len(lxf_part['bones'])>1 else 'STUDIO_MPD'
        obj['source_matrix']=json.dumps(p['matrix']);obj['assembly_id']=owner[p['id']]
        obj['mechanical_nodes']=json.dumps([n['id'] for n in manual.get('mechanisms',[]) if p['id'] in n['members']])
        obj['lod_merge_key']=owner[p['id']]+'|'+obj['mechanical_nodes']
        objects.append(obj)
    origins={}
    for gid in roots:
        if top(gid)!=gid:continue
        vs=[v.co for obj in objects if top(obj['assembly_id'])==gid for v in obj.data.vertices]
        lo=Vector(tuple(min(v[i] for v in vs) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vs) for i in range(3)))
        origins[gid]=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    max_coordinate_error=0
    for obj in objects:
        shift=origins[top(obj['assembly_id'])]
        for v in obj.data.vertices:
            before=v.co.copy();v.co-=shift
            max_coordinate_error=max(max_coordinate_error,(v.co+shift-before).length)
    # Variant transforms are opt-in and source collection is never edited.
    for pose in manual.get('poses',[]):
        col=bpy.data.collections.new('Pose_'+pose['id']+'_'+pose['status']);bpy.context.scene.collection.children.link(col)
        col.hide_render=True;col.hide_viewport=True
        anchor=bpy.data.objects.new('PoseMetadata_'+pose['id'],None);col.objects.link(anchor)
        anchor['members']=json.dumps(pose['members']);anchor['transforms']=json.dumps(pose.get('transforms',{}))
        anchor['status']=pose['status']
        # Pending poses deliberately contain metadata only: no guessed geometry.
        if pose['status']=='CONFIRMED':
            for obj in objects:
                if obj['source_id'] in pose['members']:
                    clone=obj.copy();clone.data=obj.data.copy();col.objects.link(clone);clone.parent=None
                    transform=pose.get('transforms',{}).get(obj['source_id'])
                    if transform: clone.matrix_world=Matrix(transform)
    for node in manual.get('mechanisms',[]):
        anchor=bpy.data.objects.new('Mechanical_'+node['id'],None);source_collection.objects.link(anchor)
        anchor['description']=json.dumps(node);anchor['animation_enabled']=False
    bpy.context.scene['source_sha256']=data['source']['sha256']
    bpy.context.scene['scale_candidate']=manual['coordinate']['world_units_per_stud_candidate']
    bpy.context.scene['forward_source']=forward
    bpy.context.scene['diagnostic_only']=bool(data.get('diagnostic_only',False))
    bpy.context.scene['assembly_status']=data.get('status','REVIEW_REQUIRED')
    # Read-only layout uses collection instances, preserving identity source roots.
    review=bpy.data.scenes.new('Review_Preparation')
    cursor=0;layout=[]
    for gid,col in asset_collections.items():
        instance=bpy.data.objects.new('Review_'+gid,None);review.collection.objects.link(instance)
        vs=[v.co for o in objects if top(o['assembly_id'])==gid for v in o.data.vertices]
        width=max(v.x for v in vs)-min(v.x for v in vs);height=max(v.z for v in vs)
        instance.instance_type='COLLECTION';instance.instance_collection=col;instance.location.x=cursor+width/2
        layout.append((width,height));cursor+=width+1
    camera_data=bpy.data.cameras.new('ReviewCamera');camera=bpy.data.objects.new('ReviewCamera',camera_data);review.collection.objects.link(camera)
    span=max(cursor,max(h for w,h in layout)*2,3)
    target=Vector(((cursor-1)/2,0,max(h for w,h in layout)/2));camera.location=target+Vector((span*0.4,span*1.5,span));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera_data.type='ORTHO';camera_data.ortho_scale=span*1.3;review.camera=camera
    light_data=bpy.data.lights.new('ReviewLight','AREA');light_data.energy=700;light_data.size=6
    light=bpy.data.objects.new('ReviewLight',light_data);review.collection.objects.link(light);light.location=(2,-3,7)
    review.world=bpy.data.worlds.new('ReviewWorld');review.world.color=(0.18,0.18,0.18)
    review.render.engine='CYCLES';review.cycles.device='CPU';review.cycles.samples=12
    review.render.resolution_x=1000;review.render.resolution_y=700;review.render.resolution_percentage=100
    review.render.filepath=str(blend.parent/'preview.png');review.view_settings.view_transform='Standard'
    review['notice']=('DIAGNOSTIC ONLY — groups are preliminary and unapproved; .32 candidate; no game integration'
                      if data.get('diagnostic_only',False) else
                      'Private preparation only; .32 candidate; LXF decorations not mapped; embedded LDraw print geometry retained; no game integration')
    review['diagnostic_only']=bool(data.get('diagnostic_only',False))
    review['assembly_status']=data.get('status','REVIEW_REQUIRED')
    bpy.context.window.scene=review
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    checks={'no_missing_parts':not missing,'placement_conservation':len(objects)==len(data['parts']),
            'identity_roots':all(obj.matrix_world==Matrix.Identity(4) for obj in roots.values()),
            'source_pose_roundtrip':max_coordinate_error<1e-5,
            'ownership_retained':all(obj.get('lod_merge_key') for obj in objects),
            'ground_centred':all(abs(min(v.co.z for o in objects if top(o['assembly_id'])==gid for v in o.data.vertices))<1e-5 for gid in origins)}
    result={'part_count':len(objects),'checks':checks,'coordinate_error':max_coordinate_error,
            'diagnostic_only':bool(data.get('diagnostic_only',False)),
            'assembly_status':data.get('status','REVIEW_REQUIRED'),
            'library_parts_sha256':library_used,'blender_version':bpy.app.version_string,
            'assembly_origins_blender':{k:list(v) for k,v in origins.items()},
            'objects':[{'source_id':o['source_id'],'assembly':o['assembly_id'],'merge_key':o['lod_merge_key'],'vertices':len(o.data.vertices)} for o in objects]}
    (blend.parent/'blender-result.json').write_text(json.dumps(result,indent=2)+'\n')
    # Verify persisted IDs, pose matrices and ownership after opening the exact file.
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    reloaded={o.get('source_id'):o for o in bpy.data.objects if o.get('source_id') is not None}
    checks['saved_part_ids']=set(reloaded)=={p['id'] for p in data['parts']}
    checks['saved_source_matrices']=all(json.loads(reloaded[p['id']]['source_matrix'])==p['matrix'] for p in data['parts'])
    checks['saved_ownership']=all(reloaded[p['id']]['assembly_id']==owner[p['id']] for p in data['parts'])
    result['checks']=checks
    (blend.parent/'blender-result.json').write_text(json.dumps(result,indent=2)+'\n')
    if not all(checks.values()): raise ValueError('failed Blender checks '+repr(checks))
    print('LEGO BLENDER PASS '+json.dumps(checks))

main()
