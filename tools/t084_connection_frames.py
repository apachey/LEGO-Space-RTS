#!/usr/bin/env python3
"""Read-only LDraw primitive-frame inspection for bounded T084 evidence.

Coaxial candidates are geometric witnesses, not automatic ownership or identity
decisions. Canonical primitives retain their own datum and axis; transformed
shell vertices and spatial proximity are never treated as connector frames.
"""
from pathlib import Path
import math

IDENTITY = [[1., 0., 0., 0.], [0., 1., 0., 0.], [0., 0., 1., 0.], [0., 0., 0., 1.]]
PRIMITIVES = {'peghole.dat', 'connhole.dat', 'confric.dat', 'connect.dat',
              'conpin1.dat', 'conpin2.dat', 'axlehol8.dat'}


def compose(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def reference(row):
    f = row.split()
    if not f or f[0] != '1' or len(f) < 15:
        raise ValueError('LDraw type-1 reference required')
    v = list(map(float, f[2:14]))
    return [[*v[3+i*3:6+i*3], v[i]] for i in range(3)] + [[0., 0., 0., 1.]], f[14].replace('\\', '/').lower()


def unit(v):
    n = math.sqrt(sum(x*x for x in v))
    if n < 1e-12:
        raise ValueError('zero connector axis')
    return [x/n for x in v]


def primitives(root, name, placement=None, evidence_files=None, stack=()):
    name = name.replace('\\', '/').lower()
    if name in stack:
        raise ValueError('cyclic LDraw dependency')
    path = next((p for p in [root/'parts'/name, root/'p'/name] if p.is_file()), None)
    if path is None:
        raise FileNotFoundError(name)
    if evidence_files is not None:
        import hashlib
        evidence_files[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    placement = placement or IDENTITY
    result = []
    for line in path.read_text(errors='strict').splitlines():
        if not line.startswith('1 '):
            continue
        local, child = reference(line)
        world = compose(placement, local)
        if child in PRIMITIVES:
            if evidence_files is not None:
                import hashlib
                primitive = next((p for p in [root/'parts'/child,root/'p'/child] if p.is_file()),None)
                if primitive is None:
                    raise FileNotFoundError(child)
                evidence_files[str(primitive)] = hashlib.sha256(primitive.read_bytes()).hexdigest()
            result.append({'primitive': child, 'datum': [world[i][3] for i in range(3)],
                           'axis': unit([world[i][1] for i in range(3)]),
                           'parent': name, 'reference': line})
        elif child.startswith('s/') or '/s/' in child or child.endswith('.dat') and (root/'parts'/child).exists():
            result += primitives(root, child, world, evidence_files, stack+(name,))
    return result


def coaxial(a, b):
    alignment = abs(sum(x*y for x, y in zip(a['axis'], b['axis'])))
    delta = [b['datum'][i]-a['datum'][i] for i in range(3)]
    axial = sum(x*y for x, y in zip(delta, a['axis']))
    radial = math.sqrt(sum((delta[i]-axial*a['axis'][i])**2 for i in range(3)))
    return {'axis_alignment': alignment, 'radial_residual_ldu': radial, 'axial_offset_ldu': axial}
