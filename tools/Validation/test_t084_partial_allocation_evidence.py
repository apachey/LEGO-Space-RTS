"""Reject broken attachment evidence and accidental boundary/ammo promotion."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_partial_hose_evidence as hose
import t084_partial_installation_evidence as installed


class PartialAllocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native={s:w.read(hose.FOLDER/(s+'-native.json')) for s in ['7316','7697','7645']}
        cls.converted=w.read(w.ROOT/'Artifacts/T084-Library-QA/converted/7645-provenance.json')

    def test_two_endpoint_complete_runs_not_final_curve(self):
        runs=hose.validate_runs(self.native['7316'])
        self.assertEqual(len(runs),2)
        self.assertEqual(len({e['source_part'] for run in runs for e in run['endpoints']}),4)
        for run in runs:
            self.assertIsNone(run['computed_final_curve_length'])
            self.assertEqual(run['nominal_length_studs'],13)
            self.assertLess(run['connector_chord_studs'],13)
            self.assertAlmostEqual(run['diagnostic_core_bone_length_studs'],8,places=4)

    def test_missing_endpoint_joint_rejected(self):
        native=deepcopy(self.native['7316']);j=next(j for j in native['mechanical_candidates'] if j['id']=='joint:92');j['members']=['part:513','part:463']
        with self.assertRaisesRegex(ValueError,'attachment graph'):hose.validate_runs(native)

    def test_displaced_endpoint_rejected(self):
        native=deepcopy(self.native['7316']);p=next(p for p in native['parts'] if p['id']=='part:511');p['matrix'][0][3]+=.02
        with self.assertRaisesRegex(ValueError,'endpoint frame'):hose.validate_runs(native)

    def test_shared_boundary_keeps_excluded_body(self):
        evidence=w.read(hose.FILE);r.validate_shared_integral_allocations(evidence)
        a=evidence['composite_allocations'][0];included=set(a['included_endpoint_source_parts'])
        self.assertEqual(r.manifest_allocation_scope(a,included),'SHARED_INTEGRAL_ALLOCATION')
        self.assertEqual(r.manifest_allocation_scope(a,included|{a['excluded_diagnostic_source_parts'][0]}),'UNRESOLVED_SPLIT_SCOPE')

    def test_body_partition_change_rejected(self):
        evidence=deepcopy(w.read(hose.FILE));evidence['composite_allocations'][0]['excluded_diagnostic_source_parts'].pop()
        with self.assertRaisesRegex(ValueError,'accepted ownership'):r.validate_shared_integral_allocations(evidence)

    def test_duplicate_run_rejected(self):
        evidence=deepcopy(w.read(hose.FILE));evidence['composite_allocations'][1]=deepcopy(evidence['composite_allocations'][0])
        with self.assertRaises(ValueError):r.validate_shared_integral_allocations(evidence)

    def test_flex_gate_does_not_authorize_mesh_fit(self):
        evidence=w.read(hose.FILE);gate=r.validated_production_gates(evidence)[0]
        self.assertTrue(gate['canonical_mesh_available']);self.assertEqual(gate['fit_pose'],'OPEN')
        bad=deepcopy(evidence);bad['production_gates'][0]['production_authorized']=True
        with self.assertRaises(ValueError):r.validated_production_gates(bad)

    def test_launcher_keeps_ammo_separate(self):
        measure=installed.validate_launcher(self.native['7697'])
        self.assertEqual(measure['separate_loaded_ammunition_source_part'],'7697:part:161')
        self.assertNotIn(161,installed.LAUNCHER)
        self.assertAlmostEqual(measure['proxy_height_native']/.96,4+2/3)

    def test_launcher_pin_pitch_change_rejected(self):
        native=deepcopy(self.native['7697']);j=next(j for j in native['mechanical_candidates'] if j['id']=='joint:86');j['connection_points_source'][1][2]+=.02
        with self.assertRaises(ValueError):installed.validate_launcher(native)

    def test_slopes_have_four_distinct_installed_studs(self):
        measure=installed.validate_slopes(self.native['7645'],self.converted)
        self.assertEqual(len(measure),2);self.assertEqual(sum(len(m['top_stud_centres_in_bridge_ldu']) for m in measure),4)

    def test_converted_slope_shift_rejected(self):
        converted=deepcopy(self.converted);p=next(p for p in converted if p['ref']=='124');t=p['rows'][0].split();t[2]=str(float(t[2])+.1);p['rows'][0]=' '.join(t)
        with self.assertRaisesRegex(ValueError,'bridge underside'):installed.validate_slopes(self.native['7645'],converted)

    def test_opposed_slope_facing_change_rejected(self):
        native=deepcopy(self.native['7645']);p=next(p for p in native['parts'] if p['id']=='part:131');p['matrix'][0][2]*=-1
        with self.assertRaisesRegex(ValueError,'facing'):installed.validate_slopes(native,self.converted)

if __name__=='__main__':unittest.main()
