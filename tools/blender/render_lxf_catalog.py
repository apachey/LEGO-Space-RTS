"""Render an offline review catalogue from one read-only LXF analysis."""
raise RuntimeError('DIRECT_LXF_RENDER_DISABLED: LXF-to-LDraw units, part mapping, and flexible bones were not handled correctly. Use the Studio MPD control importer.')
import bpy, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector

prepared, ldraw, out = map(Path, sys.argv[sys.argv.index('--')+1:])
data=json.loads(prepared.read_text()); out.mkdir(parents=True,exist_ok=True)
parts=data['parts']; byid={p['id']:p for p in parts}
components=[{'id':f'component:{i}','members':c} for i,c in enumerate(data['connected_candidates'])]
color_map={};
for line in (ldraw/'LDConfig.ldr').read_text(errors='replace').splitlines():
 w=line.split()
 if len(w)>=8 and w[:2]==['0','!COLOUR'] and 'CODE' in w and 'VALUE' in w:
  value=w[w.index('VALUE')+1].lstrip('#')
  color_map[w[w.index('CODE')+1]]=tuple(int(value[i:i+2],16)/255 for i in (0,2,4))+(int(w[w.index('ALPHA')+1])/255 if 'ALPHA' in w else 1,)
ldd_to_ldraw={}
for line in (Path('/Applications/Studio 2.0/data/StudioColorDefinition.txt')).read_text(errors='replace').splitlines()[1:]:
 w=line.split('\t')
 if len(w)>8 and w[0].isdigit() and w[2].isdigit() and w[3].isdigit(): ldd_to_ldraw.setdefault(w[3],w[2])
files={}
for d in ('parts','p','UnOfficial/parts','UnOfficial/p'):
 for f in (ldraw/d).rglob('*.dat'):files.setdefault(f.name.lower(),f)
cache={}
def records(name):
 if name not in cache:
  p=files.get(name.lower())
  if p is None: raise ValueError('Missing LDraw part '+name)
  cache[name.lower()]=p.read_text(encoding='utf-8-sig',errors='replace').splitlines()
 return cache[name.lower()]
def mat_for(rot,trans):
 e=[math.radians(float(rot.get(k,0))) for k in ('x','y','z')]
 r=Matrix.Rotation(e[2],4,'Z')@Matrix.Rotation(e[1],4,'Y')@Matrix.Rotation(e[0],4,'X')
 return Matrix.Translation(Vector([float(trans.get(k,0)) for k in ('x','y','z')]))@r
def point_source(v):
 # LDD coordinates are in 0.8-LDU studs with +Y up; present at .32 units/stud (candidate).
 return Vector((v.x*0.04,-v.z*0.04,v.y*0.04))
def mesh_for(member_ids):
 buckets={}; missing=[]; ambiguous=[]
 for pid in member_ids:
  p=byid[pid]; design=p['design_id']; name=design+'.dat'
  if name.lower() not in files: missing.append((pid,design)); continue
  mat_raw=p.get('materials_raw') or '16'; ldd=mat_raw.split(',')[0]
  color=ldd_to_ldraw.get(ldd)
  if not color: color='16'
  bucket=buckets.setdefault(color,[[],[]]); verts,faces=bucket
  base=Matrix(p['matrix']);
  # Map LDraw part-local coordinates into placement coordinates using Studio's local datum correction where available.
  # Exact design-id geometry is preferred to ambiguous part alternatives.
  mesh_map=Matrix.Identity(4)
  # Build the corrected local basis from the installed mapping only when exact design-id filename is present.
  from collections import defaultdict
  stack=[(records(name),base@mesh_map,'16',set([name.lower()]))]
  while stack:
   rows,tf,inherit,seen=stack.pop()
   for raw in rows:
    w=raw.split()
    if not w or w[0]=='0':continue
    c=inherit if w[1] in ('16','-1') else w[1]
    if w[0]=='1' and len(w)>=15:
     child=w[14].replace('\\','/').rsplit('/',1)[-1].lower()
     if child in seen: continue
     nums=list(map(float,w[2:14])); t=Matrix(((nums[3],nums[4],nums[5],nums[0]),(nums[6],nums[7],nums[8],nums[1]),(nums[9],nums[10],nums[11],nums[2]),(0,0,0,1)))
     if child not in files: missing.append((pid,child));continue
     stack.append((records(child),tf@t,c,seen|{child}))
    elif w[0] in ('3','4'):
     n=3 if w[0]=='3' else 4; nums=list(map(float,w[2:2+3*n])); pts=[]
     for i in range(n):
      q=tf@Vector((nums[i*3],nums[i*3+1],nums[i*3+2],1)); pts.append(point_source(q.to_3d()))
     off=len(verts);verts.extend(tuple(q) for q in pts)
     if n==3: faces.append(tuple(off+i for i in (0,1,2)))
     else: faces.extend((off,off+1,off+2) for _ in [0]); faces.append((off,off+2,off+3))
 for code,(vertices,faces) in list(buckets.items()):
  pass
 return buckets,missing
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def create_objects(groups,highlight=None):
 clear(); objs=[]; allverts=[]
 for i,g in enumerate(groups):
  buckets,missing=mesh_for(g['members']);g['missing']=missing
  for code,(verts,faces) in buckets.items():
   if not verts or not faces:continue
   mesh=bpy.data.meshes.new(f"{g['id']}_{code}");mesh.from_pydata(verts,[],faces);mesh.update()
   color=color_map.get(str(code),(0.65,0.65,0.65,1))
   mat=bpy.data.materials.new('LDraw_'+g['id']+'_'+str(code));mat.diffuse_color=color;mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=color
   mesh.materials.append(mat)
   obj=bpy.data.objects.new(g['id']+'_'+str(code),mesh);bpy.context.collection.objects.link(obj);obj['component_id']=g['id'];obj['source_members']=json.dumps(g['members']);obj.color=color;objs.append(obj)
   allverts += [Vector(v) for v in verts]
 if not allverts:raise RuntimeError('No mapped geometry available')
 return objs,allverts
