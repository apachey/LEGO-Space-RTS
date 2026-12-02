"""Current four-model continuation: exact geometry, contracts and protection.

This verifies engineering evidence and isolation. It never submits a human
receipt or certifies physical manufacturing tolerances.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16'
PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
IDS={'building.mar.settlement_station','building.mar.routing_laboratory',
     'building.ast.solar_energy_array','building.rock_raiders.crystal_vault'}
read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
    sys.path.insert(0,str(ROOT/'tools/t086_production'))
    from validate import geometry
    from functional_quality import ready_for_geometry
    entries={e['stableId']:e for e in read(PROJECT/'manifest.json')}
    old={e['stableId']:e for e in read(ART/'Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json')}
    canonical={e['stableId']:e for e in read(ROOT/'Content/PrototypeEntities.json')['buildingDefinitions']}
    assert set(entries)==set(canonical) and len(entries)==31
    baseline=read(ART/'protected-start.json')
    for path,h in baseline.items():assert sha(ROOT/path)==h,('PROTECTED_FILE_CHANGED',path)
    for sid,e in entries.items():
        assert e['footprintMask']==canonical[sid]['footprintMask']
        assert e['productionExit']==canonical[sid].get('productionExit')
        assert all(sha(PROJECT/p)==h for p,h in e['reviewFilesSha256'].items())
        if sid not in IDS:
            for field in ['version','glb','glbSha256','ready','constructionClass','functionalQuality']:
                assert e.get(field)==old[sid].get(field),('UNRELATED_REVIEW_CHANGED',sid,field)
    deterministic=read(ART/'deterministic-final.json');assert deterministic['status']=='PASS'
    models=[]
    for sid in sorted(IDS):
        e=entries[sid];folder=ART/'BuildGridFinal'/sid;c=read(folder/'candidate.json')
        assert sha(folder/(sid+'.glb'))==sha(PROJECT/e['glb'][6:])==e['glbSha256']
        assert not e['directorAccepted'] and not e['globalIntegrationAuthorized']
        assert ready_for_geometry(e,e['functionalQuality']),sid
        rows=read(folder/'assembly.json');p=read(folder/'physical-audit.json')
        assert len(rows)==e['parts']
        assert not any(p[k] for k in ['belowGround','outsideFootprint','nonRigidParts','deepContacts'])
        assert p['duplicatedWholeParts']==0 and p['buildingGlbSha256']==e['glbSha256']
        assert not p['ordinaryStudGrid']['failures']
        assert all(r.get('constructionEvidence',{}).get('nativeShapeUnscaled') for r in rows)
        assert all(r['parent']=='fixed' and r['datum']==[0,0,0] for r in rows)
        assert all(deterministic['files'][sid].values())
        counts=geometry(folder/(sid+'.glb'),c)
        models.append(dict(stableId=sid,assetVersion=e['version'],glbSha256=e['glbSha256'],parts=len(rows),triangles=counts))
    fit=read(ART/'worker-fit-BuildGridFinal.json')
    assert fit['status']=='PASS' and len(fit['poses'])==14 and fit['nativeScalePreserved']
    assert fit['buildingGlbSha256']==entries['building.mar.settlement_station']['glbSha256']
    worker=read(ROOT/'Content/Presentation/Assets/unit.martians.worker_robot.asset.json')
    assert fit['acceptedWorkerGlbSha256']==worker['glbSha256']
    assert not any(p['crossings'] for p in fit['poses'])
    cat=read(ART/'mould-catalog-v3.json');cfg=read(ART/'catalog-input.json')
    for relative,d in cat['dependencies'].items():
        source=Path(cfg.get('sourceOverrides',{}).get(relative,str(Path(cfg['official'])/relative)))
        assert sha(source)==d['sha256']==cfg['expected'][relative],relative
    captures=read(ART/'ReviewGridFinal/designer-renderer-captures.json')
    assert captures['status']=='CAPTURED_NOT_DIRECTOR_ACCEPTED' and captures['renderer']=='forward_plus' and len(captures['files'])==37
    for v in captures['versions']:
        assert v['version']==entries[v['stableId']]['version']
        assert v['glbSha256']==entries[v['stableId']]['glbSha256']
    visual=read(ART/'visual-self-review.json');assert visual['status']=='PASS_INTERNAL_NOT_DIRECTOR_ACCEPTED'
    assert set(visual['imageSha256'])==set(captures['files'])
    for path,h in visual['imageSha256'].items():assert sha(path)==h,path
    assert not (ART/'director-review.jsonl').exists()
    journal=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/director-review.jsonl'
    assert journal.read_bytes()==(ROOT/'Artifacts/T086-Review-Intake-2026-10-16/director-review-original.jsonl').read_bytes()
    result=dict(status='PASS',models=models,protectedFiles=len(baseline),sourceDependencies=len(cat['dependencies']),
                acceptedWorkerPoses=14,actualRendererImages=37,newHumanAcceptances=0,canonImpact='NONE',
                normalGameIntegration=False,manufacturingToleranceCertification=False)
    (ART/'validation-final.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: four exact candidates; native geometry/LODs/contacts/Worker/source/protection;37 real renderer images. No human acceptance inferred.')


if __name__=='__main__':main()
