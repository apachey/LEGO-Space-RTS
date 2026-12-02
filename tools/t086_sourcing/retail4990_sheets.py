"""Actual official pixels | corrected editable CAD | actual Godot geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from retail4990_prepare import ART,OLD,sha,save
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
def make(name,views,caption):
    w,h=540,405;canvas=Image.new('RGB',(1620,140+len(views)*450+110),'#eef1f4');d=ImageDraw.Draw(canvas)
    font=lambda n:ImageFont.truetype(FONT,n)
    d.text((18,12),'T086 · LEGO4990 · ВІДНОВЛЕННЯ ОБРАНОЇ АРХІТЕКТУРИ',font=font(27),fill='#173346')
    d.text((18,52),caption,font=font(18),fill='#173346')
    for i,label in enumerate(['ОФІЦІЙНИЙ РЕФЕРЕНС4990','ВИПРАВЛЕНА CAD · нативні деталі','GODOT · реальний Metal-рендер']):d.text((i*w+12,94),label,font=font(19),fill='#173346')
    inputs=[]
    for i,(key,label,ref) in enumerate(views):
        y=140+i*450;d.text((18,y),label,font=font(20),fill='#173346')
        fs=[ref,ART/'SourceCADRenders'/('retail4990-reconstructed-'+key+'.png'),ART/'GodotRenders'/('retail4990-reconstructed-'+key+'.png')]
        for col,p in enumerate(fs):
            im=ImageOps.contain(Image.open(p).convert('RGB'),(528,397));canvas.paste(im,(col*w+(w-im.width)//2,y+33+(h-im.height)//2))
        inputs.append({str(p):sha(p) for p in fs})
    y=canvas.height-95
    for n,s in enumerate(['CAD ↔ Godot: однакові камери. Реальні фото/інструкції: наближені кути; зворотні референси не вигадані.',
      'Не відновлено малюнок скель та7 декорацій Crew. Геометрія71613 має вихідні обмеження Needs Work.',
      'Вигляд не прийнято автоматично. Фізична збірність, габарит стріли, права й інтеграція залишаються окремо.']):d.text((18,y+28*n),s,font=font(17),fill='#644627' if n==1 else '#173346')
    target=ART/'ComparisonSheets'/name;target.parent.mkdir(exist_ok=True);canvas.save(target,quality=95)
    return dict(path=str(target),sha256=sha(target),inputs=inputs)
def main():
    final=OLD/'References/official4990-final-assembly.png';photo=OLD/'References/official4990-photo.png'
    rows=[('front','Спереду',final),('rear','Ззаду · офіційного заднього ракурсу немає',final),('left','Зліва',final),('right','Справа',final),('elevated','Згори ¾',final),('official','Наближений ракурс роздрібного фото',photo)]
    out=[make('4990-reference-cad-godot.jpg',rows,'Статична реконструкція retail1999 · джерело обрано директором; Beta не використано')]
    out.append(make('4990-24-44-72.jpg',[(b,b+' клітини · '+lod,final) for b,lod in [('24','Close'),('44','Combat'),('72','Strategic')]],'Оригінальний масштаб0.32world/stud · фактичні3 LOD · без деформації конструкції'))
    out.append(make('4990-details.jpg',[(k,l,p) for k,l,p in [
      ('chain','Ланцюг30104 / кріплення / захват6541',ART/'Evidence/instruction-16.png'),
      ('hoses-gantry','Два73590c02b на каретці',OLD/'References/official4990-hi-34.png'),
      ('hoses-pad','Два73590c02b на платформі',final),
      ('laser','71613 / робоче місце / принти',ART/'Evidence/instruction-13.png'),
      ('foundation','Справжня30271 / посадки модулів',OLD/'References/official4990-hi-35.png')]],'Крупні види справжніх деталей · невідновлена декорація показана чесно'))
    save(ART/'Evidence/comparison-sheets.json',out);print('Three actual comparison sheets')
if __name__=='__main__':main()
