"""Reconstruct verified LXF Flex-System hoses from their Bone frames.

Coordinates are source LDD units. No set-specific placements are stored here.
The profile values are checked against the installed LDraw definitions before use.
"""
from __future__ import annotations

import math
from pathlib import Path


# Source IDs and observed Stud.io exports; dimensions come from the LDraw files.
HOSES = {
    '55668': {'ldraw': '76260.dat', 'segments': 16, 'length_ldu': 160},
    '76270': {'ldraw': '76270.dat', 'segments': 34, 'length_ldu': 340},
}
OUTER_RADIUS_LDU = 4.0
INNER_RADIUS_LDU = 2.0
LDU_PER_LDD = 25.0


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _norm(a):
    n = math.sqrt(_dot(a, a))
    if n < 1e-8:
        raise ValueError('degenerate LXF Bone frame')
    return tuple(x/n for x in a)


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def profile_for(part, studio_ref, ldraw_root):
    """Fail closed if the source/Studio pair or installed LDraw profile differs."""
    profile = HOSES.get(part['design_id'])
    if profile is None:
        raise ValueError(f"unsupported flexible designID {part['design_id']} ({part['id']})")
    if studio_ref.lower() != profile['ldraw']:
        raise ValueError(f"flex mapping mismatch {part['id']}: {studio_ref} != {profile['ldraw']}")
    if len(part['bones']) != profile['segments']+1:
        raise ValueError(f"flex Bone count mismatch {part['id']}")
    root = Path(ldraw_root)/'parts'
    body = (root/profile['ldraw']).read_text(errors='replace').lower()
    length = profile['length_ldu']
    if f'0 {length} 0 -1 0 0 0 -1 0 0 0 1 u9053.dat' not in body:
        raise ValueError(f"LDraw endpoint definition changed: {profile['ldraw']}")
    if f'0 1 0 1 0 0 0 {length-2} 0 0 0 1 77.dat' not in body:
        raise ValueError(f"LDraw segment definition changed: {profile['ldraw']}")
    end = (root/'u9053.dat').read_text(errors='replace').lower()
    segment = (root/'77.dat').read_text(errors='replace').lower()
    if '4 4-4cyli.dat' not in segment or '2 4-4cyli.dat' not in segment or '4-4ring1.dat' not in end:
        raise ValueError('LDraw Flex-System cross-section definition changed')
    return profile


def sweep(part, profile, sides=16):
    """Return hollow tube with true Bone positions, orientation, and end annuli."""
    bones = part['bones']
    points = [tuple(b['matrix'][i][3] for i in range(3)) for b in bones]
    length_ldu = sum(math.dist(a, b)*LDU_PER_LDD for a, b in zip(points, points[1:]))
    if abs(length_ldu-profile['length_ldu']) > 0.05:
        raise ValueError(f"flex length mismatch {part['id']}: {length_ldu:.4f} LDU")
    radii = (OUTER_RADIUS_LDU/LDU_PER_LDD, INNER_RADIUS_LDU/LDU_PER_LDD)
    vertices=[];frames=[]
    for i,bone in enumerate(bones):
        m=bone['matrix']
        tangent=_norm(tuple(m[j][0] for j in range(3)))
        direction=_norm(tuple(points[min(i+1,len(points)-1)][j]-points[max(i-1,0)][j] for j in range(3)))
        terminal_connector_frame = i == len(bones)-1 and abs(_dot(tangent,direction)) < 0.05
        if terminal_connector_frame:
            # LXF stores the far socket frame quarter-turned: its local Z is
            # the hose tangent, while local Y stays the cross-section normal.
            tangent=direction
        elif _dot(tangent,direction)<0.95:
            raise ValueError(f"flex Bone tangent disagrees with path {part['id']} bone {i}")
        normal=tuple(m[j][1] for j in range(3))
        normal=_norm(tuple(normal[j]-_dot(normal,tangent)*tangent[j] for j in range(3)))
        binormal=_norm(_cross(tangent,normal))
        if not terminal_connector_frame and _dot(binormal,tuple(m[j][2] for j in range(3)))<0.95:
            raise ValueError(f"flex Bone handedness mismatch {part['id']} bone {i}")
        frames.append((tangent,normal,binormal))
        for radius in radii:
            for k in range(sides):
                angle=2*math.pi*k/sides
                vertices.append(tuple(points[i][j]+radius*(math.cos(angle)*normal[j]+math.sin(angle)*binormal[j]) for j in range(3)))
    faces=[];stride=2*sides
    for i in range(len(bones)-1):
        for k in range(sides):
            nxt=(k+1)%sides
            o=i*stride; n=(i+1)*stride
            faces.append((o+k,o+nxt,n+nxt,n+k))
            faces.append((o+sides+k,n+sides+k,n+sides+nxt,o+sides+nxt))
    for k in range(sides):
        nxt=(k+1)%sides;last=(len(bones)-1)*stride
        faces.append((nxt,k,sides+k,sides+nxt))
        faces.append((last+k,last+nxt,last+sides+nxt,last+sides+k))
    return {'vertices':vertices,'faces':faces,'length_ldu':length_ldu,
            'endpoints_ldd':[points[0],points[-1]],'frames':frames,
            'outer_radius_ldu':OUTER_RADIUS_LDU,'inner_radius_ldu':INNER_RADIUS_LDU,
            'profile_ldraw':profile['ldraw'],'source_part_id':part['id']}
