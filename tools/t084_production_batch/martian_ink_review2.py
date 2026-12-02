"""Flat reference-landmark traces, with one canonical Martian face projection.

The catalog photographs remain SHA-locked evidence only. Eye whites, respirator
vents and forehead/freckle marks are solid ink, without captured glare/shading.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import paint_review2 as physical
from prepare import sha,read,write,OUT,ROOT
P=physical.PALETTE;S=3
original=physical.marking
original_uv=physical.uv
def uv(file,v,side):
 if file=='30529.dat':return ((v[0]+19.11)/38.22,1-(v[1]-v[2]+40.67)/40.75)
 return original_uv(file,v,side)
def marking(ref):
 cid=ref['part']
 if cid not in physical.MARS:return original(ref)
 assert sha(ref['file'])==ref['sha256']
 im=Image.new('RGB',(500*S,500*S),P['DarkTurquoise']);d=ImageDraw.Draw(im)
 def poly(col,pts,outline=None):
  q=[(round(x*S),round(y*S)) for x,y in pts];d.polygon(q,fill=P[col])
  if outline:d.line(q+[q[0]],fill=P[outline],width=5*S,joint='curve')
 def ellipse(col,b,outline=None,width=5):d.ellipse(tuple(round(v*S) for v in b),fill=P[col],outline=P[outline] if outline else None,width=width*S)
 def line(col,pts,width=5):d.line([(round(x*S),round(y*S)) for x,y in pts],fill=P[col],width=width*S,joint='curve')
 def smoothpoly(col,pts,outline=None):
  q=[];n=len(pts)
  for i in range(n):
   a,b,c,e=[pts[k%n] for k in (i-1,i,i+1,i+2)]
   for j in range(24):
    t=j/24;q.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(-a[k]+3*b[k]-3*c[k]+e[k])*t*t*t) for k in range(2)))
  poly(col,q,outline)
 def eye(cx,cy,w=110,h=108):
  ellipse('White',(cx-w/2,cy-h/2,cx+w/2,cy+h/2),'Black')
  ellipse('Black',(cx-w*.28,cy-h*.4,cx+w*.30,cy+h*.47))
  ellipse('White',(cx-4,cy-2,cx+9,cy+20))
  # Teal upper eyelid with a black curved lower edge, traced independently
  # of the UV orientation. Both eyes share the native front head frame.
  pts=[(cx-w*.5,cy-h*.08),(cx-w*.36,cy-h*.28),(cx-w*.1,cy-h*.36),(cx+w*.17,cy-h*.24),(cx+w*.47,cy+h*.07),(cx+w*.51,cy-h*.14),(cx+w*.38,cy-h*.40),(cx+w*.12,cy-h*.5),(cx-w*.17,cy-h*.5),(cx-w*.40,cy-h*.35)]
  smoothpoly('DarkTurquoise',pts,'Black')
 if cid=='30529pr0004':
  poly('DarkOrange',[(134,92),(171,83),(164,105),(185,95),(190,116),(205,112),(210,164),(234,129),(279,173),(278,118),(294,120),(288,83),(347,92),(318,68),(288,53),(269,62),(252,49),(233,60),(218,50),(203,62),(183,67)],'Black')
  eye(148,163,112,108);eye(350,159,110,107)
  line('Black',[(97,229),(112,220),(139,217),(175,216)],5);line('Black',[(318,210),(346,210),(375,211),(401,222)],5)
  for x,y,r in [(128,248,3),(141,257,3),(155,261,3),(167,250,4),(172,267,5),(184,251,4),(194,270,4),(209,246,7),(303,243,7),(320,265,5),(330,248,4),(344,261,5),(354,247,3),(361,256,3),(375,246,3)]:ellipse('White',(x-r,y-r,x+r,y+r))
 elif cid=='30529pr0005':
  poly('DarkBluishGrey',[(177,113),(178,96),(188,83),(201,99),(235,100),(226,125),(202,132)],None)
  ellipse('DarkBluishGrey',(273,98,289,118));poly('DarkBluishGrey',[(344,102),(357,99),(369,107),(370,126),(352,128)])
  for x,y in [(130,118),(176,111),(198,119),(216,144),(225,133),(243,128),(254,133),(281,124),(310,112),(311,139),(272,153),(234,162),(247,175)]:ellipse('Black',(x-3,y-3,x+3,y+3))
  # Complete respirator physical print, including both corrugated hoses.
  for mirror in (False,True):
   def pts(q):return [(500-x,y) if mirror else (x,y) for x,y in q]
   poly('DarkBluishGrey',pts([(79,182),(63,187),(61,207),(80,227),(97,239),(115,213),(112,191)]),'Black')
   poly('LightGrey',pts([(122,211),(103,226),(98,249),(111,273),(129,286),(152,295),(174,293),(194,311),(209,319),(214,285),(196,270),(186,237),(176,217),(158,224),(151,211)]),'Black')
   line('Black',pts([(103,245),(117,226),(132,231),(128,252),(116,268)]),6)
   line('Black',pts([(132,281),(133,259),(145,240),(161,242),(166,251)]),6)
   line('Black',pts([(157,291),(159,272),(170,258),(182,262),(187,276)]),6)
  poly('LightGrey',[(203,196),(227,201),(247,203),(276,202),(296,195),(307,220),(299,261),(288,305),(280,345),(269,365),(242,373),(220,361),(210,340),(202,303),(194,258),(193,220)],'Black')
  poly('Black',[(210,248),(289,248),(287,279),(212,282)])
  poly('DarkBluishGrey',[(218,258),(279,257),(278,270),(220,272)])
  poly('Black',[(212,297),(285,295),(281,327),(216,329)])
  poly('DarkBluishGrey',[(222,307),(274,304),(272,317),(224,319)])
  line('Black',[(215,343),(238,348),(269,343),(280,337)],5)
  eye(150,173,118,104);eye(350,167,115,105)
 elif cid=='30529pr0010':
  poly('LightGrey',[(123,129),(168,111),(181,88),(211,77),(262,77),(311,96),(331,117),(373,130),(390,152),(378,174),(348,179),(329,211),(282,232),(246,247),(211,231),(183,210),(167,180),(126,172),(107,168),(106,151)],'Black')
  ellipse('LightGrey',(166,80,333,181),'Black');ellipse('Lime',(183,103,313,163),'Black')
  ellipse('DarkTurquoise',(207,118,237,152),'Black');ellipse('DarkTurquoise',(261,116,291,151),'Black')
  ellipse('LightGrey',(107,135,144,170),'Black');ellipse('LightGrey',(351,136,387,171),'Black')
  eye(147,230,113,108);eye(354,230,110,109)
  for x,y,r in [(163,295,5),(178,300,5),(195,287,6),(214,280,7),(230,264,5),(260,265,5),(280,281,7),(293,302,6),(303,288,5),(313,307,5),(331,295,5),(203,303,6),(194,317,4),(179,310,4)]:ellipse('DarkOrange',(x-r,y-r,x+r,y+r))
 else:raise AssertionError(cid)
 return im.crop(tuple(v*S for v in (24,49,478,409))).resize((physical.SIZE,physical.SIZE),Image.Resampling.LANCZOS)
def register():
 for sid in ('7302','7303','7311'):
  path=OUT/sid/'input.json';d=read(path);d['appearancePipeline']='tools/t084_production_batch/martian_ink_review2.py';d['inputHashes'][str(Path(__file__))]=sha(Path(__file__))
  if sid=='7311':
   proof=d['secondDirectorReviewCorrection']['proof'][0]
   a=next(a for a in d['productionAssembly']['allocations'] if a.get('controlGrip'))
   a['rootLdraw']=proof['legsRoot'];a['upperHipTiltDegrees']=proof['upperHipTiltDegrees'];a['pose']='physical seated hip/neck frame; unchanged controls'
  write(path,d);write(OUT/sid/'production-assembly.json',d['productionAssembly'])
def paint(folder):
 physical.marking=marking;physical.uv=uv;physical.paint(folder)
 data=read(folder/'surfaces.json')
 for part in data['parts']:
  if part['file']!='30529.dat':continue
  rgba=next(s['linearRGBA'] for s in part['surfaces'] if 'texture' not in s)
  def srgb(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
  base=tuple(srgb(v) for v in rgba[:3]);textures=[s for s in part['surfaces'] if 'texture' in s];assert textures
  path=Path(textures[0]['texture']);image=Image.open(path).convert('RGB');image.putdata([base if p==P['DarkTurquoise'] else p for p in image.getdata()]);image.save(path,compress_level=9)
  for surface in textures:surface['textureSha256']=sha(path)
  part['productionPrintTrace']['unprintedBackgroundCanonicalSrgb']=base
  part['productionPrintTrace']['frontProjectionWidthLdu']=38.22
  part['productionPrintTrace']['projectionAuthority']='Pinned30529 full mould x=-19.11..19.11; front facets selected separately' 
 data['productionAppearance']['inkAuthoringToolSha256']=sha(Path(__file__));write(folder/'surfaces.json',data)
if __name__=='__main__':
 import sys
 if sys.argv[1]=='--register':register()
 else:paint(Path(sys.argv[1]))
