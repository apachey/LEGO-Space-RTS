"""A shared digital ball belongs once to the evidenced two-slot grabber pair."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_grabber_pair_evidence as g
import t084_review_workbench as w
import t084_resolve_review as r


class GrabberPairs(unittest.TestCase):
    def setUp(self):self.e=deepcopy(g.current(g.FILE))
    def test_three_pairs_six_slots_and_twenty_seven_disjoint_parts(self):
        self.assertEqual(len(g.validate_allocations(self.e)),3)
        allocations=r.materialized_allocations(self.e)
        self.assertEqual(sum(a['canonical_quantity'] for a in allocations),6)
        ids=[p for a in allocations for p in a['source_parts']]
        self.assertEqual(len(ids),27);self.assertEqual(len(set(ids)),27)
        self.assertTrue(all(a['shared_interface_source_parts'][0] not in {p for s in a['individual_slots'] for p in s['source_parts']} for a in allocations))
    def test_holder_cannot_be_spent_by_each_finger(self):
        a=self.e['composite_allocations'][0]
        a['individual_slots'][0]['source_parts'].extend(a['shared_interface_source_parts'])
        with self.assertRaises(ValueError):g.validate_allocations(self.e)
    def test_three_part_alias_cannot_drop_ball(self):
        self.e['composite_allocations'][0]['individual_slots'][0]['source_parts'].pop()
        with self.assertRaises(ValueError):g.validate_allocations(self.e)
    def test_two_slot_budget_cannot_be_one(self):
        self.e['composite_allocations'][0]['official_quantity']=1
        with self.assertRaises(ValueError):g.validate_allocations(self.e)
    def test_unrelated_pair_not_admitted(self):
        self.e['composite_allocations'][0]['id']='7314:invented-pair'
        with self.assertRaises(ValueError):g.validate_allocations(self.e)
    def test_missing_repeated_pair_not_admitted(self):
        self.e['composite_allocations'].pop()
        with self.assertRaises(ValueError):g.validate_allocations(self.e)
    def test_native_socket_and_graph_required(self):
        n=w.read(g.FOLDER/'7314-native.json');n=deepcopy(n)
        next(p for p in n['parts'] if p['id']=='part:76')['design_id']='3004'
        with self.assertRaises(ValueError):g.validate_native(n,'7314')
    def test_native_ball_joint_cannot_be_rewired(self):
        n=deepcopy(w.read(g.FOLDER/'7316-native.json'))
        next(j for j in n['mechanical_candidates'] if j['id']=='joint:46')['members']=['part:330','part:364']
        with self.assertRaises(ValueError):g.validate_native(n,'7316')
    def test_ordinary_quantity_two_not_allowed(self):
        e=deepcopy(r.current_evidence())
        aid=e['whole_part_correspondences'][0]['composite_allocation_ids'][0]
        a=next(a for a in e['composite_allocations'] if a['id']==aid);a['canonical_quantity']=2
        data=w.read(w.OUT/'review-data.json');rows={p['id']:p for p in data['part_cases']}
        with self.assertRaises(ValueError):
            list(r.validated_whole_progress(e,rows,w.read(w.OUT/'review-overrides.v1.json')))
    def test_no_production_authority(self):
        self.assertFalse(self.e['production_authorized'])
        self.assertEqual(len(r.validated_production_gates(self.e)),2)
        self.e['composite_allocations'][0]['production_authorized']=True
        with self.assertRaises(ValueError):g.validate_allocations(self.e)


if __name__=='__main__':unittest.main()
