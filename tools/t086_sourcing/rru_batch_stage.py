"""Stage one shared Ukrainian review; read-only inspection uses the same viewer.

All copied models/references stay in task Artifacts. Old review and fan archives
are untouched. Final review contains qualified new imports plus the two exact
positively reviewed reference geometries, never normal-game asset replacements.
"""
import json
import hashlib
import shutil
import sys
from pathlib import Path
from rru_batch_prepare import ROOT, ART, PREVIOUS, sha, save

def copy(source,dest):dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)

TARGETS={
 'building.rock_raiders.hq':('Канон: командний Worksite-вузол, випуск Crew, приймання ресурсів; модульні машини, кран, робочі лампи. Вихід2×2 клітини, Tiny. Площа8×8; без додаткової переробки Ore.',
  'Кран, командні консолі, робочий двір, дах/сервісний портал і приймальний вузол існують у донорі; власних будівельних модулів не додано. Full Beta HQ має ширину19.684world при канонічних16 і не обраний.',
  'Поворотна опора крана, стріла, барабан/трос, ковш, платформні вузли й оригінальні гнучкі деталі збережені. Анімація не виготовлялась.'),
 'building.rock_raiders.cutter_mast':('Канон: висока краноподібна anti-air щогла з промисловою світною різальною головою. Не ракетна башта. Площа2×2 клітини; цілі, дальність і правила наведення незмінні.',
  'Повна Mining Laser Baraklava має високий промисловий стовбур, справжній laser-drill та поворотну опору. Низькі альтернативи Thomkok збережені для порівняння, не перетворені на щоглу добудовою.',
  'Нативна поворотна опора3403c01, Technic-кріплення голови та light/sound laser-drill71613. Автоматичного наведення, променя чи анімації немає; кінематична перевірка — наступний окремий крок.'),
 'building.rock_raiders.crystal_vault':('Канон: захищене закрите промислове сховище Crystals, освітлені контейнери й затискачі. Без генерації енергії. Площа5×5 клітин.',
  'Діагностичне порівняння: Support Station має якісну оболонку, але це вентиляційна споруда без справжнього crystal-контейнера/затискачів. Не приймати тематичну схожість за готову відповідність.',
  'Збережені джерельні панелі та вентиляційні вузли; не додано вигаданого crystal-механізму.')}

def old_geometry(sid):
    if sid=='building.rock_raiders.hq':
        path=ROOT/'GodotClient/InfrastructureReview/ProductionBatch/Models/building.rock_raiders.hq.modular-61dd6651611441dd.glb'
        assert sha(path)=='c1ae04f53c30d01f7ee24856ea0105dc9cd63a55da22c047d322545f28e681b8'
        return path
    return ROOT/'GodotClient/Assets/M85'/sid/(sid+'.glb')

