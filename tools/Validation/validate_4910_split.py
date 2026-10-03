#!/usr/bin/env python3
"""Validate private 4910 assembly split outputs and their Blender evidence."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'Artifacts/SourceModelAudit/4910'

def fail(msg):
    print('4910 SPLIT AUDIT: FAIL '+msg,file=sys.stderr); raise SystemExit(1)

def identity(m):
    return isinstance(m,list) and len(m)==4 and all(len(r)==4 for r in m) and all(abs(m[r][c]-(1.0 if r==c else 0.0))<1e-7 for r in range(4) for c in range(4))

def main():
    split=json.loads((BASE/'4910_split_report.json').read_text())
    if split.get('status')!='SPLIT_CONFIRMED' or split.get('root_placements')!=48: fail('set-level split is incomplete')
    if sorted(split['assemblies'][n]['source_part_placements'] for n in ('HoverScout','Station'))!=[19,29]: fail('expected independent 29-part Scout and 19-part station')
    if abs(split['assemblies']['HoverScout']['source_part_placements']+split['assemblies']['Station']['source_part_placements']-48): fail('assembly part counts do not conserve source placements')
    for name in ('HoverScout','Station'):
        data=json.loads((BASE/f'4910_{name}_T081.json').read_text())
        for ext,magic in (('blend',b'BLENDER'),('png',b'\x89PNG\r\n\x1a\n')):
            p=BASE/f'4910_{name}_T081.{ext}'
            if not p.is_file() or p.stat().st_size==0 or p.read_bytes()[:len(magic)]!=magic: fail(f'{p.name} missing or malformed')
        if data['assembly']!=name or data['missing_parts']: fail(f'{name} import identity/references failed')
        if data['root_location']!=[0.0,0.0,0.0] or data['root_rotation_euler']!=[0.0,0.0,0.0] or data['root_scale']!=[1.0,1.0,1.0]: fail(f'{name} root transform is not identity')
        if not identity(data['root_matrix_world']): fail(f'{name} root world matrix is not identity')
        if not all(identity(o['matrix_world']) for o in data['mesh_object_world_matrices']): fail(f'{name} mesh matrices are not identity')
        if not all(v is True for v in data['checks'].values()): fail(f'{name} contains failed geometry/origin/matrix checks')
        if sum(data['source_part_color_counts'].values())!=data['source_part_placements']: fail(f'{name} color inventory count mismatch')
        d=data['bounds_blender_world_units']; b=data['bounds_after_root_origin']
        if not (abs(b['min'][2])<1e-7 and abs((b['max'][2]-b['min'][2])-d['Z'])<1e-6): fail(f'{name} ground placement/dimensions mismatch')
    scout=json.loads((BASE/'4910_HoverScout_T081.json').read_text())
    vec=scout.get('scout_forward_blender_vector',[])
    if scout['scout_forward_source_axis']!='-Z' or len(vec)!=3 or abs(vec[0])>1e-7 or abs(vec[1]-.016)>1e-6 or abs(vec[2])>1e-7: fail('Scout forward vector is not verified as Blender +Y')
    evidence=scout.get('source_forward_evidence',{})
    if evidence.get('pilot_reference_part')!='3815.dat (hips)' or evidence.get('control_console_part')!='2342.dat' or evidence.get('horizontal_source_axis')!='-Z' or evidence.get('source_origin_delta_ldu_xyz',[0,0,0])[2]>=-20: fail('Scout forward does not have local construction evidence')
    if scout['pilot_part_placements']!=11 or scout['pilot_dimensions_blender_world_units']['Z']<=0: fail('pilot is not isolated for size measurement')
    comp=json.loads((BASE/'4910_HoverScout_vs_Production.json').read_text())
    if comp.get('game_lod')!='Close' or not all(v>0 for v in comp['game_dimensions_blender_world_units'].values()): fail('game GLB measurement is incomplete')
    image=BASE/'4910_HoverScout_vs_Production.png'
    if not image.is_file() or image.read_bytes()[:8]!=b'\x89PNG\r\n\x1a\n': fail('comparison render missing')
    print('4910 SPLIT AUDIT: PASS parts=29+19 axes=+Y/+Z matrices=identity pilot=11 comparison=GLB-Close')

if __name__=='__main__': main()
