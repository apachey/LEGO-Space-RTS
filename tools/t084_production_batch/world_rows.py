"""Resolve tagged donor rows through the complete MPD assembly hierarchy.

Production-only. The pinned converter and frozen provenance are never modified.
Matching by source ref also disambiguates identical local limb rows in two crews.
"""
from collections import defaultdict
import math

IDENTITY=[[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]
def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,b):return [sum(a[i][j]*b[j] for j in range(3)) for i in range(3)]
def add(a,b):return [a[i]+b[i] for i in range(3)]
def frame(row):
    t=row.split() if isinstance(row,str) else row
    n=list(map(float,t[2:14]));return n[:3],[n[3+i*3:6+i*3] for i in range(3)]
def row(colour,position,rotation,file):
    values=position+sum(rotation,[])
    assert all(math.isfinite(v) for v in values)
    return '1 '+str(colour)+' '+' '.join(format(v,'.12g') for v in values)+' '+file
def world_rows(text):
    sections={};name=None;first=None
    for line in text.splitlines():
        if line.startswith('0 FILE '):
            name=line[7:];sections[name]=[];first=first or name
        elif name:sections[name].append(line.strip())
    result=defaultdict(list)
    def walk(name,position,rotation,chain):
        assert name not in chain,'Cyclic MPD subassembly'
        source=None
        for line in sections[name]:
            if line.startswith('0 !T084_SOURCE_REF '):source=line.split()[-1]
            if not line.startswith('1 '):continue
            t=line.split();p,r=frame(t);p=add(position,mv(rotation,p));r=mm(rotation,r)
            if t[14] in sections:
                walk(t[14],p,r,chain+[name]);source=None
            else:
                assert source is not None,('Untagged physical donor',name,line)
                result[source].append({'row':row(t[1],p,r,t[14]),'localRow':line,'parents':chain+[name]})
    walk(first,[0.,0.,0.],IDENTITY,[])
    return dict(result)
