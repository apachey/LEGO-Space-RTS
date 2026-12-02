"""Final targeted registrations and unchanged acceptance baselines."""
import json,math,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import OUT,read,sha
from world_rows import frame,mv,add

def parts(sid):return {p['sourcePart'].split(':')[-1]:p for p in read(OUT/sid/'input.json')['parts']}
def point(p,local):a,r=frame(p['row']);return add(a,mv(r,local))
class FinalThreeRegression(unittest.TestCase):
 def test_all_nine_accepted_4910_7648_sealed(self):
  sealed=read(OUT/'review3/accepted-and-7648-protection.json');self.assertGreater(len(sealed),400)
  for file,h in sealed.items():self.assertEqual(sha(file),h,file)
 def test_cab_independent_chassis_rear_floor_and_closed_rim_contacts(self):
  p=parts('4940');b=p['factory-30299'];c=p['factory-30298']
  for a,al,d,dl in [('factory-30299',[0,32,-30],'18',[0,0,0]),('factory-30299',[0,24,80],'41',[0,0,0]),('38',[0,24,0],'factory-30299',[0,0,30]),('factory-30298',[0,64,-150],'factory-30299',[0,-24,-120]),('factory-30298',[-30,2,20],'75',[10,-14,0]),('factory-30298',[30,2,20],'76',[10,-14,0])]:self.assertLess(math.dist(point(p[a],al),point(p[d],dl)),.0001,a)
  #Independent floor witness:unchanged operator/console bottom must meet inside24, not outside32.
  self.assertLess(abs(point(b,[0,24,0])[1]-point(p['73'],[0,24,0])[1]),.0001)
 def test_grilles_and_lights_actual_mount_planes(self):
  p=parts('4940')
  for a,al,d,dl in [('36',[0,8,0],'factory-30299',[90,-16,20]),('72',[0,8,0],'factory-30299',[-90,-16,20]),('56',[0,8,0],'51',[0,0,0]),('57',[0,8,0],'49',[0,0,0]),('87',[0,8,0],'85',[0,10,-6]),('88',[0,8,0],'86',[0,10,-6]),('110',[0,8,0],'108',[0,10,-6]),('111',[0,8,0],'109',[0,10,-6]),('factory-72040',[0,160,0],'20',[42,10,0])]:self.assertLess(math.dist(point(p[a],al),point(p[d],dl)),.0001,a)
 def test_scooter_feet_are_stud_seated_and_upper_factory_is_upright(self):
  p=parts('7303')
  for x in [-10,10]:self.assertLess(math.dist(point(p['4'],[x,0,0]),point(p['5'],[-50,0,-x])),.0001)
  foot,_=frame(p['4']['row']);self.assertAlmostEqual(foot[2],50,places=4)
  self.assertLess(math.dist(point(p['1'],[0,-32,0]),point(p['0'],[0,0,0])),1e-7)
  _,r=frame(p['1']['row']);self.assertEqual(mv(r,[0,1,0]),[0,1,0])
 def test_control_registration_and_exact_clip_contact(self):
  p=parts('7303')
  for a,al,d,dl in [('20',[0,2,-20],'10',[0,10,-20]),('21',[0,0,0],'20',[0,0,0]),('22',[0,8,0],'21',[0,16,-10])]:self.assertLess(math.dist(point(p[a],al),point(p[d],dl)),1e-6)
  for a in ['2','3']:
   grip=point(p[a],[0,38.202,-12.045]);axis=point(p['21'],[0,8,-10]);self.assertLess(math.hypot(grip[1]-axis[1],grip[2]-axis[2]),1e-6)
  _,r=frame(p['21']['row']);_,c=frame(p['20']['row']);self.assertLess(sum(a*b for a,b in zip(mv(r,[0,-1,0]),mv(c,[0,-1,0]))),-.99999)
 def test_scooter_face_ink_unchanged_and_fixed_chassis_unchanged(self):
  old={p['sourcePart']:p for p in read(OUT/'review3/7303/input.json')['parts']}
  for p in read(OUT/'7303/input.json')['parts']:
   if ':figure:' not in p['semanticAssembly'] and p['sourcePart'].split(':')[-1] not in ['20','21','22']:self.assertEqual(p['row'],old[p['sourcePart']]['row'])
  before=next(p for p in read(OUT/'review3/7303/surfaces.before.json')['parts'] if p['file']=='30529.dat');now=next(p for p in read(OUT/'7303/surfaces.json')['parts'] if p['file']=='30529.dat')
  self.assertEqual(before['productionPrint'],now['productionPrint']);self.assertEqual([s['textureSha256'] for s in before['surfaces'] if 'texture' in s],[s['textureSha256'] for s in now['surfaces'] if 'texture' in s])
 def test_rear_stickers_only_horizontal_uv_changes(self):
  before={p['sourcePart']:p for p in read(OUT/'review3/7695/surfaces.before.json')['parts']};now=read(OUT/'7695/surfaces.json')['parts'];mirrors=0
  for p in now:
   old=before[p['sourcePart']];self.assertEqual(p['row'],old['row']);self.assertEqual(len(p['surfaces']),len(old['surfaces']))
   for s,prev in zip(p['surfaces'],old['surfaces']):
    for key in ['vertices','normals','colour','linearRGBA','textureSha256']:self.assertEqual(s.get(key),prev.get(key))
    if 'texture' in s and p['file'] in ['43720.dat','43721.dat']:
     self.assertEqual(s['uv'][1::2],prev['uv'][1::2]);self.assertTrue(all(abs(a+b-1)<1e-12 for a,b in zip(s['uv'][::2],prev['uv'][::2])));mirrors+=1
    else:self.assertEqual(s.get('uv'),prev.get('uv'))
  self.assertEqual(mirrors,2)
 def test_review_three_only(self):
  ledger=read(ROOT/'GodotClient/Assets/T084Batch/review-ledger.json');self.assertEqual({e['Key'].split(':')[0] for e in ledger if e['Ready'] and e['ReviewEligible']},{'4940','7303','7695'})
  self.assertIn('Повторна перевірка: 3 моделі',(ROOT/'GodotClient/Scripts/Client/T084BatchReview.cs').read_text())
if __name__=='__main__':unittest.main()
