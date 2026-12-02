"""Bounded physical repair gates; no inferred director or full-roster acceptance."""
import collections, hashlib, importlib.util, json, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Eagle-Connection-Audit-2026-10-13'
PROJECT=ROOT/'GodotClient/InfrastructureReview/InstructionReview'
SID='building.ast.mb01_eagle_command_base'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
save=lambda p,v:Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

def main():
    e=read(PROJECT/'manifest.json')[0]
    old=read(ART/'Before/GodotClient/InfrastructureReview/InstructionReview/manifest.json')[0]
    folder=ART/'Build'/SID
    rebuild=ART/'Rebuild'/SID
    assert e['predecessorGlbSha256']==old['glbSha256'] and e['preservedAssetVersion']==old['version']
    assert sha(PROJECT/old['glb'][6:])==old['glbSha256']
    assert sha(PROJECT/e['glb'][6:])==e['glbSha256']==sha(folder/(SID+'.glb'))
    assert e['version']!=old['version'] and not e['directorAccepted'] and not e['globalIntegrationAuthorized']
    assert all(sha(PROJECT/n)==h for n,h in e['reviewFilesSha256'].items())
    assert sha(PROJECT/'baseline_review.gd')==old['reviewRuntimeSha256']
    repeat={n:sha(folder/n)==sha(rebuild/n) for n in [SID+'.glb',SID+'.ldr','assembly.json','project-surface-ink.json']}
    assert all(repeat.values()),repeat
    sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
    from validate import geometry
    counts=geometry(folder/(SID+'.glb'),e)
    canonical=next(x for x in read(ROOT/'Content/PrototypeEntities.json')['buildingDefinitions'] if x['stableId']==SID)
    assert e['footprintMask']==canonical['footprintMask'] and e['productionExit']==canonical['productionExit']
    design=next(x for x in read(ROOT/'Docs/Development/M85InfrastructureDesign/registry.json')['assets'] if x['identity']['stableId']==SID)
    assert e['eventBindings']==design['eventBindings'] and e['designVersion']==design['designVersion']
    rows=read(folder/'assembly.json');before=read(Path(old['sourceBlend']).parent/'assembly.json')
    assert len(rows)==e['parts']
    trace=e['connectionRepair']
    # Every retained instructed gantry piece must preserve its actual transform.
    retained={p['semantic']:p for p in rows if p['semantic'].startswith('7690_verified')}
    removed=set(trace['removedProxyHousingParts'])
    for p in before:
        if p['semantic'].startswith('7690_verified') and p['semantic'] not in removed:
            assert retained[p['semantic']]==p,p['semantic']
    for p in rows:
        assert p['datum']==[0,0,0]
        assert p['parent']=='fixed' or p['parent'] in e['mechanisms']
    # Native plate/tile/round-plate positions are TOP datums, not bottom heights.
    # AABB/minZ alone misses a tile hidden entirely inside its support plate.
    lane=[p for p in rows if p['semantic']=='GroundWorkerLane']
    tiles=[p for p in rows if p['semantic']=='SmoothLaneSurface']
    assert len(lane)==3 and len(tiles)==9
    for p in lane:assert p['position'][2]==.4
    for p in tiles:assert p['position'][2]==.8,'Tile solid body buried in support plate'
    lamps=[p for p in rows if p['semantic']=='SeparateOperationsLamp']
    foundations=[p for p in rows if p['semantic']=='OperationsLampFoundation']
    assert len(lamps)==len(foundations)==2
    for p in lamps:assert p['position'][2]==2.0,'Round lamp plate buried in brick'
    for p in foundations:assert p['mould']=='3022' and p['position'][2]==.4
    assert len([p for p in before if p['semantic']=='SmoothLaneSurface' and p['position'][2]==.4])==9
    assert len([p for p in before if p['semantic']=='SeparateOperationsLamp' and p['position'][2]==1.6])==2
    identities=[json.dumps({k:p[k] for k in ('mould','position','rotation','datum','parent')},sort_keys=True)+str(p.get('basis')) for p in rows]
    assert len(identities)==len(set(identities)),'Duplicated complete part'
    contacts=read(ART/'repair-preflight-contacts.json')
    assert contacts['parts']==len(rows)
    source=lambda s:s.startswith('7690_verified')
    hose=lambda s:s in trace['routesStuds']
    pump=lambda s:s=='PumpRegisteredBase' or s.startswith('FactoryPump_')
    before_contacts=read(ART/'eagle-before-contacts.json')
    reproduced=sum((pump(p['sa']) and source(p['sb'])) or (pump(p['sb']) and source(p['sa'])) for p in before_contacts['pairs'])
    assert reproduced>0,'Director-reported pump penetration was not reproduced'
    assert e['mechanicalScenario']['kind']=='static-instruction-repair'
    assert e['mechanisms']['Pivot_CommandArray']['mode']=='static'
    classified=collections.Counter()
    remaining=[]
    for p in contacts['pairs']:
        a,b=p['sa'],p['sb']
        if source(a) and source(b):
            classified['PREEXISTING_SOURCE_CONTACT_DIAGNOSTIC']+=1
            continue
        assert not ((pump(a) and source(b)) or (pump(b) and source(a))),p
        assert not ((hose(a) and source(b)) or (hose(b) and source(a))),p
        assert not (hose(a) and hose(b) and a!=b),p
        if hose(a) and a==b:
            assert abs(p['a']-p['b'])<=6,('Remote hose self intersection',p)
            classified['NEAR_FLEX_SECTION_FOLD_CONTACT_DIAGNOSTIC']+=1
        elif 'Joiner' in a+b and (hose(a) or hose(b)):
            classified['HOSE_END_COLLAR_CONTACT_DIAGNOSTIC']+=1
        elif source(a) and b=='ScannerPedestal':
            assert p['ma']=='41539' and min(p['overlapStuds'])<.201,p
            classified['STUD_CLUTCH_SEATING']+=1
        elif 'Joiner' in a+b and source(a):
            assert p['ma'] in ['3032','6636'] and min(p['overlapStuds'])<.201,p
            classified['STUD_CLUTCH_SEATING']+=1
        elif pump(a) and pump(b):
            classified['FACTORY_PUMP_INTERNAL_ASSEMBLY']+=1
        elif (a,b)==('GroundWorkerLane','SmoothLaneSurface'):
            assert min(p['overlapStuds'])<.201,p
            classified['STUD_CLUTCH_SEATING']+=1
        elif (a,b) in {('LaneLightFoot','SeparateOperationsLamp'),
                       ('LaneLightFoot','OperationsLampFoundation'),
                       ('ScannerPedestal','ScannerBearing'),
                       ('ScannerBearing','CommandDish'),
                       ('GroundTubeTerminalFoundation','Instruction30585GroundJoiner')}:
            assert min(p['overlapStuds'])<.201,p
            classified['STUD_CLUTCH_SEATING']+=1
        else:
            # Tiles, plate undersides and lamp/dish studs: retained explicit
            # diagnostics, not a blanket proof of all LEGO legality.
            remaining.append(p)
    for p in contacts['partBounds']:
        assert p['low'][2]>=-.001,(p['semantic'],'below ground')
        for k in (0,1):assert p['low'][k]>=-25.001 and p['high'][k]<=25.001,(p['semantic'],'outside mask')
        # Canonical exit is outside y25. Low receiving machinery also stays
        # outside the central 3-cell deployment approach from y18 onward.
        if 'GroundJoiner' in p['semantic'] or p['semantic']=='GroundTubeTerminalFoundation':
            assert p['high'][0]<-9.375 or p['low'][0]>9.375,p
    scaffold=ART/'AcceptedProtection';scaffold.mkdir(exist_ok=True)
    # The required --targeted assets profile executed pinned .NET restore.
    # These three ignored NuGet metadata files contain restore path/cache data,
    # not SimCore source or accepted outputs. Retain their before/after hashes
    # explicitly; do not pretend the old all-file snapshot still matches.
    restore_metadata={'SimCore/obj/LegoSpaceRTS.SimCore.csproj.nuget.dgspec.json',
                      'SimCore/obj/project.nuget.cache','SimCore/obj/project.assets.json'}
    legacy=read(ROOT/'Artifacts/T086-Instruction-Based-2026-10-13/protected-start.json')
    save(scaffold/'protected-start.json',{p:h for p,h in legacy.items() if p not in restore_metadata})
    spec=importlib.util.spec_from_file_location('accepted',ROOT/'tools/Validation/validate_t086_current_protection.py')
    accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted);accepted.ART=scaffold;accepted.main()
    changes={}
    exceptions={'GodotClient/InfrastructureReview/InstructionReview/manifest.json','GodotClient/InfrastructureReview/InstructionReview/review.gd'} | restore_metadata
    for name,h in read(ART/'protected-start.json').items():
        now=sha(ROOT/name)
        if now!=h:
            assert name in exceptions,('Protected state changed',name)
            reason='Pinned .NET restore metadata regenerated by required existing --targeted assets profile; no source/dependency version change' if name in restore_metadata else 'Director-reported pump/illegal geometry correction; historical version archived'
            changes[name]={'before':h,'after':now,'authorization':reason}
    save(ART/'protected-validation.json',dict(status='PASS',baselineFiles=1283,authorizedActiveReviewChanges=changes,protectedRemainderUnchanged=True))
    renders=read(ART/'renderer-captures.json')
    assert renders['count']==8 and renders['renderer']=='forward_plus'
    assert renders['versions'][0]['glbSha256']==e['glbSha256']
    audit=read(ART/'godot-audit.json');assert audit['status']=='PASS',audit
    assert audit['glbSha256']==e['glbSha256'] and audit['assetVersion']==e['version'] and audit['reviewVersion']==e['reviewVersion']
    assert audit['staticPresentationVerified']
    result=dict(status='PASS_BOUNDED_REPAIR_GATES',parts=len(rows),retainedGantryParts=len(retained),removedSolidProxyHousingParts=len(removed),nativeJoiners=4,
                beforePumpFrameContactPairs=reproduced,pumpFrameTriangleContacts=0,hoseFrameTriangleContacts=0,crossRouteTriangleContacts=0,
                classifiedContacts=dict(classified),otherStudContacts=remaining,triangles=counts,deterministic=repeat,
                assetVersion=e['version'],reviewVersion=e['reviewVersion'],glbSha256=e['glbSha256'],godotAudit=audit['status'],godotRenderedViews=8,
                sourceFidelity='ADAPTED, not exact inventory/assembly certification',
                limitations=['Existing CAD gantry contacts are retained diagnostics, not all certified physical joints.','Corrugated hose segment folds and end-collar contacts need physical mesh/fit assessment; centreline routes are adapted, not certified exact uncut 23221 lengths.'],
                other28Rebuilt=0,directorAccepted=False,normalGameIntegration=False)
    save(ART/'connection-validation.json',result)
    print('EAGLE CONNECTION REPAIR PASS',len(rows),repeat)

if __name__=='__main__':main()
