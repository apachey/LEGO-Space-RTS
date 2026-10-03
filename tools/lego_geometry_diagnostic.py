#!/usr/bin/env python3
"""Measure LXF-to-Studio differences for one source, without importing geometry."""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

from lego_prepare import read_lxf

AXIS = ((1, 0, 0), (0, -1, 0), (0, 0, -1))  # LDD +Y up -> LDraw -Y up

def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))

def mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))

def transpose(a):
    return tuple(tuple(a[j][i] for j in range(3)) for i in range(3))

def rotation(values):
    # Stud.io mapping stores an axis-angle rotation vector in degrees, not
    # three Euler angles. E.g. (±69.28,±69.28,±69.28) has norm ~120 degrees.
    vector=tuple(math.radians(float(values[k])) for k in ('x','y','z'))
    angle=math.sqrt(sum(x*x for x in vector))
    if angle<1e-12:return ((1,0,0),(0,1,0),(0,0,1))
    x,y,z=(v/angle for v in vector);c=math.cos(angle);s=math.sin(angle);u=1-c
    return ((c+x*x*u,x*y*u-z*s,x*z*u+y*s),
            (y*x*u+z*s,c+y*y*u,y*z*u-x*s),
            (z*x*u-y*s,z*y*u+x*s,c+z*z*u))

def mpd_root_rows(path):
    text=Path(path).read_text(encoding='utf-8-sig',errors='replace')
    files={};current='(implicit)'
    for raw in text.splitlines():
        if raw.upper().startswith('0 FILE '):
            current=raw[7:].strip().replace('\\','/').lower()
            if current in files:raise ValueError('duplicate MPD subfile '+current)
            files[current]=[]
        elif raw.upper().startswith('0 NOFILE'):current='(implicit)'
        else:files.setdefault(current,[]).append(raw)
    files={k:v for k,v in files.items() if v}
    if not files:raise ValueError('empty MPD')
    main=next(iter(files));rows=[]
    for raw in files[main]:
        w=raw.split(maxsplit=14)
        if w and w[0]=='1':
            if len(w)!=15:raise ValueError('malformed root MPD type-1 row')
            rows.append(w)
    return rows,files

def flex_metrics(part):
    bs=part['bones'];points=[tuple(b['matrix'][i][3] for i in range(3)) for b in bs]
    if len(points)<2:return None
    length=sum(math.dist(a,b) for a,b in zip(points,points[1:]));chord=math.dist(points[0],points[-1]);a,b=points[0],points[-1]
    deviation=0.0
    if chord:
        for p in points:
            t=sum((p[i]-a[i])*(b[i]-a[i]) for i in range(3))/(chord*chord)
            deviation=max(deviation,math.dist(p,tuple(a[i]+t*(b[i]-a[i]) for i in range(3))))
    return {'part_id':part['id'],'design_id':part['design_id'],'bones':len(bs),
            'path_studs':round(length/0.8,4),'chord_studs':round(chord/0.8,4),
            'max_deviation_studs':round(deviation/0.8,4)}

