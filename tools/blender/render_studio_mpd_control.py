"""Render selected top-level Studio MPD placements with exact LDraw geometry."""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

source, mpd, library, selection, destination = map(Path, sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_geometry_diagnostic import mpd_root_rows
from lego_prepare import read_lxf
from lego_flex_geometry import profile_for, sweep

data,_=read_lxf(source);placements,embedded=mpd_root_rows(mpd)
if len(placements)!=len(data['parts']):
    raise ValueError(f'Studio root placement count {len(placements)} != LXF Part count {len(data["parts"])}; ID pairing blocked')
request=json.loads(selection.read_text());indices=request['part_indices']
catalog_groups=request.get('catalog_groups',[])
catalog_by_index={i:g['id'] for g in catalog_groups for i in g['part_indices']}
if catalog_groups and (len(catalog_by_index)!=sum(len(g['part_indices']) for g in catalog_groups) or set(catalog_by_index)!=set(indices)):
    raise ValueError('catalog groups must partition selected source parts')
view_sign=-1 if request.get('reverse_views',False) else 1
side_sign=-1 if request.get('studio_right_camera',False) else view_sign
highlight_indices={i for i in indices if data['parts'][i]['id'] in request.get('highlight_part_ids',[])}
if not indices or len(indices)!=len(set(indices)) or any(not isinstance(i,int) or i<0 or i>=len(placements) for i in indices):
    raise ValueError('invalid/duplicate selection indices')
paths={}
for folder in ('parts','p','UnOfficial/parts','UnOfficial/p'):
    directory=library/folder
    if not directory.is_dir():continue
    for p in directory.rglob('*.dat'):
        paths.setdefault(p.relative_to(directory).as_posix().lower(),p)
        paths.setdefault(p.name.lower(),p)
colors={}
for raw in (library/'LDConfig.ldr').read_text(errors='replace').splitlines():
    w=raw.split()
    if w[:2]==['0','!COLOUR'] and 'CODE' in w and 'VALUE' in w:
        value=w[w.index('VALUE')+1].lstrip('#')
        if len(value)!=6:continue
        alpha=int(w[w.index('ALPHA')+1])/255 if 'ALPHA' in w else 1.0
        colors[w[w.index('CODE')+1]]=tuple(int(value[i:i+2],16)/255 for i in (0,2,4))+(alpha,)
records_cache={};used_files={};missing=[];verts_by_color={};faces_by_color={};part_geometry={};flex_surfaces=[];flex_unconfirmed=[]
reference_verts_by_color={};reference_faces_by_color={};highlight_points={}
def records(name):
    key=name.replace('\\','/').lower()
    if key in embedded:return embedded[key]
    path=paths.get(key) or paths.get(key.rsplit('/',1)[-1])
    if path is None:raise ValueError('unresolved LDraw geometry reference: '+key)
    if key not in records_cache:
        records_cache[key]=path.read_text(encoding='utf-8-sig',errors='replace').splitlines()
        used_files[key]=str(path)
    return records_cache[key]
def placement_matrix(w):
    v=list(map(float,w[2:14]))
    if len(v)!=12 or not all(math.isfinite(x) for x in v):raise ValueError('invalid LDraw placement matrix')
    return Matrix(((v[3],v[4],v[5],v[0]),(v[6],v[7],v[8],v[1]),(v[9],v[10],v[11],v[2]),(0,0,0,1)))
def convert(point):
    # T081 candidate scale: 20 LDU per stud, 0.32 world units per stud.
    return (point.x*0.016,-point.z*0.016,-point.y*0.016)
def collect(rows,parent,inherited,stack,part_index,reference=False):
    if len(stack)>40:raise ValueError('LDraw recursion depth exceeded')
    for raw in rows:
        w=raw.split(maxsplit=14)
        if not w or w[0]=='0':continue
        if w[0]=='1':
            if len(w)!=15:raise ValueError('malformed LDraw reference')
            ref=w[14].replace('\\','/').lower()
            if ref in stack:raise ValueError('cyclic LDraw reference '+ref)
            color=inherited if w[1] in ('16','-1') else w[1]
            collect(records(ref),parent@placement_matrix(w),color,stack+[ref],part_index,reference)
        elif w[0] in ('3','4'):
            v=raw.split();n=3 if w[0]=='3' else 4
            if len(v)<2+3*n:raise ValueError('malformed LDraw face')
            color=inherited if v[1] in ('16','-1') else v[1]
            if color not in colors:raise ValueError('unresolved LDraw colour '+color)
            nums=list(map(float,v[2:2+3*n]))
            target_vs=reference_verts_by_color if reference else verts_by_color
            target_fs=reference_faces_by_color if reference else faces_by_color
            key=(catalog_by_index[part_index],color) if catalog_groups and not reference else color
            vs=target_vs.setdefault(key,[]);fs=target_fs.setdefault(key,[]);off=len(vs)
            points=[convert((parent@Vector((nums[i],nums[i+1],nums[i+2],1))).to_3d()) for i in range(0,3*n,3)]
            vs.extend(points)
            if not reference and part_index in highlight_indices:highlight_points.setdefault(part_index,[]).extend(points)
            fs.append((off,off+1,off+2))
            if n==4:fs.append((off,off+2,off+3))
            part_geometry[part_index]=part_geometry.get(part_index,0)+n-2
for idx in indices:
    row=placements[idx];ref=row[14].replace('\\','/').lower();color=row[1]
    part=data['parts'][idx]
    if len(part['bones'])>1:
        if request.get('matched_mpd_reference'):
            collect(records(ref),placement_matrix(row),color,[ref],idx,reference=True)
        try:
            profile=profile_for(part,ref,library)
            surface=sweep(part,profile)
            flex_surfaces.append((idx,color,surface))
            part_geometry[idx]=len(surface['faces'])*2
        except ValueError as exc:
            flex_unconfirmed.append((idx,color,str(exc)))
            part_geometry[idx]=0
    else:
        collect(records(ref),placement_matrix(row),color,[ref],idx)
if set(part_geometry)!=set(indices):raise ValueError('one or more selected Studio MPD placements have no triangle geometry')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
all_points=[]
catalog_objects={g['id']:[] for g in catalog_groups};catalog_bounds={}
def include_bounds(group,points):
    if group not in catalog_bounds:catalog_bounds[group]=[Vector(points[0]),Vector(points[0])]
    low,high=catalog_bounds[group]
    for point in points:
        for axis in range(3):
            low[axis]=min(low[axis],point[axis]);high[axis]=max(high[axis],point[axis])
for key,vs in verts_by_color.items():
    color=key[1] if catalog_groups else key
    group=key[0] if catalog_groups else None
    fs=faces_by_color[key];mesh=bpy.data.meshes.new('Studio_'+str(key))
    mesh.from_pydata(vs,[],fs);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    mat=bpy.data.materials.new('LDraw_'+(group+'_' if group else '')+color);mat.diffuse_color=colors[color];mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    if shader:shader.inputs['Base Color'].default_value=colors[color];shader.inputs['Alpha'].default_value=colors[color][3]
    mesh.materials.append(mat);obj=bpy.data.objects.new('Geometry_'+(group+'_' if group else '')+color,mesh);bpy.context.collection.objects.link(obj)
    if group:catalog_objects[group].append(obj);include_bounds(group,vs)
    all_points.extend(Vector(p) for p in vs)
for color,vs in reference_verts_by_color.items():
    mesh=bpy.data.meshes.new('Studio_MPDBoneLoss_'+color)
    mesh.from_pydata(vs,[],reference_faces_by_color[color]);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    mat=bpy.data.materials.get('LDraw_'+color)
    if mat is None:
        mat=bpy.data.materials.new('LDraw_'+color);mat.diffuse_color=colors[color];mat.use_nodes=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        if shader:shader.inputs['Base Color'].default_value=colors[color]
    mesh.materials.append(mat)
    obj=bpy.data.objects.new('Studio_MPDBoneLoss_'+color,mesh);bpy.context.collection.objects.link(obj)
    obj.hide_render=True
    all_points.extend(Vector(p) for p in vs)
for idx,color,surface in flex_surfaces:
    part_id=data['parts'][idx]['id']
    group=catalog_by_index.get(idx)
    vs=[(p[0]*0.4,p[2]*0.4,p[1]*0.4) for p in surface['vertices']]
    mesh=bpy.data.meshes.new('LXF_Flex_'+part_id)
    mesh.from_pydata(vs,[],surface['faces']);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    mat=bpy.data.materials.get('LDraw_'+(group+'_' if group else '')+color)
    if mat is None:
        if color not in colors:raise ValueError('unresolved LDraw colour '+color)
        mat=bpy.data.materials.new('LDraw_'+(group+'_' if group else '')+color);mat.diffuse_color=colors[color];mat.use_nodes=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        if shader:shader.inputs['Base Color'].default_value=colors[color]
    mesh.materials.append(mat)
    obj=bpy.data.objects.new('LXF_Flex_'+part_id,mesh);bpy.context.collection.objects.link(obj)
    if group:catalog_objects[group].append(obj);include_bounds(group,vs)
    all_points.extend(Vector(p) for p in vs)
for idx,color,reason in flex_unconfirmed:
    part=data['parts'][idx]
    curve=bpy.data.curves.new('UNCONFIRMED_Bones_'+part['id'],'CURVE')
    curve.dimensions='3D';curve.bevel_depth=0.025;curve.bevel_resolution=3
    spline=curve.splines.new('POLY');spline.points.add(len(part['bones'])-1)
    for point,bone in zip(spline.points,part['bones']):
        m=bone['matrix'];pos=(m[0][3]*0.4,m[2][3]*0.4,m[1][3]*0.4)
        point.co=(*pos,1.0);all_points.append(Vector(pos))
    mat=bpy.data.materials.new('UNCONFIRMED_'+part['id']);mat.diffuse_color=(1.0,0.05,0.05,1.0)
    curve.materials.append(mat)
    obj=bpy.data.objects.new('UNCONFIRMED_Bones_'+part['id'],curve);bpy.context.collection.objects.link(obj)
    group=catalog_by_index.get(idx)
    if group:catalog_objects[group].append(obj)
lo=Vector(tuple(min(v[i] for v in all_points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in all_points) for i in range(3)))
center=(lo+hi)/2;size=hi-lo;span=max(size.x,size.y,size.z,0.5)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=900;scene.render.resolution_y=700
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.world.color=(0.18,0.18,0.18)
scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast'
if request.get('diagnostic_light_background'):
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.78,0.84,0.88,1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.8
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode='RGB'
destination.mkdir(parents=True,exist_ok=True)
camera_data=bpy.data.cameras.new('OrthographicReference');camera=bpy.data.objects.new('OrthographicReference',camera_data)
scene.collection.objects.link(camera);camera_data.type='ORTHO';camera_data.ortho_scale=span*1.35;scene.camera=camera
light_data=bpy.data.lights.new('ControlKey','AREA');light=bpy.data.objects.new('ControlKey',light_data)
# Large controls need lower irradiance: the old quadratic 120 coefficient
# clipped dark LEGO colours to white at hangar scale.
scene.collection.objects.link(light);light_data.energy=max(150,span*span*(20 if span>4 else 120));light_data.size=span*1.4
def diagnostic_material(name,rgba):
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*rgba[:3],1);mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear();outnode=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value=(*rgba[:3],1);em.inputs['Strength'].default_value=1.4
    mat.node_tree.links.new(em.outputs[0],outnode.inputs['Surface'])
    return mat
