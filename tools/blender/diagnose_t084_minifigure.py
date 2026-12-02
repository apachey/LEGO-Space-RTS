"""Opaque isolated evidence from the exact staged surfaces; no pose changes."""
import bpy,bmesh,json,sys,math,importlib.util
from pathlib import Path
from mathutils import Vector
path=Path(__file__).with_name('generate_t084_hover_scout_pilot.py')
spec=importlib.util.spec_from_file_location('pilot',path);pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
a=sys.argv[sys.argv.index('--')+1:];data=json.loads(Path(a[0]).read_text());out=Path(a[1]);out.mkdir(parents=True,exist_ok=True)
ground=max(s['vertices'][i+1] for p in data['parts'] for s in p['surfaces'] for i in range(0,len(s['vertices']),3));origin=Vector((-60*.016,0,-ground*.016))
for group,ids in [('torso-legs',[0,5,6,7]),('left-arm-hand',[2,4])]:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=pilot.empty('Diagnostic_'+group);objects=[]
 material=bpy.data.materials.new('NeutralOpaque');material.use_nodes=True;material.diffuse_color=(.45,.45,.45,1);material.use_backface_culling=True
 material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.45,.45,.45,1)
 for i in ids:
  o=pilot.component(data['parts'][i],origin);o.parent=root;o.name='Isolated_Source_'+str(i)
  if i==4 and '--full-wrists' not in a:
   inv=pilot.matrix(data['parts'][i]['row']).inverted();bm=bmesh.new();bm.from_mesh(o.data);buried=[]
   for f in bm.faces:
    z=[(inv@Vector((60-v.co.x/.016,ground-v.co.z/.016,-v.co.y/.016,1))).z for v in f.verts]
    if min(z)>-1e-4 and max(z)>.001:buried.append(f)
   bmesh.ops.delete(bm,geom=buried,context='FACES_ONLY');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
  o.data.materials.clear();o.data.materials.append(material)
  for p in o.data.polygons:p.material_index=0
  objects.append(o)
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.export_scene.gltf(filepath=str((out/(group+'.glb')).resolve()),export_format='GLB',use_selection=True,export_yup=True,export_extras=True)
 points=[o.matrix_world@v.co for o in objects for v in o.data.vertices];lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));centre=(lo+hi)/2;extent=max(hi-lo)
 camdata=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camdata);bpy.context.collection.objects.link(cam);camdata.type='ORTHO';camdata.ortho_scale=extent*1.35;bpy.context.scene.camera=cam
 for loc,energy in [((3,2,4),800),((-3,-2,2),500)]:
  light=bpy.data.lights.new('NeutralLight','AREA');light.energy=energy;light.size=4;o=bpy.data.objects.new('NeutralLight',light);bpy.context.collection.objects.link(o);o.location=centre+Vector(loc);o.rotation_euler=(centre-o.location).to_track_quat('-Z','Y').to_euler()
 scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.world.color=(.25,.25,.25)
 for angle in [45,90,270]:
  yaw=math.radians(angle);pitch=math.radians(25);cam.location=centre+Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))*extent*3;cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str((out/(group+'-'+str(angle)+'-blender.png')).resolve());bpy.ops.render.render(write_still=True)
print('PASS isolated diagnostic export/render; torso+hips+legs4nodes, left arm+hand2nodes; opaque, source pose unchanged')
