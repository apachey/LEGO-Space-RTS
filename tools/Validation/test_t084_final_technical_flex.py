"""Physical negative witnesses must not become aliases, poses or exclusions."""
from pathlib import Path
import math
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_final_technical_flex as p
import t084_acceptance_integrity as acceptance


class FinalPhysicalWitnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=p.w.read(p.FILE);cls.g=cls.r['clusters']

    def test_exact_scope_excludes_parked_dependencies(self):
        self.assertEqual(set(self.r['cases']),p.CASES)
        self.assertEqual(len(p.CASES),13)
        self.assertNotIn('identity:0164',self.r['cases'])
        self.assertEqual(set(self.r['parked_excluded']),{'identity:0164','7648/57702'})

    def test_build_step_is_not_source_rigid_id(self):
        for x in self.g['7316-handed-seats']['pair']:
            self.assertEqual(x['source_rigid'],'7')
            self.assertIn('main19',x['slot'])

    def test_equal_fairing_holes_do_not_prove_host_seating(self):
        for x in self.g['7316-handed-seats']['pair']:
            self.assertTrue(x['port_layout_equal'])
            for port in x['port_registration']:
                self.assertEqual(port['typed_physical_seats'],[])
                for c in port['parallel_seat_checks']:
                    self.assertGreater(c['radial_residual_ldu'],40)

    def test_entry_direction_is_retained(self):
        # Both DAT peghole references have local +Y mapped to +Z. Their
        # opposite shell/BFC normals do not reverse the connector axis.
        for x in self.g['7316-handed-seats']['pair']:
            self.assertTrue(x['handedness_preserved'])
            self.assertEqual({q['signed_source_target_axis_dot'] for q in x['port_registration']},{1.})

    def test_angle_connector_halves_have_distinct_socket_axes(self):
        hs=self.g['7316-handed-seats']['hosts']
        ids={x['source_part'] for x in hs if x['design']=='32014'}
        for pid in ids:
            ports=[x for x in hs if x['source_part']==pid and x['kind'].startswith('angled_axle')]
            self.assertEqual(len(ports),2)
            self.assertLess(abs(np.dot(ports[0]['axis'],ports[1]['axis'])),.00001)

    def test_two_distinct_rod_phases_satisfy_same_physical_clips(self):
        for r in self.g['7649-rod-stop-phase']['installations']:
            lo,hi=r['clip_support_interval_ldu']
            alternatives=r['nonunique_axial_registration_witnesses']
            self.assertEqual([a['rod_stop_phase_ldu'] for a in alternatives],[0,10])
            for a in alternatives:
                x,y=a['canonical_long_shaft_interval']
                self.assertLessEqual(x,lo);self.assertGreaterEqual(y,hi)
            a,b=r['allowable_canonical_axial_phase_interval_ldu']
            self.assertGreater(b-a,60)

    def test_source_and_canonical_stops_not_silently_equated(self):
        for r in self.g['7649-rod-stop-phase']['installations']:
            self.assertEqual(r['source_geometry']['stop'],[-4,0])
            self.assertEqual(r['canonical_geometry']['stop'],[-8,0])
            self.assertAlmostEqual(r['source_short_tip_in_cone_ldu'],6.8)
            self.assertAlmostEqual(r['cone_in_rod_frame'][1][3],5.2,places=3)
            self.assertEqual(r['cone_round_bore']['interval'],[0,12])

    def test_studio_obsolete_tip_is_not_new_corrected_geometry(self):
        self.assertEqual(self.r['studio_fixed_first_records']['63965']['first_datum'],[0,18,0])
        self.assertEqual(self.g['7649-rod-stop-phase']['studio_revision_difference']['pinned_corrected_short_stub_ldu'],16)

    def test_flex_lengths_recomputed_without_rescaling(self):
        allruns=[*self.g['7312-7314-tabbed-runs']['runs']['7312'],
                 *self.g['7312-7314-tabbed-runs']['runs']['7314'],*self.g['7313-tabbed-runs']['runs']]
        for r in allruns:
            length=sum(math.dist(a,b) for a,b in zip(r['source_path'],r['source_path'][1:]))/.8
            self.assertAlmostEqual(length,r['bone_polyline_studs'],places=10)
            self.assertGreater(abs(length-12),3)
            self.assertFalse(r['path_rescaled']);self.assertFalse(r['production_geometry_generated'])
            self.assertEqual(r['canonical_end_origin_span_ldu'],224)

    def test_shared_body_rigid_does_not_select_hose_host(self):
        for r in self.g['7313-tabbed-runs']['runs']:
            end=next(x for x in r['terminal_rigid_summaries'] if x['rigid']=='17')
            self.assertTrue(end['shared_body_is_not_a_host_selection'])
            self.assertGreater(len(end['non_hose_parts']),40)
            self.assertFalse(r['terminal_seat_canonical_verified'])

    def test_halfpin_bore_error_is_not_hidden_by_tolerance(self):
        runs=[*self.g['7312-7314-tabbed-runs']['runs']['7314'],*self.g['7313-tabbed-runs']['runs']]
        for r in runs:
            a=r['adapter'];self.assertFalse(a['physical_seating_proven'])
            for s in a['physical_bore_checks']:
                self.assertAlmostEqual(s['registration']['radial_residual_ldu'],.5,places=3)

    def test_loose_copy_permutations_do_not_prove_surplus(self):
        self.assertEqual(len(self.r['samples']),6)
        for r in self.r['samples'].values():
            self.assertEqual(r['joint_count'],0)
            self.assertFalse(r['surplus_proven']);self.assertFalse(r['copy_binding_present'])
        self.assertEqual(self.g['7649-two-14L-arches']['source_installed_hose_parts'],[])
        self.assertEqual(len(self.g['7649-two-14L-arches']['copy_permutation_witness']),2)

    def test_black_and_dark_gray_tabbed_cap_catalogs_are_distinct(self):
        self.assertIn('30527c02.dat',self.g['7312-7314-tabbed-runs']['runs']['7312'][0]['nominal_12L_authority'])
        self.assertIn('30527c01.dat',self.g['7313-tabbed-runs']['runs'][0]['nominal_12L_authority'])
        self.assertNotIn('30527c03.dat',self.g['7313-tabbed-runs']['runs'][0]['nominal_12L_authority'])

    def test_current_accepted_asset_authority_unchanged(self):
        acceptance.verify()
        self.assertEqual(self.r['new_proofs'],{})
        self.assertFalse(self.r['production_authorized'])


if __name__=='__main__':unittest.main()
