"""Regression of actual digital import hazards, using real source witnesses."""
import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/t086_production'))
import digital_assemblies as d
class SourceImportTests(unittest.TestCase):
 def setUp(self):
  self.records={r['identity']['stableId']:r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']}
 def test_native_alias_is_verified_not_blanket_name_match(self):
  r=d.build(self.records['building.rock_raiders.hq'])
  aliases=[p for p in r.parts if p['instruction'].get('identityResolution')=='OFFICIAL_IDENTITY_ALIAS']
  self.assertTrue(aliases)
  self.assertTrue(all(p['instruction']['sourceDesignId']=='30499' and p['mould']=='3684a' for p in aliases))
 def test_recovers_actual_reinforced_foundation(self):
  r=d.build(self.records['building.rock_raiders.hq'])
  p=next(p for p in r.parts if p['instruction']['sourcePartRef']=='619')
  self.assertEqual(p['mould'],'43802');self.assertEqual(p['instruction']['convertedMould'],'4201')
 def test_diagnostic_flexible_proxy_rejected(self):
  a=d.Construction(self.records['building.rock_raiders.hq'])
  with self.assertRaisesRegex(AssertionError,'SOURCE_PROXY_OR_IDENTITY_MISMATCH'):
   d.import_module(a,'4990',[3],(0,0,0),[17],'not_a_real_chain')
 def test_unknown_same_family_remap_rejected(self):
  a=d.Construction(self.records['building.rock_raiders.hq'])
  row={'row':'1 7 0 0 0 1 0 0 0 1 0 0 0 1 3001.dat','parents':['test']}
  with patch.object(d,'source',return_value=({'1':[row]},{'1':{'designID':'3004'}})):
   with self.assertRaisesRegex(AssertionError,'SOURCE_PROXY_OR_IDENTITY_MISMATCH'):
    d.import_module(a,'test',[1],(0,0,0),[1],'bad_mapping')
 def test_whole_facilities_unique_and_actual_pivot_has_geometry(self):
  for sid in d.IDS:
   a=d.build(self.records[sid]);keys=[json.dumps({k:p.get(k) for k in ['mould','position','basis','parent']},sort_keys=True) for p in a.parts]
   self.assertEqual(len(keys),len(set(keys)))
   self.assertTrue(all(p['instruction']['nativeShapeUnscaled'] for p in a.parts))
  a=d.build(self.records['building.rock_raiders.hq'])
  self.assertIn('Pivot_CraneTurntable',a.joints)
  self.assertTrue(any(p['mould']=='2350c' and p['parent']=='Pivot_CraneTurntable' for p in a.parts))
  self.assertTrue(any(p['mould']=='3404' and p['parent']=='Pivot_CraneTurntable' for p in a.parts))
 def test_omits_unrelated_terrain_and_optional_low_ground_cargo(self):
  a=d.build(self.records['building.rock_raiders.vehicle_service_bay'])
  refs={int(p['instruction']['sourcePartRef']) for p in a.parts}
  self.assertFalse(refs.intersection({97,103,129,133,140,141,142,143,146,151,152,153,154,157,158,159}))
  self.assertEqual(sum(p['mould']=='4476' for p in a.parts),4)
  self.assertTrue(any(p['mould']=='30072' for p in a.parts))
 def test_exit_is_canon_socket_and_not_guessed_visual_centre(self):
  a=d.build(self.records['building.rock_raiders.vehicle_service_bay']);self.assertEqual(a.sockets['Socket_ProductionExit'],[-3.125,18.75,0])
if __name__=='__main__':unittest.main()
