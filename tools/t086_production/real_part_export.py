"""Blender4.4 deterministic infrastructure-only build. No unit/source mutation.
Usage: Blender --background --python-exit-code 1 --python generate.py -- OUT [IDS]
"""
import sys,json,hashlib,math,shutil
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent));from assemblies import build,IDS
STUD=.32
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13'
RGB={'TransClear':'e8eff0','TransBlack':'657582','TransDarkBlue':'5d8da9','Green':'237841','Red':'c91a09','Brown':'583927','Black':'1b2a34','White':'f4f4f0','DarkTurquoise':'008f9b','Yellow':'fac80a','DarkBluishGray':'5b6267','LightBluishGray':'a1a5a2','Orange':'f47b22','Blue':'0055bf','DarkBlue':'143044','Lime':'a5ca18','Tan':'dccb9a','SandRed':'c78b86','Purple':'745495','SandPurple':'845e84','LightGray':'9ba19d','DarkGray':'6d6e5c','PearlSandBlue':'70819a','TransLightBlue':'a4d4e7','TransOrange':'ed9b3b','TransYellow':'efd459','TransNeonGreen':'b1e438','ChromeSilver':'cecece','LightTurquoise':'00aaa4','MetallicSilver':'767676','PearlBlack':'0a1327'}
MATS={};CACHE={};MOULD_QA={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def mat(c,role):
 key=role+'_LEGO_'+c
 if key in MATS:return MATS[key]
 rgb=[int(RGB[c][i:i+2],16)/255 for i in (0,2,4)];rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
 alpha=.58 if c.startswith('Trans') and role=='Glass' else 1
 m=bpy.data.materials.new(key);m.use_nodes=True;m.diffuse_color=(*rgb,alpha)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,alpha);bs.inputs['Metallic'].default_value=1.0 if c in ('ChromeSilver','MetallicSilver','PearlBlack') else 0.0;bs.inputs['Roughness'].default_value=.28 if role!='Rubber' else .75;bs.inputs['Alpha'].default_value=alpha
 if alpha<1:m.surface_render_method='DITHERED'
 m.use_backface_culling=True;MATS[key]=m;return m

def moulds():
 data=json.loads((ART/'mould-catalog-v3.json').read_text())
 for name,info in data['moulds'].items():
  v=[(info['vertices'][i]/20*STUD,info['vertices'][i+2]/20*STUD,-info['vertices'][i+1]/20*STUD) for i in range(0,len(info['vertices']),3)]
  # (x,z,-y) is a proper rotation, parity already baked by canonical loader.
  mesh=bpy.data.meshes.new('Mould_'+name);mesh.from_pydata(v,[],[(i,i+1,i+2) for i in range(0,len(v),3)]);mesh.update()
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bm.to_mesh(mesh);bm.free()
  CACHE[name,'Close']=mesh
  reference=BVHTree.FromPolygons([tuple(v.co) for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons])
  MOULD_QA[name]={'Close':len(mesh.polygons)}
  for lod,ratio,bound in [('Combat',.72,.026),('Strategic',.28,.064)]:
   o=bpy.data.objects.new('Reduction_'+name,mesh.copy());bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
   dec=o.modifiers.new('Coplanar','DECIMATE');dec.decimate_type='DISSOLVE';dec.angle_limit=math.radians(.5);bpy.ops.object.modifier_apply(modifier=dec.name)
   # Bounded mould-only reduction, no generic reduced building surrogate.
   trial=o.data.copy();dec=o.modifiers.new('MouldReduction','DECIMATE');dec.ratio=ratio;bpy.ops.object.modifier_apply(modifier=dec.name)
   candidate=BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
   error=max(max((reference.find_nearest(v.co)[3] for v in o.data.vertices),default=0),max((candidate.find_nearest(v.co)[3] for v in mesh.vertices),default=0))
   if error>bound:o.data=trial;error=0
   CACHE[name,lod]=o.data;MOULD_QA[name][lod]={'polygons':len(o.data.polygons),'maxSurfaceErrorWorld':error,'boundWorld':bound}
   bpy.data.objects.remove(o,do_unlink=True)
 return data['dependencies']
def empty(name,parent,pos):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=Vector(pos)*STUD;return o

