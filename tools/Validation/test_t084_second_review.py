"""Director second-review regressions; no mutation of accepted inputs."""
import sys,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import OUT,read,sha
from world_rows import frame,mv,add
from paint_review2 import on_front
from sticker_ink_review2 import physical_face,uv
class SecondReviewRegression(unittest.TestCase):
 def test_accepted_and_7648_every_protected_file_unchanged(self):
  for file,digest in read(OUT/'review2/accepted-and-7648-protection.json').items():self.assertEqual(sha(file),digest,file)
 def test_cage_actual_primitive_pivot_and_rear_lip(self):
  parts={p['file']:p for p in read(OUT/'4940/input.json')['parts']};pos,r=frame(parts['30298.dat']['row'])
  byref={p['sourcePart'].split(':')[-1]:p for p in read(OUT/'4940/input.json')['parts']}
  for local,ref in [([-30,2,20],'75'),([30,2,20],'76')]:
   hp,hr=frame(byref[ref]['row']);self.assertLess(math.dist(add(pos,mv(r,local)),add(hp,mv(hr,[10,-14,0]))),.0001)
  bp,br=frame(parts['30299.dat']['row'])
  self.assertAlmostEqual(add(pos,mv(r,[0,56,-150]))[2],add(bp,mv(br,[0,-24,-120]))[2],places=4)
  for p in read(OUT/'4940/input.json')['parts']:
   if p['sourcePart'] in ('4940:part:61','4940:part:62'):
    at,rr=frame(p['row']);self.assertAlmostEqual(at[1]+24,-260,places=4);self.assertAlmostEqual(at[2],50,places=4)
 def test_aliens_all_regions_transparent_green_and_pose_preserved(self):
  for sid in ('5617','7691'):
   before={p['sourcePart']:p for p in read(OUT/'review2'/sid/'input.json')['parts']}
   parts=read(OUT/sid/'input.json')['parts'];surfaces=read(OUT/sid/'surfaces.json')['parts']
   for p in parts:
    if p['file'] not in ('58844.dat','58845.dat'):continue
    self.assertEqual(p['row'].split()[1],'34');self.assertEqual(p['row'].split()[2:],before[p['sourcePart']]['row'].split()[2:])
   for p in surfaces:
    if p['file'] in ('58844.dat','58845.dat'):
     for s in p['surfaces']:self.assertEqual(s['colour'].strip().replace('_',''),'TransGreen');self.assertAlmostEqual(s['linearRGBA'][3],128/255)
 def test_martian_face_uses_only_canonical_front_not_clip(self):
  self.assertTrue(on_front([0,-29.71,7.7]));self.assertFalse(on_front([0,0,0]))
  for sid in ('7302','7303','7311'):
   p=next(p for p in read(OUT/sid/'surfaces.json')['parts'] if p['file']=='30529.dat');pos,r=frame(p['row']);inv=list(map(list,zip(*r)))
   for s in p['surfaces']:
    if 'texture' not in s:continue
    for j in range(0,len(s['vertices']),9):
     local=[mv(inv,[s['vertices'][k+i]-pos[i] for i in range(3)]) for k in range(j,j+9,3)]
     self.assertTrue(physical_face('30529.dat',local))
 def test_martian_print_background_matches_canonical_plastic(self):
  from PIL import Image
  for sid in ('7302','7303','7311'):
   p=next(p for p in read(OUT/sid/'surfaces.json')['parts'] if p['file']=='30529.dat')
   textures=[s for s in p['surfaces'] if 'texture' in s];rgba=next(s['linearRGBA'] for s in p['surfaces'] if 'texture' not in s)
   rgb=tuple(round(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in rgba[:3])
   with Image.open(textures[0]['texture']) as image:self.assertEqual(image.convert('RGB').getpixel((0,0)),rgb)
 def test_fighter_endcaps_not_long_side_and_fin_handed_uv(self):
  self.assertTrue(physical_face('43720.dat',[[0,0,40],[20,0,40],[-20,20,40]]))
  self.assertFalse(physical_face('43720.dat',[[0,0,-40],[20,0,-40],[20,24,-40]]))
  self.assertFalse(physical_face('43720.dat',[[0,0,-40],[0,0,40],[-20,20,40]]))
  self.assertAlmostEqual(sum(uv('44661.dat',[3,-20,20],s)[0] for s in (-1,1)),1)
 def test_fighter_pose_is_byte_identical_registration(self):
  before={p['sourcePart']:p for p in read(OUT/'review2/7695/input.json')['parts']}
  for p in read(OUT/'7695/input.json')['parts']:self.assertEqual(p['row'],before[p['sourcePart']]['row'])
 def test_broad_staging_and_accepted_rebuild_fail_before_mutation(self):
  import build
  from unittest.mock import patch
  for argv in (['build.py','--stage'],['build.py','--build-only','--sets','1195']):
   with patch('sys.argv',argv),self.assertRaises(AssertionError):build.main()
  for file,digest in read(OUT/'review2/accepted-and-7648-protection.json').items():self.assertEqual(sha(file),digest,file)
 def test_only_current_director_scope_in_next_review(self):
  ledger=read(ROOT/'GodotClient/Assets/T084Batch/review-ledger.json')
  self.assertEqual({e['Key'].split(':')[0] for e in ledger if e['Ready'] and e.get('ReviewEligible',True)},set(read(OUT/'batch-report.json')['secondReviewSets']))
  self.assertIn('Повторна перевірка: 3 моделі',(ROOT/'GodotClient/Scripts/Client/T084BatchReview.cs').read_text())
if __name__=='__main__':unittest.main()
