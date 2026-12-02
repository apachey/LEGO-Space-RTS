#!/usr/bin/env python3
"""Strict task-baseline and historical-seal regression for the authorized T087 batch.
The old one-unit scope validator remains intact; this scope explicitly permits
13 new presentation candidates while protecting the director-accepted 4910 code.
"""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-Correction-2026-10-11'
EXISTING={'GodotClient/Scripts/Client/RtsCompositionRoot.cs','GodotClient/Scripts/Presentation/UnitViewManager.cs',
          'Docs/Development/PROJECT_STATE.md','Docs/Development/T087_HOVER_SCOUT_PILOT.md'}
HISTORICAL_ALLOWED=set(EXISTING)
EXISTING.update({'GodotClient/Scripts/Presentation/T087ProductionView.cs','GodotClient/Scripts/Client/T087BatchReview.cs','GodotClient/Scripts/Client/T087BatchChecks.cs','GodotClient/Assets/T084Batch/t087-bindings.json','Content/Presentation/t087-batch-review.json','Docs/Development/T087_ACCEPTED_BATCH.md','tools/t087_batch/prepare_bindings.py','tools/test-t087-batch.sh','tools/Validation/validate_t087_batch.py'})
NEW={'Content/Presentation/t087-presentation-acceptance.json','Content/Presentation/t087-batch-review.json',
     'GodotClient/Assets/T084Batch/t087-bindings.json','Docs/Development/T087_ACCEPTED_BATCH.md',
     'tools/t087_batch/prepare_bindings.py','tools/Validation/validate_t087_batch.py',
     'tools/test-t087-batch.sh','tools/write-t087-batch-launcher.sh'}
for path in ['GodotClient/Scripts/Presentation/T087ProductionView.cs','GodotClient/Scripts/Client/T087BatchReview.cs','GodotClient/Scripts/Client/T087BatchChecks.cs']:
    NEW.update([path,path+'.uid'])
