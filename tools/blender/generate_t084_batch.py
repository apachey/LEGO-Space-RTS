"""Canonical component staging using the accepted parity/normal pipeline.

Incomplete models are isolated diagnostics, never installed as production units.
Run Blender4.4 --background --python-exit-code1 --python this.py -- FOLDER.
"""
import importlib.util
import hashlib
import json
import sys
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def canonical_component(p,origin,pilot):
    """Batch extension of the frozen accepted helper; opposing sides differ.

    Do not edit the accepted4910 generator or change its verified build hash.
    """
    vertices=[];faces=[];materials=[];face_materials=[];normals=[];uvs=[];seen=set()
    for s in p['surfaces']:
        material=pilot.mat(s['colour'],s['linearRGBA'])
        if s['colour'].strip().replace('_','')=='ChromeBlue':
            shader=material.node_tree.nodes.get('Principled BSDF');shader.inputs['Metallic'].default_value=1.;shader.inputs['Roughness'].default_value=.15
        if 'texture' in s:
            assert hashlib.sha256(Path(s['texture']).read_bytes()).hexdigest()==s['textureSha256']
            texture=material.node_tree.nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(s['texture'],check_existing=True)
            texture.interpolation='Linear';texture.extension='EXTEND';material.node_tree.links.new(texture.outputs['Color'],material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
        if material not in materials:materials.append(material)
        mid=materials.index(material)
        for i in range(0,len(s['vertices']),9):
            triangle=[pilot.convert(s['vertices'][j:j+3],origin) for j in range(i,i+9,3)]
            if (triangle[1]-triangle[0]).cross(triangle[2]-triangle[0]).length<1e-12:continue
            corners=[tuple(round(x,7) for x in v) for v in triangle]
            signature=(mid,min(tuple(corners[k:]+corners[:k]) for k in range(3)))
            if signature in seen:continue
            seen.add(signature);index=len(vertices);vertices.extend(triangle);faces.append((index,index+1,index+2));face_materials.append(mid)
            uvs.extend([s['uv'][j//3*2:j//3*2+2] if 'uv' in s else [0,0] for j in range(i,i+9,3)])
            normals.extend(Vector((-s['normals'][j],-s['normals'][j+2],-s['normals'][j+1])) for j in range(i,i+9,3))
    mesh=bpy.data.meshes.new(p['sourcePart']);mesh.from_pydata(vertices,[],faces);mesh.update()
    for material in materials:mesh.materials.append(material)
    for poly,mid in zip(mesh.polygons,face_materials):poly.material_index=mid;poly.use_smooth=True
    mesh.normals_split_custom_set_from_vertices(normals)
    layer=mesh.uv_layers.new(name='CanonicalPrintUV')
    for loop in mesh.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
    o=bpy.data.objects.new('Source_'+p['sourcePart'].replace(':','_'),mesh);bpy.context.collection.objects.link(o)
    o['source_part']=p['sourcePart'];o['canonical_identity']=p['canonicalIdentity'];o['physical_file']=p['file'];o['semantic_assembly']=p['semanticAssembly']
    return o

def simplify(o,lod):
    if lod=='Close':return 0
    points=[tuple(v.co) for v in o.data.vertices]
    bvh=BVHTree.FromPolygons(points,[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bm.to_mesh(o.data);bm.free()
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    d=o.modifiers.new('BoundedCoplanarTessellation','DECIMATE');d.decimate_type='DISSOLVE'
    d.angle_limit=math.radians(.1 if lod=='Combat' else 1);d.delimit={'MATERIAL','NORMAL'}
    bpy.ops.object.modifier_apply(modifier=d.name);o.select_set(False)
    # Choose each mould's reduction from measured bidirectional surface error,
    # rather than copying the pilot ratio. Preserve print/material boundaries.
    reference=o.data.copy();best=o.data.copy();ratio_kept=1.
    low=.12;high=1.
    original_points=[v.co.copy() for v in reference.vertices]
    for attempt in range(5):
        ratio=(low+high)/2;o.data=reference.copy()
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        modifier=o.modifiers.new('MeasuredMouldReduction','DECIMATE');modifier.decimate_type='COLLAPSE';modifier.ratio=ratio;modifier.delimit={'MATERIAL','UV'}
        bpy.ops.object.modifier_apply(modifier=modifier.name);o.select_set(False)
        reduced=BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
        if not reduced:high=ratio;continue
        outward=max((bvh.find_nearest(v.co)[3] for v in o.data.vertices),default=0)
        inward=max((reduced.find_nearest(v)[3] for v in original_points),default=0)
        # Half-LDU Close/Combat; Strategic permits the same bound, never a
        # silhouette-changing generic percentage or identical copied meshes.
        if max(outward,inward)<=(.002 if lod=='Combat' else .008):
            best=o.data.copy();ratio_kept=ratio;high=ratio
        else:low=ratio
    o.data=best;o['measured_lod_ratio']=ratio_kept
    final_bvh=BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
    error=max(max((bvh.find_nearest(v.co)[3] for v in o.data.vertices),default=0),max((final_bvh.find_nearest(v)[3] for v in original_points),default=0))
    assert error<=.008,'Canonical surface error exceeds accepted0.5LDU bound'
    return error

def main():
    assert bpy.app.version==(4,4,0)
    folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    root=Path(__file__).resolve().parents[2]
    spec=importlib.util.spec_from_file_location('pilot',Path(__file__).with_name('generate_t084_hover_scout_pilot.py'))
    pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
    source=json.loads((folder/'input.json').read_text());data=json.loads((folder/'surfaces.json').read_text())
    auth=json.loads((root/'Content/Presentation/t084-production-geometry-authorization.json').read_text())
    assert source['key'] in auth['geometryWorkKeys'] and not source['key'].startswith('4910:')
    assert source['geometryWorkAuthorized'] and not source['globalProductionAuthorized']
    for p,h in source['inputHashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,(p,'changed')
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
    parts=data['parts'];assert len(parts)>0
    points=[s['vertices'][i:i+3] for p in parts for s in p['surfaces'] for i in range(0,len(s['vertices']),3)]
    lo=[min(p[i] for p in points) for i in range(3)];hi=[max(p[i] for p in points) for i in range(3)]
    origin=Vector((-(lo[0]+hi[0])*.008,-(lo[2]+hi[2])*.008,-hi[1]*.016))
    centre=[(lo[0]+hi[0])/2,hi[1],(lo[2]+hi[2])/2]
    # Subtract the distant source/template offset in double precision before
    # the one Float32 conversion. Repeated Vector(float32) operations on large
    # LXF world offsets lose small joints even when the asset itself is small.
    pilot.convert=lambda p,unused:Vector((-(p[0]-centre[0])*.016,-(p[2]-centre[2])*.016,-(p[1]-centre[1])*.016))
    target=source['key'].split(':',1)[1];name='Asset_'+''.join(x.title() for x in target.split('.')[-1].split('_'))
    asset=pilot.empty(name);asset['stable_id']=target;asset['source_set']=source['key'].split(':')[0]
    asset['world_units_per_stud']=.32;asset['geometry_stage']=source['buildPurpose']
    editable=bpy.data.collections.new('EditableCanonicalComponents');bpy.context.scene.collection.children.link(editable)
    originals=[]
    for p in parts:
        # Opposing certified faces at LEGO contact planes are different sides,
        # not a repeated outward shell. Retain both; co-oriented copies remain
        # removed and independent oriented source conservation is mandatory.
        o=canonical_component(p,origin,pilot);o.parent=asset
        for c in list(o.users_collection):c.objects.unlink(o)
        editable.objects.link(o);o.hide_render=True;o.hide_set(True);originals.append(o)
    report={'schema':'t084-batch-generation.v1','key':source['key'],'buildPurpose':source['buildPurpose'],
        'root':name,'worldUnitsPerStud':.32,'stagedComponents':len(parts),'originLdraw':[(lo[0]+hi[0])/2,hi[1],(lo[2]+hi[2])/2],
        'geometryWorkOnly':True,'visualAccepted':False,'lods':{},'generatorSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    for lod in ['Close','Combat','Strategic']:
        lr=pilot.empty('LOD_'+lod,asset);copies=[];error=0
        for base in originals:
            o=base.copy();o.data=base.data.copy();bpy.context.collection.objects.link(o);o.hide_render=False;o.hide_set(False);o.parent=lr
            error=max(error,simplify(o,lod));copies.append(o)
        bpy.ops.object.select_all(action='DESELECT')
        for o in copies:o.select_set(True)
        bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=bpy.context.object
        o.name='Body_Hero_CompleteUnit_'+lod
        # The batch ledger is disjoint: each source row represented once. No
        # hidden editable source or omitted proxy is exported simultaneously.
        for key in list(o.keys()):del o[key]
        o['source_parts']=[p['sourcePart'] for p in parts]
        unique=[];mapping={}
        for i,m in enumerate(o.data.materials):
            if m not in unique:unique.append(m)
            mapping[i]=unique.index(m)
        mids=[mapping[p.material_index] for p in o.data.polygons];o.data.materials.clear()
        for m in unique:o.data.materials.append(m)
        for poly,mid in zip(o.data.polygons,mids):poly.material_index=mid
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
        seen=set();duplicates=[];degenerate=[]
        for face in bm.faces:
            a,b,c=[v.co for v in face.verts]
            if (b-a).cross(c-a).length_squared<=1e-20:degenerate.append(face);continue
            corners=[tuple(round(c,8) for c in v.co) for v in face.verts]
            key=(face.material_index,min(tuple(corners[k:]+corners[:k]) for k in range(3)))
            if key in seen:duplicates.append(face)
            else:seen.add(key)
        if duplicates or degenerate:bmesh.ops.delete(bm,geom=duplicates+degenerate,context='FACES_ONLY')
        bm.to_mesh(o.data);bm.free()
        # Dissolve/weld can leave invalid polygon records that Blender's glTF
        # exporter omits. Validate the actual editable mesh before counting or
        # exporting, rather than silently accepting mismatching LOD reports.
        validated=o.data.validate(verbose=True,clean_customdata=False)
        o.data.update();o.data.calc_loop_triangles()
        assert len(o.data.polygons)==len(o.data.loop_triangles),'Non-triangular/invalid authored LOD faces remain'
        normals=[n.vector.copy() for n in o.data.corner_normals];corrected=0
        # A welded zero-thickness contact has both certified face directions.
        # Blender's inherited smooth corner normal is undefined at that vertex
        # and varied between independent processes (7691 Strategic:2/4 repairs).
        # Determine the ambiguity from geometry, never from that unstable normal.
        incident={}
        face_normals={}
        for t in o.data.loop_triangles:
            a,b,c=[o.data.vertices[i].co for i in t.vertices]
            face_normals[t.polygon_index]=(b-a).cross(c-a).normalized()
            for v in t.vertices:incident.setdefault(v,[]).append(t.polygon_index)
        contact_faces=set()
        for faces in incident.values():
            if any(face_normals[a].dot(face_normals[b])<-.999 for i,a in enumerate(faces) for b in faces[i+1:]):contact_faces.update(faces)

        # Coplanar dissolve/BMesh can leave an obsolete custom normal on a
        # newly tessellated support face. Preserve geometry and winding; repair
        # only invalid corner normals using that face's oriented geometric normal.
        # A welded opposed contact may have ZERO smooth corner normals. glTF
        # otherwise substitutes its default normal, creating a reversed face
        # despite preserved triangle winding. Treat zeros as invalid too.
        for triangle in o.data.loop_triangles:
            a,b,c=[o.data.vertices[i].co for i in triangle.vertices];normal=(b-a).cross(c-a).normalized()
            loops=list(triangle.loops)
            if triangle.polygon_index in contact_faces or any(normals[i].length_squared<.5 for i in loops) or normal.dot(sum((normals[i] for i in loops),Vector())) < -1e-7:
                for i in loops:normals[i]=normal
                # Custom split normals can be merged across a smooth edge by
                # Blender export. A repaired face must retain its own oriented
                # normal, independent of adjacent mould surfaces.
                o.data.polygons[triangle.polygon_index].use_smooth=False
                corrected+=1
        if corrected:o.data.normals_split_custom_set(normals)
        report['lods'][lod]={'triangles':len(o.data.polygons),'maximumSurfaceErrorWorld':error,'exactCoincidentTrianglesRemoved':len(duplicates),
            'numericalDegenerateTrianglesRemoved':len(degenerate),'meshValidationRepairedInvalidData':validated,'invalidTessellatedFaceNormalsCorrected':corrected,'geometryDefinedContactFaces':len(contact_faces)}
    top=max(v.co.z for o in originals for v in o.data.vertices)
    pilot.empty('Socket_Selection',asset);pilot.empty('Socket_Health',asset,(0,0,top+.18))
    # Functional sockets are not guessed from an incomplete assembly.
    bpy.context.preferences.filepaths.save_version=0
    for o in bpy.context.scene.objects:
        if o.name.endswith(('_Combat','_Strategic')):o.hide_set(True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'canonical-components.blend'))
    bpy.ops.object.select_all(action='DESELECT')
    def select(o):
        if editable in o.users_collection:return
        o.hide_set(False);o.select_set(True)
        for c in o.children:select(c)
    select(asset)
    bpy.ops.export_scene.gltf(filepath=str(folder/'canonical-components.glb'),export_format='GLB',use_selection=True,export_apply=True,
        export_yup=True,export_materials='EXPORT',export_cameras=False,export_lights=False,export_extras=True)
    for f in ['input.json','surfaces.json','canonical-components.glb']:
        report[f+'Sha256']=hashlib.sha256((folder/f).read_bytes()).hexdigest()
    (folder/'generation-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('BATCH CANONICAL COMPONENT BUILD:',source['key'],report['lods'])
if __name__=='__main__':main()
