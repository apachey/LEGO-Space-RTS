"""Source integrity/scope checks. PASS never means instruction-derived buildings exist."""
import collections,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13';DOC=ROOT/'Docs/Development/M85InfrastructureDesign'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 r=json.loads((DOC/'instruction-sources.json').read_text());canonical=json.loads((ROOT/'Content/PrototypeEntities.json').read_text())['buildingDefinitions'];designs=json.loads((DOC/'registry.json').read_text())['assets'];assets=r['assets'];byid={a['canonicalObjectId']:a for a in assets}
 assert len(byid)==len(assets)==len(canonical)==31
 assert set(byid)=={a['stableId'] for a in canonical}=={a['identity']['stableId'] for a in designs}
 assert r['canonicalRegistrySha256']==sha(DOC/'registry.json')
 assert collections.Counter(a['constructionReadiness'] for a in assets)==r['readinessCounts']
 assert collections.Counter(a['faction'] for a in assets)=={'RockRaiders':8,'Astronauts':8,'Aliens':6,'Martians':9}
 allowed={'EXACT_INSTRUCTIONS_AVAILABLE','ADAPTABLE_INSTRUCTIONS_AVAILABLE','PARTIAL_INSTRUCTIONS_AVAILABLE','NO_SUITABLE_INSTRUCTIONS'}
 sources=r['sources'];pages={}
 for key,s in sources.items():
  p=ROOT/s['localPdf'];assert p.read_bytes().startswith(b'%PDF-');assert sha(p)==s['sha256']
  info=subprocess.run(['pdfinfo',str(p)],text=True,capture_output=True,check=True).stdout
  pages[key]=int(re.search(r'Pages:\s+(\d+)',info).group(1));assert pages[key]==s['pageCount'],(key,'PDF page mismatch')
  assert s['url'].startswith(('https://www.lego.com/','https://assets.education.lego.com/'))
  assert s['rights'] and s['digitalGeometry'];assert s['atlasPaths']
  for atlas in s['atlasPaths']:assert (ROOT/atlas).is_file()
 for c,d in zip(canonical,designs):
  # Join by stable ID rather than silently relying on roster ordering.
  a=byid[c['stableId']];d=next(x for x in designs if x['identity']['stableId']==c['stableId'])
  assert a['footprint']==c['footprintMask']==d['contentBuilding']['footprintMask']
  assert a['productionExit']==c.get('productionExit')
  assert a['existingEventBindings']==d['eventBindings'] and a['dependencies']==d['dependencies']
  assert a['constructionReadiness'] in allowed
  for field in ['intendedTarget','selectedInstructions','proposedAdaptations','visualCompatibility','mechanicalCompatibility','provenanceAndRights','specificLimitation']:assert a[field]
  assert not a['directorAccepted'] and not a['productionImplementationAuthorized'] and not a['globalGameplayIntegrationAuthorized']
  assert a['intendedTarget']['silhouette']==d['identity']['silhouetteThesis']
  assert a['intendedTarget']['anchors']==d['identity']['identityAnchors']
  for m in a['selectedInstructions']:
   assert m['sourceKey'] in sources and m['setNumber']==sources[m['sourceKey']]['setNumber']
   first,last=m['pdfPages'];assert 1<=first<=last<=pages[m['sourceKey']]
   assert (ROOT/m['referenceAtlas']).is_file()
  if a['scope']=='RESEARCH_ONLY_REBUILD_NOT_AUTHORIZED':assert not a['boundedPrototypeAuthorized'] and not a['geometryReady']
  if a['scope']=='FAILED_PILOT_SOURCE_BLOCKED':assert a['boundedPrototypeAuthorized'] and not a['geometryReady'] and a['constructionReadiness']=='PARTIAL_INSTRUCTIONS_AVAILABLE'
 assert sum(a['scope']=='RESEARCH_ONLY_REBUILD_NOT_AUTHORIZED' for a in assets)==28
 assert sum(a['scope']=='FAILED_PILOT_SOURCE_BLOCKED' for a in assets)==2
 assert len(r['sourceContentCorrections'])==1 and 'rail cabin' in r['sourceContentCorrections'][0]['verifiedCorrection']
 expected_fan={'JimbobJeffers-RRU-4041':'EXCLUDED_PENDING_AUTHOR_PERMISSION','RRSlugger-OreRefinery-Instructions-2023-04-28':'NOT_SELECTED_UNVERIFIED_COMPLETE_INSTRUCTIONS_AND_RIGHTS'}
 assert {f['id']:f['reuseStatus'] for f in r['fanSources']}==expected_fan
 for fan in r['fanSources']:assert not fan['geometryImported'] and fan['rights']
 protected=json.loads((ART/'protected-start.json').read_text());changed=[]
 for p,h in protected.items():
  f=ROOT/p
  if not f.is_file() or sha(f)!=h:changed.append(p)
 assert not changed,('Protected state modified',changed)
 old=ROOT/'GodotClient/InfrastructureReview/Examples';new=old.parent/'InstructionReview';freeze=json.loads((ART/'eagle-preservation.json').read_text());e=json.loads((new/'manifest.json').read_text())
 assert len(e)==1 and e[0]['stableId']==freeze['stableId'];e=e[0]
 assert sha(new/e['glb'][6:])==sha(old/e['glb'][6:])==freeze['glbSha256']
 assert sha(new/'baseline_review.gd')==sha(old/'review.gd')==freeze['reviewRuntimeSha256']
 assert (new/'M7Post.gdshader').read_bytes()==(old/'M7Post.gdshader').read_bytes()
 assert (new/'project.godot').read_bytes()==(old/'project.godot').read_bytes()
 assert e['version']==e['preservedAssetVersion']==freeze['assetVersion'] and e['mechanisms']==freeze['mechanisms'] and e['mechanicalScenario']==freeze['mechanicalScenario']
 for n,h in e['reviewFilesSha256'].items():assert sha(new/n)==h
 assert len(list((new/'Models').glob('*.glb')))==1
 # Independent exported normals, duplicate triangles, all LODs, roots and sockets.
 sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'));from validate import geometry
 lods=geometry(new/e['glb'][6:],e)
 review=json.loads((ART/'godot-audit.json').read_text());assert review['status']=='PASS' and review['humanJournalUnchanged'] and review['separateAspectCommentsVerified']
 result={'status':'PASS','canonicalCoverage':'31/31','readinessCounts':r['readinessCounts'],'verifiedPdfWitnesses':len(sources),'factions':dict(collections.Counter(a['faction'] for a in assets)),'protectedFilesUnchanged':len(protected),'eagleGlbSha256':freeze['glbSha256'],'eagleLods':lods,'frozenPresentationUnchanged':True,'newBuildingGeometryGenerated':0,'failedPilotsBlocked':2,'other28Rebuilds':0,'visualAcceptanceInferred':False,'freshGodotAudit':review,'deterministicRebuild':'NOT_RUN: no new geometry; frozen successful baseline must not be rebuilt'}
 (ART/'instruction-source-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
