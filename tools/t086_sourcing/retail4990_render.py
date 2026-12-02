"""Independent neutral Blender renders of immutable editable source assemblies.
Uses native per-part meshes, never GLB runtime meshes, decimated LODs or AI images.
"""
import json,sys,math,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from retail4990_prepare import ART,SID,save,sha
VIEWS=[('front',0,20,0),('right',90,20,0),('rear',180,20,0),('left',270,20,0),('elevated',225,40,0),('official',45,35,0),('24',225,35,48),('44',225,35,88),('72',225,35,144),('chain',45,20,5.5),('hoses-gantry',45,25,5),('hoses-pad',45,30,4.2),('laser',45,25,5),('foundation',225,20,9)]
def main():
    sources=json.loads((ART/'sources.json').read_text());args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    only_view=args[1] if args and args[0]=='--only-view' else None
    selected=[] if only_view else args
    sources=[s for s in sources if not selected or s['key'] in selected]
    proof=json.loads((ART/'Evidence/source-cad-renders.json').read_text()) if selected or only_view else []
    proof=[p for p in proof if p['sourceKey'] not in {s['key'] for s in sources} or (only_view and p['view']!=only_view)]
    out=ART/'SourceCADRenders';out.mkdir(exist_ok=True)
    for s in sources:
        folder=Path(s['folder']);blend=folder/(SID+'.blend');bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
        # Editable parts predate runtime cleanup and retain all source transforms.
        for parts in bpy.data.collections:
            if parts.name.startswith('Editable_LEGO_Parts'):parts.hide_render=False;parts.hide_viewport=False
        original=[o for o in bpy.data.objects if o.name.startswith('Part_')]
        assert len(original)>0, 'Missing actual editable source parts'
        for o in bpy.data.objects:o.hide_render=o not in original
        for o in original:o.hide_render=False;o.hide_set(False)
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.use_denoising=True
        # CPU renderer avoids dependence on viewport materials or Godot's exporter.
        scene.render.resolution_x=1024;scene.render.resolution_y=768;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
        scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast' if False else 'None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
        scene.world=bpy.data.worlds.new('NeutralComparisonWorld');scene.world.use_nodes=True
        scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.68,.72,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.6
        bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.02));ground=bpy.context.object
        m=bpy.data.materials.new('ComparisonGround');m.diffuse_color=(.38,.42,.45,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.38,.42,.45,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.85;ground.data.materials.append(m)
        for name,location,energy,size in [('Key',(15,-20,28),2000,12),('Fill',(-16,10,18),1300,15)]:
            data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=location;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
        data=bpy.data.cameras.new('ComparisonCamera');data.type='PERSP';data.sensor_fit='VERTICAL';data.sensor_height=24;data.lens=24/(2*math.tan(math.radians(18)));data.clip_end=600
        camera=bpy.data.objects.new('ComparisonCamera',data);scene.collection.objects.link(camera);scene.camera=camera
        b=s['report']['boundsBlender']['Close'];lo=b['min'];hi=b['max'];focus=Vector([(lo[i]+hi[i])/2 for i in range(3)]);detail=max(hi[i]-lo[i] for i in range(3))*1.65
        for key,yaw,pitch,span in VIEWS:
            if only_view and key!=only_view:continue
            detail_focus={'chain':(-10.976,2.56,6.035),'hoses-gantry':(0,.32,7.315),'hoses-pad':(5.12,-2.08,3.795),'laser':(5.28,2.56,9.795),'foundation':(-.96,2.24,1.971)}
            selected_focus=Vector(detail_focus[key]) if key in detail_focus else focus
            span=span or detail;d=span/(2*math.tan(math.radians(18))*(1024/768));a=math.radians(yaw);e=math.radians(pitch)
            camera.location=selected_focus+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d
            camera.rotation_euler=(selected_focus-camera.location).to_track_quat('-Z','Y').to_euler()
            path=out/(s['key']+'-'+key+'.png');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            proof.append({'sourceKey':s['key'],'view':key,'yaw':yaw,'pitch':pitch,'span':span,'focusBlender':list(selected_focus),'cameraBlender':list(camera.location),'path':str(path.relative_to(ART)),'sha256':sha(path),'sourceBlend':str(blend),'sourceBlendSha256':sha(blend),'editableMaterialFragments':len(original),'renderer':'Blender4.4 Cycles CPU 12 samples denoised','sourceMeshMode':'unmerged editable native moulds / no GLB, no LOD reduction'})
            save(ART/'Evidence/source-cad-renders.json',proof)
    print('SOURCE_CAD_RENDERS',len(proof))
if __name__=='__main__':main()
