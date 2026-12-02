"""Focused exemplars: objective integrity, explicit visual failures, no acceptance."""
import sys,json,math,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13';PROJECT=ROOT/'GodotClient/InfrastructureReview/Examples'
sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'));from validate import geometry
sys.path.insert(0,str(ROOT/'tools/t086_examples'));from architecture import IDS
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 entries=json.loads((PROJECT/'manifest.json').read_text());design={r['identity']['stableId']:r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']};canonical={r['stableId']:r for r in json.loads((ROOT/'Content/PrototypeEntities.json').read_text())['buildingDefinitions']}
 assert [e['stableId'] for e in entries]==IDS and len(design)==31
 results=[]
 for e in entries:
  sid=e['stableId'];d=design[sid];f=PROJECT/e['glb'][6:];assert sha(f)==e['glbSha256']
  assert e['footprintMask']==canonical[sid]['footprintMask'] and e['productionExit']==canonical[sid].get('productionExit')
  assert e['eventBindings']==d['eventBindings'] and e['designVersion']==d['designVersion']
  assert {s['name'] for s in d['sockets']}<=set(e['sockets']);assert e['directorAccepted'] is False and e['globalIntegrationAuthorized'] is False
  assert sha(PROJECT/'review.gd')==e['reviewRuntimeSha256']
  assert all(sha(PROJECT/n)==h for n,h in e['renderFilesSha256'].items())
  try:counts=geometry(f,e);geometry_status='PASS';errors=[]
  except AssertionError as err:counts={k:v['triangles'] for k,v in e['lods'].items()};geometry_status='FAIL';errors=[str(err)]
  bounds=e['boundsBlender']['Close'];half_x=len(e['footprintMask'][0]);half_y=len(e['footprintMask'])
  assert bounds['min'][0]>=-half_x-.001 and bounds['max'][0]<=half_x+.001 and bounds['min'][1]>=-half_y-.001 and bounds['max'][1]<=half_y+.001
  if bounds['min'][2]<-.001:errors.append('Visible geometry below ground: '+str(bounds['min'][2]))
  results.append(dict(id=sid,geometryStatus=geometry_status,errors=errors,triangles=counts,visualStatus=e['reviewStatus'],ready=e['ready']))
 # Analytical closure is diagnostic: it does not prove the authored plate axes/carriers are correct.
 worst=0
 for step in range(1440):
  phase=step*math.tau/1440;Jy,Jz=-4,12;Dy=3+.5*math.cos(phase);Dz=7+.5*math.sin(phase);dy=Dy-Jy;dz=Dz-Jz;dist=math.hypot(dy,dz);along=(36-16+dist*dist)/(2*dist);h=math.sqrt(36-along*along);By=Jy+along*dy/dist+h*dz/dist;Bz=Jz+along*dz/dist-h*dy/dist
  worst=max(worst,abs(math.hypot(By-Jy,Bz-Jz)-6),abs(math.hypot(By-Dy,Bz-Dz)-4))
 assert worst<1e-12
 result=dict(status='PARTIAL_ONE_VISUAL_CANDIDATE_TWO_CONNECTION_BLOCKERS',entries=results,canonicalAuditCovered=31,selectedExamples=3,completeExamples=sum(e['ready'] for e in entries),geometryPassing=sum(e['geometryStatus']=='PASS' for e in results),fourBarAnalyticalClosureDiagnosticMaxErrorStuds=worst,deterministicRebuild=json.loads((ART/'v3-deterministic.json').read_text())['status'],normalGameIntegration=False,directorAccepted=0)
 (ART/'examples-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='entries'},ensure_ascii=False))
 return 1 # Known physical connection blockers are retained, not weakened into PASS
if __name__=='__main__':raise SystemExit(main())
