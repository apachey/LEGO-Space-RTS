"""Versioned four-object overlay; all accepted geometry and raw history retained."""
import copy
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16'
PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
IDS=['building.mar.settlement_station','building.mar.routing_laboratory','building.ast.solar_energy_array','building.rock_raiders.crystal_vault']
FIELDS=['assemblyValidity','architecturalCompleteness','functionalCredibility','referenceFidelity']
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())


def save(p,d):
    Path(p).parent.mkdir(parents=True,exist_ok=True)
    Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')


def main():
    build=ART/(sys.argv[1] if len(sys.argv)>1 else 'BuildV1')
    before=ART/'Before/GodotClient/InfrastructureReview/ProductionBatch'
    entries=read(before/'manifest.json');audit=read(before/'functional-audit.json')
    qa=read(ART/'engineering-qa.json') if (ART/'engineering-qa.json').exists() else {}
    for e in entries:
        sid=e['stableId']
        if sid not in IDS:continue
        folder=build/sid;c=read(folder/'candidate.json')
        version=hashlib.sha256(json.dumps(dict(glb=c['glbSha256'],source=sha(folder/'assembly.json'),design=c['designVersion']),sort_keys=True).encode()).hexdigest()
        archive=ART/'Versions'/version;archive.mkdir(parents=True,exist_ok=True)
        for name,key in [('designer_assemblies.py','assembliesSha256'),('export.py','generatorSha256'),('real_part_export.py','realPartExporterSha256')]:
            src=Path(__file__).with_name(name)
            if sha(src)==c[key] and not (archive/name).exists():shutil.copy2(src,archive/name)
        for src in folder.iterdir():
            if not src.is_file():continue
            dest=archive/src.name
            if dest.exists():
                if src.name in [sid+'.glb',sid+'.ldr','assembly.json','project-surface-ink.json']:assert sha(dest)==sha(src)
            else:shutil.copy2(src,dest)
        target=PROJECT/'Models'/(sid+'.designer-'+version[:16]+'.glb')
        if target.exists():assert sha(target)==c['glbSha256']
        else:shutil.copy2(folder/(sid+'.glb'),target)
        old={k:e.get(k) for k in ['version','glb','glbSha256','constructionClass']}
        e.update(c)
        e.update(version=version,glb='res://Models/'+target.name,sourceBlend=str(archive/(sid+'.blend')),
            hasGeometry=True,alternate=None,ready=False,constructionClass='PARTIAL_ASSEMBLY',batchStatus='INTERNAL_RENDER_QA',
            previousCandidate=old,designContinuationCandidate=True,engineeringBuildFolder=str(folder.relative_to(ROOT)),
            engineeringAuthorization='Content/Presentation/t086-designer-authorization-2026-10-16.json',
            qualityNote='Нова авторська LEGO-конструкція · внутрішня перевірка. Вашого прийняття ще немає.',
            sourceAssessment='Director-delegated genuine-part LEGO design; instructed modules and custom connections distinguished per part.',
            preferredReviewYaw=225,preferredReviewPitch=27)
        g=copy.deepcopy(next(g for g in audit['assets'] if g['stableId']==sid))
        g.update(assetVersion=version,glbSha256=c['glbSha256'],directorAccepted=False,
            classification='PARTIAL_ASSEMBLY',geometryAcceptEnabled=False,currentCandidate='DESIGNER_CONTINUATION_UNDER_QA')
        g.update({f:'NOT_VERIFIED' for f in FIELDS})
        q=qa.get(sid,{})
        if q.get('assetVersion')==version and q.get('glbSha256')==c['glbSha256']:
            g.update(q)
            ready=g.get('classification')=='COMPLETE_BUILDING' and all(g.get(f)=='PASS' for f in FIELDS)
            g['geometryAcceptEnabled']=ready
            e.update(ready=ready,constructionClass=g['classification'],batchStatus='NEW_COMPLETE_PENDING_REVIEW' if ready else 'PENDING_FUNCTION_PROBLEM',qualityNote=q['reasonUa'])
        e['functionalQuality']=g
        audit['assets']=[g if x['stableId']==sid else x for x in audit['assets']]
        if sid.endswith('settlement_station'):
            e.update(fitEntryPosition=[-1,0,-6.6],fitInsidePosition=[-1,.448,0],
                diagnosticVariants=[
                    dict(nameUa='Worker7302 · передній / задній прохід',glb='res://Diagnostics/worker-robot.glb',sha256=sha(PROJECT/'Diagnostics/worker-robot.glb')),
                    dict(nameUa='Worker7302 · лівий / правий прохід',glb='res://Diagnostics/worker-robot.glb',sha256=sha(PROJECT/'Diagnostics/worker-robot.glb'),yawDegrees=90,fitEntryPosition=[-6.6,0,0],fitInsidePosition=[0,.448,0])])
        e['officialReferenceLabel']='Офіційна інструкція LEGO '+e['officialReferenceSet']+' · донор; поточна споруда — модульна авторська адаптація'
    audit['newCompleteBuildings']=sum(g['classification']=='COMPLETE_BUILDING' for g in audit['assets'])
    audit['designerContinuation']='Explicit2026-10-16 director delegates independent appearance/layout judgement for recognizable buildable facilities; no human ACCEPT inferred.'
    save(PROJECT/'functional-audit.json',audit)
    for e in entries:
        e['reviewFilesSha256']={name:sha(PROJECT/name) for name in ['review.gd','baseline_review.gd','project.godot','M7Post.gdshader','review.tscn','functional-audit.json']}
        e['reviewVersion']=hashlib.sha256(json.dumps(e['reviewFilesSha256'],sort_keys=True).encode()).hexdigest()
    save(PROJECT/'manifest.json',entries)
    save(ART/('staged-'+build.name+'.json'),[{k:e[k] for k in ['stableId','version','glbSha256','ready']} for e in entries if e['stableId'] in IDS])
    print('STAGED',build.name,'FOUR candidates; READY',sum(e['ready'] for e in entries if e['stableId'] in IDS))


if __name__=='__main__':main()
