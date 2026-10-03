"""Split the two authored builds in LEGO 4910 and export private Blender audits.

Run inside Blender 4.4 GUI from the Text Editor. This script never writes to
the production model. Ambiguous spatial grouping stops with a review manifest.
"""
import bpy, bmesh, json, math, pathlib
from collections import Counter
from mathutils import Matrix, Vector

ROOT = pathlib.Path('/Users/pavlosidash/Developer/Lego-Space-RTS')
BASE = ROOT / 'Artifacts/SourceModelAudit/4910'
MPD = BASE / '4910_Hover_Scout.mpd'
LDRAW = pathlib.Path('/Applications/Studio 2.0/ldraw')
WU_STUD = 0.32
LDU_STUD = 20.0
SCALE = WU_STUD / LDU_STUD
PILOT_PARTS = {'973.dat','3818.dat','3819.dat','3820.dat','3815.dat','3816c.dat','3817c.dat','3626c.dat','30038.dat','2447.dat'}

def part_map():
    out = {}
    for d in (LDRAW/'parts', LDRAW/'p', LDRAW/'UnOfficial/parts', LDRAW/'UnOfficial/p'):
        if d.exists():
            for f in d.rglob('*.dat'):
                out.setdefault(f.name.lower(), f)
    return out

def colors_map():
    out = {'16':(0.72,0.72,0.72,1), '24':(0.08,0.08,0.08,1)}
    for line in (LDRAW/'LDConfig.ldr').read_text(errors='replace').splitlines():
        w=line.split()
        if len(w)>7 and w[:2]==['0','!COLOUR'] and 'CODE' in w and 'VALUE' in w:
            code=w[w.index('CODE')+1]; hx=w[w.index('VALUE')+1].lstrip('#')
            if len(hx)==6:
                rgb=tuple(int(hx[i:i+2],16)/255 for i in (0,2,4)); alpha=1
                if 'ALPHA' in w: alpha=int(w[w.index('ALPHA')+1])/255
                out[code]=(*rgb,alpha)
    return out

def xform(row):
    n=[float(v) for v in row[2:14]]
    return Matrix(((n[3],n[4],n[5],n[0]),(n[6],n[7],n[8],n[1]),(n[9],n[10],n[11],n[2]),(0,0,0,1)))

def ldraw_to_blender(p):
    # Verified from the Scout itself: source -Z points from torso/hips toward
    # its control console; source -Y is up. This proper rotation maps -Z -> +Y.
    return Vector((-p.x*SCALE, -p.z*SCALE, -p.y*SCALE))

def make_groups(lines):
    roots=[l.split() for l in lines if l.split()[:1]==['1'] and len(l.split())>=15]
    pos=[tuple(map(float,r[2:5])) for r in roots]
    adj=[set() for _ in roots]
    for i,a in enumerate(pos):
        for j in range(i+1,len(pos)):
            b=pos[j]
            if math.dist(a,b)<=100.0: adj[i].add(j); adj[j].add(i)
    todo=set(range(len(roots))); comps=[]
    while todo:
        seed=todo.pop(); comp={seed}; stack=[seed]
        while stack:
            for j in adj[stack.pop()] & todo:
                todo.remove(j); comp.add(j); stack.append(j)
        comps.append(sorted(comp))
    if len(comps)!=2:
        review={'model':'4910','status':'MANUAL_REVIEW_REQUIRED','threshold_ldu':100,
                'groups':[[{'part':roots[i][14],'origin_ldu':pos[i]} for i in c] for c in comps]}
        (BASE/'4910_manual_assembly_review.json').write_text(json.dumps(review,indent=2)+'\n')
        raise RuntimeError('Ambiguous assembly split; wrote 4910_manual_assembly_review.json')
    comps.sort(key=lambda c:sum(pos[i][0] for i in c)/len(c),reverse=True)
    return roots,pos,{'HoverScout':comps[0],'Station':comps[1]}

