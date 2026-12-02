"""Offline multiview diagnostic only; never changes production .blend/GLB."""
from pathlib import Path
import bpy,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];out=ROOT/'Artifacts/T084-Production-7694'
bpy.ops.wm.open_mainfile(filepath=str(out/'canonical-components.blend'))
for o in bpy.context.scene.objects:
    if o.type=='MESH':o.hide_render=not o.name.endswith('_Close')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12
scene.render.resolution_x=850;scene.render.resolution_y=650;scene.render.resolution_percentage=100
scene.world.color=(.18,.18,.18)
for pos,energy,size in [((6,-8,10),1800,8),((-6,4,7),1500,8),((0,8,10),1300,7)]:
 d=bpy.data.lights.new('DiagnosticArea','AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,0,1.7))-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('DiagnosticCamera');cam=bpy.data.objects.new('DiagnosticCamera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=11
for name,pos,target,scale in [('front',(0,12,5),(0,0,1.7),11),('rear',(0,-12,5),(0,0,1.7),11),('left',(-12,0,5),(0,0,1.7),11),('right',(12,0,5),(0,0,1.7),11),('top',(0,0,15),(0,0,0),11),('three-quarter',(9,12,9),(0,0,1.7),11),('cockpit',(5,10,8),(0,3,3),4)]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale;scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
print('7694 MULTIANGLE DIAGNOSTICS PASS')
