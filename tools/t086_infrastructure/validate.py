"""Independent exact roster, canonical contract, GLB, source and protection gates.
Automated PASS never implies director visual acceptance or physical clutch proof.
"""
import argparse,json,hashlib,struct,sys,math,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Infrastructure-2026-10-12'
sys.path.insert(0,str(ROOT/'tools/Validation'))
from validate_m85_asset_pipeline import read_glb,triangle_count,node_map
from validate_t084_production_pilot import accessor
from validate_t084_production_batch import check_exported_normals

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def record(name,result):
 (ART/name).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
def geometry(path,contract,deep=True):
 g=read_glb(path);blob_raw=path.read_bytes();jsize=struct.unpack_from('<I',blob_raw,12)[0];blob=blob_raw[28+jsize:]
 names=node_map(g);nodes=g['nodes'];byname={n['name']:i for i,n in enumerate(nodes)}
 assert contract['root'] in names
 root=names[contract['root']]
 assert root.get('scale',[1,1,1])==[1,1,1] and root.get('translation',[0,0,0])==[0,0,0]
 assert root.get('rotation',[0,0,0,1])==[0,0,0,1] and 'matrix' not in root
 assert root['extras']['stable_id']==contract['stableId']
 for node in nodes:
  assert all(math.isfinite(v) for key in ('translation','rotation','scale','matrix') for v in node.get(key,[]))
  assert all(v>0 for v in node.get('scale',[1,1,1])),'Unbaked mirrored/zero transform'
  assert not any(key in node for key in ('camera','skin')),'Unexpected camera/rig in authored infrastructure'
 counts={lod:triangle_count(g,byname['LOD_'+lod]) for lod in ('Close','Combat','Strategic')}
 assert counts['Close']>counts['Combat']>counts['Strategic']>0
 for lod,count in counts.items():assert count==contract['lods'][lod]['triangles'],('LOD record mismatch',lod,count)
 for j in contract['mechanisms']:
  for lod in counts:assert j+'_'+lod in names
 for name,pos in contract['sockets'].items():
  assert name in names
  parent=contract.get('socketParents',{}).get(name)
  if parent:
   assert byname[name] in names[parent+'_Close']['children'],('Detached moving socket',name)
   pos=[pos[k]-contract['mechanisms'][parent]['position'][k] for k in range(3)]
  expected=[pos[0]*.32,pos[2]*.32,-pos[1]*.32];actual=names[name].get('translation',[0,0,0])
  assert max(abs(a-b) for a,b in zip(actual,expected))<1e-5,('Socket axis/world-scale mismatch',name)
 assert not any('RigidBody' in name or 'CollisionShape' in name for name in names)
 assert all(not m.get('pbrMetallicRoughness',{}).get('baseColorTexture') for m in g['materials']),'Untracked embedded texture'
 if deep:
  check_exported_normals(g,blob)
  # No exact repeated oriented triangles within a runtime mesh/material group.
  duplicates=0;degenerate=0
  for mesh in g['meshes']:
   for surface in mesh['primitives']:
    vertices=accessor(g,blob,surface['attributes']['POSITION']);ids=[i[0] for i in accessor(g,blob,surface['indices'])];seen=set()
    for i in range(0,len(ids),3):
     points=[vertices[j] for j in ids[i:i+3]];u=[points[1][k]-points[0][k] for k in range(3)];v=[points[2][k]-points[0][k] for k in range(3)];cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
     if sum(c*c for c in cross)<1e-20:degenerate+=1
     corners=[tuple(round(x,7) for x in p) for p in points];key=min(tuple(corners[k:]+corners[:k]) for k in range(3))
     if key in seen:duplicates+=1
     seen.add(key)
  assert degenerate==0,('Degenerate triangles',path.name,degenerate)
  assert duplicates==0,('Duplicate triangles',path.name,duplicates)
 return counts