def parse_group(name, roots, indices, fmap):
    geo={}; missing=set(); visits=0
    def walk(rows,parent,inherited,pilot,depth=0):
        nonlocal visits
        if depth>24: raise RuntimeError('LDraw recursion exceeds 24 levels')
        for line in rows:
            f=line.strip().split()
            if not f or f[0]=='0': continue
            typ=f[0]
            if typ=='1' and len(f)>=15:
                col=inherited if f[1] in ('16','-1') else f[1]
                file=f[14].replace('\\','/').rsplit('/',1)[-1].lower(); child=fmap.get(file)
                if child is None: missing.add(file); continue
                walk(child.read_text(encoding='utf-8-sig',errors='replace').splitlines(), parent@xform(f), col, pilot, depth+1)
                visits+=1
            elif typ in ('3','4') and len(f)>=(11 if typ=='3' else 14):
                col=inherited if f[1] in ('16','-1') else f[1]
                nums=list(map(float,f[2:])); count=9 if typ=='3' else 12
                pts=[Vector(nums[i:i+3]) for i in range(0,count,3)]
                pts=[ldraw_to_blender((parent@Vector((*v,1))).to_3d()) for v in pts]
                faces=[(0,1,2)] if typ=='3' else [(0,1,2),(0,2,3)]
                bucket=geo.setdefault((col,pilot),([],[])); off=len(bucket[0])
                bucket[0].extend(tuple(v) for v in pts)
                bucket[1].extend([tuple(off+i for i in face) for face in faces])
    placement_colors=Counter(); part_ids=[]
    for i in indices:
        row=roots[i]; pid=row[14].replace('\\','/').rsplit('/',1)[-1].lower()
        is_pilot=pid in PILOT_PARTS
        placement_colors[row[1]]+=1; part_ids.append(pid)
        walk([' '.join(row)],Matrix.Identity(4),'7',is_pilot)
    if missing: raise RuntimeError('Missing LDraw parts: '+', '.join(sorted(missing)))
    return geo,missing,visits,placement_colors,part_ids

def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        if block.users==0: bpy.data.meshes.remove(block)

