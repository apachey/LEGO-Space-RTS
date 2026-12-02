"""4910 pilot: pinned LDraw surfaces + immutable source assembly placements.

Run Blender4.4 --background --python this.py -- surfaces.json input.json
 output.glb output.blend. Only4910 is supported; no batch procedure yet.
"""
import bpy
import bmesh
import json
import math
import sys
import hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree

SCALE=.016
MATERIALS={}
REPORT={'removed_degenerate':0,'removed_exact_duplicate':0,'lods':{},'parts':[]}

def empty(name,parent=None,pos=(0,0,0)):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o)
    o.parent=parent;o.location=pos;return o

def convert(p,origin):return Vector((-p[0],-p[2],-p[1]))*SCALE-origin

def mat(name,rgba):
    name=name.strip().replace('_','')
    role='Glass' if rgba[3]<1 else 'Body' if name in ('Blue','DarkTurquoise') else 'Accent' if name in ('Yellow','TeamTile') else 'Neutral'
    key=role+'_LEGO_'+name
    if key in MATERIALS:return MATERIALS[key]
    m=bpy.data.materials.new(key);m.use_nodes=True;m.diffuse_color=rgba
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba
    p.inputs['Roughness'].default_value=.3;p.inputs['Alpha'].default_value=rgba[3]
    m.use_backface_culling=True
    if rgba[3]<1:m.surface_render_method='DITHERED'
    MATERIALS[key]=m;return m

def matrix(row):
    n=list(map(float,row.split()[2:14]));return Matrix(((n[3],n[4],n[5],n[0]),(n[6],n[7],n[8],n[1]),(n[9],n[10],n[11],n[2]),(0,0,0,1)))

def face_ink(head):
    """Project-authored vector ink traced from catalog Jet photo + official inset.
    This is flat decoration on the canonical head, not substitute shell geometry.
    Neither a photograph texture nor an authenticated LDraw pattern is claimed.
    """
    shapes=[]
    def polygon(col,pts):shapes.append((col,pts))
    def stroke(col,pts,width):
        for a,b in zip(pts,pts[1:]):
            v=Vector((b[0]-a[0],b[1]-a[1]));n=Vector((-v.y,v.x)).normalized()*width/2
            polygon(col,[(a[0]+n.x,a[1]+n.y),(b[0]+n.x,b[1]+n.y),(b[0]-n.x,b[1]-n.y),(a[0]-n.x,a[1]-n.y)])
    # White hair with irregular fringe; black outlines, lashes, red lips and
    # a gray radio earpiece/microphone. All coordinates are head-local LDU.
    polygon('White',[(-17,4),(-9,3.8),(-3,5.7),(-7,8.1),(-9,13.9),(-11,9.5),(-13,17),(-16,15)])
    polygon('White',[(3,5.8),(9,3.7),(17,4),(17,16),(13,18),(10,14),(8,7.7)])
    for p in [[(-13,17),(-13,8),(-9,6),(-11,15)],[(-8,12),(-7,7),(-5,5.3),(-3,8),(-2,6.8),(0,9),(0,5.7),(3,6.9),(5,10),(5,7),(3,5.8)],[(9,7),(12,10),(13,14),(12,18)],[(15,7),(16,16)]]:stroke('Black',p,.45)
    for sign in (-1,1):
        polygon('Black',[(sign*3,10),(sign*5.1,10.2),(sign*5.6,11.6),(sign*5,12.7),(sign*3.3,12.6),(sign*2.9,11.4)])
        stroke('Black',[(sign*3.8,10.6),(sign*5.7,9.2)],.6)
        stroke('Black',[(sign*4.5,10.9),(sign*6.5,10)],.6)
    polygon('Black',[(-3.5,17.5),(-1.4,16.9),(0,17.3),(1.6,16.8),(3.4,17.4),(2.6,19.4),(0,20),(-2.5,19.1)])
    polygon('Red',[(-2.8,17.5),(-1.3,17.3),(0,17.8),(1.6,17.2),(2.8,17.5),(2.1,18.9),(0,19.5),(-2.1,18.7)])
    stroke('Black',[(-2.5,18),(0,18.4),(2.6,17.9)],.4)
    polygon('Black',[(10,12),(13,12.8),(12.5,17.1),(9.1,16.4)])
    polygon('LightGrey',[(10.4,12.7),(12.3,13.1),(11.9,16.2),(9.9,15.9)])
    stroke('Black',[(10.5,16.4),(8,18),(4.8,18.4)],.7)
    polygon('Black',[(2.2,16.9),(5.8,16.8),(6.1,19.5),(2.5,19.6)])
    polygon('LightGrey',[(2.8,17.4),(5.3,17.4),(5.5,19),(3,19.1)])
    t=matrix(head['row']);verts=[];faces=[];cols=[]
    # Different ink layers are offset by micrometres, not raised LEGO shapes.
    for layer,(c,pts) in enumerate(shapes):
        r=13.04+layer*.0002
        plane=[Vector((x,y,0)) for x,y in pts]
        pending=[tuple(plane[v] if isinstance(v,int) else v for v in tri) for tri in tessellate_polygon([plane])]
        while pending:
            tri=pending.pop();lengths=[(tri[(i+1)%3]-tri[i]).length for i in range(3)]
            if max(lengths)>2:
                i=lengths.index(max(lengths));a,b,d=tri[i],tri[(i+1)%3],tri[(i+2)%3];mid=(a+b)/2
                pending.extend([(a,mid,d),(mid,b,d)]);continue
            if (tri[1]-tri[0]).cross(tri[2]-tri[0]).z>0:tri=(tri[0],tri[2],tri[1])
            idx=len(verts)
            for x,y,_ in tri:verts.append(tuple((t@Vector((r*math.sin(x/13),y,-r*math.cos(x/13),1))).to_3d()))
            faces.append((idx,idx+1,idx+2));cols.append(c)
    return verts,faces,cols