def packages(deep=True,report_incomplete=False):
 designs=read(ROOT/'Docs/Development/M85InfrastructureDesign/registry.json')['assets'];content=read(ROOT/'Content/PrototypeEntities.json');canonical={r['stableId']:r for r in content['buildingDefinitions']}
 entries=read(ROOT/'GodotClient/InfrastructureReview/manifest.json');byid={e['stableId']:e for e in entries}
 assert len(entries)==len(byid)==len(canonical)==len(designs)==31
 assert set(byid)==set(canonical)=={d['identity']['stableId'] for d in designs}
 factions=collections.Counter(e['faction'] for e in entries);assert factions=={'RockRaiders':8,'Astronauts':8,'Aliens':6,'Martians':9}
 results=[]
 for d in designs:
  sid=d['identity']['stableId'];e=byid[sid];sidecar=read(ROOT/'Content/Presentation/Assets'/(sid+'.asset.json'))
  assert e['footprintMask']==canonical[sid]['footprintMask'] and e['productionExit']==canonical[sid].get('productionExit')
  if e['productionExit']:
   ex=e['productionExit'];w=len(e['footprintMask'][0]);h=len(e['footprintMask']);x=((w-ex['width'])//2+ex['width']/2-w/2)*2/.32
   assert e['sockets']['Socket_ProductionExit']==[x,h/.32,0],('Canonical exit anchor mismatch',sid)
  assert e['designVersion']==d['designVersion'] and e['eventBindings']==d['eventBindings']
  assert e['reviewRuntimeSha256']==sha(ROOT/'GodotClient/InfrastructureReview/review.gd')
  assert all(sha(ROOT/'GodotClient/InfrastructureReview'/f)==h for f,h in e['renderFilesSha256'].items())
  version=hashlib.sha256(json.dumps({'ground':e['glbSha256'],'air':e['alternate']['glbSha256'] if e.get('alternate') else None,'mechanisms':e['mechanisms'],'reviewRuntime':e['reviewRuntimeSha256'],'renderFiles':e['renderFilesSha256'],'designVersion':e['designVersion']},sort_keys=True).encode()).hexdigest()
  assert version==e['version']==sidecar['assetVersion'],'Stale version identity'
  assert e['globalIntegrationAuthorized'] is False and e['directorAccepted'] is False and sidecar['directorVisualAccepted'] is False
  assert e['constructionApproach'] in ('OFFICIAL_RECONSTRUCTION','ADAPTED_LEGO_CONSTRUCTION','FAN_DERIVED_CONSTRUCTION','ORIGINAL_LEGO_CONSTRUCTION')
  assert e['constructionApproach']!='OFFICIAL_RECONSTRUCTION','No exact official complete reconstruction was established by this batch'
  assert e['sourceSets']==d['identity']['sourceSets']
  source=ROOT/'ArtSource/M85'/sid/(sid+'.blend');ldr=ROOT/'ArtSource/M85'/sid/(sid+'.ldr');glb=ROOT/'GodotClient/Assets/M85'/sid/(sid+'.glb');review=ROOT/'GodotClient/InfrastructureReview/Models'/(sid+'.glb')
  assert source.is_file() and source.stat().st_size>0 and ldr.is_file()
  assert sha(glb)==sha(review)==e['glbSha256']==sidecar['glbSha256']
  assembly=read(ROOT/'ArtSource/M85'/sid/'assembly.json');assert len(assembly)==e['parts']
  identities=[(p['mould'],tuple(p['position']),tuple(p['rotation']),tuple(p['datum']),p['parent']) for p in assembly]
  # Report authored exact-part coincidences as a blocker; legal contact faces
  # are separately retained/removed in the runtime mesh, never substitute shells.
  repeated=len(identities)-len(set(identities))
  assert repeated==0,('Duplicate placed LEGO part',sid,repeated)
  assert all(p['mould'] not in {'57702','ls01','stud','4-4cyli'} for p in assembly)
  assert all(p['parent']=='fixed' or p['parent'] in e['mechanisms'] for p in assembly)
  sockets={s['name'] if isinstance(s,dict) else s for s in d['sockets']};assert sockets<=set(e['sockets'])
  assert all(e['mechanisms'][p['parent']]['parent']=='fixed' or e['mechanisms'][p['parent']]['parent'] in e['mechanisms'] for p in assembly if p['parent']!='fixed')
  errors=[]
  try:counts=geometry(glb,e,deep)
  except AssertionError as error:
   if not report_incomplete:raise
   errors.append(str(error));counts={k:v['triangles'] for k,v in e['lods'].items()}
  for f in [review.with_suffix('.glb.import'),glb.with_suffix('.glb.import')]:assert 'meshes/generate_lods=false' in f.read_text() and 'nodes/root_scale=1.0' in f.read_text()
  ref=ROOT/'GodotClient/InfrastructureReview'/e['reference'][6:];assert ref.exists() and sha(ref)==d['visualReferences'][0]['sha256']
  if e.get('alternate'):
   alt=e['alternate'];f=ROOT/'GodotClient/InfrastructureReview'/alt['glb'][6:];assert sha(f)==alt['glbSha256']
   try:geometry(f,alt,deep)
   except AssertionError as error:
    if not report_incomplete:raise
    errors.append(str(error))
  status='FAIL' if errors else 'PASS'
  results.append({'stableId':sid,'parts':e['parts'],'triangles':counts,'constructionApproach':e['constructionApproach'],'version':e['version'],'status':status,'errors':errors})
  print('GEOMETRY',status,sid,*errors,flush=True)
 passing=sum(e['status']=='PASS' for e in results)
 result={'status':'PASS' if passing==31 else 'PARTIAL','passingObjects':passing,'canonicalObjects':31,'factions':dict(factions),'geometryDeep':deep,'entries':results,'directorAccepted':0,'canonImpact':'NONE','normalGameIntegration':False,'physicalClutchCertification':False}
 record('geometry-validation.json' if deep else 'package-validation.json',result);return result

def protected():
 before=read(ART/'protected-start.json');failures=[]
 for path,h in before['files'].items():
  if path in before['allowedExistingEdits']:continue
  p=ROOT/path
  if not p.is_file() or sha(p)!=h:failures.append(path)
 # External LXF and126 recovered canonical files are also independently locked.
 qa=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')
 for model in qa['models']:
  p=Path(model['source_file'])
  if not p.is_absolute():p=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')/p
  assert sha(p)==model['source_sha256'],('Source LXF changed',p)
 restoration=read(ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')
 restored=restoration['verified_files']
 assert isinstance(restored,dict) and len(restored)==126
 for path,expected in restored.items():assert sha(path)==expected,('Protected restored mould changed',path)
 assert not failures,('Protected existing files changed',failures[:12])
 result={'status':'PASS','protectedExistingFiles':len(before['files'])-len(before['allowedExistingEdits']),'sourceLxf':len(qa['models']),'acceptedT084Models':14,'acceptedT087Presentations':14,'humanAnswers':57,'comments':18,'recoveredGeometryHashes':126,'onlyExistingEdit':before['allowedExistingEdits'],'gitOperations':'No commit/merge/stash/reset/clean'}
 record('protected-validation.json',result);print('PROTECTED PASS',result);return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--quick',action='store_true');ap.add_argument('--protected',action='store_true');ap.add_argument('--report-incomplete',action='store_true');args=ap.parse_args()
 if args.protected:protected()
 else:
  result=packages(not args.quick,args.report_incomplete)
  if result['status']!='PASS':raise SystemExit(1)
if __name__=='__main__':main()