def scene_for(name, geo, colors, indices, part_ids, visits, origins, placement_colors):
    clear_scene()
    allv=[Vector(v) for (c,p),(vs,fs) in geo.items() for v in vs]
    lo=[min(v[k] for v in allv) for k in range(3)]; hi=[max(v[k] for v in allv) for k in range(3)]
    origin=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]))
    dims=Vector(tuple(hi[k]-lo[k] for k in range(3)))
    pilotv=[Vector(v) for (c,p),(vs,fs) in geo.items() if p for v in vs]
    pmin=[min(v[k] for v in pilotv) for k in range(3)] if pilotv else None
    pmax=[max(v[k] for v in pilotv) for k in range(3)] if pilotv else None
    root=bpy.data.objects.new('Asset_'+name,None); bpy.context.collection.objects.link(root)
    root['source_set']='LEGO 4910'; root['assembly']=name; root['forward_axis']='+Y' if name=='HoverScout' else 'not assigned'
    root['root_origin']='centre of this assembly ground projection'; root['world_units_per_stud']=WU_STUD
    meshes=[]
    for (code,is_pilot),(verts,faces) in geo.items():
        rgba=colors.get(str(code),(0.7,0.7,0.7,1)); mat=bpy.data.materials.new('LDraw_'+str(code)); mat.diffuse_color=rgba; mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if bs: bs.inputs['Base Color'].default_value=rgba; bs.inputs['Alpha'].default_value=rgba[3]
        mesh=bpy.data.meshes.new('LDrawFaces_'+str(code)); mesh.from_pydata([tuple(Vector(v)-origin) for v in verts],[],faces); mesh.update()
        bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mesh); bm.free()
        obj=bpy.data.objects.new(('Pilot_' if is_pilot else name+'_')+'LDrawColor_'+str(code),mesh)
        bpy.context.collection.objects.link(obj); obj.parent=root; obj.location=(0,0,0); obj.rotation_euler=(0,0,0); obj.scale=(1,1,1); obj.data.materials.append(mat); meshes.append(obj)
    # Per-scene render camera and light: hidden in the viewport, identity is checked on asset objects.
    center=Vector((0,0,dims.z/2)); extent=max(dims)
    bpy.ops.object.camera_add(location=center+Vector((extent*1.9,extent*2.5,extent*1.9))); cam=bpy.context.object; cam.name='AuditCamera'
    cam.data.type='ORTHO'; cam.data.ortho_scale=extent*2.35; cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam; cam.hide_set(True)
    bpy.ops.object.light_add(type='AREA',location=center+Vector((extent,extent,extent*2))); light=bpy.context.object
    light.data.energy=90; light.data.shape='DISK'; light.data.size=extent*2; light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler(); light.hide_set(True)
    scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'; scene.render.resolution_x=1200; scene.render.resolution_y=900; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.world.color=(0.16,0.16,0.16); scene.view_settings.view_transform='Standard'; scene.view_settings.look='Medium High Contrast'
    scene.view_settings.look='Medium High Contrast'
    root.location=(0,0,0); root.rotation_euler=(0,0,0); root.scale=(1,1,1)
    mats_identity=all(all(abs(o.matrix_world[r][c]-(1.0 if r==c else 0.0))<1e-7 for r in range(4) for c in range(4)) for o in meshes)
    scout_forward=ldraw_to_blender(Vector((0,0,-1)))
    report={'model':'4910_Hover_Scout','assembly':name,'source_part_placements':len(indices),'source_part_ids':part_ids,
        'source_part_color_counts':dict(sorted(placement_colors.items(),key=lambda kv:int(kv[0]))),
        'bounds_blender_world_units':{'X':dims.x,'Y':dims.y,'Z':dims.z},
        'bounds_after_root_origin':{'min':[-dims.x/2,-dims.y/2,0.0],'max':[dims.x/2,dims.y/2,dims.z]},
        'ground_projection_centre_source_ldu':[-origin.x/SCALE,-origin.z/SCALE,-origin.y/SCALE],
        'dimensions_studs':{'X':dims.x/WU_STUD,'Y':dims.y/WU_STUD,'Z':dims.z/WU_STUD},
        'root_location':list(root.location),'root_rotation_euler':list(root.rotation_euler),'root_scale':list(root.scale),
        'root_matrix_world':[list(r) for r in root.matrix_world],
        'mesh_object_world_matrices':[{'name':o.name,'matrix_world':[list(r) for r in o.matrix_world]} for o in meshes],
        'mesh_objects':len(meshes),'face_count':sum(len(fs) for _,fs in geo.values()),'part_subfile_references_traversed':visits,
        'missing_parts':[],'source_ldu_per_stud':LDU_STUD,'world_units_per_stud':WU_STUD,'world_units_per_ldu':SCALE,
        'up_axis':'+Z','forward_axis':'+Y' if name=='HoverScout' else None,
        'scout_forward_source_axis':'-Z' if name=='HoverScout' else None,
        'scout_forward_blender_vector':list(scout_forward) if name=='HoverScout' else None,
        'pilot_part_placements':sum(pid in PILOT_PARTS for pid in part_ids) if name=='HoverScout' else 0,
        'pilot_dimensions_blender_world_units':({'X':pmax[0]-pmin[0],'Y':pmax[1]-pmin[1],'Z':pmax[2]-pmin[2]} if pilotv else None),
        'pilot_bounds_after_root_origin':({'min':[pmin[k]-origin[k] for k in range(3)],'max':[pmax[k]-origin[k] for k in range(3)]} if pilotv else None),
        'checks':{'source_up_minus_y_to_blender_plus_z':ldraw_to_blender(Vector((0,-1,0)))==Vector((0,0,SCALE)),
        'scout_local_forward_minus_z_to_blender_plus_y':name!='HoverScout' or scout_forward==Vector((0,SCALE,0)),
        'root_identity_transform':list(root.location)==[0,0,0] and list(root.rotation_euler)==[0,0,0] and list(root.scale)==[1,1,1],
        'mesh_world_matrices_identity':mats_identity,'ground_at_zero':abs(lo[2]-origin[2])<1e-7,
        'ground_projection_centered':abs(origin[0]-(lo[0]+hi[0])/2)<1e-7 and abs(origin[1]-(lo[1]+hi[1])/2)<1e-7,
        'all_part_references_resolved':True,'positive_dimensions':all(math.isfinite(v) and v>0 for v in dims)}}
    return report

