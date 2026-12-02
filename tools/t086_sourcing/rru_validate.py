"""Source fidelity, isolated import, exact export and accepted-state gates.

PASS certifies this two-model experiment, never appearance, manufacturing fit,
shipping permission, operational animation or normal-game integration.
"""
import collections
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile
from rru_inventory import ROOT, ART, flatten, mm

sys.path.insert(0, str(ROOT/'tools/t086_infrastructure'))
from validate import geometry


def read(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def verify_hashes(entries):
    for name, expected in entries.items():
        assert sha(ROOT/name)==expected, name
    return len(entries)
def near(a,b):
    if isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):near(x,y)
    else:assert math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-10),(a,b)


def protected_state():
    before=read(ART/'Evidence/task-start-hashes.json')
    allowed=set(read(ART/'Evidence/scope.json')['allowedExistingEdits'])
    changes=[name for name,h in before.items() if sha(ROOT/name)!=h]
    assert set(changes)<=allowed, changes
    count=verify_hashes({p:h for p,h in before.items() if p not in allowed})
    reviews=verify_hashes(read(ROOT/'Artifacts/T086-Donor-Quality-2026-10-18/review-protected-start.json'))
    ledger=read(ROOT/'Docs/Development/T086_ART_REPLACEMENT_BACKLOG_2026-10-18.json')
    for row in ledger['buildings']:
        assert sha(ROOT/'Content/Presentation/Assets'/(row['stableId']+'.asset.json'))==row['sidecarSha256']
        if row.get('acceptedGeometry'):
            assert sha(ROOT/row['acceptedGeometry']['path'])==row['acceptedGeometry']['sha256']
    accepted=read(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
    accepted=accepted['accepted']+accepted['acceptedAdditional']+[accepted['acceptedPilot']]
    assert len(accepted)==14
    for r in accepted:
        assert sha(ROOT/r.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'))==r['glbSha256']
    motion=read(ROOT/'Content/Presentation/t087-available-production-acceptance.json')
    assert motion['acceptedCount']==len(motion['accepted'])==14
    verify_hashes(motion['currentSourceSha256'])
    for r in motion['accepted']:
        verify_hashes(r.get('currentSourceSha256',{}))
        assert r['glbSha256']==next(a['glbSha256'] for a in accepted if a['key']==r['key'])
    dll=ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    assert sha(dll)==motion['currentExportAssemblySha256']
    history=ROOT/'Artifacts/T087-Acceptance-Finalization-2026-10-12'
    verify_hashes(read(history/'previous-history-sha256.json'))
    journal=Path.home()/'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
    assert journal.read_bytes()==(history/'director-review-original.jsonl').read_bytes()
    lxf=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models'];assert len(lxf)==41
    for r in lxf:
        path=Path(r['source_file'])
        if not path.is_absolute():path=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')/path
        assert sha(path)==r['source_sha256']
    pins=read(ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(pins)==126;verify_hashes(pins)
    old=read(ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
    recon=verify_hashes({p:h for p,h in old.items() if '/T084-Reconciliation/' in p or '/T084-Library-QA/' in p})
    if (ART/'Evidence/t084-issues-before.md').exists():
        assert (ROOT/'Docs/Development/T084_ISSUES.md').read_bytes().startswith((ART/'Evidence/t084-issues-before.md').read_bytes())
    return dict(unchangedBaselineFiles=count,authorizedExistingChanges=changes,
                previousReviewsAndJournals=reviews,acceptedBuildings=2,acceptedT084=14,acceptedT087=14,
                originalLxf=41,pinnedMoulds=126,reconciliationFiles=recon,acceptedExportAndPresentationUnchanged=True)


def main():
    archives=read(ART/'Evidence/archive-directory-inventory.json')
    for r in archives:
        assert sha(r['originalPath'])==r['sha256']
        with zipfile.ZipFile(r['originalPath']) as z:assert z.testzip() is None
    payloads=read(ART/'Evidence/all-studio-payload-index.json')
    assert len(payloads)==127 and all(r['hasAssembledType1Rows'] for r in payloads)
    payload_lookup={(r['archive'],r['entry']):r for r in payloads}
    inventory=read(ART/'Evidence/resolved-building-inventory.json');assert len(inventory)==33
    for r in inventory:
        assert sha(ROOT/r['local'])==r['sha256']
        assert sha(ROOT/r['decodedModel'])==r['payloadSha256']
        original=payload_lookup[r['archive'],r['entry']]
        assert original['ioSha256']==r['sha256'] and original['modelSha256']==r['payloadSha256']
        rows,_=flatten((ROOT/r['decodedModel']).read_text(encoding='utf-8-sig'))
        assert rows==read(ROOT/r['rowsPath']) and len(rows)==r['resolvedNativeInstances']
        assert not r['missingMoulds'] and r['rootMouldsAvailable']
    dependencies=read(ART/'Evidence/native-dependencies.json')
    assert len(dependencies)==285
    for name,r in dependencies.items():
        assert sha(r['source'])==sha(ART/'Quarantine/LDraw'/name)==r['sha256']
    cat=read(ART/'mould-catalog-v3.json');assert len(cat['sourceMoulds'])==64
    assert {p:r['sha256'] for p,r in cat['dependencies'].items()}=={p:r['sha256'] for p,r in dependencies.items()}
    selected=read(ART/'Evidence/selected.json');assert len(selected)==2
    manifest=read(ART/'Review/manifest.json');assert len(manifest)==2
    registry={r['identity']['stableId']:r for r in read(ROOT/'Docs/Development/M85InfrastructureDesign/registry.json')['assets']}
    results=[]
    C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
    for choice in selected:
        sid=choice['canonicalId'];folder=ART/'Build'/sid;report=read(folder/'candidate.json')
        source=ART/'Quarantine/baraklava24/Decoded'/choice['sourceName']
        rows=read(source/'resolved-world-rows.json');fidelity=report['sourceFidelity'];datum=fidelity['datumLdu']
        assert sha(source/'model.ldr')==fidelity['sourceFileSha256']
        assert read(source/'errorPartList.err')==[]
        exported=[line.split(maxsplit=14) for line in (folder/(sid+'.ldr')).read_text().splitlines() if line.startswith('1 ')]
        assert len(exported)==len(rows)==fidelity['resolvedMouldInstances']
        parts=read(folder/'assembly.json');by_index=collections.defaultdict(list)
        for part in parts:by_index[part['sourcePartIndex']].append(part)
        assert set(by_index)==set(range(len(rows)))
        for i,row in enumerate(rows):
            out=exported[i];assert out[14]==row['mould'] and int(out[1])==row['colourCode']
            near(list(map(float,out[2:5])),[row['positionLdu'][j]-datum[j] for j in range(3)])
            near(list(map(float,out[5:14])),sum(row['basis'],[]))
            patches=cat['sourceMoulds'][row['mould'][:-4]]
            assert sorted(p['mould'] for p in by_index[i])==sorted(patches)
            for part in by_index[i]:
                x,y,z=row['positionLdu']
                near(part['position'],[(x-datum[0])/20,(z-datum[2])/20,(datum[1]-y)/20])
                near(part['basis'],mm(mm(C,row['basis']),CI))
                assert part['nativeSourceMould']==row['mould']
                assert part['sourceRow']==row['sourceRow'] and part['sourceHierarchy']==row['sourceHierarchy']
                native=cat['moulds'][part['mould']]['sourceColourCode']
                assert part['surfaceColourCode']==(row['colourCode'] if native==16 else native)
        for ext in [sid+'.glb',sid+'.ldr','assembly.json']:
            assert sha(folder/ext)==sha(ART/'Repeat'/sid/ext), ('NONDETERMINISTIC',sid,ext)
        glb=folder/(sid+'.glb');assert sha(glb)==report['glbSha256']
        assert report['footprintMask']==registry[sid]['contentBuilding']['footprintMask']
        assert report['productionExit']==registry[sid]['contentBuilding'].get('productionExit')
        counts=geometry(glb,report)
        for lod,bounds in report['boundsBlender'].items():
            assert bounds['min'][0]>=-len(report['footprintMask'][0])-.003
            assert bounds['max'][0]<=len(report['footprintMask'][0])+.003
            assert bounds['min'][1]>=-len(report['footprintMask'])-.003
            assert bounds['max'][1]<=len(report['footprintMask'])+.003
            assert bounds['min'][2]>=-.003
        entry=next(e for e in manifest if e['stableId']==sid)
        assert sha(ART/'Review'/entry['glb'][6:])==report['glbSha256']==entry['glbSha256']
        assert sha(ART/'Review/review.gd')==sha(ROOT/'tools/t086_sourcing/rru_review.gd')==entry['reviewRuntimeSha256']
        assert sha(ART/'Review'/entry['oldGlb'][6:])==entry['oldGlbSha256']
        assert report['rightsStatus']=='PERMISSION_REQUIRED'
        assert report['candidateStatus']=='PENDING_SOURCE_DERIVED_GEOMETRY'
        assert not any(report[k] for k in ['shippingUseAuthorized','globalIntegrationAuthorized','directorAccepted'])
        results.append(dict(stableId=sid,physicalParts=fidelity['studioPhysicalParts'],nativeInstances=len(rows),
                            renderMaterialFragments=len(parts),glbSha256=sha(glb),triangles=counts,sourcePlacementsAndColoursPreserved=True))
    assert read(ART/'Evidence/godot-audit.json')['status']=='PASS'
    assert not (ART/'director-rru-review.jsonl').exists(), 'No automated human verdict is permitted'
    renders=list((ART/'Renders').glob('*.png'));assert len(renders)==20
    captures=read(ART/'Evidence/renderer-captures.json')
    assert captures['status']=='CAPTURED_NOT_ACCEPTED'
    assert captures['models']==[{'stableId':e['stableId'],'glbSha256':e['glbSha256']} for e in manifest]
    backlog=read(ART/'building-source-match.json')
    assert len(backlog['buildings'])==31
    assert {r['stableId'] for r in backlog['buildings']}==set(registry)
    assert sum(r['geometryStatus']=='PENDING_SOURCE_DERIVED_GEOMETRY' for r in backlog['buildings'])==2
    assert sum(r['geometryStatus']=='FINAL_ACCEPTED_GEOMETRY' for r in backlog['buildings'])==2
    assert all(r['gameplayAssetStatus']=='TEMPORARY_GAMEPLAY_ASSET' for r in backlog['buildings'])
    result=dict(status='PASS',classification='BLOCKING_NOW',meaning=__doc__.strip(),
                sourceArchivesUnchanged=2,allStudioPayloadsRead=127,mainBuildingAssemblies=25,betaBuildingAssemblies=7,
                additionalFenceTool=1,nativeDependencyFiles=285,rootNativeMoulds=64,
                repeatExport='BYTE_IDENTICAL_GLB_LDR_ASSEMBLY',models=results,
                actualGodotFrames={str(p.relative_to(ROOT)):sha(p) for p in sorted(renders)},
                protection=protected_state(),humanAcceptanceCreated=False,shippingAuthorized=False,normalGameIntegration=False)
    (ART/'Evidence/import-validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='actualGodotFrames'}))


if __name__=='__main__':main()
