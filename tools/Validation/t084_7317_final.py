#!/usr/bin/env python3
"""One bounded, self-contained 7317 final geometry review; no set classification."""
from __future__ import annotations

import argparse
import base64
from collections import defaultdict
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

TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS))
from lego_prepare import read_lxf
from lego_geometry_diagnostic import AXIS, mpd_root_rows, mul, mv, rotation, run as audit, transpose
from lego_flex_geometry import profile_for, sweep

ROOT=Path.home()/'Documents/LEGO-Space-RTS-Source-Models'
BASE=ROOT/'Preparation/T084-controls/7317/geometry-diagnosis'
SOURCE=BASE/'7317-large-module-control.lxf'
FULL=ROOT/'Life_on_Mars/7317 - Aero Tube Hangar/7317.lxf'
MPD=BASE/'7317-large-module-studio.mpd'
MAPPING=Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json')
LDRAW=Path('/Applications/Studio 2.0/ldraw')
FLEX_IDS={'part:450','part:759','part:773','part:1018','part:1098'}
PRINT_BASES={('3069','3069bpc1.dat'):'3069b.dat',
             ('3039','3039pc9.dat'):'3039.dat',
             ('3070','3070bp07.dat'):'3070b.dat'}


def ldu_world(v):
    return [v[0]*.016,-v[2]*.016,-v[1]*.016]


def ldd_world(v):
    return [v[0]*.4,v[2]*.4,v[1]*.4]


def matrix_parts(part,row,mapping):
    R=tuple(tuple(part['matrix'][i][j] for j in range(3)) for i in range(3))
    t=tuple(part['matrix'][i][3] for i in range(3))
    sr=tuple(tuple(float(row[5+i*3+j]) for j in range(3)) for i in range(3))
    st=tuple(float(row[i]) for i in (2,3,4))
    candidates=[x for x in mapping if x.get('type')=='transformation' and
                str(x.get('ldd',{}).get('designId'))==part['design_id'] and
                x.get('ldraw',{}).get('filename','').lower()==row[-1].lower()]
    if len(candidates)!=1:raise ValueError('one mapping row required for '+part['id'])
    rec=candidates[0];Ai=transpose(rotation(rec['rotation']))
    pr=mul(mul(mul(AXIS,R),Ai),AXIS)
    correction=mv(mul(mul(AXIS,R),Ai),tuple(float(rec['translation'][k]) for k in 'xyz'))
    pt=tuple(25*mv(AXIS,t)[i]-correction[i] for i in range(3))
    return {'source_ldd_matrix':part['matrix'],
            'mapping_rotation_vector_degrees':rec['rotation'],
            'mapping_translation_ldu':rec['translation'],
            'predicted_mpd_ldu':{'origin':pt,'rotation':pr},
            'actual_mpd_ldu':{'origin':st,'rotation':sr},
            'translation_error_ldu':math.dist(pt,st),
            'rotation_max_abs_error':max(abs(pr[i][j]-sr[i][j]) for i in range(3) for j in range(3))}


def refs(name):
    for root in (LDRAW/'parts',LDRAW/'UnOfficial/parts'):
        path=root/name
        if path.exists():
            return {w[-1].replace('\\','/').lower() for raw in path.read_text(errors='replace').splitlines()
                    if (w:=raw.split(maxsplit=14)) and len(w)==15 and w[0]=='1'}
    raise ValueError('missing LDraw part '+name)


def closest_linked_joint(full,part_id,point):
    pairs=[]
    for joint in full['mechanical_candidates']:
        if part_id not in joint['members'] or len(joint['members'])<2:continue
        for pos in joint['connection_points_source']:
            pairs.append((math.dist(point,pos),joint,pos))
    if not pairs:raise ValueError('no authored attachment joint for '+part_id)
    distance,joint,pos=min(pairs,key=lambda x:x[0])
    return {'distance_ldd':distance,'joint_id':joint['id'],'joint_world':ldd_world(pos),
            'other_parts':[p for p in joint['members'] if p!=part_id][:8]}


