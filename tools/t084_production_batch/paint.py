"""Flat production ink derived from exact hash-locked catalog marking references.

No photographs, lighting or background are exported. A finite LEGO ink palette
recolours tessellated existing canonical surfaces, with no coincident decal shell.
This is project-authored appearance from evidence, not an official LDraw pattern.
"""
import hashlib
import json
import math
from pathlib import Path
from PIL import Image
from ink import authored,SIZE
from world_rows import frame,mv
from prepare import LIBRARY,sha,read,write

# Rectified front marking boundaries: actual part face, not arms, stud or backdrop.
QUADS={
 '973c22h01pr0025':[(181,180),(321,175),(363,360),(147,362)],
 '973c03h01pr0143':[(166,134),(337,139),(365,372),(118,365)],
 '973c28h01pr0056':[(185,162),(340,195),(360,387),(152,347)],
 '973c27h27pr1317':[(79,69),(132,88),(134,137),(62,125)],
}
CROPS={
 '3626bpr0345':(72,141,454,437),'3626bpr0312':(63,145,440,430),
 '3626bpr9956':(66,152,444,427),'3626bpr0322':(45,136,454,412),
 '3626bpr0250':(26,70,169,167),'3626bpr0233':(25,65,173,168),
 '30529pr0005':(24,50,477,408),'30529pr0004':(23,49,478,409),
 '30529pr0010':(27,58,475,410),
 '4150pr0042':(20,34,475,478),'4150pr0031':(20,31,476,465),
 '3960pr9974':(14,35,480,453),
}
PALETTE={
 'Black':(26,27,26),'White':(227,234,233),'Yellow':(232,204,45),
 'Red':(166,56,41),'DarkOrange':(156,90,47),'Blue':(38,115,171),
 'LightGrey':(168,179,173),'DarkBluishGrey':(85,93,89),
 'DarkTurquoise':(40,151,151),'Lime':(208,227,108),'SandGreen':(149,167,147),
 'MetallicGold':(160,146,98),'Orange':(254,138,24),
}
def rgblinear(rgb):
    return [c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4 for c in rgb]+[1.]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(v):
    n=math.sqrt(dot(v,v));return [x/n for x in v]
def subtract(a,b):return [x-y for x,y in zip(a,b)]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]

def image_for(ref):
    assert sha(ref['file'])==ref['sha256'];im=Image.open(ref['file']).convert('RGB')
    cid=ref['part']
    if cid.startswith('7695stk01-'):
        region=ref['region']
        box={'wedge-right':(90,183,160,223),'wedge-left':(179,183,249,223),'tile-strip':(22,128,278,162),'fin-both-sides':(29,51,80,112)}[region]
        return im.crop(box).resize((SIZE,SIZE),Image.Resampling.LANCZOS)
    ink=authored(cid,PALETTE)
    if ink is not None:return ink
    if cid in QUADS:
        tl,tr,br,bl=QUADS[cid]
        im=im.transform((SIZE,SIZE),Image.Transform.QUAD,tuple(tl+bl+br+tr),Image.Resampling.BILINEAR)
    elif cid in CROPS:im=im.crop(CROPS[cid]).resize((SIZE,SIZE),Image.Resampling.BILINEAR)
    else:raise ValueError('Unregistered exact marking face: '+cid)
    return im

def comold(part):
    ref=part['coMoldReference'];assert sha(ref['file'])==ref['sha256']
    im=Image.open(ref['file']).convert('RGB').crop((40,0,148,188)).resize((SIZE,SIZE),Image.Resampling.BILINEAR)
    position,rotation=frame(part['row']);inverse=list(map(list,zip(*rotation)));surfaces={}
    for source in part['surfaces']:
        for j in range(0,len(source['vertices']),9):
            vv=[source['vertices'][k:k+3] for k in range(j,j+9,3)]
            local=[mv(inverse,subtract(v,position)) for v in vv];centre=[sum(v[i] for v in local)/3 for i in range(3)]
            u=min(SIZE-1,max(0,int((centre[0]+28)/56*(SIZE-1))));v=min(SIZE-1,max(0,int((centre[1]+58)/58*(SIZE-1))))
            pixel=im.getpixel((u,v));green=(pixel[1]-pixel[0]>17 and pixel[1]-pixel[2]>15 and pixel[0]<180)
            name='AlienCoMoldGreen' if green else 'AlienCoMoldGlowWhite'
            rgba=rgblinear((35,120,65) if green else (189,198,173));rgba[3]=128/255 if green else 200/255
            dest=surfaces.setdefault(name,dict(colour=name,linearRGBA=rgba,doubleSided=source['doubleSided'],vertices=[],normals=[]))
            dest['vertices'].extend(source['vertices'][j:j+9]);dest['normals'].extend(source['normals'][j:j+9])
    assert len(surfaces)==2,'Both physical co-mold materials required'
    part['surfaces']=list(surfaces.values());part['productionCoMoldTrace']={'referenceUrl':ref['url'],'referenceSha256':ref['sha256'],'method':'PROJECT_AUTHORED_REFERENCE_CO_MOLD_MATERIAL_REGIONS_LDCONFIG_TRANS_GREEN34_GLOW_TRANS294','physicalShape':'LEGO_LDD58844','photographicTextureExported':False,'coincidentDecalShells':0}

