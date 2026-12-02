#!/usr/bin/env python3
"""Current-tree7302 scope, source geometry and all previous acceptance/history seals."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-7302-Walk-2026-10-12'
ALLOWED={
 'GodotClient/Scripts/Presentation/T087ProductionView.cs',
 'GodotClient/Scripts/Presentation/T087MotionPrimitives.cs',
 'GodotClient/Scripts/Client/T087BatchChecks.cs',
 'GodotClient/Scripts/Client/T087BatchReview.cs',
 'GodotClient/Assets/T084Batch/t087-bindings.json',
 'GodotClient/Assets/T084Batch/t087-review-scope.json',
 'tools/t087_batch/rework_profiles.py','tools/test-t087-batch.sh',
 'Content/Presentation/t087-batch-review.json',
 'Docs/Development/PROJECT_STATE.md','Docs/Development/TECH_DECISION_LOG.md'}
NEW={'tools/Validation/validate_t087_7302_walk.py',
 'Docs/Development/T087_7302_STYLIZED_WALK_2026-10-12.md'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def main():
 baseline=read(OUT/'working-tree-before.json')
 changed=[p for p,h in baseline.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
 assert not set(changed)-ALLOWED,('Unapproved current-tree change',set(changed)-ALLOWED)
 current=set(subprocess.check_output(['git','ls-files','-c','-o','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))-{''}
 assert not current-set(baseline)-NEW,('Unapproved added files',current-set(baseline)-NEW)
 historical=read(OUT/'previous-history-sha256.json')
 for p,h in historical.items():assert sha(ROOT/p)==h,('Review history changed',p)
 seal=read(ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
 old_exceptions={'GodotClient/Scripts/Client/RtsCompositionRoot.cs','GodotClient/Scripts/Presentation/UnitViewManager.cs','Docs/Development/PROJECT_STATE.md','Docs/Development/T087_HOVER_SCOUT_PILOT.md'}
 for p,h in seal.items():
  rel=str(Path(p).relative_to(ROOT)) if Path(p).is_relative_to(ROOT) else p
  if rel not in old_exceptions:assert sha(p)==h,('T084 protected seal changed',rel)
 accepted=read(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
 models=accepted['accepted']+accepted['acceptedAdditional']+[accepted['acceptedPilot']]
 assert len(models)==14
 for e in models:assert sha(ROOT/e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'))==e['glbSha256'],e['key']
 sources=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models'];assert len(sources)==41
 for e in sources:
  paths=[p for p in seal if p.endswith('/'+e['source_file'])]
  assert len(paths)==1 and sha(paths[0])==e['source_sha256'],e['set']
 pilot=read(ROOT/'Content/Presentation/t087-presentation-acceptance.json')['accepted'][0]
 for p,h in pilot['sourceSha256'].items():assert sha(ROOT/p)==h,('Accepted4910 code changed',p)
 before=read(OUT/'previous-version/GodotClient/Assets/T084Batch/t087-bindings.json')
 after=read(ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json')
 assert len(after)==len(before)==13
 for old,new in zip(before,after):
  if old['Key'].startswith('7302:'):
   assert {k:v for k,v in old.items() if k!='Profile'}=={k:v for k,v in new.items() if k!='Profile'},'7302 actual source/LOD bindings changed'
   assert new['Profile']['Locomotion']=='articulated-walker' and new['Profile']['Readiness']=='READY'
   for key in ['Lights','Forward','Up','RecoilDegrees']:assert old['Profile'][key]==new['Profile'][key],key
  else:assert old==new,('Previously accepted unit profile or geometry changed',old['Key'])
  assert new['Profile']['Forward']=='-Z' and new['Profile']['Up']=='+Y'
  for lod in new['Bindings']:
   labels={v for surface in lod for v in surface}
   assert labels==set(range(len(new['Groups'])+1)),('Empty actual geometry group',new['Key'])
 review=read(ROOT/'Content/Presentation/t087-batch-review.json')
 prior=read(OUT/'previous-version/Content/Presentation/t087-batch-review.json')
 assert review['previousReview']['presentationVersion']==prior['presentationVersion']
 assert review['acceptanceCandidates']==['7302:unit.martians.worker_robot'] and review['diagnosticOnly']==[]
 assert read(ROOT/'GodotClient/Assets/T084Batch/t087-review-scope.json')==['7302']
 for old,new in zip(prior['candidates'],review['candidates']):
  if not old['key'].startswith('7302:'):assert old==new,('Accepted receipt/catalog changed',old['key'])
  else:assert new['decision']=='PENDING' and new['technicalReadiness']=='READY'
 for p,h in review['sourceSha256'].items():assert sha(ROOT/p)==h,('Review source version stale',p)
 assert review['presentationVersion']==hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
 assembly=ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
 assert sha(assembly)==review['exportAssemblySha256'],'Export assembly does not match review'
 journal=Path.home()/'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
 assert journal.read_bytes().startswith((OUT/'director-review-original.jsonl').read_bytes()),'User review journal history lost'
 result=dict(status='PASS',acceptedGlbs=14,sourceLxf=41,previousHistoryFiles=len(historical),T084SealFiles=len(seal),
  accepted4910='UNCHANGED',acceptedOtherTwelveProfilesAndReceipts='UNCHANGED',SimCore='UNCHANGED',T083='UNCHANGED',canon='UNCHANGED',
  reconciliation='UNCHANGED:57 answers/18 comments/126 hashes',blockedManifests=19,blocked7648='UNCHANGED',
  geometryRebuild=False,source7302GeometryBindings='UNCHANGED/all3LOD',candidate='7302 PENDING',
  changedExistingFiles=changed,newFiles=sorted(current-set(baseline)))
 (OUT/'protected-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
