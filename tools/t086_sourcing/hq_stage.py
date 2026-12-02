"""One isolated Ukrainian HQ comparison project and launcher; no normal game changes."""
import json,hashlib,shutil
from pathlib import Path
from hq_prepare import ROOT,ART,PREVIOUS,SID,sha,save

def copy(p,d):d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
def main():
    project=ART/'Review';project.mkdir(exist_ok=True)
    for name in ['project.godot','review.tscn','M7Post.gdshader']:copy(PREVIOUS/'Review'/name,project/name)
    p=project/'project.godot';p.write_text(p.read_text().replace('T086 джерельна партія','T086 HQ · порівняння джерел'))
    copy(ROOT/'tools/t086_sourcing/hq_review.gd',project/'review.gd')
    copy(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb',project/'Models/accepted4910.glb')
    if (ART/'SourceCADRenders').exists():
        for f in (ART/'SourceCADRenders').glob('*.png'):copy(f,project/'SourceCADRenders'/f.name)
    for f in (ART/'References').glob('*.png'):copy(f,project/'References'/f.name)
    entries=[];old=json.loads((PREVIOUS/'Review/manifest.json').read_text())
    for s in json.loads((ART/'sources.json').read_text()):
        r=s['report'];key=s['key'];folder=Path(s['folder']);copy(folder/(SID+'.glb'),project/'Models'/(key+'.glb'))
        if key=='retail4990-local':thumb='original-LXF-thumbnail.png'
        else:
            source=next(x for x in json.loads((PREVIOUS/'inspection-sources.json').read_text()) if x['key']==key)
            thumb=key+'-original-thumbnail.png';copy((ROOT/source['decodedModel']).parent/'thumbnail.png',project/'References'/thumb)
        version=next(x['version'] for x in old if x['stableId']==SID) if key=='hq-beta' else hashlib.sha256((r['sourceFidelity']['sourceFileSha256']+r['glbSha256']).encode()).hexdigest()
        limits={
          'hq-beta':'Вміщується16×16. Немає повного порталу4990; попередній ACCEPT збережено, вибір джерела переглядаємо.',
          'hq-full':'Ширина19.684 >16world; додатковий рельєф не додає фінального порталу. Не стискали й не обрізали.',
          'retail4990-local':'ДІАГНОСТИКА: сцена20.028×10.544world;5 flex-поверхонь відсутні, принти/замінники LDD; основа на0.237world вище підлоги. Не готова заміна.'}
        classes={'hq-beta':'BETA · фан-реконструкція Brian Roney','hq-full':'BETA · повна сцена Brian Roney','retail4990-local':'FINAL RETAIL1999 · локальна фан-LDD-реконструкція, автор не підтверджений'}
        entries.append(dict(sourceKey=key,stableId=SID,nameUa=s['nameUa'],glb='res://Models/'+key+'.glb',glbSha256=r['glbSha256'],assetVersion=version,
          boundsBlender=r['boundsBlender'],reviewRuntimeSha256=sha(project/'review.gd'),sourceFidelityStatus=r.get('candidateStatus'),rightsStatus='PERMISSION_REQUIRED',
          classificationUa=classes[key],limitationsUa=limits[key],originalThumbnail=thumb,sourceFileSha256=r['sourceFidelity']['sourceFileSha256']))
    save(project/'manifest.json',entries)
    for d in (project/'Models').glob('*.glb'):
        resource='res://Models/'+d.name;imported='res://.godot/imported/'+d.name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
        d.with_suffix('.glb.import').write_text('[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+imported+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+imported+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/force_disable_compression=true\n')
    launcher=ROOT/'Builds/macOS/Review T086 HQ Source Comparison.command'
    content=(ROOT/'Builds/macOS/Review T086 RRU Source Batch.command').read_text().replace('T086-RRU-Batch-2026-10-18','T086-HQ-Selection-2026-10-18')
    content=content.replace('T086: нова джерельна партія та два позитивно оцінені еталони; без нової архітектури.','T086: Beta HQ, Full Beta HQ та локальний4990; референс / CAD / Godot.')
    content=content.replace('24/44/72; канонічна ціль, донор IO, старий прототип, альтернативний донор; вигляд і механізми окремо.','24/44/72, спереду/ззаду/збоку/згори; ізольована діагностика, жодного автоматичного прийняття.')
    launcher.write_text(content);launcher.chmod(0o755)
    print('ONE focused review staged:',len(entries),'HQ alternatives')
if __name__=='__main__':main()