marker_mats={};marker_objects={}
for marker in request.get('markers',[]):
    rgba=tuple(marker['color']);key=str(rgba)
    if key not in marker_mats:marker_mats[key]=diagnostic_material('Marker_'+str(len(marker_mats)),rgba)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=marker.get('radius',0.10),location=marker['world'])
    obj=bpy.context.object;obj.name='Diagnostic_'+marker['id'];obj.data.materials.append(marker_mats[key])
    obj.hide_render=bool(marker.get('focus_only',False));marker_objects[marker['id']]=obj
for idx,points in highlight_points.items():
    p=data['parts'][idx];v=[Vector(x) for x in points]
    low=Vector(tuple(min(x[i] for x in v) for i in range(3)));high=Vector(tuple(max(x[i] for x in v) for i in range(3)))
    low-=Vector((0.045,0.045,0.045));high+=Vector((0.045,0.045,0.045))
    corners=[Vector((high.x if i&1 else low.x,high.y if i&2 else low.y,high.z if i&4 else low.z)) for i in range(8)]
    curve=bpy.data.curves.new('HighlightBox_'+p['id'],'CURVE');curve.dimensions='3D';curve.bevel_depth=0.018;curve.bevel_resolution=2
    for i in range(8):
        for bit in (1,2,4):
            if i&bit:continue
            spline=curve.splines.new('POLY');spline.points.add(1)
            spline.points[0].co=(*corners[i],1);spline.points[1].co=(*corners[i|bit],1)
    color=(1,0.3,0.04) if p['id']=='part:903' else (0.5,0.1,1)
    curve.materials.append(diagnostic_material('Highlight_'+p['id'],color))
    obj=bpy.data.objects.new('HighlightBox_'+p['id'],curve);bpy.context.collection.objects.link(obj)
    group=catalog_by_index.get(idx)
    if group:catalog_objects[group].append(obj)