def render_save(name, report):
    out=BASE/f'4910_{name}_T081.blend'; png=BASE/f'4910_{name}_T081.png'; js=BASE/f'4910_{name}_T081.json'
    bpy.context.scene.render.filepath=str(png); bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out)); bpy.ops.render.render(write_still=True)
    js.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

def main():
    if bpy.app.version[:2]!=(4,4): raise RuntimeError('Blender 4.4 required')
    lines=MPD.read_text(encoding='utf-8-sig',errors='replace').splitlines()
    roots,positions,groups=make_groups(lines); fmap=part_map(); colors=colors_map()
    nearest_gap=min(math.dist(positions[i],positions[j]) for i in groups['HoverScout'] for j in groups['Station'])
    if nearest_gap<=110.0:
        review={'model':'4910','status':'MANUAL_REVIEW_REQUIRED','reason':'assembly-origin gap is too close to the 100-LDU grouping threshold',
                'threshold_ldu':100,'minimum_accepted_gap_ldu':110,
                'groups':[[{'part':roots[i][14],'origin_ldu':positions[i]} for i in groups[k]] for k in ('HoverScout','Station')]}
        (BASE/'4910_manual_assembly_review.json').write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
        raise RuntimeError('Assembly separation is ambiguous; wrote 4910_manual_assembly_review.json')
    reports={}; saved_geo={}; group_indices={}; group_ids={}; group_visits={}
    for name in ('HoverScout','Station'):
        geo,missing,visits,partcols,pids=parse_group(name,roots,groups[name],fmap)
        if missing: raise RuntimeError('Unresolved LDraw parts '+repr(missing))
        report=scene_for(name,geo,colors,groups[name],pids,visits,positions,partcols)
        if name=='HoverScout':
            hips_i=next(i for i in groups[name] if roots[i][14].lower()=='3815.dat')
            console_i=next(i for i in groups[name] if roots[i][14].lower()=='2342.dat')
            delta=[positions[console_i][k]-positions[hips_i][k] for k in range(3)]
            local_front=ldraw_to_blender(Vector((delta[0],0,delta[2])))
            if delta[2]>=-20 or local_front.y<=abs(local_front.x):
                raise RuntimeError('Scout pilot/control-console evidence does not support Blender +Y forward')
            report['source_forward_evidence']={'pilot_reference_part':'3815.dat (hips)','control_console_part':'2342.dat',
                'source_origin_delta_ldu_xyz':delta,'horizontal_source_axis':'-Z','converted_blender_horizontal_vector':list(local_front),
                'basis':'part origins within the isolated Hover Scout group; whole-MPD position is not used'}
            report['checks']['pilot_console_indicates_forward_plus_y']=True
        reports[name]=report; saved_geo[name]=geo; group_indices[name]=groups[name]; group_ids[name]=pids; group_visits[name]=visits
        render_save(name,report)
    # Set-level split evidence is kept separate from each assembly report.
    cross_gap=nearest_gap
    (BASE/'4910_split_report.json').write_text(json.dumps({'status':'SPLIT_CONFIRMED','rule':'two connected components of root placements; ambiguous counts or weak separation stop for manual review','grouping_threshold_ldu':100,'minimum_accepted_inter_group_gap_ldu':110,'root_placements':len(roots),'inter_group_nearest_origin_distance_ldu':cross_gap,'assemblies':reports},indent=2)+'\n',encoding='utf-8')
    # Build a side-by-side visual comparison using the current game GLB's Close
    # LOD. It is read-only; no asset or game file is exported or changed.
    scene_for('HoverScout',saved_geo['HoverScout'],colors,group_indices['HoverScout'],group_ids['HoverScout'],group_visits['HoverScout'],positions,reports['HoverScout']['source_part_color_counts'])
    source_root=next(o for o in bpy.context.scene.objects if o.name=='Asset_HoverScout')
    source_root.location.x=-3.8
    before=set(bpy.context.scene.objects)
    game_glb=ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
    bpy.ops.import_scene.gltf(filepath=str(game_glb))
    added=set(bpy.context.scene.objects)-before
    game_root=next((o for o in added if o.type=='EMPTY' and o.name.startswith('Asset_HoverScout')),None)
    if game_root: game_root.location.x+=3.8
    close_meshes=[o for o in added if o.type=='MESH' and 'Close' in o.name]
    if not close_meshes: raise RuntimeError('Could not identify current game Hover Scout Close LOD in GLB')
    # Remove non-Close LOD render geometry while retaining the production source.
    for o in added:
        if o.type=='MESH' and 'Close' not in o.name: o.hide_render=True
    deps=bpy.context.evaluated_depsgraph_get()
    game_points=[o.matrix_world@Vector(c) for o in close_meshes for c in o.bound_box]
    glo=[min(v[k] for v in game_points) for k in range(3)]; ghi=[max(v[k] for v in game_points) for k in range(3)]
    game_dims=[ghi[k]-glo[k] for k in range(3)]
    src=reports['HoverScout']['bounds_blender_world_units']
    # T084's authored pilot geometry spans Z=.875..5.62 studs at .32 world
    # units/stud; report the corresponding production mesh specification.
    production_pilot_height=(5.62-.875)*WU_STUD
    reports['comparison']={'current_game_asset':str(game_glb.relative_to(ROOT)),
        'game_lod':'Close','game_dimensions_blender_world_units':dict(zip('XYZ',game_dims)),
        'isolated_source_dimensions_blender_world_units':src,
        'source_minus_game_dimensions_world_units':{axis:src[axis]-dict(zip('XYZ',game_dims))[axis] for axis in 'XYZ'},
        'source_over_game_dimensions_percent':{axis:(src[axis]/dict(zip('XYZ',game_dims))[axis]-1)*100 for axis in 'XYZ'},
        'pilot_height_world_units':{'isolated_source_LDraw':reports['HoverScout']['pilot_dimensions_blender_world_units']['Z'],
                                    'current_game_T084_authored_mesh':production_pilot_height,
                                    'source_minus_game':reports['HoverScout']['pilot_dimensions_blender_world_units']['Z']-production_pilot_height,
                                    'source_over_game_percent':(reports['HoverScout']['pilot_dimensions_blender_world_units']['Z']/production_pilot_height-1)*100},
        'pilot_game_source':'tools/blender/generate_t084_hover_scout.py pilot() vertices at .32 units/stud'}
    (BASE/'4910_HoverScout_vs_Production.json').write_text(json.dumps(reports['comparison'],indent=2)+'\n',encoding='utf-8')
    scene=bpy.context.scene; scene.render.resolution_x=1600; scene.render.resolution_y=900; scene.render.resolution_percentage=100
    center=Vector((0,0,max(src['Z'],game_dims[2])/2)); span=max(game_dims[0]+7.6,src['X']+7.6,8.0)
    bpy.ops.object.camera_add(location=center+Vector((span*.04,span*1.7,span*.72))); camera=bpy.context.object
    camera.name='ComparisonCamera'; camera.data.type='ORTHO'; camera.data.ortho_scale=span*1.30
    camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler(); scene.camera=camera
    scene.render.filepath=str(BASE/'4910_HoverScout_vs_Production.png')
    bpy.ops.render.render(write_still=True)
    print('4910 split audit complete: '+json.dumps({k:{'bounds':reports[k]['bounds_blender_world_units'],'parts':reports[k]['source_part_placements'],'pilot':reports[k]['pilot_dimensions_blender_world_units'],'checks':reports[k]['checks']} for k in ('HoverScout','Station')},sort_keys=True))

main()