def paint(folder):
    source=read(folder/'input.json');data=read(folder/'surfaces.json');count=0
    for part in data['parts']:
        if 'coMoldReference' in part:comold(part)
        ref=part.get('productionPrint')
        if not ref:continue
        im=image_for(ref);cid=ref['part'];position,rotation=frame(part['row']);inverse=list(map(list,zip(*rotation)))
        file=part['file'];ishead=file.startswith('3626');ismars=file.startswith('30529');roundpart=file.startswith(('3960','4150'))
        sticker=cid.startswith('7695stk01-')
        assert ishead or ismars or roundpart or sticker or file=='973.dat',('Physical print surface not registered',file,cid)
        base=part['surfaces'][0]['colour'];base_rgb=PALETTE.get(base.strip().replace('_',''),(168,179,173))
        palette=dict(PALETTE);palette[base]=base_rgb
        if sticker:allowed=[base,'Black','White','Red','Orange','DarkBluishGrey','LightGrey']
        elif ishead:allowed=[base,'Black','Red','DarkOrange','Blue','White','LightGrey']
        elif ismars:allowed=[base,'Black','White','LightGrey','DarkBluishGrey','Red','DarkOrange','Lime']
        elif roundpart:allowed=[base,'Black','White','LightGrey','DarkBluishGrey','Lime','SandGreen','Yellow','Red','Blue']
        else:allowed=[base,'Black','White','LightGrey','DarkBluishGrey','Lime','Yellow','Red','DarkOrange','MetallicGold']
        # Print ink is a flat, palette-only PNG on the existing physical face.
        # Keep canonical topology; tessellating each ink pixel into geometry is
        # unnecessary game-asset cost and prevents useful strategic LODs.
        colours=[palette[name] for name in allowed]
        pal=Image.new('P',(1,1));pal.putpalette(sum((list(c) for c in colours),[])+[0]*(768-3*len(colours)))
        image=im.quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB')
        texture=folder/('ink-'+cid+'.png');image.save(texture,compress_level=9)
        output=[];painted=0
        def local(v):return mv(inverse,subtract(v,position))
        def uv(v):
            if sticker:
                if file=='2431.dat':return ((v[0]+40)/80,1-(v[2]+10)/20)
                if file=='44661.dat':return ((v[2]+10)/58, -v[1]/40)
                return ((v[2]+40)/80,1-v[1]/20)
            if ishead:return (.5+math.atan2(v[0],-v[2])/math.pi,1-v[1]/24)
            if ismars:return ((v[0]+22)/44,1-(v[1]-v[2]+44)/40)
            if roundpart:
                radius=40 if file.startswith('3960') else 20
                return ((v[0]+radius)/(2*radius),1-(v[2]+radius)/(2*radius))
            width=12+min(1,max(0,v[1]/29))*7
            return ((v[0]+width)/(2*width),1-v[1]/32)
        for surface in part['surfaces']:
            unchanged={k:v for k,v in surface.items() if k not in ['vertices','normals']};unchanged.update(vertices=[],normals=[])
            printed=dict(colour='Print'+cid+surface['colour'].replace('_',''),linearRGBA=[1,1,1,1],doubleSided=surface['doubleSided'],vertices=[],normals=[],uv=[],texture=str(texture.resolve()),textureSha256=sha(texture))
            for j in range(0,len(surface['vertices']),9):
                vertices=[surface['vertices'][k:k+3] for k in range(j,j+9,3)];lv=[local(v) for v in vertices]
                geometric=cross(subtract(lv[1],lv[0]),subtract(lv[2],lv[0]));length=math.sqrt(dot(geometric,geometric));normal=[v/(length or 1) for v in geometric]
                centre=[sum(v[i] for v in lv)/3 for i in range(3)]
                physical_sticker=sticker and ((file=='2431.dat' and abs(centre[1])<.001 and normal[1]<-.9) or (file=='44661.dat' and abs(abs(centre[0])-3)<.001 and abs(normal[0])>.9) or (file=='43720.dat' and centre[0]<=.01 and normal[0]<-.1 and normal[1]<.1) or (file=='43721.dat' and centre[0]>=-.01 and normal[0]>.1 and normal[1]<.1))
                eligible=physical_sticker or (ishead and centre[2]<-1 and .5<centre[1]<23.9 and normal[2]<-.1) or (ismars and centre[1]<-8 and centre[2]<12 and normal[1]+normal[2]<-.3) or (roundpart and normal[1]<-.3 and (not file.startswith('3960') or math.hypot(centre[0],centre[2])>7)) or (file=='973.dat' and max(abs(v[2]+10) for v in lv)<.001)
                dest=printed if eligible else unchanged
                dest['vertices'].extend(surface['vertices'][j:j+9]);dest['normals'].extend(surface['normals'][j:j+9])
                if eligible:dest['uv'].extend(sum((list(uv(v)) for v in lv),[]));painted+=1
            output.extend(d for d in [unchanged,printed] if d['vertices'])
        assert painted>0,('No actual marking surface',part['sourcePart'])
        part['surfaces']=output;part['productionPrintTrace']={'referenceSha256':ref['sha256'],'referenceUrl':ref['url'],
            'method':'PROJECT_AUTHORED_HIGH_RES_FLAT_INK_ON_PHYSICAL_FRONT_UV_SURFACE','paintedTriangles':painted,'photographicTextureExported':False,'coincidentDecalShells':0}
        count+=1
    data['productionAppearance']={'printedElements':count,'authoringToolSha256':sha(Path(__file__))}
    write(folder/'surfaces.json',data);print('Exact-reference production markings:',folder.name,count)

if __name__=='__main__':
    import sys
    paint(Path(sys.argv[1]))