def component(p,origin):
    verts=[];faces=[];materials=[];face_mats=[];normals=[];seen=set()
    for s in p['surfaces']:
        m=mat(s['colour'],s['linearRGBA'])
        if m not in materials:materials.append(m)
        mid=materials.index(m)
        for i in range(0,len(s['vertices']),9):
            triangle=[convert(s['vertices'][j:j+3],origin) for j in range(i,i+9,3)]
            if (triangle[1]-triangle[0]).cross(triangle[2]-triangle[0]).length<1e-12:
                REPORT['removed_degenerate']+=1;continue
            signature=(mid,tuple(sorted(tuple(round(x,7) for x in v) for v in triangle)))
            if signature in seen:REPORT['removed_exact_duplicate']+=1;continue
            seen.add(signature);k=len(verts);verts.extend(triangle);faces.append((k,k+1,k+2));face_mats.append(mid)
            normals.extend(Vector((-s['normals'][j],-s['normals'][j+2],-s['normals'][j+1])) for j in range(i,i+9,3))
    mesh=bpy.data.meshes.new(p['sourcePart']);mesh.from_pydata(verts,[],faces);mesh.update()
    for m in materials:mesh.materials.append(m)
    for poly,mid in zip(mesh.polygons,face_mats):poly.material_index=mid;poly.use_smooth=True
    mesh.normals_split_custom_set_from_vertices(normals)
    o=bpy.data.objects.new('Source_'+p['sourcePart'].replace(':','_'),mesh);bpy.context.collection.objects.link(o)
    o['source_part']=p['sourcePart'];o['canonical_identity']=p['canonicalIdentity'];o['physical_file']=p['file'];o['semantic_assembly']=p['semanticAssembly']
    REPORT['parts'].append({'source_part':p['sourcePart'],'canonical_identity':p['canonicalIdentity'],'physical_file':p['file'],'triangles':len(faces)})
    return o

