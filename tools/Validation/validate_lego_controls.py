#!/usr/bin/env python3
"""Validate only the three private controls; no library-wide traversal/import."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_prepare import digest,load,validate,validate_lod_membership

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('controls',type=Path)
args=ap.parse_args()
for s,count,comps in [('4910',48,[29,19]),('7647',246,[59,11,170,1,1,1,1,2]),('7317',1591,[1,307,142,690,2,5,65,1,277,89,5,5,1,1])]:
    out=args.controls/s/'source-analysis';data=json.loads((out/'prepared.json').read_text());src=Path(data['source']['path'])
    assert digest(src)==data['source']['sha256'],s+' source changed'
    fresh,_=load(src)
    assert len(fresh['parts'])==count and fresh['parts']==data['parts'],s+' inventory/coordinates changed'
    assert [len(c) for c in fresh['connected_candidates']]==comps,s+' connectivity changed'
    assert fresh['mechanical_candidates']==data['mechanical_candidates'],s+' mechanical links changed'
    assert fresh['authored_groups']==data['authored_groups'],s+' authored groups changed'
    assert all(validate(data,data['manual']).values())
    print(s+' SOURCE PASS parts='+str(count)+' links='+str(len(data['mechanical_candidates'])))
out=args.controls/'4910/blender-preparation';data=json.loads((out/'prepared.json').read_text());result=json.loads((out/'blender-result.json').read_text())
assert digest(data['source']['path'])==data['source']['sha256']
assert result['part_count']==48 and all(result['checks'].values())
assert digest(out/'prepared.blend')==result['blend_sha256']
assert (out/'preview.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
assert all(Path(p).is_file() and digest(p)==h for p,h in result['library_parts_sha256'].items())
assert sum(g['relationship']=='figure' for g in data['manual']['assemblies'])==9
assert all(not p['transforms'] for p in data['manual']['poses'])
assert not any(p['design_id'].split('.')[0] in ('30162',) for p in data['parts'])  # actual binocular ID is 30162
meshes=[{'source_members':[o['source_id']],'mechanical_nodes':json.loads(o['merge_key'].split('|',1)[1])} for o in result['objects']]
assert validate_lod_membership(data,meshes)
print('4910 BLENDER PASS saved geometry, IDs, pose, coordinates, mechanical ownership; no binocular; neutral remains pending')
