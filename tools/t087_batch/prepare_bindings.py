#!/usr/bin/env python3
"""Source-provenance bindings to immutable accepted triangles. No export/rebuild.
Exact faces bind directly; decimated faces bind by their existing source surface.
Only the finite approved mechanical groups below can move.
"""
import hashlib,json,struct,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from rework_profiles import configure
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/Validation'))
from validate_t084_production_pilot import accessor
GROUPS={
 '1277': [('SawFeedLeft',[30],[-.48,.352,.238],'feed'),('SawFeedRight',[31],[.48,.352,.238],'feed')],
 '7301': [('WheelRightRear',[12,13],[.64,.32,.33],'wheel'),('WheelLeftRear',[15,16],[-.64,.32,.33],'wheel'),('WheelLeftFront',[18,19],[-.64,.32,-.63],'wheel'),('WheelRightFront',[21,22],[.64,.32,-.63],'wheel')],
 '7302': [('LegLeft',list(range(20,25)),[-.854,.751,-.764],'legLeft'),('LegRight',list(range(25,30)),[.854,.751,-.764],'legRight')],
 '4940': [('FootLeft',list(range(78,96))+[99],[-.96,1.776,-1.488],'skiLeft'),('FootRight',list(range(101,119))+[126],[.96,1.776,-1.488],'skiRight'),*[(f'LinkLeft{i}',[96+i],[-.96,1.776,-2.128+i*.64],'linkLeft') for i in range(3)],*[(f'LinkRight{i}',[119+i],[.96,1.776,-2.128+i*.64],'linkRight') for i in range(3)],('Drill',['factory-72040'],[0,2.466,.784],'drill')],
 '7694': [('WheelFront',[39,40],[.032,1.12,-3.137],'wheel'),('WheelRight',[62,63],[3.385,1.168,3.057],'wheel'),('WheelLeft',[61,64],[-3.385,1.168,3.057],'wheel')],
 '5617': [('EmitterTips',[3,19],[0,0,0],'emitter')],
 '1195': [('Lamps',[2,3,12],[0,0,0],'lamp')],
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def face_key(t):return tuple(sorted(tuple(round(float(x),5) for x in p) for p in t))
def distances(p,t):
 # Distance to a finite triangle (plane interior or closest edge), vectorized.
 a,b,c=t[:,0],t[:,1],t[:,2];ab=b-a;ac=c-a;ap=p-a
 n=np.cross(ab,ac);nn=np.sum(n*n,axis=1);d=np.sum(ap*n,axis=1)/np.maximum(nn,1e-30)
 q=p-d[:,None]*n;aq=q-a
 aa=np.sum(ab*ab,axis=1);bb=np.sum(ab*ac,axis=1);cc=np.sum(ac*ac,axis=1)
 u=(cc*np.sum(aq*ab,axis=1)-bb*np.sum(aq*ac,axis=1))/np.maximum(aa*cc-bb*bb,1e-30)
 v=(aa*np.sum(aq*ac,axis=1)-bb*np.sum(aq*ab,axis=1))/np.maximum(aa*cc-bb*bb,1e-30)
 result=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001),d*d*nn,np.inf)
 for x,y in [(a,b),(b,c),(c,a)]:
  e=y-x;f=np.clip(np.sum((p-x)*e,axis=1)/np.maximum(np.sum(e*e,axis=1),1e-30),0,1)
  result=np.minimum(result,np.sum((p-x-f[:,None]*e)**2,axis=1))
 return result