if catalog_groups:
    gray=diagnostic_material('Context_Muted',(0.47,0.53,0.57))
    result=[]
    def set_view(target,direction,scale):
        camera_data.ortho_scale=scale
        camera.location=target+direction*scale*2.5
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        light.location=target+direction*scale*1.8+Vector((0,0,scale*1.2))
        light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
        light_data.energy=max(150,scale*scale*22)
        light_data.size=scale*1.4
    full_lo=Vector(tuple(min(pair[0][i] for pair in catalog_bounds.values()) for i in range(3)))
    full_hi=Vector(tuple(max(pair[1][i] for pair in catalog_bounds.values()) for i in range(3)))
    full_center=(full_lo+full_hi)/2;full_span=max(*(full_hi-full_lo),0.5)
    for spec in catalog_groups:
        gid=spec['id'];low,high=catalog_bounds[gid];target=(low+high)/2
        span=max(*(high-low),0.45)
        for group,objects in catalog_objects.items():
            for obj in objects:obj.hide_render=group!=gid
        for name,direction in (('a',Vector((1,-1,0.7)).normalized()),
                               ('b',Vector((-1,-1,0.7)).normalized())):
            set_view(target,direction,span*1.55)
            scene.render.filepath=str(destination/(gid+'-'+name+'.png'))
            bpy.ops.render.render(write_still=True)
        originals={}
        for group,objects in catalog_objects.items():
            for obj in objects:
                obj.hide_render=False
                if obj.type=='MESH' and group!=gid:
                    originals[obj.name]=obj.active_material;obj.active_material=gray
                elif obj.type=='CURVE' and group!=gid:obj.hide_render=True
        set_view(full_center,Vector((1,-1,0.8)).normalized(),full_span*1.55)
        scene.render.filepath=str(destination/(gid+'-context.png'))
        bpy.ops.render.render(write_still=True)
        for name,material in originals.items():bpy.data.objects[name].active_material=material
        result.append({'id':gid,'part_count':len(spec['part_indices']),
                       'bbox_world':{'min':list(low),'max':list(high)},
                       'images':[gid+'-'+suffix+'.png' for suffix in ('a','b','context')]})
    (destination/'render-result.json').write_text(json.dumps({
        'source_parts':len(data['parts']),'rendered_parts':len(part_geometry),
        'parts_with_geometry':sum(v>0 for v in part_geometry.values()),
        'unconfirmed_flex':[{'part_id':data['parts'][i]['id'],'reason':reason} for i,_,reason in flex_unconfirmed],
        'groups':result,'camera':'orthographic; isolated two views plus muted full context',
        'scale_status':'T081_0.32_candidate'},indent=2)+'\n')
    print('CATALOG_RENDER_PASS '+json.dumps({'parts':len(part_geometry),'groups':len(result)}))
    sys.exit(0)
