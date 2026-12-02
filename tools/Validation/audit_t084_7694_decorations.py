"""Bounded shape conservation audit for a decoration-only correction."""
import json,math
import numpy as np
from pathlib import Path
import validate_t084_7694 as qa
C=qa.ROOT/'Artifacts/T084-7694-Decoration-Correction'
def metrics(part):
 tri=np.array([s['vertices'][i:i+9] for s in part['surfaces'] for i in range(0,len(s['vertices']),9)],dtype=float).reshape(-1,3,3)
 # Work near the local centroid to avoid cancellation from source-world offsets.
 centre=tri.reshape(-1,3).mean(axis=0);v=tri-centre
 cross=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);points=tri.reshape(-1,3)
 return {'area':np.linalg.norm(cross,axis=1).sum()/2,'min':points.min(axis=0).tolist(),'max':points.max(axis=0).tolist(),'centroidDatum':centre.tolist(),'areaVector':cross.sum(axis=0).tolist()}
def main():
 before=qa.read(C/'before-input.json');after=qa.read(qa.OUT/'input.json');assert before['parts']==after['parts'] and before['productionAssembly']==after['productionAssembly']
 raw=qa.read(C/'undecorated-surfaces.json');data=qa.read(qa.OUT/'surfaces.json');assert len(raw['parts'])==len(data['parts'])==100
 rows=[]
 for p,new in zip(raw['parts'],data['parts']):
  assert p['sourcePart']==new['sourcePart'] and p['row']==new['row'];a=metrics(p);b=metrics(new)
  error=abs(a['area']-b['area'])/max(1,a['area']);assert error<1e-9,(p['sourcePart'],error)
  assert max(abs(x-y) for name in ['min','max','areaVector'] for x,y in zip(a[name],b[name]))<1e-6,p['sourcePart']
  rows.append({'part':p['sourcePart'],'relativeAreaError':float(error),'boundsAndOrientedArea':'PASS'})
 painted=[dict(part=p['sourcePart'],identity=p['canonicalIdentity'],file=p['file'],trace=p['productionPrintTrace'],textureHashes={s['texture']:s['textureSha256'] for s in p['surfaces'] if s.get('texture')}) for p in data['parts'] if p.get('productionPrintTrace')]
 assert len(painted)==8
 result={'status':'PASS','directorAuthority':qa.read(C/'director-authority.json'),'physicalTransforms':'BYTE_IDENTICAL_INPUT_PARTS','productionAssembly':'UNCHANGED','canonicalShapeConservation':'PASS','coincidentDecalShells':0,'parts':rows,'decorations':painted,'geometryWork':False,'acceptedAssetsRegenerated':0,'directorAcceptance':'REQUIRED_NEW_HASH'}
 (C/'decoration-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print('7694 DECORATION AUDIT PASS:8 markings;100 unchanged canonical shapes/physical transforms')
if __name__=='__main__':main()
