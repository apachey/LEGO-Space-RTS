"""One4990-only review. No Beta reselection, no changes to historical journals."""
import hashlib,json,shutil
from retail4990_prepare import ROOT,ART,OLD,SID,sha,save
def cp(p,d):d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
def main():
    project=ART/'Review';project.mkdir(exist_ok=True)
    for n in ['project.godot','review.tscn','M7Post.gdshader']:cp(OLD/'Review'/n,project/n)
    cp(ROOT/'tools/t086_sourcing/retail4990_review.gd',project/'review.gd')
    for f in (OLD/'References').glob('*.png'):cp(f,project/'References'/f.name)
    cp(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb',project/'Models/accepted4910.glb')
    for f in (ART/'SourceCADRenders').glob('*.png'):cp(f,project/'SourceCADRenders'/f.name)
    report=json.loads((ART/'Build'/SID/'candidate.json').read_text());key='retail4990-reconstructed';cp(ART/'Build'/SID/(SID+'.glb'),project/'Models'/(key+'.glb'))
    entry=dict(sourceKey=key,stableId=SID,nameUa='4990 · відновлена збірка',glb='res://Models/'+key+'.glb',glbSha256=report['glbSha256'],assetVersion=hashlib.sha256((report['glbSha256']+report['reconstructionLedgerSha256']).encode()).hexdigest(),boundsBlender=report['boundsBlender'],reviewRuntimeSha256=sha(project/'review.gd'),sourceFidelityStatus=report['candidateStatus'],rightsStatus='PERMISSION_REQUIRED',classificationUa='Роздрібна LEGO4990 · архітектура підтверджена директором',limitationsUa='Відновлено основу, лазер,26 друкованих деталей,5 flex. Не відновлено малюнок скель та7 декорацій Crew. Штатна стріла перевищує8×8; повна фізична перевірка відкрита. Без анімації.',originalThumbnail='original-LXF-thumbnail.png',sourceFileSha256=report['sourceFidelity']['sourceFileSha256'])
    save(project/'manifest.json',[entry])
    for d in (project/'Models').glob('*.glb'):
        resource='res://Models/'+d.name;target='res://.godot/imported/'+d.name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
        d.with_suffix('.glb.import').write_text('[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+target+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+target+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/force_disable_compression=true\n')
    launcher=ROOT/'Builds/macOS/Review T086 4990 HQ.command';text=(ROOT/'Builds/macOS/Review T086 HQ Source Comparison.command').read_text().replace('T086-HQ-Selection-2026-10-18','T086-4990-Reconstruction-2026-10-18').replace('T086: Beta HQ, Full Beta HQ та локальний4990; референс / CAD / Godot.','T086: відновлена4990; офіційний референс / виправлена CAD / Godot. Архітектуру обрано; новий вигляд не прийнято.')
    launcher.write_text(text);launcher.chmod(0o755);print('ONE4990-only review; exact GLB',entry['glbSha256'])
if __name__=='__main__':main()
