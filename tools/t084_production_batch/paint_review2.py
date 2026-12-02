"""Shared physical-face correction for the second review, versioned separately.

Accepted Martian p01 meshes use native LDraw ink and never enter this path.
Exact reference ink is flattened to a finite palette; no lit photo is exported.
"""
import math
from pathlib import Path
from PIL import Image,ImageFilter
import paint as baseline
from prepare import LIBRARY,read,write,sha
from world_rows import frame,mv
from paint import PALETTE,SIZE,subtract,cross,dot
MARS=('30529pr0004','30529pr0005','30529pr0010')
def facets(file):
 out=[]
 for line in (LIBRARY/'parts'/file).read_text().splitlines():
  t=line.split()
  if not t or t[0] not in ('3','4'):continue
  vv=[list(map(float,t[k:k+3])) for k in range(2,len(t),3)]
  out.append(vv[:3])
  if len(vv)==4:out.append([vv[0],vv[2],vv[3]])
 return out
FRONT=facets('30529.dat')
def on_front(v):
 for a,b,c in FRONT:
  u=subtract(b,a);w=subtract(c,a);q=subtract(v,a);n=cross(u,w);nn=dot(n,n)
  if abs(dot(q,n))>math.sqrt(nn)*.002:continue
  uu,uw,ww=dot(u,u),dot(u,w),dot(w,w);den=uu*ww-uw*uw
  x=(dot(q,u)*ww-dot(q,w)*uw)/den;y=(dot(q,w)*uu-dot(q,u)*uw)/den
  if x>=-.0001 and y>=-.0001 and x+y<=1.0001:return True
 return False

def marking(ref):
 assert sha(ref['file'])==ref['sha256'];im=Image.open(ref['file']).convert('RGB');cid=ref['part']
 if cid in MARS:
  # Same native-front rectification for all three exact patterns. Separate
  # decorated identities retain their exact eyebrows/mask/freckles/devices.
  im=im.crop((24,49,478,409)).resize((SIZE,SIZE),Image.Resampling.BILINEAR)
  pixels=im.load();black=Image.new('L',im.size);bp=black.load()
  for y in range(SIZE):
   for x in range(SIZE):
    r,g,b=pixels[x,y];bp[x,y]=255 if r<65 and g<105 and b<105 else 0
  near=black.filter(ImageFilter.MaxFilter(21));np=near.load()
  out=Image.new('RGB',im.size,PALETTE['DarkTurquoise']);op=out.load()
  for y in range(SIZE):
   for x in range(SIZE):
    r,g,b=pixels[x,y];name='DarkTurquoise'
    if bp[x,y]:name='Black'
    elif r>g*1.12 and r>b*1.12 and r>75:name='DarkOrange'
    elif cid=='30529pr0010' and r>115 and g>135 and b<g*.8:name='Lime'
    elif max(r,g,b)-min(r,g,b)<55 and r>g*.7:
     if min(r,g,b)>170:
      # Preserve whites inside eyes/respirator and the exact0004 freckles;
      # isolated specular glare on an unprinted nose is not LEGO ink.
      freckles=cid=='30529pr0004' and .48<y/SIZE<.8 and (x/SIZE<.4 or x/SIZE>.6)
      if np[x,y] or freckles:name='White'
     else:name='LightGrey' if g>105 else 'DarkBluishGrey'
    op[x,y]=PALETTE[name]
  return out
 # Exact sheet crops include only the individual sticker, not neighbours.
 box={'wedge-right':(90,180,160,219),'wedge-left':(178,180,248,219),
      'tile-strip':(75,124,258,163),'fin-both-sides':(207,56,292,115)}[ref['region']]
 return im.crop(box).resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def physical_face(file,lv):
 c=[sum(v[i] for v in lv)/3 for i in range(3)]
 if file=='30529.dat':return all(on_front(v) for v in lv)
 if file in ('43720.dat','43721.dat'):return all(abs(v[2]+40)<.002 for v in lv)
 if file=='44661.dat':return all(abs(abs(v[0])-3)<.002 for v in lv) and all(v[0]*lv[0][0]>0 for v in lv)
 if file=='2431.dat':return all(abs(v[1])<.002 for v in lv)
 raise AssertionError(file)