def simplify(o,lod):
    # Limited dissolution removes coplanar tessellation first. Bounded collapse
    # then reduces support geometry; never changes the authored source placement.
    if lod=='Close':return 0
    original=[tuple(v.co) for v in o.data.vertices];polys=[tuple(p.vertices) for p in o.data.polygons]
    bvh=BVHTree.FromPolygons(original,polys,all_triangles=False)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000001)
    bm.to_mesh(o.data);bm.free()
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    d=o.modifiers.new('CoplanarTessellation','DECIMATE');d.decimate_type='DISSOLVE';d.angle_limit=math.radians(.1 if lod=='Combat' else 1);d.delimit={'MATERIAL','NORMAL'}
    bpy.ops.object.modifier_apply(modifier=d.name)
    # No silhouette collapse for moulded LEGO elements in this pilot.
    # Strategic removes only more coplanar near-zero seams (larger dissolve
    # angle); exact silhouette planes and coloured print boundaries survive.
    if lod=='Strategic':
        d=o.modifiers.new('BoundedSupportReduction','DECIMATE');d.ratio=.80;d.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=d.name)
    distance=max((bvh.find_nearest(v.co)[3] for v in o.data.vertices),default=0)
    if distance>.008:raise RuntimeError('LOD vertex departed canonical surface beyond0.5LDU')
    o.select_set(False);return distance

