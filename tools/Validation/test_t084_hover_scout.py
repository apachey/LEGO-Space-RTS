#!/usr/bin/env python3
"""Regression coverage for the exported production contract."""
import copy
import json
import unittest
from validate_t084_hover_scout import RECORD,ROOT,validate
from validate_m85_asset_pipeline import read_glb
class ContractTests(unittest.TestCase):
    def setUp(self):
        self.record=json.loads(RECORD.read_text());self.glb=read_glb(ROOT/self.record['runtimeGlb'])
    def test_actual_export(self):validate(self.record,self.glb)
    def test_missing_body_rejected(self):
        for n in self.glb['nodes']:
            if n['name']=='Assembly_ChassisPilot_Combat':n['children']=[]
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
    def test_duplicate_limb_or_source_replacement_rejected(self):
        for part in ('LegRight','HandLeft','ArmLeft'):
            g=copy.deepcopy(self.glb);n=next(n for n in g['nodes'] if n['name']=='Body_Minifig_'+part+'_Close')
            clone=copy.deepcopy(n);clone['name']='Accidental_SourceProxy_'+part;g['nodes'].append(clone)
            root=next(n for n in g['nodes'] if n['name']=='Assembly_ChassisPilot_Close');root['children'].append(len(g['nodes'])-1)
            with self.subTest(part=part),self.assertRaises(AssertionError):validate(self.record,g)
    def test_reflected_or_singular_limb_frame_rejected(self):
        for scale in ([-1,1,1],[0,1,1]):
            g=copy.deepcopy(self.glb);next(n for n in g['nodes'] if n['name']=='Body_Minifig_LegRight_Close')['scale']=scale
            with self.subTest(scale=scale),self.assertRaises(AssertionError):validate(self.record,g)
    def test_scale_repair_rejected(self):
        next(n for n in self.glb['nodes'] if n['name']=='Asset_HoverScout')['scale']=[2,2,2]
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
    def test_bounds_drift_rejected(self):
        self.record['lodBounds']['Close']['max'][1]+=.1
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
    def test_wrong_socket_rejected(self):
        self.record['requiredSockets'].append('Socket_Weapon_Invented')
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
    def test_budget_overrun_rejected(self):
        self.record['lods'][0]['maximumMeshes']=0
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
    def test_self_acceptance_rejected(self):
        self.record['review']['gameDirectorAcceptance']='ACCEPTED'
        with self.assertRaises(AssertionError):validate(self.record,self.glb)
if __name__=='__main__':unittest.main()
