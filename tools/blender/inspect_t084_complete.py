"""Internal renderer inspection only; never a director review candidate."""
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(folder/'canonical-components.blend'))
for root in bpy.data.objects:
    if root.name.startswith('LOD_'):
        for child in root.children:child.hide_render=root.name!='LOD_Close'
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1000;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.world.color=(.25,.25,.25)
asset=next(o for o in bpy.data.objects if o.name.startswith('Asset_'))
meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
points=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
centre=(lo+hi)/2;size=max(hi-lo)
camera_data=bpy.data.cameras.new('InternalInspection');camera=bpy.data.objects.new('InternalInspection',camera_data);scene.collection.objects.link(camera);scene.camera=camera
camera_data.type='ORTHO';camera_data.ortho_scale=size*1.45
for location,power in [((-.6,-.8,1.4),1700),((1,.5,.8),900)]:
    ld=bpy.data.lights.new('NeutralInspection','AREA');light=bpy.data.objects.new(ld.name,ld);scene.collection.objects.link(light)
    light.location=centre+Vector(location)*size;light.rotation_euler=(centre-light.location).to_track_quat('-Z','Y').to_euler();ld.energy=power*size*size/12;ld.shape='DISK';ld.size=size
for label,position in [('front',(1.3,1.7,1.3)),('rear',(-1.3,-1.7,1.2)),('side',(2,0,.8))]:
    camera.location=centre+Vector(position)*size;camera.rotation_euler=(centre-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(folder/('internal-'+label+'.png'));bpy.ops.render.render(write_still=True)
