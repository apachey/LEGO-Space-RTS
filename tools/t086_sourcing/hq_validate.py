"""HQ source-selection evidence and protection gates; not art/rights acceptance."""
import collections,json,math,sys
from pathlib import Path
from hq_prepare import ROOT,ART,PREVIOUS,SID,sha,save,LXF,MPD
from rru_inventory import flatten,mm
import rru_validate
sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
from validate import geometry

def read(p):return json.loads(Path(p).read_text())
def near(a,b,tol=1e-6):
    if isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):near(x,y,tol)
    else:assert abs(a-b)<tol,(a,b)
def main():
    rru_validate.ART=ART;protected=rru_validate.protected_state()
    old=read(ART/'Evidence/previous-rru-hashes.json')
    for p,h in old.items():assert sha(ROOT/p)==h,('previous RRU changed',p)
    assert sha(LXF)==sha(ART/'Quarantine/4990.lxf')=='35533885481066f0bb1f4f0b1e2d39e3084f65397af9fb8773493373682ec43e'
    assert sha(MPD)==sha(ART/'Quarantine/4990.mpd')=='52c26f99b09acee41657f443f45c6ae7aa94ad9664a14621b7d5f3bc4af1fa3f'
    original,_=flatten(MPD.read_text());render=[dict(r,flattenedIndex=i) for i,r in enumerate(original) if r['mould']!='ls01.dat']
    assert len(original)==1051 and len(render)==954
    assert render==read(ART/'Quarantine/4990-renderable-rows.json')
    dep=read(ART/'Evidence/native-dependencies.json')
    for key,r in dep.items():assert sha(r['source'])==sha(ART/'Quarantine/LDraw'/key)==r['sha256']
    sources=read(ART/'sources.json');manifest=read(ART/'Review/manifest.json');assert len(manifest)==len(sources)==3
    geometry_proof=[]
    for s,e in zip(sources,manifest):
        folder=Path(s['folder']);r=s['report'];glb=folder/(SID+'.glb')
        assert sha(glb)==r['glbSha256']==e['glbSha256']==sha(ART/'Review'/e['glb'][6:])
        assert e['reviewRuntimeSha256']==sha(ART/'Review/review.gd')==sha(ROOT/'tools/t086_sourcing/hq_review.gd')
        counts=geometry(glb,r)
        geometry_proof.append({'sourceKey':s['key'],'glbSha256':sha(glb),'triangles':counts,'status':'PASS_RENDER_GEOMETRY_ONLY'})
        assert e['rightsStatus']=='PERMISSION_REQUIRED'
    r=sources[2]['report'];f=r['sourceFidelity'];assert f['rows']==render
    assembly=read(ART/'Build'/SID/'assembly.json');by=collections.defaultdict(list)
    for p in assembly:by[p['sourcePartIndex']].append(p)
    assert set(by)==set(range(954)) and len(assembly)==960
    C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]];cat=read(ART/'mould-catalog-v3.json')
    lines=[l.split(maxsplit=14) for l in (ART/'Build'/SID/(SID+'.ldr')).read_text().splitlines() if l.startswith('1 ')]
    assert len(lines)==954
    for i,row in enumerate(render):
        assert f['transformedRows'][i]['basis']==row['basis'] and f['registeredRows'][i]['positionLdu']==row['positionLdu']
        assert lines[i][14]==row['mould'] and int(lines[i][1])==row['colourCode']
        near(list(map(float,lines[i][2:5])),[row['positionLdu'][j]-f['datumLdu'][j] for j in range(3)])
        assert sorted(p['mould'] for p in by[i])==sorted(cat['sourceMoulds'][row['mould'][:-4]])
        for p in by[i]:
            assert p['nativeSourceMould']==row['mould'] and p['sourceHierarchy']==row['sourceHierarchy']
            near(p['basis'],mm(mm(C,row['basis']),CI));x,y,z=row['positionLdu'];d=f['datumLdu'];near(p['position'],[(x-d[0])/20,(z-d[2])/20,(d[1]-y)/20])
            native=cat['moulds'][p['mould']]['sourceColourCode'];assert p['surfaceColourCode']==(row['colourCode'] if native==16 else native)
    for name in [SID+'.glb',SID+'.ldr','assembly.json']:assert sha(ART/'Build'/SID/name)==sha(ART/'Repeat'/SID/name),('nondeterministic',name)
    assert r['candidateStatus']=='DIAGNOSTIC_SOURCE_FIDELITY_BLOCKED' and not r['directorAccepted'] and not r['newArchitecture']
    assert not r['shippingUseAuthorized'] and not r['globalIntegrationAuthorized']
    assert r['footprintMask']==['11111111']*8 and r['productionExit']=={'width':2,'depth':2,'largestFootprint':'Tiny'}
    source_frames=read(ART/'Evidence/source-cad-renders.json');assert len(source_frames)==27
    source_index={(p['sourceKey'],p['view']):p for p in source_frames}
    for p in source_frames:
        assert sha(ART/p['path'])==p['sha256'] and sha(p['sourceBlend'])==p['sourceBlendSha256']
        assert sha(ART/'Review'/p['path'])==p['sha256']
        assert p['editableMaterialFragments']>0
    captures=read(ART/'Evidence/godot-captures.json');assert captures['renderer']=='forward_plus' and len(captures['frames'])==39
    for p in captures['frames']:
        assert Path(p['path']).is_file()
        assert p['runtimeSha256']==sha(ART/'Review/review.gd')
        if 'cameraGodot' in p:
            b=source_index[p['model'],p['view']]['cameraBlender'];near(p['cameraGodot'],[b[0],b[2],-b[1]],2e-4)
    audit=read(ART/'Evidence/godot-audit.json');assert audit['status']=='PASS' and audit['journalUnchanged'] and audit['sourceCadViews']==27
    assert not (ART/'director-hq-comparison.jsonl').exists(),'Automated task must not fabricate human review'
    result={'status':'PASS_COMPARISON_EVIDENCE_AND_PROTECTION','renderGeometry':geometry_proof,'nativeRenderableRowsPreserved':954,'unmaterializedControlsDisclosed':97,'sourceCadFrames':27,'godotFrames':39,'cameraRegistration':'EXACT_SOURCE_CAD_TO_GODOT_PARAMETERS; REFERENCES_APPROXIMATE_ONLY','protection':protected,'previousRruFilesUnchanged':len(old),'newQualifiedReplacement':False,'normalGameIntegration':False,'humanReceiptCreated':False,'shippingPermissionGranted':False}
    save(ART/'Evidence/validation.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
