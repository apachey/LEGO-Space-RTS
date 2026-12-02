"""Only rear43720/43721 turbine inks mirrored in their existing physical UVs."""
from pathlib import Path
from prepare import read,write,sha
import sticker_ink_review2 as previous

def paint(folder):
 previous.paint(folder)
 d=read(folder/'surfaces.json');changed=[]
 for p in d['parts']:
  if p['file'] not in ('43720.dat','43721.dat'):continue
  for s in p['surfaces']:
   if 'texture' not in s:continue
   assert 'wedge-' in s['texture']
   for i in range(0,len(s['uv']),2):s['uv'][i]=1-s['uv'][i]
  p['productionPrintTrace']['thirdReviewMirror']='U -> 1-U on rear z40 only; geometry,normals and other decorations unchanged';changed.append(p['sourcePart'])
 assert len(changed)==2
 d['productionAppearance']['rearTurbineMirrorToolSha256']=sha(Path(__file__));write(folder/'surfaces.json',d)
if __name__=='__main__':
 import sys
 paint(Path(sys.argv[1]))
