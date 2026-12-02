"""Lay out actual reference pixels, native CAD renders and real Godot captures.
No invented reference views, generated appearance or image retouching.
"""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from hq_prepare import ART,sha,save
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
def font(n):return ImageFont.truetype(FONT,n)
W=540;H=405

def sheet(name,rows,subtitle):
    out=ART/'ComparisonSheets';out.mkdir(exist_ok=True)
    canvas=Image.new('RGB',(W*3,115+len(rows)*(H+42)+110),'#edf0f3');d=ImageDraw.Draw(canvas)
    d.text((18,12),'T086 · ROCK RAIDERS HQ · ФАКТИЧНЕ ПОРІВНЯННЯ',font=font(28),fill='#172c3b')
    d.text((18,48),subtitle,font=font(17),fill='#263b48')
    for c,label in enumerate(['РЕФЕРЕНС','SOURCE CAD · Blender / нативні деталі','GODOT · реальний Metal-рендер']):d.text((c*W+15,82),label,font=font(20),fill='#172c3b')
    for n,(label,files) in enumerate(rows):
        y=115+n*(H+42);d.text((15,y+7),label,font=font(19),fill='#182f40')
        for c,p in enumerate(files):
            im=Image.open(p).convert('RGB');im=ImageOps.contain(im,(W-12,H-8));canvas.paste(im,(c*W+(W-im.width)//2,y+39+(H-im.height)//2))
    y=canvas.height-95
    d.text((18,y),'Фото/T082: інші камери; попіксельного суміщення немає. CAD ↔ Godot: однакові параметри камери.',font=font(18),fill='#253e4e')
    d.text((18,y+27),'4990 MPD: 5 flex-поверхонь відсутні; замінники LDD та пропущені принти НЕ виправлено приховано.',font=font(18),fill='#773c16')
    d.text((18,y+54),'Повна сцена не дорівнює готовій заміні HQ. Права та функціональна інтеграція окремо.',font=font(18),fill='#253e4e')
    p=out/name;canvas.save(p,quality=94);return {'path':str(p.relative_to(ART)),'sha256':sha(p),'inputs':[{str(f.relative_to(ART)):sha(f) for f in files} for _,files in rows]}
def main():
    records=[];sources=json.loads((ART/'sources.json').read_text());ref=ART/'References/canonical-T082.png';retail=ART/'References/official4990-photo.png'
    for name,reference,view,subtitle in [('canonical-reference-cad-godot.jpg',ref,'elevated','Одна ціль T082 для всіх3 конструкцій · жоден старий процедурний прототип не використано як референс'),('retail-reference-cad-godot.jpg',retail,'official','Одна офіційна фотографія4990 для всіх3 конструкцій · наближений ракурс фото, збережений масштаб LEGO')]:
        rows=[(s['nameUa'],[reference,ART/'SourceCADRenders'/(s['key']+'-'+view+'.png'),ART/'GodotRenders'/(s['key']+'-'+view+'.png')]) for s in sources]
        records.append(sheet(name,rows,subtitle))
    for s in sources:
        rows=[]
        for view,label in [('front','Спереду · вісь +Z Godot'),('rear','Ззаду · вісь -Z'),('left','Зліва · -X'),('right','Справа · +X'),('elevated','Підвищений ракурс¾'),('official','Наближений ракурс офіційного фото')]:
            rows.append((label,[retail if view=='official' else ref,ART/'SourceCADRenders'/(s['key']+'-'+view+'.png'),ART/'GodotRenders'/(s['key']+'-'+view+'.png')]))
        records.append(sheet(s['key']+'-all-views.jpg',rows,s['nameUa']+' · ракурси CAD/Godot точні; зворотний вид референсу не вигаданий'))
        rows=[]
        for band in ['24','44','72']:
            rows.append((band+' клітини · нативний масштаб · Godot M7', [ref,ART/'SourceCADRenders'/(s['key']+'-'+band+'.png'),ART/'GodotRenders'/(s['key']+'-M7-'+band+'.png')]))
        records.append(sheet(s['key']+'-distance-bands.jpg',rows,s['nameUa']+' · зменшується камера та LOD, жодного масштабування конструкції'))
    save(ART/'Evidence/comparison-sheets.json',records);print('Actual three-column comparison sheets:',len(records))
if __name__=='__main__':main()
