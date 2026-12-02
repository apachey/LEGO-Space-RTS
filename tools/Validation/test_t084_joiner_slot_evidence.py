"""Installation slots must follow explicit joints and preserve prior budgets."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_joiner_slot_evidence as slots
import t084_resolve_review as r


class JoinerSlotsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native=w.read(w.OUT/'partial-hose-pass/7644-native.json')

    def test_two_distinct_hinge_stations_one_inventory_budget(self):
        rows=slots.validate_slots(self.native)
        self.assertEqual({s['hinge_local_station_studs'] for s in rows},{0,2})
        self.assertEqual({s['source_part'] for s in rows},{'7644:part:409','7644:part:417'})
        evidence=w.read(slots.FILE)
        self.assertEqual(evidence['inventory_budget']['official_quantity'],6)
        self.assertEqual(len(evidence['prior_engine_slots']),4)
        self.assertFalse(evidence['production_authorized'])
        self.assertTrue(all(s['fit_pose']=='OPEN' for s in rows))

    def test_changed_hinge_connection_rejected(self):
        native=deepcopy(self.native)
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:229')['members']=['part:417','part:407']
        with self.assertRaisesRegex(ValueError,'connection graph'):slots.validate_slots(native)

    def test_changed_axis_rejected(self):
        native=deepcopy(self.native)
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:232')['axes_source_candidate'][0]=[0,1,0]
        with self.assertRaisesRegex(ValueError,'axis'):slots.validate_slots(native)

    def test_displaced_joiner_rejected(self):
        native=deepcopy(self.native)
        next(p for p in native['parts'] if p['id']=='part:409')['matrix'][2][3]+=.8
        with self.assertRaisesRegex(ValueError,'frame'):slots.validate_slots(native)

    def test_missing_cover_context_rejected(self):
        native=deepcopy(self.native)
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:231')['members'].remove('part:415')
        with self.assertRaisesRegex(ValueError,'cover hinge'):slots.validate_slots(native)

    def test_duplicate_prior_slot_rejected(self):
        evidence=deepcopy(r.current_evidence());record=next(x for x in evidence['instruction_correspondence_extensions'] if x.get('id')=='JOINER_SLOTS:identity:0177')
        record['assignments']['7644:part:382']=deepcopy(record['assignments']['7644:part:409'])
        rows={p['id']:p for p in w.read(w.OUT/'review-data.json')['part_cases']}
        with self.assertRaisesRegex(ValueError,'prior answers'):list(r.validated_instruction_progress(evidence,rows,w.read(w.OUT/'review-overrides.v1.json')))


if __name__=='__main__':unittest.main()
