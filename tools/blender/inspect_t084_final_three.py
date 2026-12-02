"""Disposable final-three diagnostic angles; never save/export edited source."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();sid=folder.name;dest=folder.parent/'review3'/sid;dest.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(folder/'canonical-components.blend'))
for o in bpy.data.objects:
 if o.name.startswith('LOD_'):
  for c in o.children:c.hide_render=o.name!='LOD_Close'
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1100;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.world.color=(.25,.25,.25)
meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
def bounds(objects):
 points=[o.matrix_world@v.co for o in objects for v in o.data.vertices];lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));return (lo+hi)/2,max(hi-lo)
centre,size=bounds(meshes);camdata=bpy.data.cameras.new('DiagnosticOnly');camera=bpy.data.objects.new('DiagnosticOnly',camdata);scene.collection.objects.link(camera);scene.camera=camera;camdata.type='ORTHO';camdata.ortho_scale=size*1.25
for vector,power in [((-.6,.8,1.4),1700),((1,-.5,.8),900)]:
 ld=bpy.data.lights.new('DiagnosticOnly','AREA');o=bpy.data.objects.new(ld.name,ld);scene.collection.objects.link(o);o.location=centre+Vector(vector)*size;o.rotation_euler=(centre-o.location).to_track_quat('-Z','Y').to_euler();ld.energy=power*size*size/12;ld.shape='DISK';ld.size=size
views=[('front',(0,2,.5)),('rear',(0,-2,.5)),('left',(-2,0,.35)),('right',(2,0,.35)),('top',(0,.001,2))]
for label,vector in views:
 camera.location=centre+Vector(vector)*size;camera.rotation_euler=(centre-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(dest/('diagnostic-'+label+'.png'));bpy.ops.render.render(write_still=True)
if sid=='4940':
 for label,files,refs,vector in [('cockpit',['30298.dat','30299.dat'],[],(.9,1.3,.65)),('chin',[],['4940:part:'+x for x in ['87','88','110','111']],(.8,2,-.1))]:
  objects=[o for o in bpy.data.objects if o.get('physical_file') in files or o.get('source_part') in refs];focus,scale=bounds(objects);camdata.ortho_scale=scale*1.5;camera.location=focus+Vector(vector)*size;camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(dest/('diagnostic-'+label+'.png'));bpy.ops.render.render(write_still=True)
print('DIAGNOSTIC MULTI-ANGLE PASS',sid)
