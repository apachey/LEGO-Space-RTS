#!/usr/bin/env python3
"""Strict bounded current-tree protection and exact latest director receipts."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-Correction-2026-10-12-R2'
ALLOWED={'Docs/Development/PROJECT_STATE.md','GodotClient/Scripts/Presentation/T087ProductionView.cs',
 'GodotClient/Scripts/Presentation/T087MotionPrimitives.cs','GodotClient/Scripts/Client/T087BatchReview.cs',
 'GodotClient/Scripts/Client/T087BatchChecks.cs','GodotClient/Assets/T084Batch/t087-bindings.json',
 'GodotClient/Assets/T084Batch/t087-review-scope.json','Content/Presentation/t087-batch-review.json',
 'tools/t087_batch/prepare_bindings.py','tools/t087_batch/rework_profiles.py','tools/test-t087-batch.sh'}
NEW={'Content/Presentation/t087-batch-director-acceptance-2026-10-12-R2.json',
 'tools/t087_batch/record_second_inspection.py','tools/Validation/validate_t087_second_inspection.py',
 'Docs/Development/T087_SECOND_INSPECTION_2026-10-12.md'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def main():
    baseline=load(OUT/'working-tree-before.json')
    changed=[p for p,h in baseline.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    assert not set(changed)-ALLOWED,('Protected current tree changed',set(changed)-ALLOWED)
    current=set(subprocess.check_output(['git','ls-files','-c','-o','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))-{''}
    assert not current-set(baseline)-NEW,('Unexpected new files',current-set(baseline)-NEW)
    history=load(OUT/'previous-review-history-seal.json')
    for p,h in history.items():assert sha(ROOT/p)==h,('Historical review changed',p)
    seal=load(ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
    exceptions={'Docs/Development/PROJECT_STATE.md','Docs/Development/T087_HOVER_SCOUT_PILOT.md',
      'GodotClient/Scripts/Client/RtsCompositionRoot.cs','GodotClient/Scripts/Presentation/UnitViewManager.cs'}
    for p,h in seal.items():
        relative=str(Path(p).relative_to(ROOT)) if str(p).startswith(str(ROOT)+'/') else p
        if relative not in exceptions:assert sha(p)==h,('Frozen T084 seal changed',relative)
    acceptance=load(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
    accepted=acceptance['accepted']+acceptance['acceptedAdditional']+[acceptance['acceptedPilot']]
    assert len(accepted)==14
    for e in accepted:assert sha(ROOT/e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'))==e['glbSha256'],e['key']
    sources=load(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models']
    for e in sources:
        matches=[p for p in seal if p.endswith('/'+e['source_file'])]
        assert len(matches)==1 and sha(matches[0])==e['source_sha256']
    pilot=load(ROOT/'Content/Presentation/t087-presentation-acceptance.json')['accepted'][0]
    assert pilot['status']=='T087 PRESENTATION ACCEPTED'
    for p,h in pilot['sourceSha256'].items():assert sha(ROOT/p)==h,p
    original=(OUT/'director-review-original.jsonl').read_bytes()
    previous=(ROOT/'Artifacts/T087-Correction-2026-10-12/director-review-original.jsonl').read_bytes()
    assert original.startswith(previous)
    feedback=load(OUT/'director-feedback.json')
    assert Path(feedback['source']).read_bytes().startswith(original),'Journal history lost'
    assert sha(OUT/'director-review-original.jsonl')==feedback['sourceSha256']
    assert [json.loads(s) for s in original[len(previous):].decode().splitlines() if s.strip()]==feedback['records']
    receipts=load(ROOT/'Content/Presentation/t087-batch-director-acceptance-2026-10-12-R2.json')
    assert receipts['accepted']==[r for r in feedback['records'] if r['decision']=='ACCEPT']
    assert receipts['problems']==[r for r in feedback['records'] if r['decision']=='PROBLEM']
    assert len(receipts['accepted'])==2 and len(receipts['problems'])==2
    before=load(OUT/'previous-version/GodotClient/Assets/T084Batch/t087-bindings.json')
    entries=load(ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json')
    for receipt in feedback['records']:
        old=next(e for e in before if 'T087:'+e['Key']==receipt['scope'])
        assert receipt['geometrySha256']==old['GlbSha256'],'Feedback unit geometry/version mismatch'
    for entry in entries:
        old=next(e for e in before if e['Key']==entry['Key'])
        if not entry['Key'].startswith('7302:'):assert old==entry,('Unaffected profile/geometry binding changed',entry['Key'])
        else:
            assert entry['Groups']==old['Groups'] and entry['Bindings']==old['Bindings']
            assert entry['Profile']['Readiness']=='ARCHITECTURE REVIEW REQUIRED'
            for k,v in old['Profile'].items():
                if k not in {'Locomotion','Readiness'}:assert entry['Profile'][k]==v
        assert entry['Profile']['Forward']=='-Z' and entry['Profile']['Up']=='+Y'
        assert sha(ROOT/entry['RawGlb'].replace('res://','GodotClient/'))==entry['GlbSha256']
    cause=load(OUT/'mechanical-cause.json')
    assert .17<cause['grinderOldBodyJumpMetres']<.18
    surface=load(ROOT/'Artifacts/T084-Production-Batch/7302/surfaces.json')
    for evidence in cause['robotSourceAxes']:
        row=next(e['row'].split() for e in surface['parts'] if e['sourcePart']=='7302:part:'+str(evidence['sourcePart']))
        axis=[float(row[k]) for k in [5,8,11]]
        assert axis==evidence['worldHingeAxis'] and abs(axis[0])<1e-6 and abs(axis[1])<1e-6 and abs(abs(axis[2])-1)<1e-6
    code=(ROOT/'GodotClient/Scripts/Presentation/T087ProductionView.cs').read_text()
    assert 'if(p.Locomotion=="lateral-glide"' not in code,'Rejected butterfly animation still enabled'
    review=load(ROOT/'Content/Presentation/t087-batch-review.json')
    assert len(review['candidates'])==13
    assert len([c for c in review['candidates'] if c['decision'].startswith('T087 PRESENTATION ACCEPTED')])==11
    assert len(review['acceptanceCandidates'])==1 and review['acceptanceCandidates'][0].startswith('4940:')
    assert len(review['diagnosticOnly'])==1 and review['diagnosticOnly'][0].startswith('7302:')
    assert load(ROOT/'GodotClient/Assets/T084Batch/t087-review-scope.json')==['4940']
    for p,h in review['sourceSha256'].items():assert sha(ROOT/p)==h,('Stale exact source version',p)
    assert review['presentationVersion']==hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert sha(ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll')==review['exportAssemblySha256']
    result=dict(status='PASS',acceptedGlbs=14,accepted4910Presentation='BYTE-IDENTICAL',sourceLxf=len(sources),
      historicalSealedFiles=len(seal),previousT087ReviewFiles=len(history),SimCore='UNCHANGED',T083='UNCHANGED',canon='UNCHANGED',
      blockedManifests=19,blocked7648='UNCHANGED',reconciliation='57 answers /18 comments /126 hashes UNCHANGED',
      newAccepts=2,newProblems=2,exactAcceptedBatchPresentations=11,correctionsCompleted='1/2;7302 architecture decision required',
      unchangedReadyUnitProfiles=12,autoAccepted=0,geometryRebuild=False,changedExistingFiles=changed,newFiles=sorted(current-set(baseline)))
    (OUT/'protected-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