def main():
 ledger=json.loads((ROOT/'GodotClient/Assets/T084Batch/review-ledger.json').read_text())+json.loads((ROOT/'GodotClient/Assets/T084Batch/review-7694.json').read_text())
 entries=[]; evidence={}
 previous={e['Key']:e for e in json.loads((ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json').read_text())} if '--units' in sys.argv else {}
 old_evidence=json.loads((ROOT/'Artifacts/T087-Correction-2026-10-12/bindings-evidence.json').read_text()) if previous else {}
 for e in ledger:
  num=e['Key'].split(':')[0]
  if num not in {'1195','1277','4920','4940','5617','7300','7301','7302','7303','7311','7691','7694','7695'}:continue
  directory=ROOT/('Artifacts/T084-Production-7694' if num=='7694' else 'Artifacts/T084-Production-Batch/'+num)
  if previous and num not in sys.argv[sys.argv.index('--units')+1].split(','):
   entries.append(previous[e['Key']])
   if num in old_evidence:evidence[num]=old_evidence[num]
   continue
  surface=json.loads((directory/'surfaces.json').read_text());origin=np.array(json.loads((directory/'generation-report.json').read_text())['originLdraw'])
  groups=[dict(Name=n,SourceParts=[f'{num}:part:{p}' if isinstance(p,int) else f'{num}:part:{p}' for p in ids],Pivot=[pivot[0],pivot[1],-pivot[2]],Motion=motion) for n,ids,pivot,motion in GROUPS.get(num,[]) ]
  groups,profile=configure(num,groups,surface,origin)
  asset=json.loads((ROOT/("Content/Presentation/Assets/"+e["Key"].split(":")[1]+".asset.json")).read_text())
  assert asset["coordinateContract"]["godotForward"]==profile["Forward"] and asset["coordinateContract"]["godotUp"]==profile["Up"]
  parts=[];exact={}
  for part in surface['parts']:
   gid=next((i+1 for i,g in enumerate(groups) if part['sourcePart'] in g['SourceParts']),0)
   triangles=np.concatenate([(np.array(sf['vertices']).reshape(-1,3,3)-origin)*np.array([-.016,-.016,.016]) for sf in part['surfaces']])
   tokens={sf['colour'].strip().replace('_','') for sf in part['surfaces']}
   parts.append((part['sourcePart'],gid,triangles,triangles.min(axis=(0,1)),triangles.max(axis=(0,1)),tokens))
   for sf in part['surfaces']:
    token=sf['colour'].strip().replace('_','')
    for tri in (np.array(sf['vertices']).reshape(-1,3,3)-origin)*np.array([-.016,-.016,.016]):exact.setdefault((token,face_key(tri)),set()).add(gid)
  for group in groups:
   points=np.concatenate([p[2].reshape(-1,3) for p in parts if p[0] in group['SourceParts']])
   group['Minimum']=points.min(axis=0).tolist();group['Maximum']=points.max(axis=0).tolist()
  raw=(ROOT/e['RawGlb'].replace('res://','GodotClient/')).read_bytes();jl=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+jl]);blob=raw[28+jl:]
  bindings=[];counts=[];maxerr=0;ambiguous=0
  for mesh in g['meshes']:
   lod=[];counter=[0]*(len(groups)+1)
   for primitive in mesh['primitives']:
    vertices=np.array(accessor(g,blob,primitive['attributes']['POSITION']));idx=np.array(accessor(g,blob,primitive['indices'])).reshape(-1,3);triangles=vertices[idx]
    labels=[];token=g['materials'][primitive['material']]['name'].split('_LEGO_')[1]
    for tri in triangles:
     ids=exact.get((token,face_key(tri)))
     if ids is not None and len(ids)==1:label=next(iter(ids))
     else:
      center=tri.mean(axis=0)
      candidates=[p for p in parts if token in p[5] and np.all(center>=p[3]-.009) and np.all(center<=p[4]+.009)]
      # No mechanical part nearby: retain the original static surface.
      if not any(p[1] for p in candidates):label=0
      else:
       scored=[(max(float(distances(v,p[2]).min()) for v in tri),p[1]) for p in candidates]
       scored.sort();distance,label=scored[0];maxerr=max(maxerr,distance**.5)
       if distance>.009**2:raise ValueError((num,'source surface not found',center.tolist(),distance**.5))
       if len(scored)>1 and abs(scored[1][0]-distance)<1e-12 and scored[1][1]!=label:ambiguous+=1
     labels.append(label);counter[label]+=1
    lod.append(labels)
   bindings.append(lod);counts.append(counter)
  assert all(all(row[k]>0 for k in range(1,len(groups)+1)) for row in counts),(num,'empty LOD group',counts)
  entries.append(dict(e,Groups=groups,Bindings=bindings,Profile=profile))
  evidence[num]=dict(trianglesByLodGroup=counts,sourceSurfaceMaximumDistance=maxerr,coincidentContactFaces=ambiguous,sourceSurfaceSha256=sha(directory/'surfaces.json'),glbSha256=e['GlbSha256'])
  print(num,counts,'maxDistance',maxerr,'contactTies',ambiguous,flush=True)
 path=ROOT/'GodotClient/Assets/T084Batch/t087-bindings.json';path.write_text(json.dumps(entries,separators=(',',':'))+'\n')
 (ROOT/'Artifacts/T087-Correction-2026-10-12-R2/bindings-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
if __name__=='__main__':main()
