#!/usr/bin/env python3
"""Render one source LXF as a private, evidence-labelled Studio/LDraw catalogue."""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

from lego_prepare import read_lxf
from lego_geometry_diagnostic import AXIS, mpd_root_rows, mul, mv, rotation, transpose, run as audit

TOOLS=Path(__file__).resolve().parent
LDRAW=Path('/Applications/Studio 2.0/ldraw')
MAPPING=Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json')
COLORS=Path('/Applications/Studio 2.0/data/ldraw_lxfv56.xml')
BLENDER=Path('/Applications/Blender.app/Contents/MacOS/Blender')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def predicted_row(part,ldraw,color,mapping,correction=None):
    R=tuple(tuple(part['matrix'][i][j] for j in range(3)) for i in range(3))
    t=tuple(part['matrix'][i][3] for i in range(3))
    if correction:
        r=mul(mul(mul(AXIS,R),correction['C']),AXIS)
        pos=tuple(25*mv(AXIS,t)[i]+mv(mul(AXIS,R),correction['d'])[i] for i in range(3))
    elif mapping:
        inv=transpose(rotation(mapping['rotation']))
        base=mul(mul(AXIS,R),inv)
        r=mul(base,AXIS)
        offset=mv(base,tuple(float(mapping['translation'][k]) for k in 'xyz'))
    else:
        r=mul(mul(AXIS,R),AXIS)
        offset=(0,0,0)
    if not correction:pos=tuple(25*mv(AXIS,t)[i]-offset[i] for i in range(3))
    nums=(*pos,*(r[i][j] for i in range(3) for j in range(3)))
    return ['1',color,*[f'{n:.6f}' for n in nums],ldraw]


def build_rows(source,studio,control_source,control_mpd):
    parts=source['parts'];source_ids=[p['id'] for p in parts]
    source_lookup={p['id']:p for p in parts}
    if studio:
        rows=mpd_root_rows(studio)[0]
        if len(rows)!=len(parts):raise ValueError('whole-set Studio MPD is not paired by Part order')
        return rows,{'mode':'whole_studio_mpd','control_parts':len(rows),'provisional_parts':[]}
    mapping=json.loads(MAPPING.read_text());by={}
    correction_rows=json.loads((TOOLS/'lego-geometry-corrections.json').read_text())['entries']
    corrections={(x['design_id'],x['ldraw']):x for x in correction_rows}
    for row in mapping:
        if row.get('type')=='transformation':
            key=(str(row.get('ldd',{}).get('designId')),row.get('ldraw',{}).get('filename','').lower())
            by.setdefault(key,[]).append(row)
    colors={}
    for mat in ET.parse(COLORS).getroot().iter('Material'):
        colors.setdefault(mat.get('lego'),mat.get('ldraw'))
    control={}
    if control_source and control_mpd:
        cp=read_lxf(control_source)[0]['parts'];cr=mpd_root_rows(control_mpd)[0]
        if len(cp)!=len(cr):raise ValueError('control LXF/MPD count mismatch')
        for part,row in zip(cp,cr):
            if part['id'] not in source_ids:raise ValueError('control has foreign part '+part['id'])
            original=source_lookup[part['id']]
            for field in ('design_id','materials_raw','decoration_raw','bones'):
                if part[field]!=original[field]:raise ValueError('control changed source '+field+' at '+part['id'])
            control[part['id']]=row
    rows=[];provisional=[]
    for part in parts:
        pid=part['id'];design=part['design_id']
        if pid in control:
            rows.append(control[pid]);continue
        material=part['materials_raw'].split(',')[0]
        if material not in colors:raise ValueError('unknown LEGO colour '+material+' at '+pid)
        exact=design+'.dat'
        flex=design in ('55668','76270') and len(part['bones'])>1
        if flex:ldraw='76260.dat' if design=='55668' else '76270.dat'
        else:ldraw=exact
        if not flex:
            alternatives=[name for did,name in corrections if did==design and name!=exact]
            if len(alternatives)==1:
                exact_file=next(((LDRAW/root/exact) for root in ('parts','UnOfficial/parts')
                                 if (LDRAW/root/exact).exists()),None)
                if exact_file and 'alias of '+alternatives[0] in exact_file.read_text(errors='replace').lower():
                    ldraw=alternatives[0]
        if not any((LDRAW/root/ldraw).exists() for root in ('parts','UnOfficial/parts')):
            raise ValueError('no exact source design LDraw geometry: '+pid+' '+ldraw)
        candidates=by.get((design,ldraw),[])
        signatures={json.dumps([r['rotation'],r['translation']],sort_keys=True) for r in candidates}
        record=candidates[0] if len(signatures)==1 else None
        if record is None and not flex:
            alias_choices=[]
            for (did,name),records in by.items():
                if did!=design or name==ldraw:continue
                alias=next(((LDRAW/root/name) for root in ('parts','UnOfficial/parts')
                            if (LDRAW/root/name).exists()),None)
                if alias is None:continue
                body=alias.read_text(errors='replace').lower()
                if ('0 ~moved to '+design.lower()) in body and (' 1 16 0 0 0 1 0 0 0 1 0 0 0 1 '+exact) in body:
                    sig={json.dumps([r['rotation'],r['translation']],sort_keys=True) for r in records}
                    if len(sig)==1:alias_choices.append((name,records[0]))
            if len(alias_choices)==1:ldraw,record=alias_choices[0]
        if record is None:
            provisional.append({'part_id':pid,'design_id':design,'ldraw':ldraw,
                                'reason':'no unambiguous exact Studio transform mapping; source pose with unverified local origin'})
        rows.append(predicted_row(part,ldraw,colors[material],record,corrections.get((design,ldraw))))
    return rows,{'mode':'source_with_paired_studio_control','control_parts':len(control),
                 'provisional_parts':provisional}