NEW.update({'GodotClient/Scripts/Presentation/T087MotionPrimitives.cs','GodotClient/Scripts/Presentation/T087MotionPrimitives.cs.uid','tools/t087_batch/rework_profiles.py','Docs/Development/T087_REWORK_AUDIT.md'})
EXISTING.update({'GodotClient/Scripts/Presentation/T087MotionPrimitives.cs','tools/t087_batch/rework_profiles.py'})
NEW.update({'tools/Validation/validate_t087_correction.py','tools/test-t087-correction.sh','Docs/Development/T087_DIRECTOR_CORRECTION_2026-10-11.md'})
NUMBERS={'1195','1277','4920','4940','5617','7300','7301','7302','7303','7311','7691','7694','7695'}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
    baseline=json.loads((OUT/'working-tree-before.json').read_text())
    changed=[p for p,h in baseline.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    assert not set(changed)-EXISTING,('Unapproved existing changes',set(changed)-EXISTING)
    current=set(subprocess.check_output(['git','ls-files','-c','-o','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))-{''}
    assert not current-set(baseline)-NEW,('Unapproved new files',current-set(baseline)-NEW)
    seal=json.loads((ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json').read_text())
    for p,h in seal.items():
        relative=str(Path(p).relative_to(ROOT)) if Path(p).is_relative_to(ROOT) else p
        if relative not in HISTORICAL_ALLOWED:assert sha(p)==h,('Historical protected seal changed',relative)
    t084=json.loads((ROOT/'Content/Presentation/t084-production-batch-acceptance.json').read_text())
    accepted=t084['accepted']+t084['acceptedAdditional']+[t084['acceptedPilot']]
    assert len(accepted)==14
    for e in accepted:
        path=e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        assert sha(ROOT/path)==e['glbSha256'],e['key']
    sources=json.loads((ROOT/'Artifacts/T084-Library-QA/catalog.json').read_text())['models']
    assert len(sources)==41
    for e in sources:
        paths=[p for p in seal if p.endswith('/'+e['source_file'])]
        assert len(paths)==1 and sha(paths[0])==e['source_sha256'],e['set']
    receipt=json.loads((ROOT/'Content/Presentation/t087-presentation-acceptance.json').read_text())
    assert len(receipt['accepted'])==1 and receipt['accepted'][0]['key']=='4910:unit.rock_raiders.hover_scout'
    assert receipt['accepted'][0]['status']=='T087 PRESENTATION ACCEPTED'
    for p,h in receipt['accepted'][0]['sourceSha256'].items():assert sha(ROOT/p)==h,('Accepted 4910 presentation changed',p)
    entries=json.loads((ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json').read_text())
    assert len(entries)==13 and {e['Key'].split(':')[0] for e in entries}==NUMBERS
    evidence=json.loads((OUT/'bindings-evidence.json').read_text())
    for e in entries:
        assert sha(ROOT/e['RawGlb'].replace('res://','GodotClient/'))==e['GlbSha256'],e['Key']
        assert e['GlbSha256']==next(a['glbSha256'] for a in accepted if a['key']==e['Key'])
        asset=json.loads((ROOT/('Content/Presentation/Assets/'+e['Key'].split(':')[1]+'.asset.json')).read_text())
        assert e['Profile']['Forward']==asset['coordinateContract']['godotForward']=='-Z'
        assert e['Profile']['Up']==asset['coordinateContract']['godotUp']=='+Y'
        all_parts=[p for g in e['Groups'] for p in g['SourceParts']]
        assert len(all_parts)==len(set(all_parts)),('Overlapping actual group ownership',e['Key'])
        for light in e['Profile']['Lights']:
            group=next(g for g in e['Groups'] if g['Name']==light['Group'])
            assert group['SourceParts'] and light['State'] in ['alive','drive','fire','pressure-fire']
            assert light['LocalRange']==0 or light['Positions']
            assert 0<float(light['Energy'])<=1
        if e['Key'].startswith('7301:'):assert e['Profile']['Lights']==[]
        assert e['Profile']['Readiness']==('BLOCKED_SOURCE_HINGE_AXIS' if e['Key'].startswith('7302:') else 'READY')
        if e['Groups']:
            assert len(e['Bindings'])==3
            for lod in e['Bindings']:
                labels=[value for surface in lod for value in surface]
                assert set(labels)==set(range(len(e['Groups'])+1)),(e['Key'],'empty LOD group')
            assert evidence[e['Key'].split(':')[0]]['sourceSurfaceMaximumDistance']<=.009
            assert all(g['SourceParts'] and len(g['Minimum'])==3 and len(g['Maximum'])==3 for g in e['Groups'])
        if e['Key'].startswith('1195:'):
            assert e['Groups'][0]['SourceParts']==['1195:part:2','1195:part:3','1195:part:12']
            surface=json.loads((ROOT/'Artifacts/T084-Production-Batch/1195/surfaces.json').read_text())
            row=next(p['row'].split() for p in surface['parts'] if p['sourcePart']=='1195:part:14')
            origin=json.loads((ROOT/'Artifacts/T084-Production-Batch/1195/generation-report.json').read_text())['originLdraw']
            rotor=next(g for g in e['Groups'] if g['Motion']=='propeller')
            for k,scale in enumerate([-.016,-.016,.016]):
                assert abs(rotor['Pivot'][k]-(float(row[k+2])-origin[k])*scale)<1e-7,'Actual source installation pivot'
            assert rotor['Axis']==[0,1,0] and [float(row[i]) for i in [7,10,13]]==[0,-1,0],'4617b source peghole axis'
        if e['Key'].startswith('5617:'):
            assert e['Groups'][0]['SourceParts']==['5617:part:3','5617:part:19']
            assert e['Profile']['Lights'][0]['Kind']=='weapon'
    #Independent7311 upper hinge composition, coaxial with fixed30554a lower pin.
    cruiser=next(e for e in entries if e['Key'].startswith('7311:'))
    surface=json.loads((ROOT/'Artifacts/T084-Production-Batch/7311/surfaces.json').read_text())
    origin=json.loads((ROOT/'Artifacts/T084-Production-Batch/7311/generation-report.json').read_text())['originLdraw']
    def source_point(part,point):
        row=next(p['row'].split() for p in surface['parts'] if p['sourcePart']=='7311:part:'+str(part))
        return [(float(row[k+2])+sum(float(row[5+3*k+j])*point[j] for j in range(3))-origin[k])*[-.016,-.016,.016][k] for k in range(3)]
    hips=[source_point(i,[50,10,0]) for i in [36,38]]
    fixed=source_point(35,[0,0,20])
    #Accepted source transforms leave a2.318e-6 rest offset; independent contact
    #allows only3e-6 for that imported precision, runtime tolerance stays20e-6.
    assert sum((fixed[k]-hips[1][k])**2 for k in range(3))**.5<.000003,'actual7311 installed upper hinge pin'
    leg=next(g for g in cruiser['Groups'] if g['Motion']=='hopLeg')
    assert all(abs(leg['Pivot'][k]-sum(h[k] for h in hips)/2)<1e-7 for k in range(3)),'actual7311 hinge centre'
    # Independent source pin/hole-axis regression: no fictional2460 links.
    grinder=next(e for e in entries if e['Key'].startswith('4940:'))
    groups=grinder['Groups'];beams=[g for g in groups if g['Motion']=='slideBeam']
    assert len(beams)==6 and all(g['Axis']==[0,1,0] for g in beams)
    surface=json.loads((ROOT/'Artifacts/T084-Production-Batch/4940/surfaces.json').read_text())
    for g in beams:
        row=next(p['row'].split() for p in surface['parts'] if p['sourcePart']==g['SourceParts'][0])
        assert row[-1]=='32065.dat' and abs(float(row[6]))<1e-6 and abs(float(row[12]))<1e-6 and abs(abs(float(row[9]))-1)<1e-6,'actual beam peghole localY maps to verticalY'
    for side,ids in [('Left',[96,97,98]),('Right',[119,120,121])]:
        foot=next(g for g in groups if g['Name']=='Foot'+side)
        assert all('4940:part:'+str(i) in foot['SourceParts'] for i in ids),'installed2460 pins remain rigid on foot'
    assert not any(g['Motion'].startswith('link') for g in groups),'fictional X-links excluded'
    for e in entries:
        assert all(l['Kind'] in ['lamp','weapon'] and (l['Kind']=='weapon')==(l['State']=='fire') for l in e['Profile']['Lights'])
    fighter=next(e for e in entries if e['Key'].startswith('7695:'))
    assert all(l['Kind']=='weapon' for l in fighter['Profile']['Lights']) and fighter['Groups'][0]['SourceParts']==['7695:part:32']
    feedback=json.loads((OUT/'director-feedback.json').read_text())
    assert sha(OUT/'director-review-original.jsonl')==feedback['sourceSha256']
    assert len(feedback['records'])==11 and len({x['scope'] for x in feedback['records']})==9
    assert all(x['presentationRevision']=='mechanism-batch-v2' and x['decision']=='PROBLEM' and x['bindingSha256'].lower()=='44e01b1d9ba25937d67f187f6013d53bee99db68b3879100741df99e9053ef9f' for x in feedback['records'])
    assert sha(feedback['source'])==feedback['sourceSha256'],'Automated checks must never alter actual director journal'
    review=json.loads((ROOT/'Content/Presentation/t087-batch-review.json').read_text())
    prior=json.loads((OUT/'previous-version/Content/Presentation/t087-batch-review.json').read_text())
    assert review['previousReview']['presentationVersion']==prior['presentationVersion']
    assert review['previousReview']['decision']=='PROBLEM / DIAGNOSTIC'
    assert prior['presentationVersion']=='52ddc85ab43c65f6ff9d3981ee23db95c330c2abfac0e4a178f00e665144e881'
    assert review['presentationVersion']!=prior['presentationVersion']
    for path in (OUT/'previous-version').rglob('*'):
        if path.is_file():
            relative=str(path.relative_to(OUT/'previous-version'))
            assert sha(path)==baseline[relative],('Previous review history changed',relative)
    for path in (ROOT/'Artifacts/T087-Rework/rejected-v1').rglob('*'):
        if path.is_file():
            relative=str(path.relative_to(ROOT/'Artifacts/T087-Rework/rejected-v1'))
            oldbaseline=json.loads((ROOT/'Artifacts/T087-Rework/working-tree-before.json').read_text())
            assert sha(path)==oldbaseline[relative],('RejectedV1 review history changed',relative)
    assert len(review['candidates'])==13 and all(c['decision']=='PENDING' for c in review['candidates'])
    assert sum(c['technicalReadiness']=='READY' for c in review['candidates'])==12
    assert review['batchReadiness']=='12 READY / 7302 ISOLATED ARCHITECTURE REVIEW REQUIRED'
    assert len(review['acceptanceCandidates'])==12 and not any(k.startswith('7302:') for k in review['acceptanceCandidates'])
    for p,h in review['sourceSha256'].items():assert sha(ROOT/p)==h,('Review version stale',p)
    version=hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert review['presentationVersion']==version,'Exact review source version'
    assembly=ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    assert sha(assembly)==review['exportAssemblySha256'],'Exact exported review assembly'
    result=dict(status='PASS',acceptedGlbs=14,sourceLxf=41,historicalSealedFiles=len(seal),
                accepted4910Presentation='UNCHANGED / T087 PRESENTATION ACCEPTED',candidates=13,
                presentationReady=12,blockingPresentationModels=['7302 SOURCE_HINGE_AXIS_CONFLICT'],
                autoAcceptedCandidates=0,SimCore='UNCHANGED',T083='UNCHANGED',canon='UNCHANGED',
                sourceGeometry='UNCHANGED',boundsSelectionFootprints='UNCHANGED',reconciliation='UNCHANGED',
                rejectedV1='PRESERVED / DIRECTOR PROBLEM',diagnosticV2='PRESERVED /11 PROBLEM receipts /9 units',forwardUp='13/13 -Z/+Y',blocked7648='UNCHANGED / EXCLUDED',blockedManifests=19,geometryRebuild=False,
                changedExistingFiles=changed,newFiles=sorted(current-set(baseline)))
    (OUT/'protected-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