for name,direction in (('front',Vector((0,-view_sign,0))),('side',Vector((-side_sign,0,0))),('isometric',Vector((1,1,0.8)).normalized())):
    camera.location=center+direction*span*2.5;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
    light.location=center+direction*span*1.8+Vector((0,0,span*1.4))
    light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(destination/(name+'.png'));bpy.ops.render.render(write_still=True)
if request.get('matched_mpd_reference'):
    for obj in bpy.context.collection.objects:
        if obj.name.startswith('LXF_Flex_'):obj.hide_render=True
        if obj.name.startswith('Studio_MPDBoneLoss_'):obj.hide_render=False
    for name,direction in (('front',Vector((0,-view_sign,0))),('side',Vector((-side_sign,0,0)))):
        camera.location=center+direction*span*2.5
        camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
        light.location=center+direction*span*1.8+Vector((0,0,span*1.4))
        light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(destination/('studio-mpd-'+name+'.png'));bpy.ops.render.render(write_still=True)
    for obj in bpy.context.collection.objects:
        if obj.name.startswith('Studio_MPDBoneLoss_'):obj.hide_render=True
        if obj.name.startswith('LXF_Flex_'):obj.hide_render=False
focus_output=[]
regular_energy=light_data.energy
regular_size=light_data.size
for focus in request.get('focus_views',[]):
    for marker in request.get('markers',[]):
        marker_objects[marker['id']].hide_render=marker['id'] not in focus.get('marker_ids',[])
    isolated=focus.get('isolate_flex_part_id')
    if isolated:
        for obj in bpy.context.collection.objects:
            if obj.name.startswith(('Geometry_','LXF_Flex_','UNCONFIRMED_','Studio_MPDBoneLoss_','HighlightBox_')):
                obj.hide_render=obj.name!='LXF_Flex_'+isolated
    camera_data.ortho_scale=focus['ortho_scale']
    focus_center=Vector(focus['center_world']);focus_span=focus['ortho_scale']
    direction=Vector(focus.get('direction',[1,1,0.75])).normalized()
    camera.location=focus_center+direction*focus_span*2.5
    camera.rotation_euler=(focus_center-camera.location).to_track_quat('-Z','Y').to_euler()
    light.location=focus_center+direction*focus_span*1.8+Vector((0,0,focus_span*1.2))
    light.rotation_euler=(focus_center-light.location).to_track_quat('-Z','Y').to_euler()
    light_data.energy=max(80,focus_span*focus_span*50)
    light_data.size=focus_span*1.4
    filename=focus['name']+'.png';scene.render.filepath=str(destination/filename)
    bpy.ops.render.render(write_still=True);focus_output.append(filename)
    if isolated:
        for obj in bpy.context.collection.objects:
            if obj.name.startswith(('Geometry_','LXF_Flex_','HighlightBox_')):
                obj.hide_render=False
