"""Inspect actual PDF pages; numbered atlases are evidence, not geometry."""
from pathlib import Path
import subprocess, concurrent.futures
from PIL import Image, ImageDraw
ART=Path(__file__).resolve().parents[2]/'Artifacts/T086-Instruction-Based-2026-10-13'
def raster(pdf):
 dest=ART/'InstructionPages'/pdf.stem;dest.mkdir(parents=True,exist_ok=True)
 if not list(dest.glob('page-*.png')):
  subprocess.run(['pdftoppm','-r','22','-png',str(pdf),str(dest/'page')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 pages=sorted(dest.glob('page-*.png'))
 for start in range(0,len(pages),60):
  group=pages[start:start+60];sheet=Image.new('RGB',(1200,((len(group)+5)//6)*152),'#d8d8d8');draw=ImageDraw.Draw(sheet)
  for i,p in enumerate(group):
   im=Image.open(p).convert('RGB');im.thumbnail((195,132));x=(i%6)*200;y=(i//6)*152;sheet.paste(im,(x+(200-im.width)//2,y+19));draw.text((x+4,y+2),pdf.stem+' p'+p.stem.split('-')[-1],fill='black')
  sheet.save(dest/('atlas-'+str(start//60+1)+'.jpg'),quality=85)
 print(pdf.stem,len(pages),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(raster,sorted((ART/'Instructions').glob('*.pdf'))))
