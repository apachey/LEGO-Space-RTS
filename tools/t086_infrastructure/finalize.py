"""Enable visual review only for exact versions with complete internal evidence.
This never creates ACCEPT, promotes gameplay integration, or edits a human journal.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Infrastructure-2026-10-12'
def read(p):return json.loads(Path(p).read_text())
def main():
 manifest=ROOT/'GodotClient/InfrastructureReview/manifest.json';entries=read(manifest)
 geometry=read(ART/'geometry-validation.json');audit=read(ART/'godot-audit.json')
 captures=read(ART/'renderer-captures.json');rebuild=read(ART/'deterministic-validation.json')
 protected=read(ART/'protected-validation.json');visual=read(ART/'visual-qa.json')
 smoke=read(ART/'review-smoke.json')
 assert geometry['status'] in ('PASS','PARTIAL')
 assert audit['status']==rebuild['status']==protected['status']=='PASS'
 assert geometry['geometryDeep'] and audit['count']==31 and audit['humanJournalUnchanged']
 assert captures['count']==250 and rebuild['comparedGlbs']==33
 assert smoke['status']=='PASS' and smoke['count']==31 and smoke['humanJournalUnchanged']
 versions={r['stableId']:r['version'] for r in captures['versions']}
 audited={r['id']:r['version'] for r in audit['entries']}
 geometries={r['stableId']:r['version'] for r in geometry['entries']}
 geometry_pass={r['stableId']:r['status']=='PASS' for r in geometry['entries']}
 qa={r['stableId']:r for r in visual['entries']}
 exercised={r['stableId']:r['version'] for r in smoke['objects']}
 assert len(qa)==31 and set(qa)=={e['stableId'] for e in entries}
 complete=0
 for e in entries:
  sid=e['stableId'];v=e['version'];check=qa[sid]
  assert v==versions[sid]==audited[sid]==geometries[sid]==check['version']==exercised[sid],'Stale QA evidence'
  assert not e['directorAccepted'] and not e['globalIntegrationAuthorized']
  e['ready']=check['status']=='COMPLETE_VISUAL_CANDIDATE'
  assert not e['ready'] or geometry_pass[sid],'Failed geometry cannot receive ACCEPT'
  e['reviewStatus']=check['status'];e['internalVisualLimitations']=check['limitations']
  e['candidateStatus']=check['status']+'_PENDING_DIRECTOR'
  complete+=e['ready']
  sidecar=ROOT/'Content/Presentation/Assets'/(sid+'.asset.json');data=read(sidecar)
  assert not data['directorVisualAccepted'] and not data['globalProductionAuthorized']
  data['productionStatus']=check['status']+'_PENDING_DIRECTOR'
  data['internalValidation']={'geometry':'PASS' if geometry_pass[sid] else 'FAIL','godot':'PASS','deterministic':'PASS','visualQA':check['status'],'version':v,'limitations':check['limitations']}
  sidecar.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 manifest.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 result={'complete3dCandidates':complete,'canonicalObjects':31,'directorAccepted':0,'globalIntegration':False,'status':'READY_FOR_VISUAL_REVIEW','journalWritten':False}
 (ART/'review-readiness.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