def image(path):
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('--studio-mpd',type=Path)
    ap.add_argument('--control-source',type=Path);ap.add_argument('--control-mpd',type=Path)
    ap.add_argument('--groups',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--timeout',type=int,default=180);ap.add_argument('--force',action='store_true')
    a=ap.parse_args();start=time.monotonic();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.timeout<=0:raise ValueError('timeout must be positive')
    if bool(a.control_source)!=bool(a.control_mpd):raise ValueError('partial control needs both LXF and MPD')
    groups=json.loads(a.groups.read_text())
    source,_=read_lxf(a.source);parts=source['parts'];lookup={p['id']:i for i,p in enumerate(parts)}
    if groups['source_sha256']!=sha(a.source):raise ValueError('group override source SHA mismatch')
    if not groups.get('review_groups'):raise ValueError('no review groups')
    selections=[];seen=[]
    for spec in groups['review_groups']:
        ids=list(dict.fromkeys(pid for ref in spec['component_refs']
                               for pid in source['connected_candidates'][int(ref.split(':')[1])]))
        if spec.get('only_part_ids'):
            selected=set(spec['only_part_ids'])
            if not selected.issubset(ids):raise ValueError('only_part_ids outside component '+spec['id'])
            ids=[pid for pid in ids if pid in selected]
        if spec.get('exclude_part_ids'):
            excluded=set(spec['exclude_part_ids'])
            if not excluded.issubset(ids):raise ValueError('exclude_part_ids outside component '+spec['id'])
            ids=[pid for pid in ids if pid not in excluded]
        if not ids or any(pid not in lookup for pid in ids):raise ValueError('empty/foreign group '+spec['id'])
        seen+=ids;selections.append({'id':spec['id'],'part_indices':[lookup[pid] for pid in ids]})
    if len(seen)!=len(set(seen)) or set(seen)!=set(lookup):raise ValueError('review groups must partition LXF Part IDs')
    input_files=[a.source,a.groups,MAPPING,COLORS,TOOLS/'lego_catalog_corrected.py',
                 TOOLS/'blender/render_studio_mpd_control.py',TOOLS/'lego_flex_geometry.py',
                 TOOLS/'lego-geometry-corrections.json']
    input_files += [p for p in (a.studio_mpd,a.control_source,a.control_mpd) if p]
    key=hashlib.sha256(''.join(sha(p) for p in input_files).encode()).hexdigest()
    stage_path=out/'stage.json'
    if not a.force and stage_path.exists() and (out/'catalog.html').exists():
        stage=json.loads(stage_path.read_text())
        if stage.get('status')=='PASS' and stage.get('cache_key')==key:
            print(json.dumps({'status':'CACHE_HIT','output':str(out/'catalog.html')},ensure_ascii=False));return
    rows,provenance=build_rows(source,a.studio_mpd,a.control_source,a.control_mpd)
    mpd_path=out/'paired-catalog.mpd';mpd_path.write_text('0 FILE paired-catalog.mpd\n'+'\n'.join(' '.join(r) for r in rows)+'\n0 NOFILE\n')
    overrides=groups if 'poses' in groups else (
        json.loads((a.groups.parent/'overrides-source.json').read_text())
        if (a.groups.parent/'overrides-source.json').exists() else {})
    issue_by_part={x['part_id']:[] for x in provenance['provisional_parts']}
    for x in provenance['provisional_parts']:issue_by_part[x['part_id']].append(x['reason'])
    if a.studio_mpd:
        diagnostic=audit(a.source,MAPPING,a.studio_mpd)['studio_mpd']
        if not diagnostic.get('paired_by_order'):raise ValueError('full Studio MPD order not supported by measured transforms')
        for row in diagnostic['outlier_transforms']:
            issue_by_part.setdefault(row['part_id'],[]).append('LXF↔Stud.io rotation/placement outside original tolerance')
        for row in diagnostic['mapping_not_comparable']:
            issue_by_part.setdefault(row['part_id'],[]).append('LXF↔Stud.io part mapping unverified: '+row['kind'])
    for issue in groups.get('geometry_exceptions',[]):
        for pid in issue['part_ids']:
            if pid not in lookup:raise ValueError('exception has foreign part '+pid)
            issue_by_part.setdefault(pid,[]).append(issue['reason'])
    geometry=source['mechanical_candidates']
    selection={'part_indices':list(range(len(parts))),'source_ids':[p['id'] for p in parts],
               'catalog_groups':selections,'diagnostic_light_background':True,
               'highlight_part_ids':sorted(issue_by_part)}
    (out/'selection.json').write_text(json.dumps(selection,indent=2,ensure_ascii=False)+'\n')
    data={'source_sha256':sha(a.source),'studio_provenance':provenance,
          'production_status':'BLOCKED_REVIEW_REQUIRED' if issue_by_part else 'CANDIDATE_ONLY',
          'source_pose':'LXF Bone matrices unchanged; no neutral or animation pose generated',
          'part_count':len(parts),'parts':parts,'groups':[],
          'issues_by_part':issue_by_part,
          'poses':overrides.get('poses',[]),'mechanical_nodes':overrides.get('mechanisms',[]),
          'mechanical_candidates':geometry}
    for spec,selected in zip(groups['review_groups'],selections):
        ids=[parts[i]['id'] for i in selected['part_indices']]
        joints=[j['id'] for j in geometry if set(j['members'])&set(ids)]
        data['groups'].append({**spec,'part_ids':ids,'part_count':len(ids),
                               'mechanical_candidate_ids':joints,
                               'geometry_issue_part_ids':[pid for pid in ids if pid in issue_by_part]})
    (out/'catalog-data.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    stage={'status':'RUNNING','cache_key':key,'analysis_seconds':round(time.monotonic()-start,3)}
    stage_path.write_text(json.dumps(stage,indent=2)+'\n')
    cmd=[str(BLENDER),'--background','--factory-startup','--python-exit-code','1',
         '--python',str(TOOLS/'blender/render_studio_mpd_control.py'),'--',
         str(a.source),str(mpd_path),str(LDRAW),str(out/'selection.json'),str(out)]
    bt=time.monotonic()
    with (out/'blender.log').open('w') as stream:
        proc=subprocess.Popen(cmd,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait();stage['status']='TIMEOUT'
            stage_path.write_text(json.dumps(stage,indent=2)+'\n')
            raise RuntimeError(f'Blender exceeded {a.timeout}s; no retry; see {out/"blender.log"}')
    stage['blender_seconds']=round(time.monotonic()-bt,3)
    if code:
        stage['status']='FAIL';stage['exit_code']=code;stage_path.write_text(json.dumps(stage,indent=2)+'\n')
        raise RuntimeError(f'Blender exit {code}; no retry; see {out/"blender.log"}')
    render=json.loads((out/'render-result.json').read_text())
    if render['parts_with_geometry']!=len(parts) or len(render['groups'])!=len(selections) or render['unconfirmed_flex']:
        raise ValueError('catalog render lost geometry or flex surface')
    css='''body{font:16px system-ui;max-width:1500px;margin:25px auto;padding:0 18px;background:#edf2f6;color:#172431}h1,h2{margin:22px 0 10px}.notice{padding:12px;background:#fff1d5;border-left:5px solid #c9781d}.card{background:#fff;padding:14px;margin:16px 0;border:1px solid #bfccd4}.views{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}img{width:100%;display:block;background:#dce7ee}figcaption{font-weight:700;margin:6px 0}.context{max-width:760px}summary{cursor:pointer}code{font-size:13px}@media(max-width:800px){.views{grid-template-columns:1fr}}'''
    page='<!doctype html><html lang="uk"><meta charset="utf-8"><title>'+html.escape(groups['title'])+'</title><style>'+css+'</style><h1>'+html.escape(groups['title'])+'</h1>'
    page+='<p class="notice"><b>ВИРОБНИЧИЙ ІМПОРТ ЗАБЛОКОВАНО ДО ОГЛЯДУ ВИНЯТКІВ.</b> '+html.escape(groups['intro'])+' Кольори вибраної групи — оригінальні LEGO/LDraw; сірий у контексті — решта набору. Масштаб 0,32 одиниці/шип залишається кандидатом. Художня поза LXF збережена; рухи та анімації не призначено.</p>'
    page+='<p>'+str(len(parts))+' Part · '+str(len(selections))+' груп огляду · '+str(len(issue_by_part))+' Part із відкритими геометричними питаннями. Групи спираються на LXF Rigid/Joint, форму виправленого MPD/LDraw та джерельні описи; це не затвердження ігрових споруд.</p>'
    for group in data['groups']:
        gid=group['id'];warnings=[pid+': '+', '.join(issue_by_part[pid]) for pid in group['geometry_issue_part_ids']]
        page+='<section class="card"><h2>'+html.escape(group['name'])+'</h2><p><b>'+str(group['part_count'])+' Part</b> · '+html.escape(group['relationship'])+' · '+html.escape(group['status'])+' · '+str(len(group['mechanical_candidate_ids']))+' джерельних механічних зв’язків</p>'
        page+='<p>'+html.escape(group.get('evidence',''))+'</p>'
        if warnings:page+='<p class="notice"><b>Геометричні винятки:</b> '+html.escape('; '.join(warnings[:15]))+(f' … ще {len(warnings)-15}' if len(warnings)>15 else '')+'</p>'
        page+='<div class="views">'
        for suffix,label in (('a','Ракурс A'),('b','Ракурс B')):
            page+='<figure><figcaption>'+label+'</figcaption><img src="'+image(out/(gid+'-'+suffix+'.png'))+'"></figure>'
        page+='</div><figure class="context"><figcaption>Місце у всьому наборі</figcaption><img src="'+image(out/(gid+'-context.png'))+'"></figure>'
        page+='<details><summary>Part ID, механічні зв’язки та винятки</summary><p><code>'+html.escape(', '.join(group['part_ids']))+'</code></p><p>Joint: <code>'+html.escape(', '.join(group['mechanical_candidate_ids']))+'</code></p><p>'+html.escape('; '.join(warnings))+'</p></details></section>'
    page+='<script type="application/json" id="catalog-data">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script></html>'
    (out/'catalog.html').write_text(page)
    stage.update({'status':'PASS','total_seconds':round(time.monotonic()-start,3),'output':str(out/'catalog.html')})
    stage_path.write_text(json.dumps(stage,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(stage,ensure_ascii=False))


if __name__=='__main__':
    try:main()
    except Exception as exc:print('CORRECTED_CATALOG_FAIL:',exc,file=sys.stderr);sys.exit(1)
