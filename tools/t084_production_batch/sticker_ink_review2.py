"""7695 step7 wide-end-cap registration from the actual sticker outline.

43720 rear z=40 trapezoid has top x0..20, base x-20..20;43721 mirrors it.
The sheet has the same2:1 lower/upper edges. Narrow z=-40 is rectangular.
Fin/tail and all vehicle/operator transforms retain the shared verified pipeline.
"""
from pathlib import Path
import paint_review2 as physical
from prepare import OUT,read,write,sha
old_face=physical.physical_face;old_uv=physical.uv

def physical_face(file,vertices):
 if file in ('43720.dat','43721.dat'):return all(abs(v[2]-40)<.002 for v in vertices)
 return old_face(file,vertices)
def uv(file,v,side):
 if file in ('43720.dat','43721.dat'):return ((v[0]+20)/40,1-v[1]/24)
 return old_uv(file,v,side)
def register():
 p=OUT/'7695/input.json';d=read(p);d['appearancePipeline']='tools/t084_production_batch/sticker_ink_review2.py';d['inputHashes'][str(Path(__file__))]=sha(Path(__file__))
 d['secondDirectorReviewCorrection']['proof']=[{'authority':'Official7695 p6 step7 plus sheet59619/4506049; pinned43720s01/43721 mirrored factory silhouette',
  'wideEndCapLocalZ':40,'physicalLowerEdgeWidthLdu':40,'physicalUpperEdgeWidthLdu':20,'stickerLowerUpperWidthRatio':2,
  'narrowFrontExcluded':True,'mainWingUnprinted':True,'operatorAndPartTransformsChanged':False}]
 write(p,d);write(OUT/'review2/7695/correction-proof.json',d['secondDirectorReviewCorrection'])
def paint(folder):
 physical.physical_face=physical_face;physical.uv=uv;physical.paint(folder)
 d=read(folder/'surfaces.json');d['productionAppearance']['stickerFrameToolSha256']=sha(Path(__file__));write(folder/'surfaces.json',d)
if __name__=='__main__':
 import sys
 if sys.argv[1]=='--register':register()
 else:paint(Path(sys.argv[1]))
