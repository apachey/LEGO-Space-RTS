"""Overlay three versioned engineering candidates into the one shared review.

Older model files and all receipt journals are retained. Readiness can only come
from a matching completed four-facet QA record, never from successful export.
"""
import copy
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'Artifacts/T086-Modular-Engineering-2026-10-15'
PROJECT = ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
IDS = ['building.rock_raiders.hq', 'building.rock_raiders.vehicle_service_bay', 'building.mar.settlement_station']
FACETS = ['assemblyValidity', 'architecturalCompleteness', 'functionalCredibility', 'referenceFidelity']
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
read = lambda p: json.loads(Path(p).read_text())


def save(p, data):
    Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')


def version(folder, c):
    return hashlib.sha256(json.dumps(dict(glb=c['glbSha256'], source=sha(folder/'assembly.json'),
                                        design=c['designVersion']), sort_keys=True).encode()).hexdigest()


def main():
    build = ART/(sys.argv[1] if len(sys.argv)>1 else 'BuildV1')
    entries = read(ART/'PriorLive/GodotClient/InfrastructureReview/ProductionBatch/manifest.json')
    audit = read(ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14/functional-audit.json')
    audit = copy.deepcopy(audit)
    live_qa = read(ART/'engineering-qa.json') if (ART/'engineering-qa.json').exists() else {}
    hover=ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
    shutil.copyfile(hover,PROJECT/'Diagnostics/hover-scout.glb')
    for e in entries:
        sid = e['stableId']
        if sid not in IDS: continue
        folder = build/sid
        c = read(folder/'candidate.json')
        v = version(folder, c)
        archive = ART/'Versions'/v
        archive.mkdir(parents=True, exist_ok=True)
        for name, field in [('modular_assemblies.py','assembliesSha256'),('export.py','generatorSha256'),('real_part_export.py','realPartExporterSha256')]:
            source=Path(__file__).with_name(name)
            if field in c and sha(source)==c[field] and not (archive/name).exists():shutil.copyfile(source,archive/name)
        for f in folder.iterdir():
            if f.is_file():
                dest = archive/f.name
                if dest.exists():
                    if f.name in [sid+'.glb',sid+'.ldr','assembly.json','project-surface-ink.json']:
                        assert sha(dest)==sha(f), ('IMMUTABLE_GEOMETRY_VERSION_CHANGED', dest)
                else: shutil.copyfile(f, dest)
        # Identical assembly/GLB versions can be rebuilt from a later recipe
        # revision whose other buildings changed. Keep original archived source
        # and metadata intact, and retain this build run separately.
        runs=ART/'BuildRuns';runs.mkdir(exist_ok=True)
        save(runs/(build.name+'-'+sid+'.json'),dict(candidate=c,version=v,
             buildFolder=str(folder.relative_to(ROOT)),sourceRecipeSha256=c['assembliesSha256']))
        dest = PROJECT/'Models'/(sid+'.modular-'+v[:16]+'.glb')
        if dest.exists(): assert sha(dest)==c['glbSha256']
        else: shutil.copyfile(folder/(sid+'.glb'), dest)
        previous = {k: e.get(k) for k in ['version', 'glb', 'glbSha256', 'constructionClass']}
        e.update(c)
        e.update(version=v, glb='res://Models/'+dest.name, sourceBlend=str(archive/(sid+'.blend')),
                 hasGeometry=True, alternate=None, ready=False, constructionClass='PARTIAL_ASSEMBLY',
                 batchStatus='INTERNAL_RENDER_QA', previousCandidate=previous,
                 engineeringAuthorization='Content/Presentation/t086-modular-engineering-authorization-2026-10-15.json',
                 engineeringBuildFolder=str(folder.relative_to(ROOT)),
                 qualityNote='Нова модульна конструкція · внутрішня перевірка чотирьох вимог. Не прийнято директором.')
        gate = copy.deepcopy(next(g for g in audit['assets'] if g['stableId']==sid))
        gate.update(assetVersion=v, glbSha256=c['glbSha256'], directorAccepted=False,
                    classification='PARTIAL_ASSEMBLY', geometryAcceptEnabled=False,
                    currentCandidate='MODULAR_ENGINEERING_UNDER_QA')
        gate.update({f: 'NOT_VERIFIED' for f in FACETS})
        q = live_qa.get(sid, {})
        if q.get('assetVersion')==v and q.get('glbSha256')==c['glbSha256']:
            gate.update(q)
            ready = gate.get('classification')=='COMPLETE_BUILDING' and all(gate.get(f)=='PASS' for f in FACETS)
            gate['geometryAcceptEnabled'] = ready
            e.update(ready=ready, constructionClass=gate['classification'],
                     batchStatus='NEW_COMPLETE_PENDING_REVIEW' if ready else 'PENDING_FUNCTION_PROBLEM',
                     qualityNote=q['reasonUa'])
        e['functionalQuality'] = gate
        audit['assets'] = [gate if g['stableId']==sid else g for g in audit['assets']]
        if sid.endswith('vehicle_service_bay'):
            e.update(fitEntryPosition=[-1, 0, -6.6], fitInsidePosition=[-1, .448, 0],
                     diagnosticName='Rapid Rider1195 · оригінальний масштаб',
                     accommodationNoteUa='Hover Scout:1,920×1,704; Rapid Rider:3,796×2,172. Loader Dozer: канонічний6×6 у плані; прийнятої форми ще немає. Усі одиниці світові.')
        if sid.endswith('settlement_station'):
            e.update(diagnosticUnit='res://Diagnostics/worker-robot.glb',
                     diagnosticUnitSha256=sha(PROJECT/'Diagnostics/worker-robot.glb'),
                     diagnosticName='Worker Robot7302 · оригінальний масштаб',
                     fitEntryPosition=[-1, 0, -6.6], fitInsidePosition=[-1, .448, 0])
            e['diagnosticVariants']=[
                dict(nameUa='Worker7302 · передній / задній прохід',glb='res://Diagnostics/worker-robot.glb',sha256=sha(PROJECT/'Diagnostics/worker-robot.glb')),
                dict(nameUa='Worker7302 · лівий / правий прохід',glb='res://Diagnostics/worker-robot.glb',sha256=sha(PROJECT/'Diagnostics/worker-robot.glb'),
                     yawDegrees=90,fitEntryPosition=[-6.6,0,0],fitInsidePosition=[0,.448,0])]
        e['officialReferenceLabel']='Офіційна інструкція LEGO '+e['officialReferenceSet']+' · донор; нові з’єднання авторські LEGO-сумісні'
        e.update(preferredReviewYaw=225,preferredReviewPitch=23)
        if sid.endswith('vehicle_service_bay'):
            e['diagnosticVariants']=[
                dict(nameUa='Rapid Rider1195 · прийнята модель',glb='res://Diagnostics/rapid-rider.glb',sha256=sha(PROJECT/'Diagnostics/rapid-rider.glb')),
                dict(nameUa='Hover Scout4910 · прийнята модель',glb='res://Diagnostics/hover-scout.glb',sha256=sha(hover)),
                dict(nameUa='Loader Dozer · лише габаритний контур',kind='CANON_PLAN_SOURCE_HEIGHT_ENVELOPE',planWorld=[6,6],sourceSceneHeightWorld=3.8891500133566614,
                     sourceReport='Artifacts/T084-Library-QA/library-viewer/output/4950-report.json',sourceReportSha256=sha(ROOT/'Artifacts/T084-Library-QA/library-viewer/output/4950-report.json'),
                     acceptedUnitMesh=False)]
        e['sourceAssessment']='Instruction-grounded modular LEGO engineering authorized2026-10-15; real unscaled parts and necessary custom connections. Four independent quality gates retained.'
    audit['newCompleteBuildings'] = sum(g['classification']=='COMPLETE_BUILDING' for g in audit['assets'])
    audit['policy'] += ' Explicit2026-10-15 modular-engineering authorization supersedes instruction-only joint restrictions for the three named facilities.'
    save(PROJECT/'functional-audit.json', audit)
    for e in entries:
        e['reviewFilesSha256']={n:sha(PROJECT/n) for n in ['review.gd','baseline_review.gd','project.godot','M7Post.gdshader','review.tscn','functional-audit.json']}
        e['reviewVersion']=hashlib.sha256(json.dumps(e['reviewFilesSha256'],sort_keys=True).encode()).hexdigest()
    save(PROJECT/'manifest.json', entries)
    save(ART/('staged-'+build.name+'.json'), [dict(stableId=e['stableId'], version=e['version'], glbSha256=e['glbSha256'], ready=e['ready']) for e in entries if e['stableId'] in IDS])
    print('STAGED three modular candidates; COMPLETE', audit['newCompleteBuildings'], '; existing Eagle/history preserved')


if __name__=='__main__': main()