def run(source, mapping_path, studio_mpd=None):
    source=Path(source);data,_=read_lxf(source);parts=data['parts']
    index=defaultdict(list)
    for row in json.loads(Path(mapping_path).read_text()):
        if row.get('type')=='transformation' and row.get('ldd',{}).get('designId') is not None:
            index[str(row['ldd']['designId'])].append(row)
    flex=[x for p in parts if (x:=flex_metrics(p)) is not None]
    unknown=[];ambiguous=[]
    for p in parts:
        names={x.get('ldraw',{}).get('filename','').lower() for x in index[p['design_id']]}
        names.discard('')
        if not names:unknown.append(p['id'])
        elif len(names)>1:ambiguous.append({'part_id':p['id'],'design_id':p['design_id'],'choices':len(names)})
    result={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_parts':len(parts),
            'connected_component_sizes':[len(x) for x in data['connected_candidates']],
            'unmapped_parts':unknown,'ambiguous_parts':ambiguous,'flexible_parts':flex,
            'geometry_status':'STUDIO_MPD_REQUIRED'}
    if studio_mpd is None:return result
    rows,files=mpd_root_rows(studio_mpd)
    result['studio_mpd']={'path':str(Path(studio_mpd).resolve()),'sha256':hashlib.sha256(Path(studio_mpd).read_bytes()).hexdigest(),
                          'root_placements':len(rows),'embedded_subfiles':len(files)-1}
    if len(rows)!=len(parts):
        result['studio_mpd']['alignment_error']='root placement count differs from LXF; source IDs cannot be paired by order'
        return result
    lossy_flex=[]
    for p,w in zip(parts,rows):
        if len(p['bones'])<2:continue
        metric=flex_metrics(p)
        ref=w[14].replace('\\','/').lower()
        if ref.endswith('.dat') and metric['max_deviation_studs']>0.1:
            lossy_flex.append({'part_id':p['id'],'studio_file':ref,
                               'max_deviation_studs':metric['max_deviation_studs'],
                               'reason':'Studio MPD uses one rigid .dat placement for a curved multi-Bone LXF Part'})
    result['studio_mpd']['lossy_flexible_parts']=lossy_flex
    correction_file=Path(__file__).with_name('lego-geometry-corrections.json')
    correction_data=json.loads(correction_file.read_text())
    corrections={(r['design_id'],r['ldraw']):r for r in correction_data['entries']}
    variant_file=Path(__file__).with_name('lego-variant-evidence.json')
    variants={(r['design_id'],r['ldraw'],r['decoration']):r for r in json.loads(variant_file.read_text())['entries']}
    compared=[];unmatched=[];fixed=[]
    for p,w in zip(parts,rows):
        name=w[14].replace('\\','/').lower();candidates=[r for r in index[p['design_id']]
                if r.get('ldraw',{}).get('filename','').lower()==name and r.get('rotation') and r.get('translation')]
        if len(candidates)!=1:
            variant=variants.get((p['design_id'],name,p['decoration_raw']))
            unmatched.append({'part_id':p['id'],'design_id':p['design_id'],'studio_file':name,
                              'mapping_rows':len(candidates),'source_decoration':p['decoration_raw'],
                              'kind':variant['kind'] if variant else 'unregistered_variant',
                              'status':'REVIEW_REQUIRED','evidence':variant['evidence'] if variant else None})
            continue
        rec=candidates[0];R=tuple(tuple(p['matrix'][i][j] for j in range(3)) for i in range(3));t=tuple(p['matrix'][i][3] for i in range(3));A=rotation(rec['rotation']);Ai=transpose(A)
        # Empirical Studio relation verified against the 4910 Studio MPD:
        # convert LDD positions to LDU (25:1), swap Y/Z signs, then apply local mapping correction.
        predicted_R=mul(mul(mul(AXIS,R),Ai),AXIS)
        correction=mv(mul(mul(AXIS,R),Ai),tuple(float(rec['translation'][k]) for k in ('x','y','z')))
        predicted_t=tuple(25*mv(AXIS,t)[i]-correction[i] for i in range(3))
        studio_t=tuple(float(w[i]) for i in range(2,5));studio_R=tuple(tuple(float(w[5+i*3+j]) for j in range(3)) for i in range(3))
        row={'part_id':p['id'],'design_id':p['design_id'],'studio_file':name,
             'translation_error_ldu':round(math.dist(predicted_t,studio_t),5),
             'rotation_max_abs_error':round(max(abs(predicted_R[i][j]-studio_R[i][j]) for i in range(3) for j in range(3)),6)}
        if row['translation_error_ldu']>0.5 or row['rotation_max_abs_error']>0.05:
            correction=corrections.get((p['design_id'],name))
            if correction:
                C=correction['C'];d=correction['d']
                recovered_R=mul(mul(mul(AXIS,R),C),AXIS)
                recovered_t=tuple(25*mv(AXIS,t)[i]+mv(mul(AXIS,R),d)[i] for i in range(3))
                verified={'part_id':p['id'],'design_id':p['design_id'],'studio_file':name,
                          'baseline_translation_error_ldu':row['translation_error_ldu'],
                          'baseline_rotation_max_abs_error':row['rotation_max_abs_error'],
                          'translation_error_ldu':round(math.dist(recovered_t,studio_t),5),
                          'rotation_max_abs_error':round(max(abs(recovered_R[i][j]-studio_R[i][j]) for i in range(3) for j in range(3)),6),
                          'correction_confidence':correction['confidence'],'evidence':correction['evidence']}
                if verified['translation_error_ldu']<=0.5 and verified['rotation_max_abs_error']<=0.05:
                    fixed.append(verified)
                    row['translation_error_ldu']=verified['translation_error_ldu']
                    row['rotation_max_abs_error']=verified['rotation_max_abs_error']
                    row['correction_applied']=True
        compared.append(row)
    passes=[r for r in compared if r['translation_error_ldu']<=0.5 and r['rotation_max_abs_error']<=0.05]
    order_supported=len(compared)/len(parts)>=0.85 and len(passes)/len(parts)>=0.80
    result['studio_mpd'].update({'paired_by_order':order_supported,'transforms_compared':len(compared),'within_tolerance':len(passes),
                                 'tolerance':{'translation_ldu':0.5,'rotation_max_abs':0.05},
                                 'correction_table':str(correction_file),'fixed_transforms':fixed,
                                 'variant_evidence_table':str(variant_file),
                                 'mapping_not_comparable':unmatched,
                                 'outlier_transforms':[r for r in compared if r not in passes]})
    if lossy_flex:result['geometry_status']='FLEX_POSE_LOST_IN_STUDIO_EXPORT'
    else:result['geometry_status']='REFERENCE_AVAILABLE_UNVERIFIED' if len(passes)!=len(parts) else 'TRANSFORMS_MATCH_REFERENCE'
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('source',type=Path);ap.add_argument('--studio-mpd',type=Path)
    ap.add_argument('--mapping',type=Path,default=Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json'))
    ap.add_argument('--output',type=Path);a=ap.parse_args();result=run(a.source,a.mapping,a.studio_mpd)
    if a.output:a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:result[k] for k in ('source_parts','geometry_status')},ensure_ascii=False),
          'unmapped',len(result['unmapped_parts']),'ambiguous',len(result['ambiguous_parts']),
          'flexible',len(result['flexible_parts']), 'studio',result.get('studio_mpd',{}).get('within_tolerance'))
if __name__=='__main__':
    try:main()
    except Exception as exc:print('GEOMETRY_DIAGNOSTIC_FAIL:',exc,file=sys.stderr);sys.exit(1)
