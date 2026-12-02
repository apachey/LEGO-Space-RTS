"""Measured, source-native part transform preflight for the three exemplars."""
import json,math
from pathlib import Path
from architecture import build,IDS
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13'
def mul(x,y):return [[sum(x[i][k]*y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def run():
 r=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'];cat=json.loads((ART/'mould-catalog-v3.json').read_text())['moulds'];results=[];errors=[]
 for d in r:
  if d['identity']['stableId'] not in IDS:continue
  a=build(d);missing=set(p['mould'] for p in a.parts)-set(cat);assert not missing,missing
  identities=[(p['mould'],tuple(p['position']),tuple(p['rotation']),str(p.get('basis')),tuple(p['datum']),p['parent']) for p in a.parts];assert len(identities)==len(set(identities)),a.id
  extrema=[]
  for p in a.parts:
   x,y,z=[math.radians(x) for x in p['rotation']];rx=[[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]];ry=[[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]];rz=[[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]];m=p.get('basis',mul(mul(rz,ry),rx));v=cat[p['mould']]['vertices'];points=[]
   for i in range(0,len(v),3):
    q=[v[i]/20-p['datum'][0],v[i+2]/20-p['datum'][1],-v[i+1]/20-p['datum'][2]];points.append([sum(m[k][j]*q[j] for j in range(3))+p['position'][k] for k in range(3)])
   b=[(min(v[k] for v in points),max(v[k] for v in points)) for k in range(3)];extrema.append((p['semantic'],b))
   if b[2][0]<-.001:errors.append([a.id,p['semantic'],'below ground',b[2][0]])
  b=[(min(e[1][k][0] for e in extrema),max(e[1][k][1] for e in extrema)) for k in range(3)];print(a.id,len(a.parts),b)
  half=[len(d['contentBuilding']['footprintMask'][0])/.32,len(d['contentBuilding']['footprintMask'])/.32]
  for k in range(2):
   if b[k][0]<-half[k]-.001 or b[k][1]>half[k]+.001:errors.append([a.id,'mask bounds',k,b[k]])
  results.append(dict(id=a.id,parts=len(a.parts),boundsStuds=b))
 (ART/'v3-preflight.json').write_text(json.dumps(dict(status='FAIL' if errors else 'PASS',entries=results,errors=errors),indent=2)+'\n');print('PREFLIGHT',errors);assert not errors
if __name__=='__main__':run()