def main():
    if bpy.app.version!=(4,4,0):raise RuntimeError('Pinned Blender4.4.0 required')
    args=sys.argv[sys.argv.index('--')+1:];surface_path,input_path,glb,blend=map(Path,args[:4])
    data=json.loads(surface_path.read_text());source=json.loads(input_path.read_text())
    assert source['key']=='4910:unit.rock_raiders.hover_scout' and source['geometryWorkAuthorized'] is True
    assert len(data['parts'])==29
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
    # Root at the chassis centre/stud grid, underside contact plane. Preserve
    # .32world/stud; low hover is a runtime presentation offset, not root scale.
    ground=max(s['vertices'][i+1] for p in data['parts'] for s in p['surfaces'] for i in range(0,len(s['vertices']),3))
    origin=Vector((-60*SCALE,0,-ground*SCALE))
    root=empty('Asset_HoverScout');root['stable_id']='unit.rock_raiders.hover_scout';root['production_status']='CANDIDATE_AWAITING_DIRECTOR'
    root['source_set']='4910 step7';root['world_units_per_stud']=.32
    editable=bpy.data.collections.new('EditableSourceParts4910');bpy.context.scene.collection.children.link(editable)
    originals=[]
    for p in data['parts']:
        o=component(p,origin);o.parent=root
        for c in list(o.users_collection):c.objects.unlink(o)
        editable.objects.link(o);o.hide_render=True;o.hide_set(True);originals.append(o)
    head=data['parts'][8];v,f,c=face_ink(head);mesh=bpy.data.meshes.new('JetFaceVectorInk');mesh.from_pydata([convert(p,origin) for p in v],[],f);mesh.update()
    rgba={'Black':(.010960094,.023153366,.034339807,1),'White':(.904661174,.904661174,.904661174,1),'Red':(.8,.006,.01,1),'LightGrey':(.254152094,.287440838,.266355605,1)}
    keys=list(rgba)
    for k in keys:mesh.materials.append(mat(k,rgba[k]))
    for poly,col in zip(mesh.polygons,c):poly.material_index=keys.index(col)
    ink=bpy.data.objects.new('ProjectAuthored_JetFaceInk',mesh);editable.objects.link(ink);ink.parent=root;ink.hide_render=True;ink.hide_set(True)
    # Director correction removes the floating team marker and held binoculars.
    # All29 hidden source objects remain editable/evidenced;28 are displayed.
    gp=Vector((0,0,0));muzzle=Vector((0,.94,.26))
    for lod in ['Close','Combat','Strategic']:
        lr=empty('LOD_'+lod,root);body=empty('Assembly_ChassisPilot_'+lod,lr)
        suffix='' if lod=='Close' else '_'+lod
        yaw=empty('Pivot_ScannerYaw'+suffix,lr,gp);pitch=empty('Pivot_ToolPitch'+suffix,yaw)
        copies=[];max_error=0
        for i,base in enumerate(originals+[ink]):
            if i==28:continue
            o=base.copy();o.data=base.data.copy();bpy.context.collection.objects.link(o);o.hide_render=False;o.hide_set(False)
            o.parent=body
            if i<29:max_error=max(max_error,simplify(o,lod))
            copies.append(o)
        # Retain independently identifiable limb nodes for shell/parity/import
        # regression; other static components still batch within16 surfaces.
        limb_names={1:'ArmRight',2:'ArmLeft',3:'HandRight',4:'HandLeft',6:'LegRight',7:'LegLeft'}
        limbs=[]
        for i,o in enumerate(copies):
            if i in limb_names:
                o.name='Body_Minifig_'+limb_names[i]+'_'+lod;limbs.append(o)
        # Batch surfaces by functional assembly; hidden originals remain editable.
        for parent in [body]:
            group=[o for o in copies if o.parent==parent and o not in limbs]
            copies=[o for o in copies if o not in group]
            bpy.ops.object.select_all(action='DESELECT')
            for o in group:o.select_set(True)
            bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join();o=bpy.context.object
            o['source_parts']=[x['sourcePart'] for i,x in enumerate(data['parts']) if i not in limb_names and i!=28]
            o.name=('Body_Hero_ChassisPilot_' if parent==body else 'Tool_Hero_SourceScanner_')+lod
            # Join can retain duplicate material slots; remove unused duplicates
            # through an exact material remap, never repaint source parts.
            unique=[];mapping={}
            for i,m in enumerate(o.data.materials):
                if m not in unique:unique.append(m)
                mapping[i]=unique.index(m)
            mids=[mapping[p.material_index] for p in o.data.polygons];o.data.materials.clear()
            for m in unique:o.data.materials.append(m)
            for p,mid in zip(o.data.polygons,mids):p.material_index=mid
        # Exact internal hip/leg mating duplicates can arise during LOD
        # tessellation. Check across every mesh, including retained limb nodes.
        seen=set();removed=0
        for mesh_object in [o]+limbs:
            bm=bmesh.new();bm.from_mesh(mesh_object.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));duplicates=[]
            for f in bm.faces:
                material=mesh_object.data.materials[f.material_index].name
                key=(material,tuple(sorted(tuple(round(x,8) for x in v.co) for v in f.verts)))
                if key in seen:duplicates.append(f)
                else:seen.add(key)
            if duplicates:bmesh.ops.delete(bm,geom=duplicates,context='FACES_ONLY')
            removed+=len(duplicates);bm.to_mesh(mesh_object.data);bm.free()
        REPORT['lods'][lod]={'coincident_internal_triangles_removed':removed}
        REPORT['lods'][lod]['maximum_vertex_surface_error_world']=max_error
    top=max(v.co.z for o in originals for v in o.data.vertices)
    for name,pos in {'Selection':(0,0,0),'Health':(0,0,top+.18),'SurveyPulse':muzzle,'ScannerVfx':muzzle,'Lamp':(0,.94,.26),'AudioHover':(0,0,.12)}.items():empty('Socket_'+name,root,pos)
    glb.parent.mkdir(parents=True,exist_ok=True);blend.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    # Editable source opens with one Close LOD, no duplicated runtime copies.
    for o in bpy.context.scene.objects:
        if any(x in o.name for x in ('_Combat','_Strategic')):o.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
    bpy.ops.object.select_all(action='DESELECT')
    def select(o):
        if editable in o.users_collection:return
        o.hide_set(False);o.select_set(True)
        for c in o.children:select(c)
    select(root)
    bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format='GLB',use_selection=True,export_apply=True,
        export_yup=True,export_materials='EXPORT',export_cameras=False,export_lights=False,export_extras=True)
    REPORT['displayed_source_parts']=28;REPORT['director_suppressed_source_parts']=['4910:part:28'];REPORT['team_marker_included']=False
    REPORT['source_parts']=29;REPORT['excluded_station_parts']=19;REPORT['root_origin_ldraw']=[60,ground,0]
    REPORT['source_forward_ldraw']='-Z';REPORT['head_ink']='PROJECT_VECTOR_FROM_CATALOG_REFERENCE_PENDING_VISUAL_ACCEPTANCE'
    REPORT['generator_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    REPORT['input_sha256']=hashlib.sha256(input_path.read_bytes()).hexdigest()
    REPORT['surfaces_sha256']=hashlib.sha256(surface_path.read_bytes()).hexdigest()
    (glb.parent/'generation-report.json').write_text(json.dumps(REPORT,indent=2)+'\n')
    print('T0844910 PILOT:29canonical/source components,3LODs,neutral seated pilot,no marker/binoculars,flat Jet ink,scoped candidate, no acceptance')

if __name__=='__main__':main()
