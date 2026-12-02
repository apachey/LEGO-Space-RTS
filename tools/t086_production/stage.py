"""One review for the entire canonical roster, with explicit unavailable states."""
import copy
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'Artifacts/T086-Production-2026-10-14'
PROJECT = ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
OLD = ROOT/'GodotClient/InfrastructureReview/InstructionReview'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
read = lambda p: json.loads(Path(p).read_text())
save = lambda p,v: Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')


def main():
    from functional_quality import ready_for_geometry
    functional_path=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14/functional-audit.json'
    functional={x['stableId']:x for x in read(functional_path)['assets']} if functional_path.exists() else {}
    PROJECT.mkdir(exist_ok=True)
    if functional_path.exists():shutil.copyfile(functional_path,PROJECT/'functional-audit.json')
    (PROJECT/'Diagnostics').mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.rapid_rider/unit.rock_raiders.rapid_rider.glb',PROJECT/'Diagnostics/rapid-rider.glb')
    shutil.copyfile(ROOT/'GodotClient/Assets/M85/unit.martians.worker_robot/unit.martians.worker_robot.glb',PROJECT/'Diagnostics/worker-robot.glb')
    for folder in ['Models','References']:
        (PROJECT/folder).mkdir(exist_ok=True)
    for name in ['M7Post.gdshader','review.tscn']:
        shutil.copyfile(OLD/name,PROJECT/name)
    shutil.copyfile(OLD/'baseline_review.gd',PROJECT/'baseline_review.gd')
    project=(OLD/'project.godot').read_text().replace('Три перебудовані LEGO-будівлі','Інструкційна інфраструктура T086')
    (PROJECT/'project.godot').write_text(project)
    original={e['stableId']:e for e in read(ROOT/'GodotClient/InfrastructureReview/manifest.json')}
    pilots={e['stableId']:e for e in read(ROOT/'GodotClient/InfrastructureReview/Examples/manifest.json')}
    eagle=read(OLD/'manifest.json')[0]
    sources=read(ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json')
    bysource={e['canonicalObjectId']:e for e in sources['assets']}
    wave_root=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14'
    wave_file=wave_root/'wave-candidates.json'
    wave={x['stableId']:x for x in read(wave_file)['candidates']} if wave_file.exists() else {}
    entries=[]
    for d in read(ROOT/'Docs/Development/M85InfrastructureDesign/registry.json')['assets']:
        sid=d['identity']['stableId']
        folder=ART/('BuildSourceVariant' if sid.endswith('pressure_generator') else 'Build')/sid
        functional_folder=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14/Build'/sid
        if (functional_folder/'candidate.json').exists():folder=functional_folder
        if sid==eagle['stableId']:
            e=copy.deepcopy(eagle)
            shutil.copyfile(OLD/e['glb'][6:],PROJECT/e['glb'][6:])
            e.update(ready=True,hasGeometry=True,batchStatus='DIRECTOR_CHAT_APPROVED_PILOT',
                     qualityNote='Точна Eagle connection-v2 схвалена словами «все виправлено». Це запис із чату; Godot ACCEPT не вигадано.',
                     animationApplicability='STATIC_PRESERVED_PILOT')
        elif sid in wave and wave[sid].get('folder'):
            current=wave[sid];folder=wave_root/current['folder']
            e=read(folder/'candidate.json');name=sid+'.source-first-v1.glb'
            shutil.copyfile(folder/(sid+'.glb'),PROJECT/'Models'/name)
            e.update(glb='res://Models/'+name,hasGeometry=True,ready=current['ready'],alternate=None,
                     batchStatus='NEW_COMPLETE_PENDING_REVIEW' if current['ready'] else 'INTERNAL_RENDER_QA',
                     qualityNote=current.get('qualityNoteUa','Новий цілий інструкційний кандидат4990 · внутрішня перевірка джерел, конструкції та Godot. Не прийнято директором.'),
                     waveBuildFolder=str(folder.relative_to(ROOT)))
            e['version']=hashlib.sha256(json.dumps(dict(glb=e['glbSha256'],source=sha(folder/'assembly.json'),design=e['designVersion']),sort_keys=True).encode()).hexdigest()
            e['mechanicalScenario']=dict(kind='static-instruction-reconstruction',idle='Documented stationary facility.',work=e['mechanismDescription'],disabled='Fixed structure.')
        elif (folder/'candidate.json').exists():
            e=read(folder/'candidate.json')
            name=sid+'.instructions-v1.glb'
            shutil.copyfile(folder/(sid+'.glb'),PROJECT/'Models'/name)
            e.update(glb='res://Models/'+name,hasGeometry=True,ready=False,alternate=None,
                     batchStatus='SOURCE_DATUM_BLOCKED' if sid.endswith('pressure_generator') else 'INCOMPLETE_SUBASSEMBLY',
                     qualityNote='Помпа7317: заводські LEGO-деталі. Контакт сильфона з приймачем та внутрішня посадка ще не сертифіковані. ACCEPT недоступний.' if sid.endswith('pressure_generator') else 'Лише верхня платформа7317: нижній багатоканальний приймач не підтверджений джерелом. ACCEPT недоступний.')
            if folder==functional_folder:
                e['batchStatus']='INTERNAL_RENDER_QA';e['qualityNote']='Цілий інструкційний Aero Tube Link · перевірка з’єднань, функції та Godot. Не прийнято директором.'
            e['version']=hashlib.sha256(json.dumps(dict(glb=e['glbSha256'],source=sha(folder/'assembly.json'),design=e['designVersion']),sort_keys=True).encode()).hexdigest()
            archive=(ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14' if folder==functional_folder else ART)/'Versions'/e['version'];archive.mkdir(parents=True,exist_ok=True)
            for filename in [sid+'.blend',sid+'.glb',sid+'.ldr','assembly.json','candidate.json','project-surface-ink.json','LDRAW_ATTRIBUTION.md']:
                if not (folder/filename).exists():continue
                target=archive/filename
                if target.exists():assert sha(target)==sha(folder/filename)
                else:shutil.copyfile(folder/filename,target)
            e['sourceBlend']=str(archive/(sid+'.blend'))
        else:
            # Old experimental GLBs are intentionally not staged as production.
            e=copy.deepcopy(original[sid])
            e.update(hasGeometry=False,glb='',glbSha256='',ready=False,alternate=None,
                     mechanisms={},sockets={},notes=[],batchStatus='SOURCE_BLOCKED' if bysource[sid]['constructionReadiness']=='PARTIAL_INSTRUCTIONS_AVAILABLE' else 'INCOMPLETE_RECONSTRUCTION',
                     qualityNote=bysource[sid]['specificLimitation'],animationApplicability='UNFINISHED_NOT_REVIEWABLE')
            if e['batchStatus']=='SOURCE_BLOCKED':
                e['qualityNote']=bysource[sid].get('productionAssessment',{}).get('reasonUa',e['qualityNote'])
            else:
                e['qualityNote']='Інструкції до вибраних модулів є; завершеної реконструкції ще немає. ACCEPT недоступний. Це не твердження про відсутність джерела.'
            if sid in pilots:
                e['batchStatus']='SOURCE_BLOCKED'
                e['qualityNote']='Директор уточнив: схвалення стосується лише Base. Цей пілот не прийнято. '+bysource[sid]['productionAssessment']['reasonUa']+' Історію збережено: '+pilots[sid]['version'][:16]
            e['version']=hashlib.sha256(json.dumps(dict(id=sid,design=e['designVersion'],status=e['batchStatus'],reason=e['qualityNote']),sort_keys=True).encode()).hexdigest()
        if sid in wave and not wave[sid].get('folder'):
            e['qualityNote']='Перевірено в source-first хвилі; не завершено. '+wave[sid]['reasonUa']
        e['reference']='res://References/'+sid+'.png'
        shutil.copyfile(ROOT/'GodotClient/InfrastructureReview/References'/(sid+'.png'),PROJECT/e['reference'][6:])
        if sid==eagle['stableId']:
            page=OLD/'References/official-7690-instruction-details.png'
            e['officialReferenceSet']='7690'
        else:
            selected=bysource[sid]['selectedInstructions'][0]
            source=sources['sources'][selected['sourceKey']]
            first=67 if sid.endswith('pressure_generator') else 44 if sid.endswith('settlement_station') else selected['pdfPages'][0]
            page=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13/InstructionPages'/selected['sourceKey']/f'page-{first:02}.png'
            if sid.endswith('pressure_generator'):
                page=ART/'InstructionPages/7317-67.png'
            elif sid.endswith('settlement_station'):
                page=ART/'InstructionPages/7317-repaired-44.png'
            elif sid.endswith('aero_tube_link') and folder==functional_folder:
                page=ART/'InstructionPages/7317-66.png'
            e['officialReferenceSet']=source['setNumber']
        if sid in wave and wave[sid].get('folder'):
            page=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13/InstructionPages/4990'/('page-18.png' if sid.endswith('.hq') else 'page-29.png')
        if page.exists():
            name=sid+'.instruction.png';shutil.copyfile(page,PROJECT/'References'/name)
            e['officialReference']='res://References/'+name
        else:
            e['officialReference']=e['reference']
        e['officialReferenceRotateClockwise']=False
        e['instructionSourceUrl']='https://www.lego.com/en-us/service/building-instructions/'+e['officialReferenceSet']
        e['instructionPdfUrls']=[sources['sources'][x['sourceKey']]['url'] for x in bysource[sid]['selectedInstructions']]
        e['officialReferenceLabel']='Офіційна інструкція LEGO '+e['officialReferenceSet']+' · джерело конструкції'
        e['referenceSha256']={e[k]:sha(PROJECT/e[k][6:]) for k in ['reference','officialReference']}
        e['sourceAssessment']=bysource[sid]['specificLimitation']
        gate=functional.get(sid,{})
        e['functionalQuality']=gate
        e['ready']=ready_for_geometry(e,gate)
        e['constructionClass']=gate.get('classification','NOT_RECONSTRUCTED')
        if sid!=eagle['stableId'] and e['hasGeometry']:
            if sid in wave and wave[sid].get('folder') and not e['ready']:e['batchStatus']='PENDING_FUNCTION_PROBLEM'
            e['qualityNote']=gate.get('reasonUa',e['qualityNote'])
            if e['ready']:e['batchStatus']='NEW_COMPLETE_PENDING_REVIEW'
            elif e['constructionClass']=='SOURCE_BLOCKED' and sid.endswith('aero_tube_link'):e['batchStatus']='SOURCE_BLOCKED'
        if sid.endswith('vehicle_service_bay'):
            e['diagnosticUnit']='res://Diagnostics/rapid-rider.glb'
            e['diagnosticUnitSha256']=sha(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.rapid_rider/unit.rock_raiders.rapid_rider.glb')
            e['diagnosticName']='Rapid Rider1195';e['fitEntryPosition']=[0,0,-4.2];e['fitInsidePosition']=[0,.384,0]
        if sid.endswith('aero_tube_link') and e['hasGeometry']:
            e['diagnosticUnit']='res://Diagnostics/worker-robot.glb'
            e['diagnosticUnitSha256']=sha(ROOT/'GodotClient/Assets/M85/unit.martians.worker_robot/unit.martians.worker_robot.glb')
            e['diagnosticName']='Worker Robot7302';e['fitEntryPosition']=[0,0,-7];e['fitInsidePosition']=[0,1.536-2.311371088027954/2,0]
        e['reviewFilesSha256']={n:sha(PROJECT/n) for n in ['review.gd','baseline_review.gd','project.godot','M7Post.gdshader','review.tscn','functional-audit.json']}
        e['reviewVersion']=hashlib.sha256(json.dumps(e['reviewFilesSha256'],sort_keys=True).encode()).hexdigest()
        entries.append(e)
    save(PROJECT/'manifest.json',entries)
    print('STAGED',len(entries),'identities;',sum(e['hasGeometry'] for e in entries),'actual geometries; no old batch geometry promoted')


if __name__=='__main__':
    main()
