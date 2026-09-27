#!/usr/bin/env python3
"""Sidecar-driven production GLB checks, no extra dependencies."""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
from validate_m85_asset_pipeline import read_glb, descendants, triangle_count
ROOT=Path(__file__).resolve().parents[2]
RECORD=ROOT/'Content/Presentation/Assets/unit.rock_raiders.hover_scout.asset.json'

def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def local(node):
    if 'matrix' in node: return [[node['matrix'][j*4+i] for j in range(4)] for i in range(4)]
    x,y,z,w=node.get('rotation',[0,0,0,1]);s=node.get('scale',[1,1,1]);t=node.get('translation',[0,0,0])
    m=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[0]],
       [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[1]],
       [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[2]],[0,0,0,1]]
    for i in range(3):
        for j in range(3):m[i][j]*=s[j]
    return m

def bounds(g,idx):
    points=[]
    def visit(i,parent):
        node=g['nodes'][i];matrix=mul(parent,local(node))
        if 'mesh' in node:
            for p in g['meshes'][node['mesh']]['primitives']:
                a=g['accessors'][p['attributes']['POSITION']]
                for xyz in itertools.product(*zip(a['min'],a['max'])):
                    points.append([sum(matrix[r][c]*(*xyz,1)[c] for c in range(4)) for r in range(3)])
        for c in node.get('children',[]):visit(c,matrix)
    visit(idx,[[int(i==j) for j in range(4)] for i in range(4)])
    return {'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]}

def validate(r,g):
    assert (ROOT/r['sourceBlend']).is_file() and (ROOT/r['generator']).is_file()
    manifest=json.loads((ROOT/r['evidence']).read_text())
    for item in manifest['references']+manifest['derivedTargets']:
        assert hashlib.sha256((ROOT/item['file']).read_bytes()).hexdigest()==item['sha256']
    names={n['name']:i for i,n in enumerate(g['nodes'])};assert len(names)==len(g['nodes'])
    root=g['nodes'][names[r['rootNode']]]
    assert root.get('translation',[0,0,0])==[0,0,0]
    assert root.get('scale',[1,1,1])==[1,1,1]
    assert root.get('rotation',[0,0,0,1])==[0,0,0,1]
    assert root['extras']['stable_id']==r['stableId']
    assert r['review']['gameDirectorAcceptance']=='PENDING_VISUAL_REVIEW'
    assert set(m['name'] for m in g['materials'])==set(r['materialBindings'])
    for m in g['materials']:
        binding=r['materialBindings'][m['name']]
        assert m['pbrMetallicRoughness']['baseColorFactor']==binding['sourceColorLinear']
        assert binding['teamOnly']==('TeamTile' in m['name'])
    counts=[]
    for lod in r['lods']:
        idx=names[lod['root']];ns=descendants(g,idx);t=triangle_count(g,idx)
        assert lod['minimumTriangles']<=t<=lod['maximumTriangles']
        assert t==lod['triangles'];counts.append(t)
        meshes=[n for n in ns if 'mesh' in n]
        surfaces=sum(len(g['meshes'][n['mesh']]['primitives']) for n in meshes)
        assert len(meshes)<=lod['maximumMeshes'] and surfaces<=lod['maximumSurfaceDraws']
        assert len(meshes)==lod['meshes'] and surfaces==lod['surfaces']
        for n in meshes: assert n['name'].endswith('_'+lod['name']) and '_Micro_' not in n['name']
        b=bounds(g,idx)
        expected=r['visualBoundsWorldUnits']
        assert b['max'][0]-b['min'][0]<=expected['maximumWidth']+.001
        assert b['max'][1]<=expected['maximumHeight']+.001
        assert b['max'][2]-b['min'][2]<=expected['maximumLength']+.001
        for key in ['min','max']:
            assert all(abs(a-e)<.001 for a,e in zip(b[key],r['lodBounds'][lod['name']][key])),(lod['name'],b)
        for logical,path in r['pivotBindings'][lod['name']].items():
            node=g['nodes'][names[path]];assert node in ns
            geometry=[n for n in descendants(g,names[path]) if 'mesh' in n]
            assert geometry,('Empty pivot',path)
        assert all(g['materials'][p['material']]['name'] in r['materialBindings'] for n in meshes for p in g['meshes'][n['mesh']]['primitives'])
    assert counts[0]>counts[1]>counts[2]>0
    for n in r['requiredSockets']:assert n in names
    assert g['nodes'][names['Socket_Selection']].get('translation',[0,0,0])==[0,0,0]
    assert not g.get('images') and not g.get('textures')
    assert not any(n['name'].lower().endswith(('_col','_wheel','_rigid','_navmesh')) for n in g['nodes'])
    assert hashlib.sha256((ROOT/r['runtimeGlb']).read_bytes()).hexdigest()==r['glbSha256']
    params=(ROOT/(r['runtimeGlb']+'.import')).read_text()
    for p in ['meshes/generate_lods=false','nodes/root_scale=1.0','nodes/use_node_type_suffixes=false'] : assert p in params
    return counts

def main():
    r=json.loads(RECORD.read_text());g=read_glb(ROOT/r['runtimeGlb'])
    print('T084 STATIC: PASS triangles='+str(validate(r,g))+' source/root/bounds/pivots/sockets/materials/import/hash')
if __name__=='__main__':main()
