#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained visual review catalogue for one private LXF set."""
import argparse, base64, html, json, subprocess, time
from pathlib import Path

def main():
    raise SystemExit('CATALOG_BLOCKED_GEOMETRY_REVIEW: direct LXF geometry produced distorted previews. Use lego_control_render.py with a Studio MPD export; resume catalog classification only after director geometry approval.')
    ap=argparse.ArgumentParser();ap.add_argument('prepared',type=Path);ap.add_argument('--blender',type=Path,required=True);ap.add_argument('--ldraw',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--timeout',type=int,default=240);a=ap.parse_args()
    prepared=a.prepared.resolve();out=a.output.resolve();data=json.loads(prepared.read_text());override_path=prepared.parent/'overrides.json';ov=json.loads(override_path.read_text())
    if ov.get('source_sha256')!=data['source']['sha256']:raise ValueError('override is for a different LXF revision')
    specs=ov.get('review_groups',[])
    if not specs:raise ValueError('overrides.json needs review_groups before catalogue render')
    valid={f'component:{i}':c for i,c in enumerate(data['connected_candidates'])}
    for g in specs:
        if not g.get('component_refs') or any(x not in valid for x in g['component_refs']):raise ValueError('unknown/empty source component reference in '+g.get('id','?'))
    out.mkdir(parents=True,exist_ok=True);imgdir=out/'rendered';imgdir.mkdir(exist_ok=True)
    script=Path(__file__).parent/'blender/render_lxf_catalog.py';log=out/'blender-render.log';stage=out/'stage.json';start=time.monotonic()
    stage.write_text(json.dumps({'status':'RUNNING','timeout_seconds':a.timeout})+'\n')
    with log.open('w') as f:
        try:r=subprocess.run([str(a.blender),'--background','--factory-startup','--python-exit-code','1','--python',str(script),'--',str(prepared),str(a.ldraw),str(imgdir)],stdout=f,stderr=subprocess.STDOUT,timeout=a.timeout,check=False)
        except subprocess.TimeoutExpired:
            stage.write_text(json.dumps({'status':'TIMEOUT','seconds':round(time.monotonic()-start,2),'timeout_seconds':a.timeout})+'\n');raise RuntimeError(f'Blender render exceeded {a.timeout}s; no retry; see {log}')
    seconds=round(time.monotonic()-start,2);stage.write_text(json.dumps({'status':'PASS' if r.returncode==0 else 'FAIL','seconds':seconds,'exit_code':r.returncode})+'\n')
    if r.returncode:raise RuntimeError(f'Blender render exit {r.returncode}; see {log}')
    parts={p['id']:p for p in data['parts']}; links=data.get('mechanical_candidates',[])
    cards=[]
    for g in specs:
        ids=list(dict.fromkeys(p for c in g['component_refs'] for p in valid[c])); mids=[m for m in links if set(m.get('members',[]))&set(ids)]
        images=[]
        for suffix,label in [('a','Ракурс 1'),('b','Ракурс 2'),('context','У цілому наборі')]:
            path=imgdir/(g['id']+'-'+suffix+'.png')
            if not path.is_file():raise ValueError('missing render '+str(path))
            images.append((label,'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')))
        cards.append({'id':g['id'],'category':g.get('category','Потребує класифікації'),'name':g['name'],'status':g.get('status','PROPOSED'),'members':ids,'count':len(ids),'components':g['component_refs'],'basis':g.get('basis',''),'uncertainty':g.get('uncertainty',''),'images':images,'mechanisms':mids})
    def esc(x):return html.escape(str(x))
    sections=[]
    for c in cards:
        thumbs=''.join(f'<figure><img loading="lazy" src="{src}" alt="{esc(c["name"])} — {esc(label)}"><figcaption>{esc(label)}</figcaption></figure>' for label,src in c['images'])
        mech=(f'<p><b>Механічні зв’язки джерела:</b> {len(c["mechanisms"])} Joint-кандидатів у цих деталях; фізична зв’язність не вмикає анімацію.' if c['mechanisms'] else '<p><b>Механічні зв’язки:</b> явного LXF Joint у цій групі не знайдено.')
        sections.append(f'<article id="{esc(c["id"])}"><h2>{esc(c["name"])} <small>{esc(c["category"])} · {c["count"]} цифрових деталей · {esc(c["status"])}</small></h2><div class="views">{thumbs}</div>{mech}<p><b>Підстава:</b> {esc(c["basis"])}</p><p class="warn"><b>Невизначеність:</b> {esc(c["uncertainty"])}</p><p class="mono">Компоненти LXF: {esc(", ".join(c["components"]))}</p></article>')
    notes='''<section class="note"><h2>Як читати каталог</h2><p>Кольори беруться з вихідного LXF через палітру Studio, а меші — з установленої локальної бібліотеки Studio/LDraw. Кадр «У цілому наборі» залишає компоненти в координатах LXF і підсвічує вибрану групу. Для окремих моделей застосовано лише кандидат масштабу 0,32 одиниці на шип із T081. Жодна поза або анімація не змінювалась.</p><p>Геометричне зіставлення LXF designID→LDraw деталь не для всіх елементів однозначне. Коли джерельний designID має однойменний файл, прев’ю використовує його; це не доводить точність усіх варіантів і принтів. Контури та розташування є для огляду; статуси й обмеження підписані на картках.</p><p>Цифрові кількості рахують вузли Part у LXF, не офіційний інвентар LEGO. Усі PNG вбудовано як data URI: HTML є самостійним файлом.</p></section>'''
    toc=''.join(f'<a href="#{esc(c["id"])}">{esc(c["name"])} · {c["count"]}</a>' for c in cards)
    doc=f'''<!doctype html><html lang="uk"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{esc(data['source']['name'])} — каталог огляду</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#101722;color:#e8eef6;font:16px/1.5 system-ui,sans-serif}}header,main{{max-width:1320px;margin:auto;padding:24px}}header{{background:#172231}}h1{{margin:.2em 0}}small{{display:block;color:#a8bbd0;font-size:.65em;font-weight:500}}nav{{display:flex;flex-wrap:wrap;gap:8px}}nav a{{background:#27394e;padding:7px 11px;border-radius:8px;color:#eef;text-decoration:none}}article,.note{{background:#1a2737;border:1px solid #33465e;border-radius:14px;padding:18px;margin:22px 0}}.views{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}figure{{margin:0;background:#0b1119;border-radius:9px;overflow:hidden}}img{{width:100%;height:auto;display:block}}figcaption{{padding:6px 10px;color:#bfccda}}.warn{{color:#ffd27d}}.mono{{font:13px ui-monospace,monospace;color:#9eb4ca}}@media(max-width:760px){{.views{{grid-template-columns:1fr}}header,main{{padding:14px}}}}</style><header><h1>{esc(data['source']['name'])}</h1><p>{len(parts)} деталей · {len(cards)} кандидатних груп · джерело збережене без змін</p><nav>{toc}</nav></header><main>{notes}{''.join(sections)}<p>Рендер Blender EEVEE · один обмежений запуск {seconds:.2f} с · генерація HTML після нього.</p></main></html>'''
    out_html=out/('catalog-'+''.join(ch for ch in data['source']['name'].split()[0] if ch.isdigit())+'.html');out_html.write_text(doc,encoding='utf-8')
    print(json.dumps({'html':str(out_html),'cards':len(cards),'images':len(cards)*3,'blender_seconds':seconds,'html_bytes':out_html.stat().st_size},ensure_ascii=False))
if __name__=='__main__':main()
