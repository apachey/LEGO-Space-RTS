"""Stage one isolated Ukrainian Godot review; never touch game asset bindings."""
import hashlib
import json
import shutil
from pathlib import Path
from rru_inventory import ROOT, ART

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def copy(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)

def main():
    project=ART/'Review';project.mkdir(exist_ok=True)
    copy(ROOT/'tools/t086_sourcing/rru_review.gd',project/'review.gd')
    for name in ['project.godot','review.tscn','M7Post.gdshader']:
        copy(ROOT/'GodotClient/InfrastructureReview/Examples'/name,project/name)
    config=(project/'project.godot').read_text().replace('LEGO Space RTS — Три перебудовані LEGO-будівлі','LEGO Space RTS — T086 готові конструкції RRU')
    (project/'project.godot').write_text(config)
    baseline=ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
    copy(baseline,project/'Models/accepted-hover-scout.glb')
    entries=[]
    specs=[('building.rock_raiders.power_station','PowerStation','powerstation',
        'В оригінальній грі генераторна камера і висока башта стоять окремо. Baraklava зберіг ці впізнавані вузли в цілісній компактній споруді. У2.4 автор навмисно прибрав проблемні шланги; ми їх не вигадуємо. Це фанатська реконструкція з відкрито зазначеним компромісом, не точна копія ігрового меша.'),
        ('building.rock_raiders.ore_processing_plant','OreRefinery','orerefinery',
        'Збережено приймальний портал, перекидний лоток, важільний переробний вузол, сигнальні лампи та два справжні гнучкі шланги. Їхня конфігурація відповідає характеру оригінальної Ore Refinery. Власних стін, кранових рам чи конвеєрів не додано.')]
    for sid,name,ref,note in specs:
        report=json.loads((ART/'Build'/sid/'candidate.json').read_text())
        copy(ART/'Build'/sid/(sid+'.glb'),project/'Models'/(sid+'.glb'))
        old=ROOT/'GodotClient/Assets/M85'/sid/(sid+'.glb')
        copy(old,project/'Models'/(sid+'.previous-prototype.glb'))
        for kind,file in [('game',ref+'1.png'),('manual',ref+'_render.png')]:
            copy(ART/'Quarantine/References'/file,project/'References'/file)
        copy(ART/'Quarantine/baraklava24/Decoded'/name/'thumbnail.png',project/'References'/(name+'.png'))
        s=report['sourceFidelity'];mask=report['footprintMask'];version=hashlib.sha256((s['sourceFileSha256']+report['glbSha256']).encode()).hexdigest()
        entries.append({**report,'version':version,'glb':'res://Models/'+sid+'.glb',
            'oldGlb':'res://Models/'+sid+'.previous-prototype.glb','oldGlbSha256':sha(old),
            'gameReference':'res://References/'+ref+'1.png','manualReference':'res://References/'+ref+'_render.png',
            'sourceReference':'res://References/'+name+'.png','comparisonUa':note,
            'sourceCountsUa':str(s['studioPhysicalParts'])+' фізичних деталей у Studio; '+str(s['resolvedMouldInstances'])+' нативних екземплярів після розкриття шлангів і вкладених модулів. Це різні способи обліку, не оцінка якості.',
            'footprintWidth':len(mask[0]),'footprintDepth':len(mask),
            'reviewRuntimeSha256':sha(project/'review.gd'),'scaleReferenceSha256':sha(baseline)})
    (project/'manifest.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
    launcher=ROOT/'Builds/macOS/Review T086 RRU Buildings.command'
    launcher.write_text('''#!/bin/bash
set -euo pipefail
TASK_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TASK_ARTIFACTS="$TASK_ROOT/Artifacts/T086-RRU-Import-2026-10-18"
TASK_PROJECT="$TASK_ARTIFACTS/Review"
TASK_GODOT="${GODOT_BIN:-/Applications/Godot_mono.app/Contents/MacOS/Godot}"
[[ -x "$TASK_GODOT" ]] || { echo "Не знайдено встановлений Godot."; exit 1; }
TASK_VERSION="$("$TASK_GODOT" --version)"
[[ "$TASK_VERSION" == 4.7.1.stable* ]] || { echo "Потрібен Godot4.7.1-stable."; exit 1; }
"$TASK_GODOT" --headless --disable-crash-handler --editor --import --path "$TASK_PROJECT" --log-file "$TASK_ARTIFACTS/Evidence/launcher-import.log" > "$TASK_ARTIFACTS/Evidence/launcher-import-stdout.log" 2>&1
echo "T086: готові Power Station та Ore Refinery Baraklava; власну архітектуру не додано."
echo "Кнопки24/44/72; донор/старий прототип; оригінальна гра/рендер/IO."
echo "Прийняття вигляду не дає прав на поширення і не інтегрує модель у гру."
TASK_ARGS=(--disable-crash-handler --path "$TASK_PROJECT" --log-file "$TASK_ARTIFACTS/Evidence/launcher-runtime.log")
for TASK_ARG in "$@"; do
 if [[ "$TASK_ARG" == --audit ]]; then TASK_ARGS=(--headless "${TASK_ARGS[@]}"); fi
done
exec "$TASK_GODOT" "${TASK_ARGS[@]}" -- "$@"
''')
    launcher.chmod(0o755)
    print('Staged one isolated review project and launcher; two whole-source imports; no game binding change.')

if __name__=='__main__':main()
