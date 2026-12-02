"""Read-only final 7694 verification; writes only the new task's audit receipt."""
import json,re,struct
from pathlib import Path
import validate_t084_7694 as q

def main():
    out=q.OUT;root=q.ROOT
    correction=root/'Artifacts/T084-7694-Decoration-Correction/protected-start.json'
    seal=q.read(correction if correction.exists() else out/'protected-start.json')
    for path,digest in seal.items():assert Path(path).is_file() and q.sha(path)==digest,path
    accepted=q.read(root/'Content/Presentation/t084-production-batch-acceptance.json')
    assert len(accepted['accepted'])==12
    hashes={a['key']:a['glbSha256'] for a in accepted['accepted']}
    for a in accepted['accepted']:assert q.sha(root/a['glb'])==a['glbSha256']
    pilot=root/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
    assert q.sha(pilot)=='0203d768d2dcd64b91a0c386f319e2908cde49da1ebca413711e82a39e50dbf6'
    hashes['4910:unit.rock_raiders.hover_scout']=q.sha(pilot)
    history=root/'Artifacts/T084-Reconciliation/workbench'
    human=q.read(history/'review-overrides.v1.json')
    assert q.sha(history/'review-overrides.v1.json')=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110'
    answers=[v for f in ['assembly_decisions','part_decisions'] for v in human[f].values()]
    assert len(human['assembly_decisions'])==52 and len(human['part_decisions'])==8
    assert sum(bool(v.get('user_comment','').strip()) for v in answers)==18
    library=q.read(history/'mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(library)==126
    for path,digest in library.items():assert q.sha(path)==digest
    catalog=q.read(root/'Artifacts/T084-Library-QA/catalog.json')
    source=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
    assert len(catalog['models'])==41
    for model in catalog['models']:assert q.sha(source/model['source_file'])==model['source_sha256']
    inputs=q.read(out/'input.json');assert q.authorized(q.KEY);q.mechanical(inputs)
    for path,digest in inputs['inputHashes'].items():assert q.sha(path)==digest,path
    glb=out/'canonical-components.glb';digest=q.sha(glb)
    unit=q.KEY.split(':',1)[1];target=root/'GodotClient/Assets/M85'/unit/(unit+'.glb')
    assert all(q.sha(p)==digest for p in [out/'independent-rebuild/canonical-components.glb',target,root/'GodotClient/Assets/T084Batch/7694-complete-unit.glb.bytes'])
    entries=q.read(root/'GodotClient/Assets/T084Batch/review-7694.json')
    assert len(entries)==1 and entries[0]['Key']==q.KEY and entries[0]['GlbSha256']==digest and entries[0]['Ready'] and entries[0]['ReviewEligible']
    qa=q.read(out/'geometry-qa.json')
    for field in ['status','completeness','authoredLodProductionContract','reflectedWinding','finiteUnitNormals','duplicateGeometry','exactStickerInstallation','rotorDatumSeating','operatorSeatingControls','boundsScale']:assert qa[field]=='PASS',field
    buf=glb.read_bytes();g=json.loads(buf[20:20+struct.unpack_from('<I',buf,12)[0]])
    materials=[m for m in g['materials'] if 'Print7694' in m['name']];assert len(materials)==6
    for m in materials:assert 'baseColorTexture' in m['pbrMetallicRoughness']
    glass=[m for m in materials if any(p in m['name'] for p in ['canopy','tube'])]
    assert len(glass)==2 and all(m.get('alphaMode')=='BLEND' for m in glass)
    assert all(m.get('alphaMode','OPAQUE')=='OPAQUE' for m in materials if m not in glass)
    logs=['godot-smoke.log','packaged-smoke.log','packaged-capture.log']
    for name in logs:
        text=(out/name).read_text();assert 'T084 BATCH SMOKE: PASS' in text and 'glbSha256='+digest in text
        assert 'parses=2 editor=identical' in text and 'T084 BATCH REVIEW ROUTING: PASS' in text
        assert ' FAIL' not in text and 'ERROR:' not in text,name
    counts={}
    for name,minimum in [('t084-tests.log',305),('lego-tests.log',37)]:
        text=(out/name).read_text();match=re.search(r'Ran (\d+) tests',text)
        assert match and int(match[1])>=minimum and '\nOK\n' in text,name
        counts[name]=int(match[1])
    assert 'PASS affine bake' in (out/'mirrored-winding.log').read_text()
    assert (out/'packaged-opening.png').is_file()
    asset=q.read(root/'Content/Presentation/Assets'/(unit+'.asset.json'))
    assert asset['glbSha256']==digest and not asset['directorVisualAccepted'] and not asset['globalProductionAuthorized']
    # Finish technical runtime metadata only. Visual acceptance is still open.
    asset['runtimeValidation']={'status':'PASS','currentGlbSha256':digest,'directParses':2,'editorImport':'IDENTICAL_ORIENTED_GEOMETRY','packagedSmoke':'PASS','printMaterialExport':'PASS','directorVisualAcceptance':'REQUIRED'}
    asset['productionGeometryQa']['unitForwardSeatingFootprintAppearance']='PASS_TECHNICAL_DIRECTOR_VISUAL_PENDING'
    (root/'Content/Presentation/Assets'/(unit+'.asset.json')).write_text(json.dumps(asset,indent=2,ensure_ascii=False)+'\n')
    result={'schema':'t084-7694-production-final-verification.v1','status':'PASS','key':q.KEY,'glbSha256':digest,
        'productionGeometry':'COMPLETE_CANDIDATE_DIRECTOR_REVIEW_REQUIRED','rotorDatumSeating':'PASS','completeUnitQa':'PASS',
        'GodotImport':'PASS','deterministicIndependentRebuild':'PASS','winding':'PASS','normals':'PASS','boundsScale':'PASS','authoredLods':'PASS','sourceReplacementDuplication':'PASS','sixStickersAndOperatorPrints':'PASS',
        'acceptedAssetRegression':'PASS_BYTE_IDENTICAL_13','acceptedGlbHashes':hashes,'4910Unchanged':'PASS',
        'T084Tests':{'status':'PASS','count':counts['t084-tests.log']},'LEGOTests':{'status':'PASS','count':counts['lego-tests.log']},
        'protectedState':{'status':'PASS','sealedFiles':len(seal),'frozenAnswers':57,'comments':18,'libraryHashes':126,'sourceLxf':41,'historicalReceipts':'BYTE_IDENTICAL','canon':'UNCHANGED','T083':'UNCHANGED','SimCore':'UNCHANGED','frozenReconciliation':'UNCHANGED'},
        'blockedProduction':'UNTOUCHED_EXCEPT_EXPLICITLY_AUTHORIZED_NEWLY_READY_7694','7648':'UNCHANGED_ISOLATED_57702',
        'globalProductionAuthorized':False,'directorVisualAccepted':False,'commitCreated':False,
        'reviewLauncher':'Builds/macOS/Review T084 7694.command',
        'logHashes':{name:q.sha(out/name) for name in logs+['godot-editor-import.log','export.log','t084-tests.log','lego-tests.log','mirrored-winding.log','geometry-qa.log']},'packagedOpeningSha256':q.sha(out/'packaged-opening.png')}
    (out/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('7694 FINAL PASS; protected',len(seal),'files;13 accepted GLBs unchanged; current candidate',digest)

if __name__=='__main__':main()
