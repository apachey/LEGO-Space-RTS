"""7694-only exact artwork rectification; accepted shared paint/ink untouched."""
from pathlib import Path
import sys,math,json,hashlib
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import read,write,sha
from world_rows import frame,mv
OUT=ROOT/'Artifacts/T084-Production-7694';SIZE=1024
INK={'Black':(10,10,10),'White':(244,244,244),'Orange':(254,138,24),'Yellow':(242,205,55),'Silver':(165,169,180)}
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def linear_rgb(rgba):return tuple(round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in rgba[:3])
def rectified(photo,src,dest):
    # Calibrated physical face corners, not a generic trapezoid-to-square warp.
    a=[];b=[]
    for (x,y),(u,v) in zip(dest,src):
        a.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);b.extend([u,v])
    coeff=np.linalg.solve(np.array(a,dtype=float),np.array(b,dtype=float))
    return photo.transform((SIZE,SIZE),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC)

def artwork(part):
    ref=part['productionPrint'];assert sha(ref['file'])==ref['sha256'];head=part['file'].startswith('3626')
    sources=read(ROOT/'Artifacts/T084-7694-Decoration-Correction/references/quality-source-recovery.json')
    source=next(v for v in sources if v.get('file','').endswith('head-bricklink.png' if head else 'torso-brickscout.png'))
    assert sha(source['file'])==source['sha256'];photo=Image.open(source['file']).convert('RGB');base=linear_rgb(part['surfaces'][0]['linearRGBA'])
    if head:
        # Full unobscured frontal catalogue marking. No oblique-photo warp.
        src=[(41,199),(354,199),(354,379),(41,379)]
        u0=.5-1.08/math.pi;u1=.5+1.08/math.pi
        dest=[(u0*SIZE,7.5/24*SIZE),(u1*SIZE,7.5/24*SIZE),(u1*SIZE,21/24*SIZE),(u0*SIZE,21/24*SIZE)]
    else:
        # Frontal part is already planar: full38x32LDU rectangle. The canonical
        # torso trapezoid clips the unprinted shoulder corners naturally.
        src=[(168,279),(582,279),(582,630),(168,630)]
        dest=[(0,0),(SIZE,0),(SIZE,SIZE),(0,SIZE)]
    im=rectified(photo,src,dest);pixels=np.array(im);r,g,b=[pixels[:,:,i].astype(float) for i in range(3)]
    colour=(r>140)&(g>115)&(g>b*1.55) if head else (r>150)&(r>g*1.28)&(g>b*1.18)
    black=np.max(pixels,axis=2)<105
    if head:
        region=np.zeros((SIZE,SIZE),bool);region[int(7.5/24*SIZE):int(21/24*SIZE),int(u0*SIZE):int(u1*SIZE)]=True
        black &= region;colour &= region
    result=np.empty_like(pixels);result[:]=base;result[colour]=INK['Yellow' if head else 'Orange'];result[black]=INK['Black']
    # Both frontal references expose the entire closed ink boundary. Fill
    # actual enclosed neutral ink areas, not photographic grey body shading.
    outline=Image.fromarray(((colour|black)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
    ImageDraw.floodfill(outline,(0,0),128)
    interior=np.array(outline)==0
    if head:
        result[interior]=INK['White']
        region=np.zeros((SIZE,SIZE),bool);region[int(7.5/24*SIZE):int(21/24*SIZE),int(u0*SIZE):int(u1*SIZE)]=True;result[~region]=base
    else:
        result[interior]=INK['Silver']
        planet=(r>145)&(g>140)&(g>b*1.25)&(abs(r-g)<35)
        result[planet&interior]=INK['Yellow']
    return Image.fromarray(result),dict(sourceCorners=src,physicalFaceCorners=dest,method='COMPLETE_FRONTAL_CATALOG_ART_CANONICAL_FACE_FRAME',appearanceSourceUrl=source['url'],appearanceSourceSha256=source['sha256'],appearanceSourceFile=source['file'])

def paint(folder=OUT):
    data=read(folder/'surfaces.json');count=0
    for part in data['parts']:
        if not part.get('productionPrint'):continue
        image,trace=artwork(part);ref=part['productionPrint'];head=part['file'].startswith('3626');texture=folder/('ink-'+ref['part']+'.png');image.save(texture,compress_level=9)
        at,r=frame(part['row']);inv=list(map(list,zip(*r)));output=[];painted=0
        def local(v):return mv(inv,[v[i]-at[i] for i in range(3)])
        for s in part['surfaces']:
            plain={k:v for k,v in s.items() if k not in ['vertices','normals','uv']};plain.update(vertices=[],normals=[])
            ink=dict(colour='Print'+ref['part']+s['colour'].replace('_',''),linearRGBA=[1,1,1,1],doubleSided=s['doubleSided'],vertices=[],normals=[],uv=[],texture=str(texture.resolve()),textureSha256=sha(texture))
            for j in range(0,len(s['vertices']),9):
                lv=[local(s['vertices'][k:k+3]) for k in range(j,j+9,3)];a=[lv[1][i]-lv[0][i] for i in range(3)];b=[lv[2][i]-lv[0][i] for i in range(3)];n=cross(a,b);length=math.sqrt(dot(n,n));n=[v/(length or 1) for v in n];c=[sum(v[i] for v in lv)/3 for i in range(3)]
                eligible=c[2]<-1 and .5<c[1]<23.9 and n[2]<-.1 if head else max(abs(v[2]+10) for v in lv)<.001
                d=ink if eligible else plain;d['vertices'].extend(s['vertices'][j:j+9]);d['normals'].extend(s['normals'][j:j+9])
                if eligible:
                    for x,y,z in lv:d['uv'].extend([.5+math.atan2(x,-z)/math.pi,1-y/24] if head else [(x+19)/38,1-y/32])
                    painted+=1
            output.extend(s for s in [plain,ink] if s['vertices'])
        assert painted>0;part['surfaces']=output;part['productionPrintTrace']=dict(trace,referenceSha256=ref['sha256'],referenceUrl=ref['url'],paintedTriangles=painted,photographicTextureExported=False,coincidentDecalShells=0);count+=1
    assert count==2;data['productionAppearance']=dict(printedElements=count,authoringToolSha256=sha(Path(__file__)));write(folder/'surfaces.json',data);print('7694 HEAD/TORSO exact artwork; canonical geometry unchanged')
if __name__=='__main__':paint(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else OUT)
