"""Reject changed construction/connector frames in bounded continuation proofs."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_commander_arm_evidence as arms
import t084_socket_family_evidence as sockets


class ContinuationEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commander={sid:w.read(arms.FOLDER/f'{sid}-native.json') for sid in arms.CONFIGS}
        cls.native=w.read(sockets.FOLDER/'7699-native.json')
        qa=next(m for m in w.read(w.QA)['models'] if m['set']=='7699')
        cls.converted=w.read(Path(qa['provenance_file']))

    def test_only_two_upper_limb_slots_allocated_per_figure(self):
        evidence=w.read(arms.FILE)
        for sid in arms.CONFIGS:
            self.assertEqual(len(arms.validate_arms(self.commander[sid],sid)),2)
            allocations=[a for a in evidence['composite_allocations'] if a['set']==sid]
            self.assertEqual(sum(a['canonical_quantity'] for a in allocations),2)
            self.assertEqual(len({p for a in allocations for p in a['source_parts']}),4)
            self.assertTrue(all(a['whole_inventory_budget']['quantity']==4 for a in allocations))
            self.assertTrue(all(a['reserved_other_slots']==['left-leg','right-leg'] for a in allocations))
            self.assertTrue(all('BLOCKING_LATER' in a['required_appearance_correction'] for a in allocations))
        self.assertFalse(evidence['production_authorized'])

    def test_wrist_without_arm_connection_rejected(self):
        native=deepcopy(self.commander['7645'])
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:5')['members']=['part:4','part:7']
        with self.assertRaisesRegex(ValueError,'graph'):arms.validate_arms(native,'7645')

    def test_wrong_wrist_axis_rejected(self):
        native=deepcopy(self.commander['7646'])
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:288')['axes_source_candidate'][0]=[0,0,0]
        with self.assertRaisesRegex(ValueError,'axis'):arms.validate_arms(native,'7646')

    def test_displaced_hand_rejected(self):
        native=deepcopy(self.commander['7645'])
        next(p for p in native['parts'] if p['id']=='part:7')['matrix'][0][3]+=.8
        with self.assertRaisesRegex(ValueError,'frame'):arms.validate_arms(native,'7645')

    def test_extra_arm_cannot_share_commander_budget(self):
        native=deepcopy(self.commander['7645'])
        p=deepcopy(next(p for p in native['parts'] if p['id']=='part:5'));p['id']='part:9999';native['parts'].append(p)
        with self.assertRaisesRegex(ValueError,'family'):arms.validate_arms(native,'7645')

    def test_seven_sockets_cover_six_wheels_and_one_cannon(self):
        rows=sockets.validate_sockets(self.native,self.converted)
        self.assertEqual(len(rows),7)
        self.assertEqual({r['socket'] for r in rows},{f'7699:part:{n}' for n in [197,409,422,487,507,530,545]})
        evidence=w.read(sockets.FILE);assignments=evidence['instruction_correspondence_extensions'][0]['assignments']
        self.assertTrue(all(a['inventory_proof']['official_quantity']==7 for a in assignments.values()))
        self.assertTrue(all('do not reuse' in a['required_appearance_correction'] for a in assignments.values()))
        self.assertFalse(evidence['production_authorized'])

    def test_displaced_suspension_socket_rejected(self):
        native=deepcopy(self.native)
        next(p for p in native['parts'] if p['id']=='part:409')['matrix'][0][3]+=.8
        with self.assertRaisesRegex(ValueError,'centre'):sockets.validate_sockets(native,self.converted)

    def test_cannon_hinge_is_not_ball_context(self):
        native=deepcopy(self.native)
        next(j for j in native['mechanical_candidates'] if j['id']=='joint:72')['motion']='hinge'
        with self.assertRaisesRegex(ValueError,'ball joint'):sockets.validate_sockets(native,self.converted)

    def test_extra_socket_cannot_spend_seven_slot_budget(self):
        native=deepcopy(self.native)
        p=deepcopy(next(p for p in native['parts'] if p['id']=='part:409'));p['id']='part:9999';native['parts'].append(p)
        with self.assertRaisesRegex(ValueError,'family'):sockets.validate_sockets(native,self.converted)


if __name__=='__main__':unittest.main()
