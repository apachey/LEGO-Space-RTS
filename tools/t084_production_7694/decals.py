"""7694 exact sheet59620 installation on physical canonical surfaces.

Clip/tessellate existing shell triangles; no coincident decal shell. UVs are
part-local. Glass outside the cut canopy marking retains exact baseRGBA.
"""
from pathlib import Path
import math,sys,json
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import read,write,sha
from world_rows import frame,mv
from paint import PALETTE,rgblinear
from decoration_frames import uv as physical_uv,eligible as physical_eligible
OUT=ROOT/'Artifacts/T084-Production-7694'
REGIONS={'2':('tube',(146,480,285,617),'p8/sub5'), '16':('left',(385,86,557,391),'p10/main12'), '17':('right',(151,87,314,392),'p10/main12'),'18':('bar',(144,397,573,470),'p10/sub3'), '39':('disc',(314,465,542,689),'p19/sub5'),'76':('canopy',(315,99,400,391),'p13/main14')}
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def normal(a,b,c):
 u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)];return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
def unit(n):l=math.sqrt(dot(n,n));return [x/l for x in n]
def lerp(a,b,t):return [[x+(y-x)*t for x,y in zip(a[k],b[k])] for k in range(2)]
def clip(poly,axis,bound,inside):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=(a[0][axis]-bound)*inside;db=(b[0][axis]-bound)*inside
  if da>=0:out.append(a)
  if (da>=0)!=(db>=0):out.append(lerp(a,b,da/(da-db)))
 return out