def main():
    phase=sys.argv[1];assert phase in ['inspection','review']
    project=ART/('InspectionReview' if phase=='inspection' else 'Review');project.mkdir(exist_ok=True)
    copy(ROOT/'tools/t086_sourcing/rru_batch_review.gd',project/'review.gd')
    for name in ['project.godot','review.tscn','M7Post.gdshader']:
        copy(ROOT/'GodotClient/InfrastructureReview/Examples'/name,project/name)
    config=(project/'project.godot').read_text().replace('LEGO Space RTS — Три перебудовані LEGO-будівлі','LEGO Space RTS — T086 джерельна партія'+(' діагностика' if phase=='inspection' else ''))
    (project/'project.godot').write_text(config)
    for sid,name in [('unit.rock_raiders.hover_scout','hover-scout'),('unit.rock_raiders.rapid_rider','rapid-rider'),('unit.rock_raiders.granite_grinder','granite-grinder')]:
        copy(ROOT/'GodotClient/Assets/M85'/sid/(sid+'.glb'),project/'Models'/('accepted-'+name+'.glb'))
    reports=json.loads((ART/('Inspection' if phase=='inspection' else 'Build')/'batch.json').read_text())
    sources={s['key']:s for s in json.loads((ART/'inspection-sources.json').read_text())}
    registry={r['identity']['stableId']:r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']}
    alternatives={'hq-beta':'hq-full','hq-full':'hq-beta','mast-baraklava':'mast-thomkok1','mast-thomkok1':'mast-baraklava','mast-thomkok2':'mast-baraklava','vault-baraklava':'vault-thomkok','vault-thomkok':'vault-baraklava'}
    entries=[]
    for report in reports:
        key=report['sourceKey'];sid=report['stableId'];source=sources[key]
        glb=ART/'Inspection'/key/sid/(sid+'.glb') if phase=='inspection' else ART/'Build'/sid/(sid+'.glb')
        copy(glb,project/'Models'/(key+'.glb'));old=old_geometry(sid);copy(old,project/'Models'/(key+'.old.glb'))
        donor=ART/'Inspection'/key/sid/(sid+'.glb');donor_report=json.loads(donor.with_name('candidate.json').read_text());copy(donor,project/'Models'/(key+'.donor.glb'))
        altkey=alternatives[key];alt=next(s for s in sources.values() if s['key']==altkey)
        altfolder=ART/'Inspection'/altkey/alt['canonicalId'];altreport=json.loads((altfolder/'candidate.json').read_text())
        copy(altfolder/(sid+'.glb'),project/'Models'/(key+'.alternative.glb'))
        source_image=ROOT/source['decodedModel'];copy(source_image.parent/'thumbnail.png',project/'References'/(key+'.source.png'))
        canonical=ROOT/registry[sid]['visualReferences'][0]['file'];copy(canonical,project/'References'/(key+'.canonical.png'))
        original=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13/4990-page-41.png' if sid.endswith('.hq') else ART/'Quarantine/References'/('mininglaser_render.png' if sid.endswith('cutter_mast') else 'supportstation_render.png')
        copy(original,project/'References'/(key+'.original.png'))
        f=report['sourceFidelity'];target,note,mechanisms=TARGETS[sid]
        mask=report['footprintMask'];version=__import__('hashlib').sha256((f['sourceFileSha256']+report['glbSha256']).encode()).hexdigest()
        entries.append({**report,'version':version,'glb':'res://Models/'+key+'.glb',
          'oldGlb':'res://Models/'+key+'.old.glb','oldGlbSha256':sha(old),
          'donorGlb':'res://Models/'+key+'.donor.glb','donorGlbSha256':sha(donor),'donorBounds':donor_report['boundsBlender'],
          'alternativeGlb':'res://Models/'+key+'.alternative.glb','alternativeGlbSha256':altreport['glbSha256'],
          'alternativeBounds':altreport['boundsBlender'],'alternativeStatusUa':'Full Beta HQ не вміщується' if altkey=='hq-full' else alt['sourceName']+' · лише порівняння',
          'canonicalReference':'res://References/'+key+'.canonical.png','manualReference':'res://References/'+key+'.original.png','sourceReference':'res://References/'+key+'.source.png',
          'targetUa':target,'comparisonUa':note,'mechanismsUa':mechanisms,
          'adaptationUa':report.get('adaptationUa','Жодної зміни конструкції чи кольорів. Лише спільне центрування й встановлення на землю.'),
          'sourceCountsUa':str(f['studioPhysicalParts'])+' фізичних деталей Studio; '+str(f['resolvedMouldInstances'])+' нативних екземплярів. Облік не є оцінкою якості.',
          'statusUa':'ДІАГНОСТИКА · НЕ ОБРАНО' if phase=='inspection' else 'НОВИЙ КАНДИДАТ · НЕ ПРИЙНЯТИЙ',
          'preferredViewYaw':180 if key=='mast-baraklava' and phase=='review' else 225,
          'previewYawOffset':-45 if key=='mast-baraklava' and phase=='review' else 0,
          'footprintWidth':len(mask[0]),'footprintDepth':len(mask),'readOnly':False,'reviewStage':phase,'reviewRuntimeSha256':sha(project/'review.gd')})
    if phase=='review':
        for original in json.loads((PREVIOUS/'Review/manifest.json').read_text()):
            sid=original['stableId'];key=sid.split('.')[-1];entry=dict(original)
            for field,label in [('glb',''),('oldGlb','.old')]:
                source=PREVIOUS/'Review'/original[field][6:];copy(source,project/'Models'/(key+label+'.glb'));entry[field]='res://Models/'+key+label+'.glb'
            for field in ['manualReference','sourceReference']:
                source=PREVIOUS/'Review'/original[field][6:];dest=project/'References'/(key+'.'+field+'.png');copy(source,dest);entry[field]='res://References/'+dest.name
            canonical=ROOT/registry[sid]['visualReferences'][0]['file'];copy(canonical,project/'References'/(key+'.canonical.png'))
            entry.update(canonicalReference='res://References/'+key+'.canonical.png',readOnly=True,reviewStage=phase,
                sourceKey='reviewed-'+key,statusUa='ПОЗИТИВНИЙ ВІДГУК ДИРЕКТОРА · ЕТАЛОН',
                targetUa='Точна геометрія попереднього огляду. Відгук директора: «запустив — виглядає добре». Права, анімація та інтеграція не прийняті.',
                adaptationUa='Геометрія й попередня версія незмінні. Жодного повторного імпорту.',
                mechanismsUa='Оригінальний статичний стан. Прийняття анімації недоступне.',
                originalReviewedRuntimeSha256=original['reviewRuntimeSha256'],reviewRuntimeSha256=sha(project/'review.gd'))
            entries.append(entry)
    save(project/'manifest.json',entries)
    # Use the established T081/T086 explicit authored-LOD import settings.
    # Only this isolated project's sidecars are written; previous review stays intact.
    for dest in (project/'Models').glob('*.glb'):
        resource='res://Models/'+dest.name
        imported='res://.godot/imported/'+dest.name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
        dest.with_suffix('.glb.import').write_text('[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+imported+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+imported+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/force_disable_compression=true\n')
    if phase=='review':
        launcher=ROOT/'Builds/macOS/Review T086 RRU Source Batch.command'
        old=(ROOT/'Builds/macOS/Review T086 RRU Buildings.command').read_text()
        text=old.replace('T086-RRU-Import-2026-10-18','T086-RRU-Batch-2026-10-18')
        text=text.replace('готові Power Station та Ore Refinery Baraklava; власну архітектуру не додано.','нова джерельна партія та два позитивно оцінені еталони; без нової архітектури.')
        text=text.replace('Кнопки24/44/72; донор/старий прототип; оригінальна гра/рендер/IO.','24/44/72; канонічна ціль, донор IO, старий прототип, альтернативний донор; вигляд і механізми окремо.')
        launcher.write_text(text);launcher.chmod(0o755)
    print('Staged',phase,len(entries),'whole-source models; previous files untouched; no game binding changes.')

if __name__=='__main__':main()
