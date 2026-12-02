"""Triangle contacts are diagnostics, not a physical LEGO acceptance verdict.

Uses part placements directly; hidden Blender collection world matrices can be
stale on load. Near flex seams and stud/axle clutch contacts need classification.
"""
import collections, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).parent))
from repair_eagle import ART, OLD, construction, record

def scan(rows, cat):
    cache = {}
    parts = []
    for i, p in enumerate(rows):
        name = p['mould']
        if name not in cache:
            v = cat[name]['vertices']
            cache[name] = [Vector((v[k]/20, v[k+2]/20, -v[k+1]/20)) for k in range(0, len(v), 3)]
        rotation = Matrix(p['basis']) if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']), 'XYZ').to_matrix()
        vertices = [rotation @ (v-Vector(p['datum'])) + Vector(p['position']) for v in cache[name]]
        faces = [(k,k+1,k+2) for k in range(0,len(vertices),3)]
        parts.append(dict(index=i, semantic=p['semantic'], mould=name, position=p['position'],
                          low=[min(v[k] for v in vertices) for k in range(3)],
                          high=[max(v[k] for v in vertices) for k in range(3)],
                          tree=BVHTree.FromPolygons(vertices, faces)))
    pairs = []
    for i, a in enumerate(parts):
        for b in parts[i+1:]:
            overlap = [min(a['high'][k],b['high'][k])-max(a['low'][k],b['low'][k]) for k in range(3)]
            if min(overlap) < .00625:
                continue
            if a['semantic'] == b['semantic'] and ('Route' in a['semantic'] or 'Terminal_' in a['semantic']):
                # Only immediate neighbouring flexible seams are exempted.
                if math.dist(a['position'], b['position']) < .95:
                    continue
            hits = a['tree'].overlap(b['tree'])
            if hits:
                pairs.append(dict(a=a['index'], b=b['index'], sa=a['semantic'], sb=b['semantic'], ma=a['mould'], mb=b['mould'], overlapStuds=overlap, trianglePairs=len(hits)))
    count = collections.Counter()
    for p in pairs:
        tags = ['SourceFrame' if p[x].startswith('7690_verified') else p[x] for x in ('sa','sb')]
        count[' / '.join(sorted(tags))] += 1
    result = dict(parts=len(parts), surfacePairs=len(pairs), groups=dict(count), pairs=pairs,
                  partBounds=[{k:v for k,v in p.items() if k!='tree'} for p in parts],
                  meaning='Surface intersections require manual stud/clutch/hole classification. Containment without surface crossing is not excluded by this diagnostic.')
    return result

def run():
    before = '--before' in sys.argv
    rows = json.loads((OLD / 'assembly.json').read_text()) if before else construction(record()).parts
    cat = json.loads((ART / 'mould-catalog-v3.json').read_text())['moulds']
    result = scan(rows, cat)
    name = 'source-before' if before else 'repair-preflight'
    (ART / (name+'-contacts.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(name, result['parts'],result['surfacePairs'])
    for name, n in result['groups'].items():
        if name != 'SourceFrame / SourceFrame':
            print(n,name)

if __name__ == '__main__':
    run()
