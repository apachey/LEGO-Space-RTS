"""Internal contact sheets from actual Godot captures, never concept assets."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Infrastructure-2026-10-12'
def main():
 entries=json.loads((ROOT/'GodotClient/InfrastructureReview/manifest.json').read_text())
 captures=json.loads((ART/'renderer-captures.json').read_text());assert captures['count']==250
 versions={e['stableId']:e['version'] for e in captures['versions']}
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16)
 for start in range(0,31,4):
  selected=entries[start:start+4];sheet=Image.new('RGB',(1600,len(selected)*350),'#eef2f4');draw=ImageDraw.Draw(sheet)
  for row,e in enumerate(selected):
   assert versions[e['stableId']]==e['version']
   for col,angle in enumerate((45,135,225,315)):
    p=ART/'Renders'/(e['stableId']+'-'+str(angle)+'.png');im=Image.open(p);im.thumbnail((400,305));sheet.paste(im,(col*400,row*350))
    draw.text((col*400+4,row*350+310),str(start+row+1)+' '+e['nameUa']+' · '+str(angle)+'°',font=font,fill='#172b38')
  sheet.save(ART/('visual-angles-'+str(start//4+1)+'.png'))
  distances=Image.new('RGB',(1200,len(selected)*350),'#eef2f4');dd=ImageDraw.Draw(distances)
  for row,e in enumerate(selected):
   for col,distance in enumerate((24,44,72)):
    im=Image.open(ART/'Renders'/(e['stableId']+'-distance'+str(distance)+'.png'));im.thumbnail((400,305));distances.paste(im,(col*400,row*350))
    dd.text((col*400+4,row*350+310),str(start+row+1)+' '+e['nameUa']+' · '+str(distance),font=font,fill='#172b38')
  distances.save(ART/('visual-distances-'+str(start//4+1)+'.png'))
 for faction in ('RockRaiders','Astronauts','Aliens','Martians'):
  selected=[e for e in entries if e['faction']==faction];sheet=Image.new('RGB',(1600,((len(selected)+3)//4)*380),'#eef2f4');draw=ImageDraw.Draw(sheet)
  for i,e in enumerate(selected):
   p=ART/'Renders'/(e['stableId']+'-work.png');im=Image.open(p);im.thumbnail((400,330));x=i%4*400;y=i//4*380;sheet.paste(im,(x,y));draw.text((x+4,y+335),e['nameUa'],font=font,fill='#172b38')
  sheet.save(ART/('visual-work-'+faction+'.png'))
 print('Eight four-angle sheets + eight distance sheets + four actual work/lamp sheets prepared.')
if __name__=='__main__':main()
