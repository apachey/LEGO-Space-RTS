"""Validate truthful partial delivery and isolation; never certifies missing work."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Production-2026-10-14'
PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
save=lambda p,v:Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')


def main():
    changed=[]
    for p,h in read(ART/'protected-start.json').items():
        if sha(ROOT/p)!=h:changed.append(p)
    assert not changed,('Protected pre-existing files changed',changed)
    legacy=ROOT/'Artifacts/T086-Eagle-Connection-Audit-2026-10-13/AcceptedProtection/protected-start.json'
    scaffold=ART/'AcceptedProtection';scaffold.mkdir(exist_ok=True)
    save(scaffold/'protected-start.json',read(legacy))
    spec=importlib.util.spec_from_file_location('accepted_protection',ROOT/'tools/Validation/validate_t086_current_protection.py')
    protection=importlib.util.module_from_spec(spec);spec.loader.exec_module(protection)
    protection.ART=scaffold;protection.main()
    sources=read(ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json')
    assert len(sources['assets'])==31
    pdfs=0
    for source in sources['sources'].values():
        assert sha(ROOT/source['localPdf'])==source['sha256']
        url=urlparse(source['url'])
        assert source['officialInstructions'] and url.scheme=='https'
        assert url.hostname=='lego.com' or url.hostname.endswith('.lego.com')
        pdfs+=1
    entries=read(PROJECT/'manifest.json')
    canon={e['stableId']:e for e in read(ROOT/'Content/PrototypeEntities.json')['buildingDefinitions']}
    assert len(entries)==len(canon)==31
    assert {e['stableId'] for e in entries}==set(canon)
    sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
    from validate import geometry
    models=[]
    for e in entries:
        sid=e['stableId'];assert e['footprintMask']==canon[sid]['footprintMask']
        assert e['productionExit']==canon[sid].get('productionExit')
        assert not e['globalIntegrationAuthorized'] and not e['directorAccepted']
        assert all(sha(PROJECT/n)==h for n,h in e['reviewFilesSha256'].items())
        assert all(sha(PROJECT/p[6:])==h for p,h in e['referenceSha256'].items())
        if not e['hasGeometry']:
            assert not e['ready'] and not e['glb']
            continue
        assert sha(PROJECT/e['glb'][6:])==e['glbSha256']
        if sid.endswith('mb01_eagle_command_base'):
            old=read(ROOT/'GodotClient/InfrastructureReview/InstructionReview/manifest.json')[0]
            assert e['version']==old['version'] and e['glbSha256']==old['glbSha256']
            assert e['batchStatus']=='DIRECTOR_CHAT_APPROVED_PILOT'
            continue
        assert not e['ready'],'Incomplete candidate acquired ACCEPT'
        if e['productionExit']:
            ex=e['productionExit'];w=len(e['footprintMask'][0]);h=len(e['footprintMask'])
            x=((w-ex['width'])//2+ex['width']/2-w/2)*2/.32
            assert e['sockets']['Socket_ProductionExit']==[x,h/.32,0]
        folder=ART/('BuildSourceVariant' if sid.endswith('pressure_generator') else 'Build')/sid
        rows=read(folder/'assembly.json')
        assert len(rows)==e['parts']
        for p in rows:
            assert p['instruction']['sourceKey']=='7317'
            assert p['instruction']['pdfPage'] in e['constructionPdfPages']
            assert p['datum']==[0,0,0] and p['parent']=='fixed'
            assert not p['mould'] in ['ls01','4185a','57702']
        audit=read(folder/'physical-audit.json')
        assert not audit['belowGround'] and audit['duplicatedWholeParts']==0
        assert all(p['low'][0]>=-len(e['footprintMask'][0])/.32-.001 and
                   p['high'][0]<=len(e['footprintMask'][0])/.32+.001 and
                   p['low'][1]>=-len(e['footprintMask'])/.32-.001 and
                   p['high'][1]<=len(e['footprintMask'])/.32+.001 for p in audit['partBounds'])
        counts=geometry(PROJECT/e['glb'][6:],e)
        repeat=ART/('RebuildSourceVariant' if sid.endswith('pressure_generator') else 'Rebuild')/sid
        equal={n:sha(folder/n)==sha(repeat/n) for n in [sid+'.glb',sid+'.ldr','assembly.json','project-surface-ink.json']}
        assert all(equal.values()),equal
        models.append(dict(stableId=sid,glbSha256=e['glbSha256'],assetVersion=e['version'],
                           parts=len(rows),triangles=counts,deterministic=equal,
                           physicalStatus='BLOCKED_OR_INCOMPLETE_NOT_CERTIFIED',reviewReady=False))
    chat=read(ROOT/'Content/Presentation/t086-director-chat-approval-2026-10-14.json')
    assert chat['source']['quote']=='все виправлено'
    assert len(chat['boundPilotApprovals'])==1 and len(chat['unresolvedPilotBindings'])==0
    assert chat['directorClarification']['quote']=='все виправлено стосувалось тільки бази астронавтів'
    excluded={x['stableId'] for x in chat['excludedPilotApprovals']}
    assert excluded=={'building.rock_raiders.ore_processing_plant','building.ali.resonance_core'}
    assert not chat['directorClarification']['orePlantAndResonanceCoreApproved']
    for e in entries:
        if e['stableId'] in excluded:
            assert e['batchStatus']=='SOURCE_BLOCKED' and not e['ready'] and not e['hasGeometry']
    assert chat['newCandidatesDirectorAccepted']==chat['godotAcceptReceiptsCreated']==0
    assert not (ART/'director-review.jsonl').exists(),'Human journal created during automation'
    gd=read(ART/'godot-audit.json');assert gd['status']=='PASS' and gd['humanJournalUnchanged']
    renders=read(ART/'renderer-captures.json');assert renders['count']==24 and renders['renderer']=='forward_plus'
    for e in renders['versions']:
        current=next(x for x in entries if x['stableId']==e['stableId'])
        assert current['version']==e['version'] and current['glbSha256']==e['glbSha256']
    result=dict(status='PASS_ISOLATION_TRACEABILITY_EXPORT_RUNTIME',protectedFiles=len(read(ART/'protected-start.json')),
                officialPdfHashes=pdfs,identities=31,boundChatPilotApprovals=1,unresolvedPilotApprovalVersions=0,explicitlyUnapprovedFormerPilots=2,
                newCompleteModels=0,newInternalSubassemblies=2,models=models,
                physicalLegality='NOT_FULLY_PASSED',sourceToTargetCompletion='NOT_FULLY_PASSED',
                normalGameIntegration=False,newGodotAcceptReceipts=0,fullMilestoneVerification='NOT_RUN')
    save(ART/'validation.json',result);print(json.dumps(result))


if __name__=='__main__':
    main()
