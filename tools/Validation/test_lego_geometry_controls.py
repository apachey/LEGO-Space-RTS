#!/usr/bin/env python3
"""Regression checks for the measured T084 geometry defects only."""
import math
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_prepare import read_lxf
from lego_geometry_diagnostic import run, mpd_root_rows, rotation
from lego_flex_geometry import profile_for, sweep
from t084_7317_final import closest_linked_joint, FLEX_IDS

ROOT=Path.home()/'Documents/LEGO-Space-RTS-Source-Models'
CONTROL=ROOT/'Preparation/T084-controls'
MAPPING=Path('/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json')
LDRAW=Path('/Applications/Studio 2.0/ldraw')


class GeometryControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lxf4910=ROOT/'Rock_Raiders/4910 - Hover Scout/4910.lxf'
        cls.mpd4910=CONTROL/'4910/blender-preparation/4910.mpd'
        cls.lxf7647=ROOT/'Mars_Mission/7647 - MX-41 Switch Fighter/7647.lxf'
        cls.mpd7647=CONTROL/'7647/geometry-diagnosis/7647-studio.mpd'
        cls.large=CONTROL/'7317/geometry-diagnosis/7317-large-module-control.lxf'
        cls.large_mpd=CONTROL/'7317/geometry-diagnosis/7317-large-module-studio.mpd'
        cls.flex=CONTROL/'7317/geometry-diagnosis/7317-flex-control.lxf'
        cls.flex_mpd=CONTROL/'7317/geometry-diagnosis/7317-flex-studio.mpd'

    def test_minifig_local_transform_repeats_across_sets(self):
        a=run(self.lxf4910,MAPPING,self.mpd4910)['studio_mpd']
        b=run(self.lxf7647,MAPPING,self.mpd7647)['studio_mpd']
        self.assertEqual({x['part_id'] for x in a['fixed_transforms'] if int(x['part_id'].split(':')[1])<11},
                         {'part:1','part:2','part:3','part:4'})
        self.assertEqual({x['part_id'] for x in b['fixed_transforms'] if 59<=int(x['part_id'].split(':')[1])<70},
                         {'part:60','part:61','part:62','part:63'})
        self.assertFalse(any(x['part_id'] in {'part:60','part:61','part:62','part:63'} for x in b['outlier_transforms']))
        self.assertTrue(all(x['translation_error_ldu']<=0.5 and x['rotation_max_abs_error']<=0.05
                            for x in a['fixed_transforms']+b['fixed_transforms']))

    def test_large_module_keeps_unique_outliers_and_variant_errors(self):
        result=run(self.large,MAPPING,self.large_mpd)
        audit=result['studio_mpd']
        self.assertEqual(len(audit['fixed_transforms']),3)
        self.assertEqual({x['part_id'] for x in audit['outlier_transforms']},{'part:903'})
        self.assertEqual(len(audit['mapping_not_comparable']),21)
        self.assertEqual(len([x for x in audit['mapping_not_comparable']
                              if x['kind'] in ('placement_only_repeated','unresolved_mapping_singleton')]),9)
        self.assertEqual(len([x for x in audit['mapping_not_comparable']
                              if x['kind']=='shape_variant_underside']),1)
        self.assertEqual(len(result['unmapped_parts']),9)

    def test_studio_mapping_rotation_is_axis_angle_vector(self):
        # [69.282, 69.282, 69.282] is a 120 degree axis-angle vector,
        # not three independent Euler rotations.
        angle=120/math.sqrt(3)
        matrix=rotation({'x':angle,'y':angle,'z':angle})
        self.assertAlmostEqual(matrix[0][1],0,places=6)
        self.assertAlmostEqual(matrix[0][2],1,places=6)
        self.assertAlmostEqual(matrix[1][0],1,places=6)
        self.assertAlmostEqual(matrix[2][1],1,places=6)

    def test_all_13_bone_surfaces_preserve_profile_and_topology(self):
        parts=read_lxf(self.flex)[0]['parts'];rows=mpd_root_rows(self.flex_mpd)[0]
        self.assertEqual(len(parts),len(rows));self.assertEqual(len(parts),13)
        for p,row in zip(parts,rows):
            with self.subTest(part=p['id']):
                profile=profile_for(p,row[-1],LDRAW)
                surface=sweep(p,profile)
                self.assertLess(abs(surface['length_ldu']-profile['length_ldu']),0.05)
                self.assertEqual(surface['outer_radius_ldu'],4)
                self.assertEqual(surface['inner_radius_ldu'],2)
                self.assertEqual(len(surface['vertices']),(profile['segments']+1)*32)
                self.assertEqual(len(surface['faces']),profile['segments']*32+32)
                edges={}
                for face in surface['faces']:
                    for a,b in zip(face,face[1:]+face[:1]):
                        edge=tuple(sorted((a,b)));edges.setdefault(edge,[]).append((a,b))
                self.assertTrue(all(len(uses)==2 and uses[0]==uses[1][::-1] for uses in edges.values()))
                def radial_dot(face):
                    a,b,c=[surface['vertices'][i] for i in face[:3]]
                    u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
                    normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
                    radial=surface['frames'][0][1]
                    return sum(x*y for x,y in zip(normal,radial))
                self.assertGreater(radial_dot(surface['faces'][0]),0)
                self.assertLess(radial_dot(surface['faces'][1]),0)
                src=p['bones']
                for end_idx in (0,-1):
                    self.assertLess(math.dist(surface['endpoints_ldd'][end_idx],
                                  tuple(src[end_idx]['matrix'][i][3] for i in range(3))),1e-8)

    def test_large_module_five_hoses_follow_bones_and_authored_joints(self):
        full=read_lxf(ROOT/'Life_on_Mars/7317 - Aero Tube Hangar/7317.lxf')[0]
        parts=read_lxf(self.large)[0]['parts'];rows=mpd_root_rows(self.large_mpd)[0]
        checked=set()
        for part,row in zip(parts,rows):
            if part['id'] not in FLEX_IDS:continue
            checked.add(part['id']);surface=sweep(part,profile_for(part,row[-1],LDRAW))
            for i,bone in enumerate(part['bones']):
                ring=surface['vertices'][i*32:i*32+16]
                center=tuple(sum(v[j] for v in ring)/16 for j in range(3))
                source=tuple(bone['matrix'][j][3] for j in range(3))
                self.assertLess(math.dist(center,source),1e-6)
            for end in (part['bones'][0],part['bones'][-1]):
                point=tuple(end['matrix'][j][3] for j in range(3))
                self.assertLessEqual(closest_linked_joint(full,part['id'],point)['distance_ldd'],.4001)
        self.assertEqual(checked,FLEX_IDS)

    def test_unknown_flex_profile_is_error(self):
        p=read_lxf(self.flex)[0]['parts'][0].copy();p['design_id']='unknown'
        with self.assertRaisesRegex(ValueError,'unsupported flexible designID'):
            profile_for(p,'76260.dat',LDRAW)
        p['design_id']='55668'
        with self.assertRaisesRegex(ValueError,'flex mapping mismatch'):
            profile_for(p,'76270.dat',LDRAW)

    def test_preparation_pairs_source_ids_without_silent_replacement(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'lego_prepare.py'),
                 str(self.flex_mpd),'--output',str(out),'--lxf-source',str(self.flex)]
            result=subprocess.run(cmd,text=True,capture_output=True,timeout=15)
            self.assertEqual(result.returncode,0,result.stderr)
            prepared=json.loads((out/'prepared.json').read_text())
            pair=prepared['source_pair']
            self.assertEqual(pair['audit_status'],'CONTROL_MATCH')
            self.assertEqual(len(pair['mpd_to_lxf']),13)
            self.assertEqual(set(pair['mpd_to_lxf'].values()),{p['id'] for p in read_lxf(self.flex)[0]['parts']})

    def test_preparation_blocks_unresolved_large_module(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'lego_prepare.py'),
                 str(self.large_mpd),'--output',str(out),'--lxf-source',str(self.large)]
            result=subprocess.run(cmd,text=True,capture_output=True,timeout=15)
            self.assertEqual(result.returncode,0,result.stderr)
            pair=json.loads((out/'prepared.json').read_text())['source_pair']
            self.assertEqual(pair['audit_status'],'REVIEW_REQUIRED')
            self.assertEqual(pair['transform_outliers'],1)
            self.assertEqual(pair['unverified_variants'],21)


if __name__=='__main__':unittest.main()