light_data.energy=regular_energy
light_data.size=regular_size
for marker in request.get('markers',[]):
    marker_objects[marker['id']].hide_render=bool(marker.get('focus_only',False))
camera_data.ortho_scale=span*1.35
flex_indices=[idx for idx in indices if len(data['parts'][idx]['bones'])>1]
if flex_indices:
    for obj in list(bpy.context.collection.objects):
        if obj.name.startswith(('Geometry_','LXF_Flex_','UNCONFIRMED_','Studio_MPDBoneLoss_','HighlightBox_','Diagnostic_')):obj.hide_render=True
    source_points=[]
    for idx in flex_indices:
        part=data['parts'][idx];curve=bpy.data.curves.new('LXF_Bones_'+part['id'],'CURVE')
        curve.dimensions='3D';curve.resolution_u=1;curve.bevel_depth=0.015
        curve.bevel_resolution=4;curve.use_fill_caps=True
        spline=curve.splines.new('POLY');spline.points.add(len(part['bones'])-1)
        for point,bone in zip(spline.points,part['bones']):
            raw=bone['matrix'];pos=Vector((raw[0][3]*0.4,raw[2][3]*0.4,raw[1][3]*0.4))
            point.co=(*pos,1.0);source_points.append(pos)
        mat=bpy.data.materials.get('LDraw_'+placements[idx][1])
        if mat:curve.materials.append(mat)
        obj=bpy.data.objects.new('LXF_Bones_'+part['id'],curve);bpy.context.collection.objects.link(obj)
    # Keep the MPD camera and framing so displacement is visible in the comparison.
    for name,direction in (('front',Vector((0,-view_sign,0))),('side',Vector((-side_sign,0,0))),('isometric',Vector((1,1,0.8)).normalized())):
        camera.location=center+direction*span*2.5
        camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
        light.location=center+direction*span*1.8+Vector((0,0,span*1.4))
        light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(destination/('source-bones-'+name+'.png'))
        bpy.ops.render.render(write_still=True)
