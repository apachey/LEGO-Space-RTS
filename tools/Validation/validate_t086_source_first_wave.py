"""Validate the completed bounded wave; never accepts geometry for the director."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14';PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
def main():
 protected=read(ROOT/'Artifacts/T086-Production-2026-10-14/protected-start.json');changed=[]
 for name,h in protected.items():
  p=ROOT/name
  if sha(p)!=h:
   # This task's AGENTS-required appended production issue status is authorized;
   # the entire earlier issue history must remain a byte-identical prefix.
   if name=='Docs/Development/T084_ISSUES.md':
    assert p.read_bytes().startswith((ART/'Before'/name).read_bytes())
   else:changed.append(name)
 assert not changed,changed
 source=read(ART/'Sources/construction-inputs.json')
 for key in ['4990','7317','7315','7690']:
  s=source[key];assert sha(s['originalLxf'])==s['originalLxfSha256']
  for file,field in [('convertedMpd','convertedMpdSha256'),('provenance','provenanceSha256'),('resolvedWorldRows','resolvedRowsSha256')]:assert sha(ROOT/s[file])==s[field]
 for name,h in source['canonicalClosure']['filesSha256'].items():assert sha(ROOT/source['canonicalClosure']['path']/name)==h
 assert sha(ART/'mould-catalog-v3.json')==sha(ART/'offline-rebuilt-catalog.json')
 sources=read(ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json')
 for s in sources['sources'].values():assert sha(ROOT/s['localPdf'])==s['sha256']
 entries=read(PROJECT/'manifest.json');canon={x['stableId']:x for x in read(ROOT/'Content/PrototypeEntities.json')['buildingDefinitions']}
 assert len(entries)==31 and {x['stableId'] for x in entries}==set(canon)
 ready={x['stableId'] for x in entries if x['ready']}
 new={'building.rock_raiders.hq','building.rock_raiders.vehicle_service_bay'}
 assert ready==new|{'building.ast.mb01_eagle_command_base'}
 original=read(ROOT/'GodotClient/InfrastructureReview/InstructionReview/manifest.json')[0]
 eagle=next(x for x in entries if x['stableId']==original['stableId']);assert eagle['version']==original['version'] and eagle['glbSha256']==original['glbSha256']
 assert sha(PROJECT/eagle['glb'][6:])==original['glbSha256']
 sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'));from validate import geometry
 report=[];qa=read(ART/'visual-qa.json');captures=read(ART/'renderer-captures.json')
 for e in entries:
  assert not e['directorAccepted'] and not e['globalIntegrationAuthorized']
  assert e['footprintMask']==canon[e['stableId']]['footprintMask'] and e['productionExit']==canon[e['stableId']].get('productionExit')
  assert all(sha(PROJECT/n)==h for n,h in e['reviewFilesSha256'].items())
  assert all(sha(PROJECT/n[6:])==h for n,h in e['referenceSha256'].items())
  if not e['hasGeometry']:assert not e['ready'] and not e['glb'];continue
  assert sha(PROJECT/e['glb'][6:])==e['glbSha256']
  if e['stableId'] not in new:continue
  sid=e['stableId'];folder=ART/'BuildFinal'/sid;repeat=ART/'RebuildFinal'/sid
  deterministic={n:sha(folder/n)==sha(repeat/n) for n in [sid+'.glb',sid+'.ldr','assembly.json','project-surface-ink.json']};assert all(deterministic.values())
  rows=read(folder/'assembly.json');assert len(rows)==e['parts']
  assert all(p['instruction']['sourceKey']=='4990' and p['instruction']['nativeShapeUnscaled'] for p in rows)
  assert all(p['role']!='Lamp' for p in rows),'Transparent source pieces mislabelled lamps'
  physical=read(folder/'physical-audit.json');assert not physical['belowGround'] and physical['duplicatedWholeParts']==0
  for p in physical['partBounds']:
   for k,half in enumerate([len(e['footprintMask'][0])/.32,len(e['footprintMask'])/.32]):assert p['low'][k]>=-half-.001 and p['high'][k]<=half+.001
  # All geometry stays behind the canonical production-exit boundary.
  assert max(p['high'][1] for p in physical['partBounds'])<=e['sockets']['Socket_ProductionExit'][1]
  if sid.endswith('.hq'):
   interfaces=[p for p in physical['pairs'] if 'flat_common_foundation' in p['sa'] or 'flat_common_foundation' in p['sb']]
   assert len(interfaces)==3 and all(abs(p['overlapStuds'][2]-.2)<.00002 for p in interfaces)
   assert 'Pivot_CraneTurntable' in e['mechanisms'] and any(p['parent']=='Pivot_CraneTurntable' and p['mould']=='3404' for p in rows)
  triangles=geometry(PROJECT/e['glb'][6:],e)
  visual=next(q for q in qa['entries'] if q['stableId']==sid);assert visual['agentInspectedActualGodotRenders'] and not visual['directorAccepted']
  assert visual['glbSha256']==e['glbSha256'] and visual['assetVersion']==e['version']
  assert len(visual['screenshots'])==8 and all(sha(ROOT/p)==h for p,h in visual['screenshots'].items())
  capture=next(q for q in captures['versions'] if q['stableId']==sid);assert capture['version']==e['version'] and capture['glbSha256']==e['glbSha256']
  archive=ART/'Versions'/e['version'];candidate=read(archive/'candidate.json')
  assert sha(archive/'digital_assemblies.py')==candidate['assembliesSha256']
  report.append({'stableId':sid,'assetVersion':e['version'],'glbSha256':e['glbSha256'],'parts':len(rows),'triangles':triangles,'deterministic':deterministic,'buried':0,'duplicateWholePieces':0,'reviewReady':True,'directorAccepted':False})
 gd=read(ART/'godot-audit.json');assert gd['status']=='PASS' and gd['humanJournalUnchanged'] and gd['actualGeometries']==5
 assert not (ART/'director-review.jsonl').exists(),'Automation created a human journal'
 assert captures['renderer']=='forward_plus' and captures['count']==40
 result={'status':'PASS_BOUNDED_SOURCE_FIRST_WAVE','newCompleteBuildings':2,'selectedCandidates':6,'skippedThisWave':4,'newDirectorAcceptances':0,'protectedBaselineFilesChecked':len(protected),'models':report,
 'physicalEvidence':'Source part/module fidelity, all placements/ground/unique parts, native clutch/support inspection and three expected common-foundation interfaces. Surface contacts remain diagnostic, not a manufacturing certificate.',
 'sourceClosureFiles':len(source['canonicalClosure']['filesSha256']),'actualRenderer':'Metal Forward+','motionCycles':'NOT_APPLICABLE_STATIC_WAVE','normalGameIntegration':False,'fullMilestoneVerification':'NOT_RUN','macOSAppExport':'NOT_PRODUCED_REVIEW_LAUNCHER_ONLY'}
 (ART/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