def generate(r,out):
 a=build(r);sid=a.id
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 MATS.clear()
 for material in list(bpy.data.materials):
  if material.users==0:bpy.data.materials.remove(material)
 for mesh in list(bpy.data.meshes):
  if mesh.users==0 and mesh not in CACHE.values():bpy.data.meshes.remove(mesh)
 root=empty('Asset_'+''.join(x.title() for x in a.name.split('_')),None,(0,0,0));root['stable_id']=sid;root['status']='ISOLATED_CANDIDATE_NOT_DIRECTOR_ACCEPTED';root['asset_schema']=1;root['world_units_per_build_cell']=2.0
 editable=bpy.data.collections.new('Editable_LEGO_Parts');bpy.context.scene.collection.children.link(editable)
 runtime=[];lod_reports={};bounds={};part_rows=[]
 # Per-mould instances are preserved in the Blender source and LDraw placement export.
 for i,p in enumerate(a.parts):
  rotation=Matrix(p['basis']).to_4x4() if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']),'XYZ').to_matrix().to_4x4()
  matrix=Matrix.Translation(Vector(p['position'])*STUD)@rotation@Matrix.Translation(-Vector(p['datum'])*STUD)
  p['_matrix']=matrix
  obj=bpy.data.objects.new(f'Part_{i:04}_{p["mould"]}_{p["semantic"]}',CACHE[p['mould'],'Close']);editable.objects.link(obj);obj.matrix_world=matrix
  obj['ldraw_mould']=p['mould'];obj['colour']=p['colour'];obj['mechanism_parent']=p['parent'];obj['semantic']=p['semantic'];obj['importance']=p['importance'];obj['part_scale_unmodified']=True
  obj.color=mat(p['colour'],p['role']).diffuse_color
  if not obj.data.materials:obj.data.materials.append(mat('White','Neutral'))
  obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=mat(p['colour'],p['role'])
  part_rows.append({k:v for k,v in p.items() if not k.startswith('_')})
 for lod in ['Close','Combat','Strategic']:
  lroot=empty('LOD_'+lod,root,(0,0,0));runtime.append(lroot);parents={'fixed':lroot};positions={'fixed':Vector((0,0,0))}
  for name,j in a.joints.items():
   pp=positions[j['parent']];pos=Vector(j['position']);node=empty(name+'_'+lod,parents[j['parent']],pos-pp);positions[name]=pos;parents[name]=node;runtime.append(node)
  groups={}
  for p in a.parts:
   if lod=='Strategic' and p['importance']=='Micro':continue
   key=(p['parent'],p['role'],p['colour']);bucket=groups.setdefault(key,{'vertices':[],'faces':[],'seen':set(),'duplicates':0})
   m=CACHE[p['mould'],lod];start=len(bucket['vertices']);base=positions[p['parent']]*STUD
   bucket['vertices'].extend(tuple(p['_matrix']@v.co-base) for v in m.vertices)
   for face in m.polygons:
    f=tuple(start+i for i in face.vertices)
    if p['_matrix'].determinant()<0:f=tuple(reversed(f))
    signature=tuple(sorted(tuple(round(v,7) for v in bucket['vertices'][i]) for i in f))
    if signature in bucket['seen']:bucket['duplicates']+=1;continue
    bucket['seen'].add(signature);bucket['faces'].append(f)
  for decal in a.decals:
   if lod=='Strategic':continue
   key=(decal['parent'],decal['role'],decal['colour']);bucket=groups.setdefault(key,{'vertices':[],'faces':[],'seen':set(),'duplicates':0})
   base=positions[decal['parent']]*STUD;start=len(bucket['vertices']);bucket['vertices'].extend(tuple(Vector(v)*STUD-base) for v in decal['points']);bucket['faces'].append(tuple(start+i for i in range(len(decal['points']))))
  meshes=[];tris=0;allpoints=[];duplicate=0;slivers=0;invalid=0
  for (parent,role,c),bucket in groups.items():
   if not bucket['faces']:continue
   mesh=bpy.data.meshes.new(f'{sid}_{parent}_{c}_{lod}');mesh.from_pydata(bucket['vertices'],[],bucket['faces'])
   # Reduction can leave slightly non-planar n-gons. Bake their triangles
   # before deriving flat normals, so GLTF never triangulates a polygon while
   # retaining the normal of a different surface plane.
   bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='EAR_CLIP')
   def collapsed_triangle(face):
    points=[tuple(float(c) for c in loop.vert.co) for loop in face.loops]
    u=[points[1][k]-points[0][k] for k in range(3)];v=[points[2][k]-points[0][k] for k in range(3)]
    cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    # Float32 BMFace.calc_area can report a sliver for exactly collinear
    # float32 corners. Evaluate those stored corners in Python double, as
    # the independent exported-triangle validator does.
    return sum(c*c for c in cross)<1e-20
   collapsed=[f for f in bm.faces if collapsed_triangle(f)]
   slivers+=len(collapsed)
   if collapsed:bmesh.ops.delete(bm,geom=collapsed,context='FACES_ONLY')
   oriented=set();repeated=[]
   for face in bm.faces:
    corners=[tuple(round(v,7) for v in loop.vert.co) for loop in face.loops]
    signature=min(tuple(corners[k:]+corners[:k]) for k in range(3))
    if signature in oriented:repeated.append(face)
    else:oriented.add(signature)
   duplicate+=len(repeated)
   if repeated:bmesh.ops.delete(bm,geom=repeated,context='FACES_ONLY')
   if sid=='building.rock_raiders.hq' or r.get('_deterministicContactCleanup',False):
    # Indexed opposed contact triangles can be created by splitting touching
    # n-gons. Mesh.validate otherwise keeps an arbitrary side. Cull both
    # interior sides explicitly on this assembly for reproducible export.
    bm.verts.index_update();contacts={}
    for face in bm.faces:contacts.setdefault(tuple(sorted(v.index for v in face.verts)),[]).append(face)
    opposed=[face for faces in contacts.values() if len(faces)>1 for face in faces]
    duplicate+=len(opposed)
    if opposed:bmesh.ops.delete(bm,geom=opposed,context='FACES_ONLY')
   bm.normal_update();bm.to_mesh(mesh);bm.free()
   for polygon in mesh.polygons:polygon.use_smooth=False
   mesh.materials.append(mat(c,role));mesh.update()
   # Blender's GLTF exporter calls Mesh.validate() itself. Do the same before
   # saving the editable runtime and counting triangles: triangulating adjacent
   # n-gons can expose duplicate indexed faces that the exporter would remove.
   before_faces=len(mesh.polygons);mesh.validate(clean_customdata=True);invalid+=before_faces-len(mesh.polygons)
   assert not mesh.validate(clean_customdata=True),'Runtime mesh cleanup is not idempotent'
   mesh.update()
   precise_normals=[None]*len(mesh.loops)
   for face in mesh.polygons:
    assert len(face.vertices)==3
    pts=[tuple(float(c) for c in mesh.vertices[i].co) for i in face.vertices]
    u=[pts[1][k]-pts[0][k] for k in range(3)];v=[pts[2][k]-pts[0][k] for k in range(3)]
    cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);length=math.sqrt(sum(c*c for c in cross))
    assert length>=1e-10,'Unresolved collapsed triangle after exact cleanup'
    normal=tuple(c/length for c in cross)
    for loop in face.loop_indices:precise_normals[loop]=normal
   mesh.normals_split_custom_set(precise_normals)
   mesh.calc_loop_triangles();tris+=len(mesh.loop_triangles)
   o=bpy.data.objects.new(f'{role}_Hero_{parent}_{c}_{lod}',mesh);bpy.context.collection.objects.link(o);o.parent=parents[parent];meshes.append(o);runtime.append(o)
   allpoints.extend(Vector(v)+positions[parent]*STUD for v in bucket['vertices']);duplicate+=bucket['duplicates']
  bounds[lod]={'min':[min(v[i] for v in allpoints) for i in range(3)],'max':[max(v[i] for v in allpoints) for i in range(3)]}
  lod_reports[lod]={'triangles':tris,'drawSurfaces':len(meshes),'parts':sum(lod!='Strategic' or p['importance']!='Micro' for p in a.parts),'coincidentFacesRemoved':duplicate,'collapsedReductionSliversRemoved':slivers,'duplicateIndexedFacesRemovedBeforeExport':invalid}
 for name,pos in a.sockets.items():
  parent=a.socket_parents.get(name)
  attachment=next(o for o in runtime if o.name==parent+'_Close') if parent else root
  local=Vector(pos)-Vector(a.joints[parent]['position']) if parent else Vector(pos)
  runtime.append(empty(name,attachment,local))
 runtime.append(root)
 assert lod_reports['Close']['triangles']>lod_reports['Combat']['triangles']>lod_reports['Strategic']['triangles'],lod_reports
 editable.hide_render=True;editable.hide_viewport=True
 for o in runtime:
  if o.name.endswith('_Combat') or o.name.endswith('_Strategic') or o.name in ('LOD_Combat','LOD_Strategic'):o.hide_set(True)
 variant=r.get('_variant','ground');fileid=sid if variant=='ground' else sid+'.air'
 dest=out/fileid;dest.mkdir(parents=True,exist_ok=True);blend=dest/(fileid+'.blend');glb=dest/(fileid+'.glb')
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(blend))
 for o in runtime:o.hide_set(False)
 bpy.ops.object.select_all(action='DESELECT')
 for o in runtime:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=True,export_apply=True,export_materials='EXPORT',export_draco_mesh_compression_enable=False,export_skins=False)
 original=a.record['identity']['sourceClassification'];approach='ORIGINAL_LEGO_CONSTRUCTION' if original=='NEW GAME CONTENT' else 'ADAPTED_LEGO_CONSTRUCTION'
 # Alien infrastructure is explicitly new content in Phase03, independent of old registry punctuation.
 if a.faction=='Aliens':approach='ORIGINAL_LEGO_CONSTRUCTION'
 report={'stableId':sid,'variant':variant,'fileId':fileid,'decorations':len(a.decals),'decorationProvenance':'Project-authored surface-only consoles and photovoltaic grids; not official authenticated prints','nameUa':r['proposal']['nameUa'],'faction':a.faction,'constructionApproach':approach,'sourceClassification':original,'sourceSets':r['identity']['sourceSets'],'sourceEvidence':r['sourceEvidence'],'designVersion':r['designVersion'],'candidateStatus':'BUILT_AWAITING_RENDER_QA','directorAccepted':False,'globalIntegrationAuthorized':False,'glbSha256':sha(glb),'sourceBlend':str(blend),'parts':len(a.parts),'moulds':sorted({p['mould'] for p in a.parts}),'lods':lod_reports,'boundsBlender':bounds,'studWorldUnits':STUD,'footprintMask':r['contentBuilding']['footprintMask'],'productionExit':r['contentBuilding'].get('productionExit'),'root':root.name,'coordinateContract':{'sourceUp':'+Z','sourceForward':'+Y','godotUp':'+Y','godotForward':'-Z','rootOrigin':'authoritative-footprint-centre','rootScale':[1,1,1],'cellWorldUnits':2},'mechanisms':a.joints,'sockets':a.sockets,'notes':a.notes,'eventBindings':r['eventBindings'],'states':r['states'],'visualReferences':r['visualReferences'],'purpose':r['proposal']['purpose'],'constraints':r['proposal']['constraint'],'mechanismDescription':r['proposal']['mechanism'],'generatorSha256':sha(__file__),'assembliesSha256':sha(Path(__file__).with_name('assemblies.py')),'geometrySource':'Pinned LDraw2026-08 moulds with retained per-file licences;58947 uses separately hash-locked installed LEGO Digital Designer CCAL2.0 shape. No accepted or blocked unit assemblies imported.'}
 report.update(socketParents=a.socket_parents,subassemblies=a.subassemblies,connections=a.connections,mechanicalScenario=a.mechanicalScenario,exemplarVersion='architecture-v3',experimentalPredecessorPreserved=True)
 save(dest/'assembly.json',part_rows);save(dest/'candidate.json',report);save(dest/'project-surface-ink.json',a.decals)
 # Independent source placement data editable without Blender.
 lines=['0 '+sid+' — '+approach,'0 !LICENSE Project assembly; moulds LDraw CC BY4.0','0 BFC CERTIFY CCW']
 for p in a.parts:
  m=p['_matrix'];conv=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));t=conv@m@conv.inverted();xyz=[t[i][3]/.016 for i in range(3)];rot=[t[i][j] for i in range(3) for j in range(3)]
  colour_codes={'TransClear':47,'TransBlack':40,'TransDarkBlue':33,'Brown':6,'Black':0,'Blue':1,'Green':2,'Red':4,'Yellow':14,'White':15,'LightBluishGray':71,'DarkBluishGray':72,'DarkTurquoise':3,'Orange':25,'Lime':27,'Tan':19,'Purple':22,'SandRed':153,'DarkBlue':272,'TransOrange':57,'TransLightBlue':43,'TransYellow':46,'TransNeonGreen':42,'LightGray':7,'DarkGray':8,'SandPurple':373,'PearlSandBlue':135,'ChromeSilver':383,'LightTurquoise':11,'MetallicSilver':80,'PearlBlack':83}
  colour_codes.update(r.get('_nativeLdrawColourCodes',{}))
  lines.append('1 '+str(colour_codes[p['colour']])+' '+' '.join(f'{v:.8g}' for v in xyz+rot)+' '+p['mould']+'.dat')
 (dest/(fileid+'.ldr')).write_text('\n'.join(lines)+'\n')
 print('BUILT',sid,len(a.parts),[lod_reports[x]['triangles'] for x in lod_reports],flush=True)
 return report

def main():
 assert bpy.app.version[:2]==(4,4),bpy.app.version
 args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve();ids=set(args[1].split(',')) if len(args)>1 else None
 records=[r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'] if r['identity']['stableId'] in IDS]
 dependencies=moulds();save(out/'mould-validation.json',{'moulds':MOULD_QA,'dependencies':dependencies,'catalogSha256':sha(ART/'mould-catalog-v3.json')})
 reports=[generate(r,out) for r in records if ids is None or r['identity']['stableId'] in ids]
 for r in records:
  if r['identity']['stableId'].endswith(('modular_sentinel_defense','etx_defense_node')) and (ids is None or r['identity']['stableId'] in ids):
   alternate=dict(r);alternate['_variant']='air';generate(alternate,out)
 save(out/'batch.json',reports)
if __name__=='__main__':main()
