"""Bounded geometry/runtime integrity and honest quarantine; not production acceptance."""
import copy,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14';PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    protected=read(ART/'protected-start.json');changed=[]
    for p,h in protected.items():
        if p=='Docs/Development/M85InfrastructureDesign/instruction-sources.json':continue
        if sha(ROOT/p)!=h:changed.append(p)
    assert not changed,changed
    # Only live assessment metadata changed; historical source/role/authority facts remain exact.
    old=read(ART/'Before/Docs/Development/M85InfrastructureDesign/instruction-sources.json');new=read(ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json')
    new.pop('functionalArchitectureAssessment',None)
    root_prior=new.pop('priorProductionAssessment2026_10_14');assert root_prior==old['productionAssessment'];new['productionAssessment']=root_prior
    for a,b in zip(old['assets'],new['assets']):
        b.pop('functionalAssessment',None);prior=b.pop('priorProductionAssessment2026_10_14',None)
        if prior is not None:
            assert prior==a.get('productionAssessment',{});b['productionAssessment']=prior
    assert old==new,'Historical construction source or canonical role changed'
    entries=read(PROJECT/'manifest.json');canon={x['stableId']:x for x in read(ROOT/'Content/PrototypeEntities.json')['buildingDefinitions']}
    assert len(entries)==31 and {e['stableId'] for e in entries}==set(canon)
    assert {e['stableId'] for e in entries if e['ready']}=={'building.ast.mb01_eagle_command_base'}
    previous={e['stableId']:e for e in read(ART/'Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json')}
    for e in entries:
        assert not e['directorAccepted'] and not e['globalIntegrationAuthorized']
        assert e['footprintMask']==canon[e['stableId']]['footprintMask'] and e['productionExit']==canon[e['stableId']].get('productionExit')
        if previous[e['stableId']]['hasGeometry']:
            assert e['version']==previous[e['stableId']]['version'] and e['glbSha256']==previous[e['stableId']]['glbSha256']
        for p,h in e['reviewFilesSha256'].items():assert sha(PROJECT/p)==h
        for p,h in e['referenceSha256'].items():assert sha(PROJECT/p[6:])==h
        if e['hasGeometry']:assert sha(PROJECT/e['glb'][6:])==e['glbSha256']
        else:assert not e['ready'] and not e['glb']
        if e.get('diagnosticUnit'):assert sha(PROJECT/e['diagnosticUnit'][6:])==e['diagnosticUnitSha256']
    a=read(ART/'functional-audit.json');assert a['newCompleteBuildings']==0 and a['directorAcceptedInfrastructure']==1
    assert len(a['assets'])==31 and all(x['sourceConstructionGap'] and x['necessarySpaceOrMachinery'] for x in a['assets'])
    link=next(e for e in entries if e['stableId'].endswith('aero_tube_link'));sid=link['stableId'];folder=ART/'Build'/sid;repeat=ART/'Rebuild'/sid
    deterministic={n:sha(folder/n)==sha(repeat/n) for n in [sid+'.glb',sid+'.ldr','assembly.json','project-surface-ink.json']};assert all(deterministic.values())
    rows=read(folder/'assembly.json');assert len(rows)==link['parts']==11
    assert sum(p['mould']=='23221' for p in rows)==1 and sum(p['mould']=='30585a' for p in rows)==2
    assert all(p['instruction']['sourceKey']=='7317' and p['instruction']['nativeShapeUnscaled'] for p in rows)
    assert all(p['role']!='Lamp' and p['parent']=='fixed' for p in rows)
    physical=read(folder/'physical-audit.json');assert not physical['belowGround'] and not physical['duplicatedWholeParts']
    assert physical['surfacePairs']==10 and len([p for p in physical['pairs'] if p['a']==0])==2
    # Both terminal stacks are native stud clutches; pipe/cuff contacts stay explicitly diagnostic.
    assert all(abs(p['overlapStuds'][2]-.2)<.001 for p in physical['pairs'] if p['a']!=0)
    assert abs(physical['tube']['tubeBoreAxisStuds'][2]-physical['tube']['joinerBoreAxisStuds'][2])<1e-6
    sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'));from validate import geometry
    lods=geometry(folder/(sid+'.glb'),link,True)
    sources=read(ART/'Sources/construction-inputs.json')
    for key in ['7317','7316','7691','4970']:
        s=sources[key];assert sha(s['originalLxf'])==s['originalLxfSha256']
        for f,h in [('convertedMpd','convertedMpdSha256'),('provenance','provenanceSha256'),('resolvedWorldRows','resolvedRowsSha256')]:assert sha(ROOT/s[f])==s[h]
    for p,h in sources['canonicalClosure']['filesSha256'].items():assert sha(ROOT/sources['canonicalClosure']['path']/p)==h
    assert sha(ART/'mould-catalog-v3.json')==sha(ART/'offline-rebuilt-catalog.json')
    q=read(ART/'link-visual-qa.json');assert not q['allFourFacetsPassed'] and q['functionalCredibility']=='FAIL' and q['glbSha256']==link['glbSha256']
    assert q['acceptedWorkerRobot']['heightWorld']>q['pipeMaximumOuterWidthWorld']
    access=read(ART/'service-bay-access.json');assert access['rapidRiderActualWidthWorld']>access['actualSupportGapWorld']
    capture=read(ART/'renderer-captures.json');assert capture['renderer']=='forward_plus' and capture['count']==48
    assert all(Path(p).exists() for p in capture['files'])
    functional=read(ART/'functional-renderer-captures.json');assert functional['renderer']=='forward_plus' and len(functional['files'])==18
    runtime=read(ART/'godot-audit.json');assert runtime['status']=='PASS' and runtime['actualGeometries']==6 and runtime['humanJournalUnchanged']
    assert not (ART/'director-review.jsonl').exists(),'Automated human receipt'
    result=dict(status='PASS_BOUNDED_QA_AND_QUARANTINE',canonicalArchitecturalAudit=31,newCompleteCanonicalBuildings=0,
        wholeNewLegoConnections=1,actualGeometries=6,deterministic=deterministic,lods=lods,normals='PASS',buriedParts=0,duplicatedWholeParts=0,
        functionalFailures={'HQ':'Missing Crew/receiver facilities','ServiceBay':'Vehicle ingress/ramp/tools','Settlement':'No occupied settlement volume/access/junction','TubeLink':'Accepted7302 cannot fit'},
        protectedTaskFiles=len(protected),acceptedProtection=read(ART/'AcceptedProtection/current-protected-validation.json'),
        notRun=['Full/milestone','Mixed-battle performance budgets','New moving mechanism cycles: all candidates static','NewmacOS app export','Normalgame integration'],
        limitations=['Surface contacts are source-specific diagnostics, not manufacturing legality certificate','25 unavailable identities received role/source architectural audit, not geometry validation','Legacy68 below-ground parts not repaired'])
    (ART/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