def uv(file,v,side):
 if file=='30529.dat':return ((v[0]+17.33)/34.66,1-(v[1]-v[2]+40.67)/40.75)
 if file in ('43720.dat','43721.dat'):
  # Front end-cap, not the long outside slope: official step7.
  return ((v[0]/20 if file=='43720.dat' else (v[0]+20)/20),1-v[1]/24)
 if file=='2431.dat':return ((v[0]+40)/80,1-(v[2]+10)/20)
 if file=='44661.dat':
  # Fin marking stays upright and readable on both sides; each physical
  # face has its own handed frame, so lettering is never mirrored.
  return ((v[2]+10)/58 if side>0 else 1-(v[2]+10)/58,-v[1]/40)
 raise AssertionError(file)

def paint(folder):
 data=read(folder/'surfaces.json');custom={};co={}
 for p in data['parts']:
  if p.get('productionPrint',{}).get('part') in MARS or p.get('productionPrint',{}).get('part','').startswith('7695stk01-'):
   custom[p['sourcePart']]=p.pop('productionPrint')
  if 'coMoldReference' in p:co[p['sourcePart']]=p.pop('coMoldReference')
 write(folder/'surfaces.json',data);baseline.paint(folder);data=read(folder/'surfaces.json')
 for part in data['parts']:
  pid=part['sourcePart']
  if part['file'] in ('58844.dat','58845.dat'):
   assert part['row'].split()[1]=='34'
   assert all(s['colour'].strip().replace('_','')=='TransGreen' and abs(s['linearRGBA'][3]-128/255)<.001 for s in part['surfaces']),part['surfaces'][0]['colour']
  if pid in co:
   ref=co[pid];part['coMoldReference']=ref
   part['productionCoMoldTrace']={'referenceSha256':ref['sha256'],'referenceUrl':ref['url'],'method':'DIRECTOR_CONFIRMED_LDCONFIG_TRANS_GREEN34_COMPLETE_VISIBLE_BODY','physicalShape':'LEGO_LDD58844','photographicTextureExported':False,'coincidentDecalShells':0}
  if pid not in custom:continue
  ref=custom[pid];part['productionPrint']=ref;cid=ref['part'];im=marking(ref)
  if cid not in MARS:
   allowed=['White','Black','Red','Orange','DarkBluishGrey','LightGrey'];pal=Image.new('P',(1,1));pal.putpalette(sum((list(PALETTE[n]) for n in allowed),[])+[0]*(768-3*len(allowed)))
   im=im.quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB')
  texture=folder/('ink-'+cid+'.png');im.save(texture,compress_level=9)
  pos,rot=frame(part['row']);inv=list(map(list,zip(*rot)));out=[];count=0
  for s in part['surfaces']:
   un={k:v for k,v in s.items() if k not in ('vertices','normals')};un.update(vertices=[],normals=[])
   pr=dict(colour='Print'+cid+s['colour'].replace('_',''),linearRGBA=[1,1,1,1],doubleSided=s['doubleSided'],vertices=[],normals=[],uv=[],texture=str(texture.resolve()),textureSha256=sha(texture))
   for j in range(0,len(s['vertices']),9):
    vv=[s['vertices'][k:k+3] for k in range(j,j+9,3)];lv=[mv(inv,subtract(v,pos)) for v in vv]
    eligible=physical_face(part['file'],lv);dest=pr if eligible else un
    dest['vertices'].extend(s['vertices'][j:j+9]);dest['normals'].extend(s['normals'][j:j+9])
    if eligible:pr['uv'].extend(sum((list(uv(part['file'],v,lv[0][0])) for v in lv),[]));count+=1
   out.extend(s for s in (un,pr) if s['vertices'])
  assert count>0,(pid,part['file']);part['surfaces']=out
  part['productionPrintTrace']={'referenceSha256':ref['sha256'],'referenceUrl':ref['url'],'method':'SECOND_REVIEW_EXACT_MARKING_CANONICAL_PHYSICAL_FACE_RECTIFICATION','paintedTriangles':count,'photographicTextureExported':False,'coincidentDecalShells':0}
 data['productionAppearance']={'printedElements':sum('productionPrint' in p for p in data['parts']),'authoringToolSha256':sha(Path(__file__))}
 write(folder/'surfaces.json',data);print('Second review physical-face/material correction',folder.name)
if __name__=='__main__':
 import sys
 paint(Path(sys.argv[1]))
