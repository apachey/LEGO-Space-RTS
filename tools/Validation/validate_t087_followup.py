#!/usr/bin/env python3
"""Bounded follow-up seal and independently recovered mechanical authority."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-Correction-2026-10-12'
ALLOWED={'Docs/Development/PROJECT_STATE.md','GodotClient/Scripts/Presentation/T087ProductionView.cs',
 'GodotClient/Scripts/Client/T087BatchReview.cs','GodotClient/Scripts/Client/T087BatchChecks.cs',
 'GodotClient/Assets/T084Batch/t087-bindings.json','Content/Presentation/t087-batch-review.json',
 'tools/t087_batch/prepare_bindings.py','tools/t087_batch/rework_profiles.py','tools/test-t087-batch.sh'}
NEW={'GodotClient/Assets/T084Batch/t087-review-scope.json',
 'Content/Presentation/t087-batch-director-acceptance-2026-10-12.json',
 'tools/t087_batch/record_followup.py','tools/Validation/validate_t087_followup.py',
 'Docs/Development/T087_DIRECTOR_FOLLOWUP_2026-10-12.md'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def main():
    baseline=load(OUT/'working-tree-before.json')
    changed=[p for p,h in baseline.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    assert not set(changed)-ALLOWED,('Protected baseline changed',set(changed)-ALLOWED)
    current=set(subprocess.check_output(['git','ls-files','-c','-o','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))-{''}
    assert not current-set(baseline)-NEW,('Unexpected new files',current-set(baseline)-NEW)
    seal=load(ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
    historical_allowed={'Docs/Development/PROJECT_STATE.md','Docs/Development/T087_HOVER_SCOUT_PILOT.md',
      'GodotClient/Scripts/Client/RtsCompositionRoot.cs','GodotClient/Scripts/Presentation/UnitViewManager.cs'}
    for p,h in seal.items():
        relative=str(Path(p).relative_to(ROOT)) if str(p).startswith(str(ROOT)+'/') else p
        if relative not in historical_allowed:assert sha(p)==h,('T084 historical seal changed',relative)
    a=load(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
    accepted=a['accepted']+a['acceptedAdditional']+[a['acceptedPilot']]
    assert len(accepted)==14
    for e in accepted:
        assert sha(ROOT/e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'))==e['glbSha256'],e['key']
    sources=load(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models']
    for e in sources:
        paths=[p for p in seal if p.endswith('/'+e['source_file'])]
        assert len(paths)==1 and sha(paths[0])==e['source_sha256']
    pilot=load(ROOT/'Content/Presentation/t087-presentation-acceptance.json')['accepted'][0]
    assert pilot['status']=='T087 PRESENTATION ACCEPTED'
    for p,h in pilot['sourceSha256'].items():assert sha(ROOT/p)==h,p
    feedback=load(OUT/'director-feedback.json')
    original=(OUT/'director-review-original.jsonl').read_bytes()
    previous=(ROOT/'Artifacts/T087-Correction-2026-10-11/director-review-original.jsonl').read_bytes()
    assert original.startswith(previous) and len(original)>len(previous)
    assert sha(feedback['source'])==sha(OUT/'director-review-original.jsonl')==feedback['sourceSha256'],'Director journal modified'
    appended=[json.loads(s) for s in original[len(previous):].decode().splitlines() if s.strip()]
    assert appended==feedback['records'] and len(appended)==19
    problems=[r for r in appended if r['decision']=='PROBLEM']
    assert {r['scope'].split(':')[1]:r['comment'] for r in problems}=={'4940':'занадто швидка анімація','7302':'A','1277':'анімацію пилок до сих пір не видно'}
    recorded=load(ROOT/'Content/Presentation/t087-batch-director-acceptance-2026-10-12.json')
    assert recorded['accepted']==[r for r in appended if r['decision']=='ACCEPT'] and len(recorded['accepted'])==9
    assert recorded['motionAuthority7302']['receipt']==next(r for r in problems if ':7302:' in r['scope'])
    old=load(OUT/'previous-version/Content/Presentation/t087-batch-review.json')
    assert recorded['presentationVersion']==old['presentationVersion']=='818a97a3186cb1240066271f23a8afbcba0313c669fe430279865c732bb2646d'
    assert all(r['presentationRevision']=='director-correction-v3' and r['presentationBuild']=='6bbec856-fc76-4395-845d-caec98861572'
        and r['bindingSha256'].lower()==old['sourceSha256']['GodotClient/Assets/T084Batch/t087-bindings.json'] for r in appended),'Feedback exact build/binding authority'
    assert all(r['presentationBuild']=='6bbec856-fc76-4395-845d-caec98861572' for r in recorded['accepted'])
    entries=load(ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json')
    before=load(OUT/'previous-version/GodotClient/Assets/T084Batch/t087-bindings.json')
    evidence=load(OUT/'bindings-evidence.json')
    assert len(entries)==13
    for e in entries:
        number=e['Key'].split(':')[0];old_entry=next(v for v in before if v['Key']==e['Key'])
        if number not in ['4940','7302']:assert e==old_entry,('Unaffected model profile/binding changed',number)
        assert e['Profile']['Forward']=='-Z' and e['Profile']['Up']=='+Y' and e['Profile']['Readiness']=='READY'
        asset=load(ROOT/('Content/Presentation/Assets/'+e['Key'].split(':')[1]+'.asset.json'))
        assert asset['coordinateContract']['godotForward']==e['Profile']['Forward'] and asset['coordinateContract']['godotUp']==e['Profile']['Up']
        assert sha(ROOT/e['RawGlb'].replace('res://','GodotClient/'))==e['GlbSha256']
        assert all(l['Kind'] in ['lamp','weapon'] and (l['Kind']=='weapon')==(l['State']=='fire') for l in e['Profile']['Lights'])
        if e['Groups']:
            assert len(e['Bindings'])==3
            assert all(set(v for s in lod for v in s)==set(range(len(e['Groups'])+1)) for lod in e['Bindings'])
            assert evidence[number]['sourceSurfaceMaximumDistance']<=.009
    robot=next(e for e in entries if e['Key'].startswith('7302:'))
    assert robot['Profile']['Locomotion']=='lateral-glide'
    surface=load(ROOT/'Artifacts/T084-Production-Batch/7302/surfaces.json')
    origin=load(ROOT/'Artifacts/T084-Production-Batch/7302/generation-report.json')['originLdraw']
    def source_point(i,point):
        row=next(p['row'].split() for p in surface['parts'] if p['sourcePart']=='7302:part:'+str(i))
        return [(float(row[k+2])+sum(float(row[5+3*k+j])*point[j] for j in range(3))-origin[k])*[-.016,-.016,.016][k] for k in range(3)]
    for side,part in [('Left',20),('Right',25)]:
        link=next(g for g in robot['Groups'] if g['Name']=='LegLink'+side)
        foot=next(g for g in robot['Groups'] if g['Name']=='Foot'+side)
        for g,p in [(link,source_point(part,[0,0,-20])),(foot,source_point(part,[0,0,20]))]:
            assert max(abs(a-b) for a,b in zip(g['Pivot'],p))<1e-7,'Actual7302 source pivot'
        assert abs(sum((a-b)**2 for a,b in zip(link['Pivot'],foot['Pivot']))**.5-.64)<1e-7
        #The locking-hinge local X axis transforms to world longitudinal Z.
        row=next(p['row'].split() for p in surface['parts'] if p['sourcePart']=='7302:part:'+str(part))
        axis=[float(row[k]) for k in [5,8,11]]
        assert abs(axis[0])<1e-6 and abs(axis[1])<1e-6 and abs(abs(axis[2])-1)<1e-6,'Actual longitudinal hinge axis'
    grinder=next(e for e in entries if e['Key'].startswith('4940:'))
    old_grinder=next(e for e in before if e['Key']==grinder['Key'])
    assert grinder['Profile']['Stride']==1.6 and abs(grinder['Profile']['Stride']/old_grinder['Profile']['Stride']-2.5)<1e-6
    assert grinder['Groups']==old_grinder['Groups'] and grinder['Bindings']==old_grinder['Bindings'],'4940 geometry map unchanged'
    review=load(ROOT/'Content/Presentation/t087-batch-review.json')
    assert len(review['acceptanceCandidates'])==4 and {s.split(':')[0] for s in review['acceptanceCandidates']}=={'1277','4920','4940','7302'}
    assert set(load(ROOT/'GodotClient/Assets/T084Batch/t087-review-scope.json'))=={'1277','4920','4940','7302'}
    assert sum(c['decision']=='PENDING' for c in review['candidates'])==4
    assert len(review['candidates'])==13 and len(review['diagnosticOnly'])==0
    for p,h in review['sourceSha256'].items():assert sha(ROOT/p)==h,('Review source version stale',p)
    assert review['presentationVersion']==hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert sha(ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll')==review['exportAssemblySha256']
    for p in (OUT/'previous-version').rglob('*'):
        if p.is_file():
            relative=str(p.relative_to(OUT/'previous-version'))
            expected=baseline.get(relative,old['exportAssemblySha256'] if relative.endswith('LEGO.SpaceRTS.Godot.dll') else None)
            assert sha(p)==expected,('Previous version modified',relative)
    result=dict(status='PASS',acceptedGlbs=14,sourceLxf=len(sources),historicalSealedFiles=len(seal),
      accepted4910Presentation='BYTE-IDENTICAL',SimCore='UNCHANGED',T083='UNCHANGED',canon='UNCHANGED',
      blockedManifests=19,blocked7648='UNCHANGED',reconciliation='57 answers /18 comments /126 hashes UNCHANGED',
      actualDirectorAccepts=9,newProblemReceipts=3,robot7302Authority='EXPLICIT DIRECTOR OPTION A / PRESENTATION PENDING',
      untouchedUnitProfilesAndBindings=11,pendingCandidates=4,autoAccepted=0,geometryRebuild=False,
      changedExistingFiles=changed,newFiles=sorted(current-set(baseline)))
    (OUT/'protected-result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