def image(path):
    blob=base64.b64encode(Path(path).read_bytes()).decode('ascii')
    return '<img src="data:image/png;base64,'+blob+'">'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'Preparation/T084-controls/7317/geometry-final')
    ap.add_argument('--timeout',type=int,default=90)
    a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.timeout<=0:raise ValueError('timeout must be positive')
    start=time.monotonic();data,_=read_lxf(SOURCE);full,_=read_lxf(FULL);rows,_=mpd_root_rows(MPD)
    parts=data['parts'];lookup={p['id']:i for i,p in enumerate(parts)}
    if len(parts)!=len(rows) or len(parts)!=690:raise ValueError('control part count changed')
    report=audit(SOURCE,MAPPING,MPD)
    if not report['studio_mpd']['paired_by_order']:raise ValueError('MPD/LXF order not corroborated')
    mapping=json.loads(MAPPING.read_text())
    details={pid:matrix_parts(parts[lookup[pid]],rows[lookup[pid]],mapping)
             for pid in ('part:903','part:923')}
    if details['part:923']['translation_error_ldu']>.5 or details['part:923']['rotation_max_abs_error']>.05:
        raise ValueError('axis-angle decoding did not resolve part:923')
    if details['part:903']['translation_error_ldu']<=.5 and details['part:903']['rotation_max_abs_error']<=.05:
        raise ValueError('part:903 unexpectedly resolved; review report logic')
    # Do not treat all non-comparable mappings as one class. Verify common mold
    # subfiles for prints, and repeated local placement for missing mappings.
    variants=[];groups=defaultdict(list)
    for row in report['studio_mpd']['mapping_not_comparable']:
        i=lookup[row['part_id']];p=parts[i];w=rows[i]
        key=(p['design_id'],w[-1].lower(),p['decoration_raw'])
        R=tuple(tuple(p['matrix'][j][k] for k in range(3)) for j in range(3))
        t=tuple(p['matrix'][j][3] for j in range(3))
        st=tuple(float(w[j]) for j in (2,3,4))
        local=mv(mul(transpose(R),AXIS),tuple(st[j]-25*mv(AXIS,t)[j] for j in range(3)))
        sr=tuple(tuple(float(w[5+j*3+k]) for k in range(3)) for j in range(3))
        pr=mul(mul(AXIS,R),AXIS)
        groups[key].append({'part_id':p['id'],'local_offset_ldu':local,
                            'rotation_error':max(abs(pr[j][k]-sr[j][k]) for j in range(3) for k in range(3))})
    for key,items in groups.items():
        design,ldraw,decoration=key
        mean=tuple(sum(x['local_offset_ldu'][i] for x in items)/len(items) for i in range(3))
        drift=max(math.dist(x['local_offset_ldu'],mean) for x in items)
        common=[];base=PRINT_BASES.get((design,ldraw))
        if base:common=sorted(refs(ldraw)&refs(base))
        if base and any(x.startswith('s/') for x in common):kind='print_only_same_mold'
        elif decoration:kind='shape_variant_underside'
        elif len(items)>=2 and drift<.001:kind='missing_map_repeated_placement'
        else:kind='missing_map_singleton'
        if any(x['rotation_error']>.05 for x in items):raise ValueError('unmapped rotation differs: '+str(key))
        variants.append({'design_id':design,'ldraw':ldraw,'decoration':decoration,'count':len(items),
                         'part_ids':[x['part_id'] for x in items],'kind':kind,
                         'shared_mold_subfiles':[x for x in common if x.startswith('s/')],
                         'local_offset_ldu':mean,'max_offset_spread_ldu':drift,
                         'max_rotation_error':max(x['rotation_error'] for x in items)})
    totals={kind:sum(v['count'] for v in variants if v['kind']==kind) for kind in
            ('print_only_same_mold','shape_variant_underside','missing_map_repeated_placement','missing_map_singleton')}
    if totals!={'print_only_same_mold':11,'shape_variant_underside':1,
                'missing_map_repeated_placement':7,'missing_map_singleton':2}:
        raise ValueError('variant classification changed: '+repr(totals))
    flex=[];full_parts={p['id']:p for p in full['parts']}
    markers=[];focus=[]
    for pid,color in [('part:903',[1,.25,.05]),('part:923',[.55,.1,1])]:
        item=details[pid];actual=ldu_world(item['actual_mpd_ldu']['origin'])
        predicted=ldu_world(item['predicted_mpd_ldu']['origin'])
        markers.append({'id':pid+'-mpd','world':actual,'color':color,'radius':.11})
        if pid=='part:903':markers.append({'id':pid+'-lxf','world':predicted,'color':[.1,.9,1],'radius':.11})
        center=[(a+b)/2 for a,b in zip(actual,predicted)]
        focus.append({'name':pid.replace(':','-')+'-detail','center_world':center,
                      'ortho_scale':2.8 if pid=='part:903' else 2.2,
                      'marker_ids':[pid+'-mpd',pid+'-lxf'] if pid=='part:903' else [pid+'-mpd']})
    for pid in sorted(FLEX_IDS):
        i=lookup[pid];p=parts[i];surface=sweep(p,profile_for(p,rows[i][-1],LDRAW))
        if p['bones']!=full_parts[pid]['bones']:raise ValueError('control lost source Bone '+pid)
        ring_size=32;centers=[]
        for bone_index,bone in enumerate(p['bones']):
            ring=surface['vertices'][bone_index*ring_size:bone_index*ring_size+16]
            center=tuple(sum(v[j] for v in ring)/len(ring) for j in range(3))
            target=tuple(bone['matrix'][j][3] for j in range(3))
            centers.append(math.dist(center,target))
        if max(centers)>1e-6:
            raise ValueError('hose ring centerline differs from source Bones '+pid)
        ends=[]
        for name,bone in (('A',p['bones'][0]),('B',p['bones'][-1])):
            pos=tuple(bone['matrix'][j][3] for j in range(3))
            linked=closest_linked_joint(full,pid,pos)
            if linked['distance_ldd']>0.4001:raise ValueError('hose endpoint detached from authored joint '+pid+name)
            if math.dist(surface['endpoints_ldd'][0 if name=='A' else -1],pos)>1e-8:
                raise ValueError('hose surface endpoint drift '+pid+name)
            world=ldd_world(pos);marker_id=pid+'-'+name
            markers.append({'id':marker_id,'world':world,'color':[.05,.8,1],
                            'radius':.025,'focus_only':True})
            joint_id=marker_id+'-joint'
            markers.append({'id':joint_id,'world':linked['joint_world'],
                            'color':[1,.28,.12],'radius':.045,'focus_only':True})
            endpoint_index=0 if name=='A' else -1
            inward=surface['frames'][endpoint_index][0]
            sign=-1 if name=='A' else 1
            lateral=(-inward[2],inward[0],0)
            outward=[sign*inward[0]+.9*lateral[0],
                     sign*inward[2]+.9*lateral[1],sign*inward[1]+.35]
            focus.append({'name':'hose-'+pid.replace(':','-')+'-'+name,
                          'center_world':world,'ortho_scale':1.15,'direction':outward,
                          'isolate_flex_part_id':pid,
                          'marker_ids':[marker_id,joint_id]})
            ends.append({'name':name,'source_world':world,**linked})
        flex.append({'part_id':pid,'design_id':p['design_id'],'max_ring_center_error_ldd':max(centers),
                     'endpoints':ends,'path_length_ldu':surface['length_ldu']})
    selection={'part_indices':list(range(len(parts))),'source_ids':[p['id'] for p in parts],
               'studio_right_camera':True,'matched_mpd_reference':True,
               'diagnostic_light_background':True,'highlight_part_ids':['part:903','part:923'],
               'markers':markers,'focus_views':focus}
    (out/'selection.json').write_text(json.dumps(selection,indent=2,ensure_ascii=False)+'\n')
    analysis={'source_sha256':report['source_sha256'],'studio_mpd_sha256':report['studio_mpd']['sha256'],
              'axis_angle_confirmed_part923':details['part:923'],'unresolved_part903':details['part:903'],
              'variant_totals':totals,'variants':variants,'flex':flex,
              'audit':{'within_tolerance':report['studio_mpd']['within_tolerance'],
                       'fixed_transforms':report['studio_mpd']['fixed_transforms'],
                       'residual_outliers':report['studio_mpd']['outlier_transforms']}}
    (out/'analysis.json').write_text(json.dumps(analysis,indent=2,ensure_ascii=False)+'\n')
    stage={'analysis_seconds':round(time.monotonic()-start,3),'status':'RUNNING'}
    (out/'stage.json').write_text(json.dumps(stage,indent=2)+'\n')
    command=['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup',
             '--python-exit-code','1','--python',str(TOOLS/'blender/render_studio_mpd_control.py'),'--',
             str(SOURCE),str(MPD),str(LDRAW),str(out/'selection.json'),str(out)]
    blender_start=time.monotonic()
    with (out/'blender.log').open('w') as stream:
        proc=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait()
            raise RuntimeError(f'Blender timeout {a.timeout}s; no retry; see {out/"blender.log"}')
    stage['blender_seconds']=round(time.monotonic()-blender_start,3)
    if code:raise RuntimeError(f'Blender exit {code}; no retry; see {out/"blender.log"}')
    rendered=json.loads((out/'render-result.json').read_text())
    if rendered['parts_with_geometry']!=690 or len(rendered['flex_surfaces'])!=5 or not rendered['matched_reference_views']:
        raise ValueError('control render lost geometry or matched reference')
    if rendered['camera']['projection']!='ORTHO' or rendered['camera']['side_direction']!=[1,0,0]:
        raise ValueError('side view did not use Stud.io Right camera')
    if len(rendered['focus_views'])!=12:raise ValueError('missing close-up views')
    # One HTML, all images embedded. The old viewport is evidence of the camera
    # mismatch; the new primary pair renders exact MPD and repaired geometry
    # using one orthographic camera, target, scale, and projection.
    css='''body{font:16px system-ui;background:#edf2f6;color:#172431;max-width:1540px;margin:24px auto;padding:0 18px}h1,h2{margin:20px 0 10px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}figure{margin:0;background:#dce5eb;padding:10px;border:1px solid #b4c4ce}img{display:block;width:100%;background:#cbd8e2}figcaption{font-weight:700;margin-bottom:7px}table{border-collapse:collapse;width:100%;background:white}td,th{border:1px solid #cbd5de;padding:7px;text-align:left}code{background:#dfe7ee;padding:1px 4px}details{margin:12px 0}.callout{background:#fff1d5;padding:12px;border-left:5px solid #d88121}@media(max-width:820px){.pair{grid-template-columns:1fr}}'''
    doc='<!doctype html><html lang="uk"><meta charset="utf-8"><title>7317 — заключний контроль геометрії</title><style>'+css+'</style><h1>7317 · заключний контроль геометрії</h1>'
    doc+='<p>690 вихідних Part. Одна ортографічна камера для кожної пари: Front (0,−1,0), Stud.io Right (+1,0,0), спільні центр і масштаб '+str(round(rendered['camera']['ortho_scale'],3))+' world units. Геометрію не віддзеркалено. Перший кадр — точний MPD Stud.io; другий — той самий MPD для твердих деталей і вихідні LXF Bone для п’яти шлангів.</p>'
    doc+='<p class="callout">Старе дзеркальне бічне порівняння мало різні камери: Stud.io «Right» дивився з +X, попередній Blender «side» — з −X. Тепер напрямок, проєкція, центр і масштаб однакові. Жовтогаряча рамка/точка — part:903; фіолетова — part:923; блакитна точка — LXF-прогноз для part:903.</p>'
    for name,label in [('side','Right · головний контроль'),('front','Front · положення на споруді')]:
        doc+='<h2>'+label+'</h2><div class="pair"><figure><figcaption>Stud.io MPD · еталон розміщення твердих деталей</figcaption>'+image(out/('studio-mpd-'+name+'.png'))+'</figure><figure><figcaption>Blender · та сама камера, шланги з LXF Bone</figcaption>'+image(out/(name+'.png'))+'</figure></div>'
    doc+='<h2>Дві колишні розбіжності</h2><table><tr><th>Part</th><th>LXF→MPD за мапою</th><th>Статус</th></tr>'
    for pid in ('part:903','part:923'):
        x=details[pid];status='ВІДКРИТО: аліас 305→2335, інша локальна рама/початок' if pid=='part:903' else 'ВИПРАВЛЕНО: rotation є вектором осі-кута, а не кутами Ейлера'
        doc+='<tr><td>'+pid+'</td><td>'+f'{x["translation_error_ldu"]:.5f} LDU; матриця {x["rotation_max_abs_error"]:.6f}'+'</td><td>'+status+'</td></tr>'
    doc+='</table><div class="pair">'
    for pid in ('part:903','part:923'):
        x=details[pid];doc+='<figure><figcaption>'+pid+' · крупний вид на споруді</figcaption>'+image(out/(pid.replace(':','-')+'-detail.png'))+'<p>LXF матриця: <code>'+html.escape(json.dumps(x['source_ldd_matrix'],ensure_ascii=False))+'</code></p><p>Прогноз MPD: <code>'+html.escape(json.dumps(x['predicted_mpd_ldu'],ensure_ascii=False))+'</code></p><p>Фактичний MPD: <code>'+html.escape(json.dumps(x['actual_mpd_ldu'],ensure_ascii=False))+'</code></p></figure>'
    doc+='</div>'
    doc+='<h2>21 незіставне призначення</h2><p>11 деталей — той самий базовий LDraw-підмеш з іншим принтом; 1 деталь — видимо інший низ (4150 проти 14769p06); 7 деталей без мапи мають повторюваний однаковий локальний зсув; 2 без мапи зустрілися лише раз. Принт не блокує висновок про форму, але відмінний низ і відсутня мапа лишаються ризиком.</p><table><tr><th>designID → MPD</th><th>Part</th><th>Висновок</th><th>Спільний підмеш / локальний зсув LDU</th></tr>'
    labels={'print_only_same_mold':'Лише принт; форма базового підмеша спільна','shape_variant_underside':'Інший низ; форма потребує огляду','missing_map_repeated_placement':'Мапи немає; розміщення повторюється','missing_map_singleton':'Мапи немає; одиничний випадок'}
    for v in variants:
        evidence=', '.join(v['shared_mold_subfiles']) if v['shared_mold_subfiles'] else str(tuple(round(x,4) for x in v['local_offset_ldu']))
        doc+='<tr><td>'+html.escape(v['design_id']+' → '+v['ldraw'])+'</td><td>'+str(v['count'])+'</td><td>'+labels[v['kind']]+'</td><td>'+html.escape(evidence)+'</td></tr>'
    doc+='</table>'
    doc+='<h2>П’ять шлангів · кінці та зв’язки</h2><p>Середина кожного поперечного кільця поверхні збігається з відповідною Bone; обидва кінці збігаються з вихідними Bone. Крупні кадри ізолюють один шланг, щоб споруда не закривала кінець: блакитна точка — кінець шланга, помаранчева — найближча точка авторського з’єднання з іншою деталлю. Головні кадри вище показують місце цих шлангів у споруді. Максимальна відстань до зв’язку — один Bone-крок, 0,4 LDD = 10 LDU; це контроль положення, а не затвердження анімації.</p>'
    for hose in flex:
        doc+='<h3>'+hose['part_id']+' · '+str(round(hose['path_length_ldu']/20,2))+' шипів</h3><p>Максимальна похибка центральної траєкторії: '+f'{hose["max_ring_center_error_ldd"]:.9f}'+' LDD.</p><div class="pair">'
        for end in hose['endpoints']:
            filename='hose-'+hose['part_id'].replace(':','-')+'-'+end['name']+'.png'
            doc+='<figure><figcaption>Кінець '+end['name']+' · '+end['joint_id']+' · '+f'{end["distance_ldd"]:.4f}'+' LDD до зв’язку</figcaption>'+image(out/filename)+'<p>Інші Part вузла: '+html.escape(', '.join(end['other_parts']))+'</p></figure>'
        doc+='</div>'
    doc+='<p class="callout">Підсумок: part:903 і форма низу 4150→14769 залишаються невизначеними. Групи 7317 не затверджені. Дані вимірів: analysis.json; характеристики камери: render-result.json. Усі зображення вбудовані в цей HTML.</p></html>'
    (out/'comparison.html').write_text(doc)
    stage.update({'status':'PASS','total_seconds':round(time.monotonic()-start,3),
                  'output':str(out/'comparison.html')})
    (out/'stage.json').write_text(json.dumps(stage,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(stage,ensure_ascii=False))


if __name__=='__main__':
    try:main()
    except Exception as exc:print('T084_7317_FINAL_FAIL:',exc,file=sys.stderr);sys.exit(1)
