"""Decoration regressions independently of7694 mechanical/geometry QA."""
import unittest,sys,math
from pathlib import Path
import validate_t084_7694 as qa
sys.path.insert(0,str(qa.ROOT/'tools/t084_production_7694'))
from decoration_frames import uv,eligible,roof_y
class TrikeDecorations(unittest.TestCase):
 def test_both_wedge_roofs_are_printable_not_studs(self):
  for side,sign in [('left',1),('right',-1)]:
   self.assertTrue(eligible(side,[-sign*5,roof_y(-50),-50],[0,-1,0]))
   self.assertFalse(eligible(side,[sign*5,-4,-50],[0,-1,0]))
   self.assertFalse(eligible(side,[sign*5,0,-50],[0,1,0]))
 def test_mirrored_sheet_halves_have_opposite_u(self):
  for x in [-10,0,10,20,30]:
   v=[x,roof_y(-50)+max(0,x-10),-50]
   self.assertAlmostEqual(uv('left',v)[0]+uv('right',[-x,v[1],v[2]])[0],1)
 def test_ramp_is_unfolded_from_actual_roof(self):
  self.assertAlmostEqual(uv('right',[-30,roof_y(-80)+20,-80])[0],1)
  self.assertAlmostEqual(uv('right',[-10,roof_y(-80),-80])[0],20/(20+20*math.sqrt(2)))
 def test_canopy_uses_surface_arc_not_flat_chord(self):
  points=[[60*math.sin(t),-70,-60*math.cos(t)+2.325] for t in [-.1,0,.1]]
  values=[uv('canopy',p)[0] for p in points]
  self.assertAlmostEqual(values[1]-values[0],6/28)
  self.assertAlmostEqual(values[2]-values[1],6/28)
  self.assertFalse(eligible('canopy',[0,-100,-40],[0,1,0]))
 def test_tube_keeps_inner_wall_unprinted(self):
  self.assertTrue(eligible('tube',[20,-30,40],[0,-1,0]))
  self.assertFalse(eligible('tube',[20,-26,40],[0,-1,0]))
 def test_all_physical_allocations_and_poses_unchanged(self):
  before=qa.read(qa.ROOT/'Artifacts/T084-7694-Decoration-Correction/before-input.json');after=qa.read(qa.OUT/'input.json')
  self.assertEqual(before['parts'],after['parts']);self.assertEqual(before['productionAssembly'],after['productionAssembly'])
 def test_all_eight_required_decoration_parents(self):
  data=qa.read(qa.OUT/'surfaces.json');parts={p['sourcePart'].split(':')[-1]:p for p in data['parts'] if p.get('productionPrintTrace')}
  self.assertEqual(set(parts),{'2','16','17','18','39','76','90','96'})
  self.assertEqual({k:parts[k]['file'] for k in ['2','16','17','18','39','76']},{'2':'58947.dat','16':'41748.dat','17':'41747.dat','18':'6636.dat','39':'2723.dat','76':'50747.dat'})
  for p in parts.values():
   self.assertEqual(p['productionPrintTrace']['coincidentDecalShells'],0)
   for s in p['surfaces']:
    if s.get('texture'):
     self.assertEqual(qa.sha(s['texture']),s['textureSha256'])
     self.assertEqual(len(s['uv'])*3,len(s['vertices'])*2)
     self.assertTrue(all(math.isfinite(v) for v in s['uv']))
 def test_complete_frontal_source_art_is_hashed(self):
  from PIL import Image
  data=qa.read(qa.OUT/'surfaces.json')
  for p in data['parts']:
   if p['sourcePart'] not in ['7694:part:90','7694:part:96']:continue
   trace=p['productionPrintTrace'];self.assertEqual(qa.sha(trace['appearanceSourceFile']),trace['appearanceSourceSha256'])
   im=Image.open(trace['appearanceSourceFile']);self.assertGreaterEqual(min(im.size),350)
   self.assertEqual(trace['method'],'COMPLETE_FRONTAL_CATALOG_ART_CANONICAL_FACE_FRAME')
 def test_head_has_white_pupils_without_white_background_box(self):
  import numpy as np
  from PIL import Image
  im=np.array(Image.open(qa.OUT/'ink-3626bpr0443.png').convert('RGB'));white=np.all(im==[244,244,244],axis=2)
  self.assertGreater(int(white.sum()),1000);self.assertLess(int(white.sum()),15000)
 def test_complete_torso_includes_previously_obscured_lower_left_print(self):
  import numpy as np
  from PIL import Image
  im=np.array(Image.open(qa.OUT/'ink-973c27h27pr1317.png').convert('RGB'))
  black=np.all(im[730:1000,10:230]==[10,10,10],axis=2)
  self.assertGreater(int(black.sum()),8000)
 def test_previous_problem_receipt_preserved(self):
  folder=qa.ROOT/'Artifacts/T084-7694-Decoration-Correction';a=qa.read(folder/'director-authority.json')
  self.assertEqual(a['decision'],'PROBLEM: різни проблеми з усіма принтами')
  self.assertEqual(qa.sha(folder/'director-review-start.json'),a['receiptSha256'])
  self.assertEqual(qa.read(a['receiptFile'])[a['receiptKey']],a['decision'])
  if (qa.ROOT/'Artifacts/T084-61680-Focused-Pass-2026-10-06/7694-acceptance-receipt.json').exists():
   import t084_acceptance_integrity
   t084_acceptance_integrity.verify()
  self.assertEqual(qa.sha(folder/'before-canonical-components.glb'),a['reviewedGlbSha256'])
if __name__=='__main__':unittest.main()
