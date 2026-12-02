"""Physical hinge datums, disjoint inventory and bounded cascade regressions."""
import copy
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import t084_7693_hinge_evidence as p
import t084_acceptance_integrity as acceptance


class HingeStationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=p.w.read(p.FILE);cls.a=cls.result['analysis']

    def test_real_pivot_is_not_primitive_origin(self):
        self.assertEqual(self.a['sourcePrimitivePivot'],[0.,0.,-10.])
        self.assertEqual(self.a['canonicalPrimitivePivot'],[0.,0.,-20.])
        self.assertEqual(self.a['studioFirstHingeRecords']['41532']['datum'],[0.,0.,-20.])
        self.assertLess(math.dist(self.a['sourcePivotWorld'],self.a['sourceOuterPivotWorld']),.002)

    def test_tip_and_stop_are_distinct_datums(self):
        self.assertAlmostEqual(self.a['sourceJointSpanLdu'],50,places=4)
        self.assertAlmostEqual(self.a['oldCanonicalReferenceSpanLdu'],20)
        self.assertEqual(self.a['canonicalPivotToTipLdu'],50)
        self.assertEqual(self.a['canonicalPivotToStopLdu'],32)
        self.assertEqual(self.a['canonicalEffectivePinLengthLdu'],18)
        self.assertEqual(self.a['hostStackDepthLdu'],16)
        self.assertFalse(self.a['sourceHasAxialStop'])

    def test_registered_collar_and_moving_host_meet(self):
        a=self.a
        p.near(p.point(a['canonicalRegistration'],a['pinStopLocal']),a['hostEntryPlanesWorld'][0],'stop')
        p.near(p.point(a['canonicalRegistration'],a['canonicalPrimitivePivot']),
               p.point(a['canonicalMovingHostRegistration'],a['outerLocalPivot']),'pivot')
        p.near(a['derivedMovingHostTranslationLdu'],[0,-2,0],'entire moving host shift')
        self.assertFalse(a['rawSourceCanBeReplacedWithoutMovingHostCorrection'])
        self.assertFalse(a['productionFitApproved'])

    def test_wrong_collar_frame_is_rejected(self):
        m=copy.deepcopy(self.a['canonicalRegistration']);m[1][3]+=2
        with self.assertRaises(ValueError):
            p.near(p.point(m,self.a['pinStopLocal']),self.a['hostEntryPlanesWorld'][0],'missing collar depth')

    def test_moving_cut_preserves_all_internal_connections(self):
        a=self.a
        self.assertEqual(set(a['movingHostRigidCut']),{'7','8','9'})
        self.assertEqual(set(a['movingHostSourceParts']),{f'7693:part:{n}' for n in range(30,38)})
        delta=np.asarray(a['derivedMovingHostTranslationLdu'])
        for pid,m in a['canonicalMovingCutFrames'].items():
            before=np.asarray(a['sourcePlacements'][pid.split(':')[-1]])
            np.testing.assert_allclose(np.asarray(m)[:3,:3],before[:3,:3],atol=1e-12)
            np.testing.assert_allclose(np.asarray(m)[:3,3]-before[:3,3],delta,atol=1e-12)
        self.assertEqual(a['internalMovingJointIds'],['joint:11','joint:12'])

    def test_one_factory_slot_not_two_parts_or_red_axle(self):
        alloc=self.result['new_proofs']['composite_allocations']
        self.assertEqual(len(alloc),1)
        self.assertEqual(alloc[0]['source_parts'],p.MEMBERS)
        self.assertEqual(alloc[0]['canonical_quantity'],1)
        self.assertNotIn('7693:part:31',alloc[0]['source_parts'])
        records=self.result['new_proofs']['instruction_correspondence_extensions']
        self.assertEqual({r['case_id'] for r in records},p.CASES)
        self.assertEqual({v['allocation_id'] for r in records for v in r['assignments'].values()},{alloc[0]['id']})

    def test_cascade_is_only_two_cases_no_new_authorization(self):
        audit=p.w.read(p.OUT/'cascade-audit.json')
        self.assertEqual(set(audit['closed_cases']),p.CASES)
        self.assertEqual(audit['after']['unresolved'],88)
        self.assertEqual(audit['after']['TECHNICAL_GEOMETRY_REQUIRED'],4)
        self.assertEqual(audit['after']['FLEX_PATH_REQUIRED'],10)
        self.assertEqual(audit['newly_ready'],[])
        self.assertFalse(audit['production_authorized'])
        self.assertEqual(audit['61680'],'UNCHANGED_OPEN')

    def test_connectivity_changed_record_is_rejected(self):
        with patch.object(Path,'read_bytes',return_value=b'\x00'*129):
            with self.assertRaises(ValueError):p.studio_hinge('30552',{})

    def test_accepted_glbs_and_reference_provenance(self):
        acceptance.verify()
        for path,digest in self.result['evidence_files'].items():
            self.assertEqual(p.w.sha(Path(path)),digest,path)


if __name__=='__main__':unittest.main()
