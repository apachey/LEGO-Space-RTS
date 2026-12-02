"""Independent fault injection for the newly authorized7694 production assembly."""
import unittest,copy,json,hashlib
from pathlib import Path
import validate_t084_7694 as qa
from world_rows import frame,row
class TrikeProduction(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.source=qa.read(qa.OUT/'input.json')
 def test_exact_scoped_authority(self):
  self.assertTrue(qa.authorized(qa.KEY));self.assertFalse(qa.authorized('4910:unit.rock_raiders.hover_scout'))
 def test_mechanical_seats_controls(self):self.assertEqual(qa.mechanical(self.source)['rotorDatumSeating'],'PASS')
 def test_disc_is_not_interchangeable_with_pulley(self):
  s=copy.deepcopy(self.source);p=next(p for p in s['parts'] if p['sourcePart']=='7694:part:39');p['canonicalIdentity']='3736';p['file']='3736.dat'
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_front_station_cannot_use_central_transform(self):
  s=copy.deepcopy(self.source);parts={p['sourcePart']:p for p in s['parts']};parts['7694:part:61']['row']=parts['7694:part:39']['row']
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_wrong_local_axis_rejected(self):
  s=copy.deepcopy(self.source);p=next(p for p in s['parts'] if p['sourcePart']=='7694:part:39');at,r=frame(p['row']);p['row']=row(0,at,[[1,0,0],[0,1,0],[0,0,1]],p['file'])
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_shifted_pulley_seat_rejected(self):
  s=copy.deepcopy(self.source);p=next(p for p in s['parts'] if p['sourcePart']=='7694:part:62');at,r=frame(p['row']);at[0]+=.1;p['row']=row(15,at,r,p['file'])
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_source_proxy_cannot_remain(self):
  s=copy.deepcopy(self.source);s['parts'][0]['file']='87751.dat'
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_detached_hand_rejected(self):
  s=copy.deepcopy(self.source);p=next(p for p in s['parts'] if p['sourcePart']=='7694:part:94');at,r=frame(p['row']);at[1]+=.2;p['row']=row(15,at,r,p['file'])
  with self.assertRaises(AssertionError):qa.mechanical(s)
 def test_all_previous_protected_files_byte_identical(self):
  correction=qa.ROOT/'Artifacts/T084-7694-Decoration-Correction/protected-start.json'
  seal=qa.read(correction if correction.exists() else qa.OUT/'protected-start.json');self.assertGreaterEqual(len(seal),4230)
  acceptance=qa.ROOT/'Artifacts/T084-61680-Focused-Pass-2026-10-06/7694-acceptance-receipt.json'
  if acceptance.exists():
   import t084_acceptance_integrity
   seal=t084_acceptance_integrity.effective_protected_seal(seal)
  for p,h in seal.items():self.assertEqual(qa.sha(p),h,p)
 def test_one_candidate_preserves_historical_review_ledger(self):
  root=qa.ROOT/'GodotClient/Assets/T084Batch';ledger=qa.read(root/'review-7694.json');self.assertEqual(len(ledger),1);self.assertEqual(ledger[0]['Key'],qa.KEY)
  old=qa.read(root/'review-ledger.json');self.assertEqual(len(old),13)
  self.assertFalse(any(e['Key'].startswith('7694:') for e in old))
if __name__=='__main__':unittest.main()