def apply(folder=OUT):
 data=read(folder/'surfaces.json');reference=read(OUT/'sticker-reference.json');assert sha(reference['file'])==reference['sha256']
 sources=read(ROOT/'Artifacts/T084-7694-Decoration-Correction/references/quality-source-recovery.json')
 source=next(v for v in sources if v.get('file','').endswith('sheet-official-scan.jpg'));assert sha(source['file'])==source['sha256']
 reference=dict(reference,file=source['file'],sha256=source['sha256'],url=source['url']);sheet=Image.open(reference['file']).convert('RGB')
 for part in data['parts']:
  ref=part['sourcePart'].split(':')[-1]
  if ref not in REGIONS:continue
  region,box,step=REGIONS[ref];pic=sheet.crop(box).resize((1024,1024),Image.Resampling.LANCZOS)
  # Exact sheet artwork rectified into finite ink colours, no photographed paper.
  palette=['Black','White','Orange','Red','Lime','Yellow','DarkBluishGrey','LightGrey'];pimage=Image.new('P',(1,1));pimage.putpalette(sum((list(PALETTE[k]) for k in palette),[])+[0]*(768-3*len(palette)))
  flat=pic.quantize(palette=pimage,dither=Image.Dither.NONE).convert('RGBA')
  if region in ['left','right','canopy']:
   # The sheet uses black/orange/white ink here. Do not quantize photographed
   # antialiasing/paper into grey, red or yellow rings around these marks.
   native=sheet.crop(box).convert('RGB');ink=Image.new('RGB',native.size,(244,244,244));dst=ink.load()
   for y in range(native.height):
    for x in range(native.width):
     r,g,b=native.getpixel((x,y))
     if max(r,g,b)<145:dst[x,y]=(10,10,10)
     elif r>175 and r>g*1.13 and g>b*1.3:dst[x,y]=(254,138,24)
   flat=ink.resize((1024,1024),Image.Resampling.LANCZOS).convert('RGBA')
  if region=='disc':
   # Native circle mask, rectified before supersampling; flat black backdrop.
   native=sheet.crop(box).convert('L').point(lambda v:255 if v>180 else 0).resize((1024,1024),Image.Resampling.LANCZOS)
   flat=Image.composite(Image.new('RGBA',(1024,1024),(244,244,244,255)),Image.new('RGBA',(1024,1024),(10,10,10,255)),native)
   # Paper/copyright outside the circular black sticker is not decoration.
   edge=native.load()
   for y in range(1024):
    for x in range(1024):
     if ((x-511.5)/511.5)**2+((y-511.5)/511.5)**2>.88:edge[x,y]=0
   flat=Image.composite(Image.new('RGBA',(1024,1024),(244,244,244,255)),Image.new('RGBA',(1024,1024),(10,10,10,255)),native)
  if region in ['canopy','tube']:
   base=next(s['linearRGBA'] for s in part['surfaces']);dest=flat.load()
   def srgb(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
   glass=tuple(srgb(v) for v in base[:3])+(round(base[3]*255),)
   # Derive the real black outline/white border from the source artwork.
   # Fill its enclosed white interior, never the sheet's cream cut-paper margin.
   if region=='canopy':
    native=sheet.crop(box);mask=Image.new('L',native.size,0);m=mask.load()
    for y in range(native.height):
     for x in range(native.width):
      pixel=native.getpixel((x,y))
      if max(pixel)<145:m[x,y]=255
    mask=mask.filter(ImageFilter.MaxFilter(3))
    filled=Image.new('L',(mask.width+2,mask.height+2),0);filled.paste(mask,(1,1));ImageDraw.floodfill(filled,(0,0),128)
    filled=filled.crop((1,1,mask.width+1,mask.height+1));filled=filled.point(lambda v:0 if v==128 else 255).resize((1024,1024),Image.Resampling.LANCZOS)
    selected=filled.load()
    for y in range(1024):
     for x in range(1024):
      t=selected[x,y]/255
      if t<1:dest[x,y]=tuple(round(t*a+(1-t)*b) for a,b in zip(dest[x,y],glass))
   else:
    # Developed width pi/3*30=31.416LDU, axial length40LDU. Square
    # artwork occupies equal physical lengths; outside remains exact glass.
    h=round(1024*math.pi/4);badge=flat.resize((1024,h),Image.Resampling.LANCZOS)
    flat=Image.new('RGBA',(1024,1024),glass);flat.paste(badge,(0,(1024-h)//2))
  texture=folder/('ink-7694-'+region+'.png');flat.save(texture,compress_level=9)
  at,r=frame(part['row']);inv=list(map(list,zip(*r)));result=[];count=0
  def local(v):return mv(inv,[v[i]-at[i] for i in range(3)])
  def uv(v):return physical_uv(region,v)
  def eligible(v,n):return physical_eligible(region,v,n)
  rect={'tube':[(0,8,48),(2,20,60)]}.get(region,[])
  for surface in part['surfaces']:
   plain={k:v for k,v in surface.items() if k not in ['vertices','normals','uv']};plain.update(vertices=[],normals=[])
   ink=dict(colour='Print7694'+region,linearRGBA=[1,1,1,1],doubleSided=surface['doubleSided'],vertices=[],normals=[],uv=[],texture=str(texture.resolve()),textureSha256=sha(texture),textureUsesAlpha=region in ['canopy','tube'])
   def emit(poly,dest):
    for i in range(1,len(poly)-1):
     tri=[poly[0],poly[i],poly[i+1]]
     if dot(normal(*[v[0] for v in tri]),normal(*[v[0] for v in tri]))<1e-18:continue
     for position,n in tri:
      dest['vertices'].extend(add_world(position));dest['normals'].extend(unit(mv(r,n)))
      if dest is ink:dest['uv'].extend(uv(position))
   def add_world(v):return [at[i]+mv(r,v)[i] for i in range(3)]
   for j in range(0,len(surface['vertices']),9):
    vv=[local(surface['vertices'][k:k+3]) for k in range(j,j+9,3)];nn=[mv(inv,surface['normals'][k:k+3]) for k in range(j,j+9,3)]
    n=unit(normal(*vv));centre=[sum(v[i] for v in vv)/3 for i in range(3)];poly=[[v,k] for v,k in zip(vv,nn)]
    if not eligible(centre,n):emit(poly,plain);continue
    for axis,lo,hi in rect:
     rejected=clip(poly,axis,lo,-1);emit(rejected,plain);poly=clip(poly,axis,lo,1)
     if not poly:break
     rejected=clip(poly,axis,hi,1);emit(rejected,plain);poly=clip(poly,axis,hi,-1)
     if not poly:break
    if poly:emit(poly,ink);count+=len(poly)-2
   result.extend(s for s in [plain,ink] if s['vertices'])
  assert count>0,('Missing actual sticker face',ref,region)
  part['surfaces']=result;part['productionPrint']=dict(reference,part='7694stk01-'+region,officialStep=step)
  part['productionPrintTrace']=dict(referenceSha256=reference['sha256'],referenceUrl=reference['url'],method='EXACT_SHEET_INK_CANONICAL_GEODESIC_OR_UNFOLDED_FACE_FRAME',paintedTriangles=count,photographicTextureExported=False,coincidentDecalShells=0)
 data['productionAppearance']['printedElements']+=len(REGIONS);write(folder/'surfaces.json',data);print('7694 SIX EXACT STICKERS: physical surfaces only')
if __name__=='__main__':apply(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else OUT)