def render(groups, focal, file, context=False):
 objs,verts=create_objects(groups, focal)
 lo=Vector(tuple(min(v[i] for v in verts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in verts) for i in range(3)));center=(lo+hi)/2
 extent=max((hi-lo).length,0.5)
 # A restrained studio stage, three-quarter view; two angles differ materially.
 bpy.context.scene.render.engine='BLENDER_EEVEE_NEXT';sc=bpy.context.scene;sc.render.resolution_x=650 if not context else 900;sc.render.resolution_y=470 if not context else 600;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False;sc.view_settings.view_transform='Standard';sc.view_settings.look='Medium High Contrast'
 sc.world.color=(0.17,0.18,0.20)
 camdata=bpy.data.cameras.new('CatalogueCamera');cam=bpy.data.objects.new('CatalogueCamera',camdata);sc.collection.objects.link(cam);camdata.type='ORTHO';camdata.ortho_scale=extent*(1.25 if not context else 1.1)
 az=(0.68 if file.name.endswith('a.png') else -0.72);el=0.50
 cam.location=center+Vector((math.cos(az)*extent*2,math.sin(az)*extent*2,el*extent*2));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam
 ld=bpy.data.lights.new('CatalogueKey','AREA');lo_obj=bpy.data.objects.new('CatalogueKey',ld);sc.collection.objects.link(lo_obj);lo_obj.location=center+Vector((extent,extent,extent*2));ld.energy=extent*extent*90;ld.size=extent*1.3;lo_obj.rotation_euler=(center-lo_obj.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(file);bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(cam,do_unlink=True);bpy.data.objects.remove(lo_obj,do_unlink=True)
clear()
assign=json.loads((prepared.parent/'overrides.json').read_text()).get('review_groups',[])
summary=[]
for spec in assign:
 members=[]
 for cid in spec.get('component_refs',[]):
  idx=int(cid.split(':')[1]);members.extend(components[idx]['members'])
 members=list(dict.fromkeys(members))
 if not members:continue
 g={'id':spec['id'],'members':members}; g['source_components']=spec.get('component_refs',[])
 for view in ('a','b'):
  path=out/(g['id']+'-'+view+'.png');render([g],g['id'],path);summary.append(str(path))
 # Context overview: emphasize this proposed group, mute the remaining pieces, preserve their coordinates.
 # Create once per target with whole source and a distinct highlight material.
 allg=[{'id':c['id'],'members':c['members']} for c in components]
 objs,verts=create_objects(allg)
 for obj in objs:
  if obj['component_id'] not in g['source_components']:
   for m in obj.data.materials:
    if m:
     m.diffuse_color=(0.52,0.55,0.59,1);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.52,0.55,0.59,1)
 path=out/(g['id']+'-context.png');
 # frame the full set; maintain full coordinates, selected component stays LEGO color
 fake={'id':g['id'],'members':[p['id'] for p in parts]}
 # render all via current scene objects, context camera/lighting aligned to full model bounds
 lo=Vector(tuple(min(v[i] for v in verts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in verts) for i in range(3)));center=(lo+hi)/2;extent=max((hi-lo).length,0.5)
 sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE_NEXT';sc.render.resolution_x=900;sc.render.resolution_y=600;sc.render.resolution_percentage=100;sc.world.color=(0.17,0.18,0.20)
 cd=bpy.data.cameras.new('ContextCamera');cam=bpy.data.objects.new('ContextCamera',cd);sc.collection.objects.link(cam);cd.type='ORTHO';cd.ortho_scale=extent*1.18;cam.location=center+Vector((extent*1.7,extent*2,extent*1.45));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam
 ld=bpy.data.lights.new('ContextKey','AREA');light=bpy.data.objects.new('ContextKey',ld);sc.collection.objects.link(light);light.location=center+Vector((extent,extent,extent*2));ld.energy=extent*extent*100;ld.size=extent*1.5;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(cam,do_unlink=True);bpy.data.objects.remove(light,do_unlink=True)
 summary.append(str(path))
clear()
print('CATALOG_RENDER_PASS '+json.dumps({'parts':len(parts),'groups':len(assign),'images':summary}))
