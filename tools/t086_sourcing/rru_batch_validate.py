"""Two-model source-derived batch gates; never appearance or shipping acceptance."""
import collections
import json
import math
import sys
from pathlib import Path
from rru_batch_prepare import ROOT, ART, PREVIOUS, sha, save
from rru_inventory import mm, mv
import rru_validate as previous_validation

sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
from validate import geometry

def read(p):return json.loads(Path(p).read_text())
def near(a,b,tolerance=1e-7):
    if isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):near(x,y,tolerance)
    else:assert math.isclose(a,b,abs_tol=tolerance,rel_tol=1e-10),(a,b)

def main():
    proof=read(ART/'Evidence/full-geometry-gate.json') if '--reuse-geometry' in sys.argv else None
    if proof:
        assert proof['status']=='PASS'
        assert proof['geometryVerifierSha256']==sha(ROOT/'tools/t086_infrastructure/validate.py')
    previous_validation.ART=ART
    protection=previous_validation.protected_state()
    for archive in read(PREVIOUS/'Evidence/archive-directory-inventory.json'):
        assert sha(archive['originalPath'])==archive['sha256'], 'Original source archive changed'
    previous=read(ART/'Evidence/reviewed-imports-start.json')
    for path,h in previous.items():assert sha(ROOT/path)==h,('PREVIOUS_REVIEW_OR_SOURCE_CHANGED',path)
    assert (ROOT/'Docs/Development/T084_ISSUES.md').read_bytes().startswith((ART/'Evidence/T084_ISSUES.md.before').read_bytes())
    receipt=read(ROOT/'Content/Presentation/t086-rru-positive-appearance-2026-10-18.json')
    oldmanifest=read(PREVIOUS/'Review/manifest.json')
    for r in receipt['models']:
        old=next(e for e in oldmanifest if e['stableId']==r['stableId'])
        assert r['assetVersion']==old['version'] and r['glbSha256']==old['glbSha256']
        assert r['reviewRuntimeSha256']==old['reviewRuntimeSha256']
        assert r['feedback']=='запустив — виглядає добре'
        assert r['origin']=='DIRECTOR_CHAT_EXPLICIT_SCOPE_BOTH_REVIEWED_IMPORTS'
        assert not any(r[k] for k in ['godotReceiptFabricated','commercialRedistributionRights','physicalManufacturabilityCertified','operationalAnimationAccepted','normalGameIntegrationAccepted','fullT086Accepted'])
    assert sha(PREVIOUS/'director-rru-review.jsonl')==receipt['existingGodotJournalSha256']
    # Preserve real human records, including the existing actual Power Station receipt.
    journal=(PREVIOUS/'director-rru-review.jsonl').read_text().splitlines()
    assert len(journal)>=1
    for line in journal:
        r=json.loads(line);assert any(e['stableId']==r['stableId'] and e['glbSha256']==r['glbSha256'] and e['version']==r['assetVersion'] for e in oldmanifest)
    sources={s['key']:s for s in read(ART/'inspection-sources.json')}
    deps=read(ART/'Evidence/native-dependencies.json');assert len(deps)==511
    for name,r in deps.items():assert sha(r['source'])==sha(ART/'Quarantine/LDraw'/name)==r['sha256']
    cat=read(ART/'mould-catalog-v3.json');assert len(cat['sourceMoulds'])==151
    assert {p:r['sha256'] for p,r in deps.items()}=={p:r['sha256'] for p,r in cat['dependencies'].items()}
    chosen=read(ART/'selected.json');assert len(chosen)==2
    manifest=read(ART/'Review/manifest.json');assert len(manifest)==4
    registry={r['identity']['stableId']:r for r in read(ROOT/'Docs/Development/M85InfrastructureDesign/registry.json')['assets']}
    C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
    result=[]
    for choice in chosen:
        sid=choice['canonicalId'];s=sources[choice['key']];folder=ART/'Build'/sid;r=read(folder/'candidate.json');f=r['sourceFidelity']
        assert sha(ROOT/s['local'])==s['sha256']==f['sourceIoSha256']
        assert sha(ROOT/s['decodedModel'])==s['payloadSha256']==f['sourceFileSha256']
        original=read(ROOT/s['rowsPath']);assert f['rows']==original
        assert len(f['rows'])==f['resolvedMouldInstances']
        transformed=f['transformedRows'];registered=f['registeredRows'];R=f['commonRigidRotationLdraw'];datum=f['datumLdu']
        assert f['adaptation']==choice
        angle=math.radians(choice['wholeYawDegrees']);near(R,[[math.cos(angle),0,-math.sin(angle)],[0,1,0],[math.sin(angle),0,math.cos(angle)]])
        reg=choice['registration'];registered_count=0
        for i,row in enumerate(original):
            expected=list(row['positionLdu'])
            if reg:
                if i in reg['upperModuleIndices']:expected=[v+reg['upperOffsetLdu'][j] for j,v in enumerate(expected)]
                if i in reg['stanchionIndices']:expected[1]=reg['stanchionSourceY']
            near(registered[i]['positionLdu'],expected)
            assert registered[i]['basis']==row['basis'] and registered[i]['mould']==row['mould'] and registered[i]['colourCode']==row['colourCode']
            near(transformed[i]['positionLdu'],mv(R,expected));near(transformed[i]['basis'],mm(R,row['basis']))
            registered_count+=expected!=row['positionLdu']
        parts=read(folder/'assembly.json');by_index=collections.defaultdict(list)
        for part in parts:by_index[part['sourcePartIndex']].append(part)
        assert set(by_index)==set(range(len(original)))
        lines=[l.split(maxsplit=14) for l in (folder/(sid+'.ldr')).read_text().splitlines() if l.startswith('1 ')]
        assert len(lines)==len(original)
        for i,row in enumerate(transformed):
            line=lines[i];assert line[14]==row['mould'] and int(line[1])==row['colourCode']
            near(list(map(float,line[2:5])),[row['positionLdu'][j]-datum[j] for j in range(3)])
            near(list(map(float,line[5:14])),sum(row['basis'],[]))
            assert sorted(p['mould'] for p in by_index[i])==sorted(cat['sourceMoulds'][row['mould'][:-4]])
            for part in by_index[i]:
                assert part['nativeSourceMould']==row['mould'] and part['sourceRow']==original[i]['sourceRow'] and part['sourceHierarchy']==original[i]['sourceHierarchy']
                near(part['sourcePositionLdu'],original[i]['positionLdu']);near(part['registeredPositionLdu'],registered[i]['positionLdu'])
                x,y,z=row['positionLdu'];near(part['position'],[(x-datum[0])/20,(z-datum[2])/20,(datum[1]-y)/20])
                near(part['basis'],mm(mm(C,row['basis']),CI))
                native=cat['moulds'][part['mould']]['sourceColourCode']
                assert part['surfaceColourCode']==(row['colourCode'] if native==16 else native)
        for filename in [sid+'.glb',sid+'.ldr','assembly.json']:
            assert sha(folder/filename)==sha(ART/'Repeat'/sid/filename),('NONDETERMINISTIC',sid,filename)
        if proof:
            executed=next(m for m in proof['models'] if m['stableId']==sid)
            assert executed['glbSha256']==sha(folder/(sid+'.glb'))
            counts=executed['triangles']
        else:counts=geometry(folder/(sid+'.glb'),r)
        assert sha(folder/(sid+'.glb'))==r['glbSha256']
        assert r['footprintMask']==registry[sid]['contentBuilding']['footprintMask']
        assert r['productionExit']==registry[sid]['contentBuilding'].get('productionExit')
        for lod,b in r['boundsBlender'].items():
            assert b['min'][0]>=-len(r['footprintMask'][0])-.003 and b['max'][0]<=len(r['footprintMask'][0])+.003
            assert b['min'][1]>=-len(r['footprintMask'])-.003 and b['max'][1]<=len(r['footprintMask'])+.003
            assert b['min'][2]>=-.003
        assert r['candidateStatus']=='PENDING_SOURCE_DERIVED_GEOMETRY' and r['rightsStatus']=='PERMISSION_REQUIRED'
        assert not any(r[k] for k in ['shippingUseAuthorized','directorAccepted','globalIntegrationAuthorized','exporterAssemblyGeneratorInvoked'])
        if choice['key']=='mast-baraklava':
            # Known source gap: lower2456 brick bottom at-143.8125; existing
            # platform top at-24. Register only those existing interfaces.
            near(registered[1]['positionLdu'][1]+24,-24)
            near(registered[2]['positionLdu'][1]+24,-24)
            for i in [52,53,54,55]:near(registered[i]['positionLdu'][1],0)
            assert registered_count==55
        else:
            assert registered_count==0
            # Canonical orientation0 exit is beyond mask +Y. The whole source
            # stays inside ±8world in both ground axes; the4x4world exit apron
            # is unobstructed in the actual rest pose, with no gameplay edits.
            assert r['productionExit']=={'width':2,'depth':2,'largestFootprint':'Tiny'}
            assert r['boundsBlender']['Close']['max'][1]<8
        result.append(dict(stableId=sid,sourceKey=s['key'],author=r['sourceAuthor'],glbSha256=r['glbSha256'],
                           sourcePhysicalParts=s['studioPhysicalPartCount'],nativeInstances=len(original),triangles=counts,
                           registeredInstanceCount=registered_count,noAddedDeletedResizedOrRecolouredSourceParts=True,
                           physicalManufacturabilityCertified=False,animationAccepted=False,normalGameIntegration=False))
    for e in manifest:
        assert sha(ART/'Review'/e['glb'][6:])==e['glbSha256']
        assert sha(ART/'Review/review.gd')==e['reviewRuntimeSha256']==sha(ROOT/'tools/t086_sourcing/rru_batch_review.gd')
        assert sha(ART/'Review'/e['oldGlb'][6:])==e['oldGlbSha256']
        if e.get('readOnly'):
            original=next(x for x in oldmanifest if x['stableId']==e['stableId'])
            assert e['glbSha256']==original['glbSha256'] and e['version']==original['version']
        else:
            assert sha(ART/'Review'/e['donorGlb'][6:])==e['donorGlbSha256']
            assert sha(ART/'Review'/e['alternativeGlb'][6:])==e['alternativeGlbSha256']
    for f in (ART/'Review/Models').glob('*.glb.import'):
        assert 'meshes/generate_lods=false' in f.read_text() and 'nodes/root_scale=1.0' in f.read_text()
    audit=read(ART/'Evidence/review-godot-audit.json');assert audit['status']=='PASS' and audit['models']==4 and audit['humanJournalUnchanged']
    assert len(audit['referenceUnitDimensions'])==3
    assert not (ART/'director-source-batch-review.jsonl').exists(), 'No automated human receipt permitted'
    captures=read(ART/'Evidence/review-renderer-captures.json')
    assert captures['status']=='CAPTURED_NOT_ACCEPTED' and len(captures['files'])==48
    assert captures['reviewRuntimeSha256']==sha(ART/'Review/review.gd')
    assert captures['models']==[{'stableId':e['stableId'],'sourceKey':e['sourceKey'],'glbSha256':e['glbSha256']} for e in manifest]
    frames={str(Path(p).relative_to(ROOT)):sha(p) for p in captures['files']}
    assessments=read(ART/'source-assessment.json');assert len(assessments['rruAssemblies'])==33
    backlog=read(ART/'building-source-match.json');assert len(backlog['buildings'])==31
    assert {r['stableId'] for r in backlog['buildings']}==set(registry)
    for row in backlog['buildings']:
        assert row['footprintMask']==registry[row['stableId']]['contentBuilding']['footprintMask']
        assert row['productionExit']==registry[row['stableId']]['contentBuilding'].get('productionExit')
        assert row['gameplayAssetStatus']=='TEMPORARY_GAMEPLAY_ASSET' and not row['normalGameIntegrationAuthorized']
    output=dict(status='PASS',classification='BLOCKING_NOW',newCompletedImports=2,newAppearanceAcceptancesCreated=0,
        positiveChatFeedbackExactVersions=2,actualExistingGodotJournalLines=len(journal),previousImportReviewFilesUnchanged=len(previous),
        nativeMoulds=151,nativeDependencyFiles=511,repeatExport='BYTE_IDENTICAL_GLB_LDR_ASSEMBLY',models=result,
        protectedState=protection,actualGodotFrames=frames,referenceUnitDimensions=audit['referenceUnitDimensions'],
        geometryVerification='REUSED_EXECUTED_FULL_EXACT_GLB' if proof else 'EXECUTED_FULL',
        canonImpact='NONE',normalGameIntegration=False,shippingPermission=False,physicalManufacturabilityCertified=False)
    save(ART/'Evidence/batch-validation.json',output)
    print(json.dumps({k:v for k,v in output.items() if k!='actualGodotFrames'},ensure_ascii=False))

if __name__=='__main__':main()
