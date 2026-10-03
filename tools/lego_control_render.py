#!/usr/bin/env python3
"""Bounded, source-paired Studio MPD render of one LXF control selection."""
import argparse
import base64
import html
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from lego_geometry_diagnostic import run as audit
from lego_prepare import read_lxf

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('source',type=Path)
    ap.add_argument('--studio-mpd',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--component',type=int);group.add_argument('--flex-only',action='store_true');group.add_argument('--part-range')
    ap.add_argument('--studio-front',type=Path);ap.add_argument('--studio-side',type=Path)
    ap.add_argument('--reference-kind',default='Stud.io')
    ap.add_argument('--reverse-views',action='store_true',help='Match an existing reference photographed from the opposite axes')
    ap.add_argument('--blender',type=Path,default=Path('/Applications/Blender.app/Contents/MacOS/Blender'))
    ap.add_argument('--ldraw',type=Path,default=Path('/Applications/Studio 2.0/ldraw'))
    ap.add_argument('--mapping',type=Path,default=Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json'))
    ap.add_argument('--timeout',type=int,default=180);a=ap.parse_args()
    if a.timeout<=0:raise ValueError('timeout must be positive')
    data,_=read_lxf(a.source);parts=data['parts'];ids={p['id']:i for i,p in enumerate(parts)}
    if a.component is not None:
        if a.component<0 or a.component>=len(data['connected_candidates']):raise ValueError('component index outside source')
        indices=[ids[x] for x in data['connected_candidates'][a.component]]
    elif a.flex_only:indices=[i for i,p in enumerate(parts) if len(p['bones'])>1]
    else:
        low,high=(int(x) for x in a.part_range.split(':'))
        if low<0 or high>len(parts) or low>=high:raise ValueError('invalid part range')
        indices=list(range(low,high))
    if not indices:raise ValueError('control selection is empty')
    result=audit(a.source,a.mapping,a.studio_mpd);studio=result['studio_mpd']
    if studio.get('alignment_error'):raise ValueError(studio['alignment_error'])
    if not studio['paired_by_order']:
        raise ValueError('Studio part order is not corroborated by source transform measurements; refusing source-ID pairing')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    (out/'geometry-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    selection=out/'selection.json';selection.write_text(json.dumps({'part_indices':indices,'source_ids':[parts[i]['id'] for i in indices],
                                                    'reverse_views':a.reverse_views,
                                                    'individual_flex_views':a.flex_only},indent=2)+'\n')
    script=Path(__file__).parent/'blender/render_studio_mpd_control.py';log=out/'blender.log';stage=out/'stage.json'
    command=[str(a.blender),'--background','--factory-startup','--python-exit-code','1','--python',str(script),'--',
             str(a.source.resolve()),str(a.studio_mpd.resolve()),str(a.ldraw.resolve()),str(selection),str(out)]
    begin=time.monotonic();stage.write_text(json.dumps({'status':'RUNNING','timeout_seconds':a.timeout})+'\n')
    with log.open('w') as stream:
        proc=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait()
            stage.write_text(json.dumps({'status':'TIMEOUT','seconds':round(time.monotonic()-begin,3)})+'\n')
            raise RuntimeError(f'Blender exceeded {a.timeout}s; no automatic retry; see {log}')
    seconds=round(time.monotonic()-begin,3);stage.write_text(json.dumps({'status':'PASS' if code==0 else 'FAIL','seconds':seconds,'exit_code':code})+'\n')
    if code:raise RuntimeError(f'Blender exit {code}; no automatic retry; see {log}')
    checks=json.loads((out/'render-result.json').read_text())
    if checks['parts_with_visualization']!=len(indices):raise ValueError('Blender lost a selected part')
    selected_ids={parts[i]['id'] for i in indices}
    outliers=[row for row in studio['outlier_transforms'] if row['part_id'] in selected_ids]
    fixed=[row for row in studio['fixed_transforms'] if row['part_id'] in selected_ids]
    unverified=[row for row in studio['mapping_not_comparable'] if row['part_id'] in selected_ids]
    unknown=[part_id for part_id in result['unmapped_parts'] if part_id in selected_ids]
    loss=[row for row in studio.get('lossy_flexible_parts',[]) if row['part_id'] in selected_ids]
    flex_surfaces=checks['flex_surfaces'];unconfirmed_flex=checks['unconfirmed_flex']
    selected_audit={'selected_parts':len(indices),'confirmed_transforms':len(indices)-len(outliers)-len(unverified),
                    'fixed_transforms':fixed,'transform_outliers':outliers,
                    'mapping_not_comparable':unverified,'unmapped_parts':unknown,
                    'lossy_flexible_parts_in_studio':loss,'reconstructed_flexible_parts':flex_surfaces,
                    'unconfirmed_flexible_parts':unconfirmed_flex,
                    'blender_geometry_parts':checks['parts_with_geometry']}
    (out/'selection-audit.json').write_text(json.dumps(selected_audit,indent=2,ensure_ascii=False)+'\n')
    def image(path):
        if not path.is_file():return '<p>Очікується скріншот Stud.io.</p>'
        ext=path.suffix.lower();mime='image/png' if ext=='.png' else 'image/jpeg' if ext in ('.jpg','.jpeg') else None
        if not mime:raise ValueError('screenshots must be PNG or JPEG')
        return '<img src="data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')+'">'
    compare=[]
    for view,path in (('front',a.studio_front),('side',a.studio_side)):
        studio_html=image(path) if path else '<p>Очікується скріншот Stud.io.</p>'
        blender_html=image(out/(view+'.png'))
        source_html=image(out/('source-bones-'+view+'.png')) if (out/('source-bones-'+view+'.png')).is_file() else ''
        source_figure=f'<figure><figcaption>Вихідні LXF Bone · траєкторії</figcaption>{source_html}</figure>' if source_html else ''
        label='Front' if view=='front' else 'Right'
        compare.append(f'<section><h2>{label}</h2><div class="pair"><figure><figcaption>Вихідна реконструкція · {html.escape(a.reference_kind)} · {label}</figcaption>{studio_html}</figure><figure><figcaption>Blender · вихідні Bone для вигинів, MPD для твердих деталей · {label}</figcaption>{blender_html}</figure>{source_figure}</div></section>')
    doc='<!doctype html><html lang="uk"><meta charset="utf-8"><title>LEGO geometry control</title><style>body{font:16px system-ui;background:#182231;color:#eef;margin:20px auto;max-width:1500px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:15px}figure{margin:0;background:#101722;padding:10px}img{display:block;max-width:100%;margin:auto}figcaption{font-weight:bold;margin-bottom:8px}section{margin:24px 0}@media(max-width:750px){.pair{grid-template-columns:1fr}}</style>'
    doc+='<h1>Контроль геометрії</h1><p>Показано '+str(len(indices))+' вихідних Part. Тверді деталі Blender походять із контрольного MPD Stud.io; гнучкі поверхні побудовано за LXF Bone та профілем LDraw. Масштаб 0,32 на шип залишається кандидатом T081. Класифікації груп не оцінюються.</p>'
    doc+='<p><b>Підтверджені трансформації:</b> '+str(len(indices)-len(outliers)-len(unverified))+' (із них виправлені правила: '+str(len(fixed))+'). <b>Залишок:</b> '+str(len(outliers))+' поза допуском (0,5 LDU / 0,05 матриці), '+str(len(unverified))+' без однозначної мапи, '+str(len(unknown))+' взагалі без LXF→LDraw мапи. <b>Гнучкі:</b> '+str(len(flex_surfaces))+' відновлених поверхонь, '+str(len(unconfirmed_flex))+' непідтверджених. Це числова звірка, а не художнє затвердження.</p>'
    if loss:
        doc+='<p style="background:#633;padding:12px">Експорт Stud.io MPD втратив вигин '+str(len(loss))+' Part. Blender відновлює їх безпосередньо з Bone; зображення Stud.io для цих частин показує втратний MPD-стан. Найбільше відхилення від прямої: '+str(max(p['max_deviation_studs'] for p in loss))+' шипа.</p>'
    if fixed:
        doc+='<details open><summary>Виправлені трансформації</summary><table><tr><th>Part</th><th>До</th><th>Після</th><th>Доказ</th></tr>'
        for row in fixed:doc+='<tr><td>'+html.escape(row['part_id'])+'</td><td>'+str(row['baseline_translation_error_ldu'])+' LDU / '+str(row['baseline_rotation_max_abs_error'])+'</td><td>'+str(row['translation_error_ldu'])+' LDU / '+str(row['rotation_max_abs_error'])+'</td><td>'+html.escape(row['correction_confidence'])+'</td></tr>'
        doc+='</table></details>'
    if outliers or unverified or unknown:
        doc+='<details><summary>Перелік розбіжностей трансформацій і мапи деталей</summary><table><tr><th>Part</th><th>Вид</th><th>Вимір / файл</th></tr>'
        for row in outliers:
            doc+='<tr><td>'+html.escape(row['part_id'])+'</td><td>Поза допуском</td><td>'+str(row['translation_error_ldu'])+' LDU; матриця '+str(row['rotation_max_abs_error'])+'</td></tr>'
        for row in unverified:
            doc+='<tr><td>'+html.escape(row['part_id'])+'</td><td>'+html.escape(row['kind'])+'</td><td>'+html.escape(row['studio_file'])+'</td></tr>'
        for part_id in unknown:
            doc+='<tr><td>'+html.escape(part_id)+'</td><td>Немає мапи LXF→LDraw</td><td>Потрібен огляд варіанта</td></tr>'
        doc+='</table></details>'
    if loss:
        doc+='<details><summary>Гнучкі деталі зі втраченою позою</summary><table><tr><th>Part</th><th>MPD</th><th>Відхилення від прямої</th></tr>'
        for row in loss:doc+='<tr><td>'+html.escape(row['part_id'])+'</td><td>'+html.escape(row['studio_file'])+'</td><td>'+str(row['max_deviation_studs'])+' шипа</td></tr>'
        doc+='</table></details>'
    if unconfirmed_flex:
        doc+='<p style="background:#633;padding:12px">Непідтверджені гнучкі поверхні: '+html.escape(', '.join(x['part_id'] for x in unconfirmed_flex))+'. Червоні лінії — лише діагностика Bone.</p>'
    if checks.get('individual_flex_views'):
        doc+='<section><h2>Кожен шланг окремо</h2><div class="hose-grid">'
        for row in checks['individual_flex_views']:
            pid=html.escape(row['part_id']);doc+='<figure><figcaption>'+pid+' · '+html.escape(row['ldraw_profile'])+' · '+str(round(row['length_ldu']/20,4))+' шипів</figcaption>'
            doc+=image(out/row['front'])+image(out/row['side'])+'</figure>'
        doc+='</div></section><style>.hose-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}.hose-grid img{width:100%}</style>'
    doc+=''.join(compare)+'<p>Числовий аудит: geometry-audit.json; деталі рендеру: render-result.json; висновки вибірки: selection-audit.json. Ракурси Front і Right орієнтовані за тими самими осями; масштаб кадру Stud.io може відрізнятися.</p></html>'
    (out/'comparison.html').write_text(doc)
    status='REVIEW_REQUIRED' if outliers or unverified or unknown or unconfirmed_flex else 'CONTROL_MATCH'
    print(json.dumps({'status':status,'selection':len(indices),'fixed_transforms':len(fixed),'transform_outliers':len(outliers),'mapping_not_comparable':len(unverified),'flex_surfaces':len(flex_surfaces),'unconfirmed_flex':len(unconfirmed_flex),'seconds':seconds,'output':str(out/'comparison.html')},ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except Exception as exc:print('CONTROL_RENDER_FAIL:',exc,file=sys.stderr);sys.exit(1)
