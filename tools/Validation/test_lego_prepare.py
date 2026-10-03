#!/usr/bin/env python3
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_prepare import load, validate, matrix, multiply, components, bounded_run, validate_lod_membership, diagnostic_assemblies, validate_blender_mode

class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.data={'parts':[{'id':str(i),'design_id':'brick','color':'4'} for i in range(3)]}
        self.manual={'assemblies':[{'id':'main','members':['0','1','2'],'relationship':'independent','parent':None}]}
    def test_partition(self): self.assertEqual(validate(self.data,self.manual)['part_count'],3)
    def test_missing_part(self):
        self.manual['assemblies'][0]['members'].pop()
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_duplicate_part(self):
        self.manual['assemblies'][0]['members'].append('0')
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_dangling_part(self):
        self.manual['assemblies'][0]['members'].append('99')
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_cycle(self):
        self.manual['assemblies'][0]['parent']='main'
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_identity_change(self):
        self.manual['part_identity']={'0':['other','4']}
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_unknown_pose_blocked(self):
        self.manual['poses']=[{'id':'test','members':['0'],'transforms':{'0':[[int(i==j) for j in range(4)] for i in range(4)]},'status':'REVIEW_REQUIRED'}]
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_dangling_mechanism(self):
        self.manual['mechanisms']=[{'id':'test','members':['99']}]
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_animation_blocked(self):
        self.manual['mechanisms']=[{'id':'test','members':['0'],'animation_enabled':True}]
        with self.assertRaises(ValueError):validate(self.data,self.manual)
    def test_connectivity_not_distance(self):
        self.assertEqual(components(['0','1','2'],[['0','2']]),[['0','2'],['1']])
    def test_mpd_submodels_inherit_color_transform(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'model.mpd'
            p.write_text('0 FILE main.ldr\n1 4 10 0 0 1 0 0 0 1 0 0 0 1 child.ldr\n0 FILE child.ldr\n1 16 0 20 0 1 0 0 0 1 0 0 0 1 brick.dat\n')
            data,_=load(p);part=data['parts'][0]
            self.assertEqual(part['color'],'4');self.assertEqual([r[3] for r in part['matrix'][:3]],[10,20,0])
            self.assertEqual(data['authored_groups'][0]['members'],[part['id']])
    def test_mpd_cycle(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'model.mpd';p.write_text('0 FILE a.ldr\n1 4 0 0 0 1 0 0 0 1 0 0 0 1 a.ldr\n')
            with self.assertRaises(ValueError):load(p)
    def test_nonfinite(self):
        with self.assertRaises(ValueError):matrix([float('nan')]*12)
    def test_lxf_matrix_layout(self):
        self.assertEqual(matrix([1,0,0,0,1,0,0,0,1,2,3,4],True),[[1,0,0,2],[0,1,0,3],[0,0,1,4],[0,0,0,1]])
    def test_timeout_no_retry(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError,'timeout.*no retry'):
                bounded_run([sys.executable,'-c','import time;time.sleep(10)'],0.1,Path(d)/'log')
    def test_failure_no_retry(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError,'exit 7.*no retry'):
                bounded_run([sys.executable,'-c','raise SystemExit(7)'],2,Path(d)/'log')
    def test_lod_boundary(self):
        data={'manual':self.manual};data['manual']['mechanisms']=[{'id':'hinge','members':['0']}]
        with self.assertRaisesRegex(ValueError,'boundary'):
            validate_lod_membership(data,[{'source_members':['0','1'],'mechanical_nodes':[]}])
    def test_lod_ownership_loss(self):
        data={'manual':self.manual};data['manual']['mechanisms']=[{'id':'hinge','members':['0']}]
        with self.assertRaisesRegex(ValueError,'ownership'):
            validate_lod_membership(data,[{'source_members':['0'],'mechanical_nodes':[]}])
    def test_lod_omission(self):
        self.assertTrue(validate_lod_membership({'manual':self.manual},[{'source_members':['1','2'],'mechanical_nodes':[]}]))
    def test_container(self):
        self.manual['containers']=[{'id':'operator','parent':'main','relationship':'figure'}]
        self.assertTrue(validate(self.data,self.manual)['references'])
    def test_diagnostic_groups_are_review_only_and_cover_all_parts(self):
        data={'parts':[{'id':'a','submodel':'main.ldr'},{'id':'b','submodel':'main.ldr'},
                       {'id':'c','submodel':'pilot.ldr'}]}
        groups=diagnostic_assemblies(data)
        self.assertEqual([g['relationship'] for g in groups],['unknown','unknown'])
        self.assertTrue(all(g['status']=='REVIEW_REQUIRED' for g in groups))
        self.assertEqual({p for g in groups for p in g['members']},{'a','b','c'})
        self.assertEqual(sum(len(g['members']) for g in groups),3)
    def test_diagnostic_mode_does_not_relax_production_gate(self):
        data={'format':'MPD','status':'DIAGNOSTIC_ONLY_REVIEW_REQUIRED','parts':[], 'source_pair':None}
        with self.assertRaisesRegex(ValueError,'confirmed partition'):
            validate_blender_mode(data,False)
        self.assertIsNone(validate_blender_mode(data,True))
    def test_unverified_geometry_stays_blocked_for_production(self):
        data={'format':'MPD','status':'SPLIT_CONFIRMED','parts':[],
              'source_pair':{'audit_status':'REVIEW_REQUIRED'}}
        with self.assertRaisesRegex(ValueError,'unresolved geometry audit'):
            validate_blender_mode(data,False)
        self.assertIsNone(validate_blender_mode(data,True))
    def test_diagnostic_mode_does_not_relax_non_mpd_input(self):
        with self.assertRaisesRegex(ValueError,'MPD/io'):
            validate_blender_mode({'format':'LXF','status':'DIAGNOSTIC_ONLY_REVIEW_REQUIRED','parts':[]},True)

if __name__=='__main__':unittest.main()