individual_flex=[]
if request.get('individual_flex_views'):
    scene.render.resolution_x=600;scene.render.resolution_y=450
    for obj in bpy.context.collection.objects:
        if obj.type=='MESH' or obj.type=='CURVE':obj.hide_render=True
    for idx,color,surface in flex_surfaces:
        part_id=data['parts'][idx]['id'];obj=bpy.data.objects.get('LXF_Flex_'+part_id)
        obj.hide_render=False
        points=[Vector((p[0]*0.4,p[2]*0.4,p[1]*0.4)) for p in surface['vertices']]
        local_lo=Vector(tuple(min(v[i] for v in points) for i in range(3)))
        local_hi=Vector(tuple(max(v[i] for v in points) for i in range(3)))
        local_center=(local_lo+local_hi)/2
        local_span=max(*(local_hi-local_lo),0.5)
        camera_data.ortho_scale=local_span*1.45
        light_data.energy=max(100,local_span*local_span*20)
        light_data.size=local_span*1.4
        record={'part_id':part_id,'ldraw_profile':surface['profile_ldraw'],'length_ldu':surface['length_ldu']}
        for name,direction in (('front',Vector((0,-view_sign,0))),('side',Vector((-view_sign,0,0)))):
            camera.location=local_center+direction*local_span*2.5
            camera.rotation_euler=(local_center-camera.location).to_track_quat('-Z','Y').to_euler()
            light.location=local_center+direction*local_span*1.8+Vector((0,0,local_span*1.4))
            light.rotation_euler=(local_center-light.location).to_track_quat('-Z','Y').to_euler()
            filename='hose-'+part_id.replace(':','-')+'-'+name+'.png'
            scene.render.filepath=str(destination/filename);bpy.ops.render.render(write_still=True)
            record[name]=filename
        individual_flex.append(record)
        obj.hide_render=True
result={'source_parts':len(data['parts']),'studio_root_placements':len(placements),
        'selection_source_ids':[data['parts'][i]['id'] for i in indices],
        'selected_parts':len(indices),'parts_with_geometry':sum(v>0 for v in part_geometry.values()),
        'parts_with_visualization':len(part_geometry),
        'triangles':sum(len(v) for v in faces_by_color.values())+sum(len(s['faces'])*2 for _,_,s in flex_surfaces),
        'materials':sorted({*verts_by_color.keys(),*(c for _,c,_ in flex_surfaces)}),
        'bbox_blender':{'min':list(lo),'max':list(hi)},'library_files_used':used_files,
        'blender_version':bpy.app.version_string,'scale_status':'T081_0.32_candidate',
        'source_bone_pose_preview_parts':len(flex_indices),
        'source_bone_tube_radius_world':0.015 if flex_indices else None,
        'flex_surfaces':[{'part_id':data['parts'][i]['id'],'ldraw_profile':s['profile_ldraw'],
                          'length_ldu':round(s['length_ldu'],5),'outer_radius_ldu':s['outer_radius_ldu'],
                          'inner_radius_ldu':s['inner_radius_ldu'],'faces':len(s['faces'])} for i,_,s in flex_surfaces],
        'unconfirmed_flex':[{'part_id':data['parts'][i]['id'],'reason':reason} for i,_,reason in flex_unconfirmed],
        'individual_flex_views':individual_flex,
        'matched_reference_views':bool(request.get('matched_mpd_reference')),
        'camera':{'projection':'ORTHO','front_direction':[0,-view_sign,0],
                  'side_direction':[-side_sign,0,0],'ortho_scale':span*1.35,
                  'target_world':list(center),'resolution':[900,700]},
        'focus_views':focus_output,
        'source_bone_pose_preview_note':'Diagnostic centerlines only; surface is independently shown in Blender views' if flex_indices else None}
(destination/'render-result.json').write_text(json.dumps(result,indent=2)+'\n')
print('STUDIO_MPD_CONTROL_PASS '+json.dumps({'selected_parts':len(indices),'triangles':result['triangles'],'views':3}))
