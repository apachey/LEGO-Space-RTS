"""Exact holes and alternating insertion faces distinguish long pin slots."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_pin_station_evidence as pins


class PinStationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.native=w.read(w.OUT/'partial-hose-pass/7692-native.json')

    def test_three_distinct_cockpit_slots_and_budget(self):
        rows=pins.validate_stations(self.native)
        self.assertEqual({r['source_part']:r['beam_hole_zero_based'] for r in rows},
                         {'7692:part:196':5,'7692:part:141':6,'7692:part:217':7})
        self.assertEqual([r['source_axis_in_97'] for r in rows],[[0,0,1],[0,0,-1],[0,0,1]])
        proof=w.read(pins.FILE);assignments=proof['instruction_correspondence_extensions'][0]['assignments']
        self.assertTrue(all(a['canonical_part']=='32556a' and a['inventory_proof']['official_quantity']==3 for a in assignments.values()))
        self.assertTrue(all('BLOCKING_LATER' in a['required_appearance_correction'] for a in assignments.values()))
        self.assertFalse(proof['production_authorized'])

    def test_neighbouring_hole_is_not_same_slot(self):
        n=deepcopy(self.native);p=next(p for p in n['parts'] if p['id']=='part:196')
        beam=next(p for p in n['parts'] if p['id']=='part:97')
        for i in range(3):p['matrix'][i][3]+=.8*beam['matrix'][i][0]
        with self.assertRaisesRegex(ValueError,'station'):pins.validate_stations(n)

    def test_middle_pin_must_have_opposite_direction(self):
        n=deepcopy(self.native);p=next(p for p in n['parts'] if p['id']=='part:141')
        for i in range(3):
            p['matrix'][i][0]*=-1;p['matrix'][i][2]*=-1
        with self.assertRaisesRegex(ValueError,'direction'):pins.validate_stations(n)

    def test_rover_white_beam_is_wrong_recipient(self):
        n=deepcopy(self.native);next(p for p in n['parts'] if p['id']=='part:97')['materials_raw']='1'
        with self.assertRaisesRegex(ValueError,'construction'):pins.validate_stations(n)

    def test_long_friction_pin_is_not_functional_alias(self):
        n=deepcopy(self.native);next(p for p in n['parts'] if p['id']=='part:196')['design_id']='6558'
        with self.assertRaisesRegex(ValueError,'non-friction'):pins.validate_stations(n)

    def test_missing_central_brick_station_rejected(self):
        n=deepcopy(self.native);next(p for p in n['parts'] if p['id']=='part:91')['matrix'][0][3]+=.8
        with self.assertRaisesRegex(ValueError,'Dark3700'):pins.validate_stations(n)

    def test_joint_cannot_move_to_rover(self):
        n=deepcopy(self.native);next(j for j in n['mechanical_candidates'] if j['id']=='joint:39')['members']=['part:196','part:24']
        with self.assertRaisesRegex(ValueError,'joint'):pins.validate_stations(n)

    def test_extra_long_pin_cannot_spend_three_slots(self):
        n=deepcopy(self.native);p=deepcopy(next(p for p in n['parts'] if p['id']=='part:196'));p['id']='part:9999';n['parts'].append(p)
        with self.assertRaisesRegex(ValueError,'family'):pins.validate_stations(n)


if __name__=='__main__':unittest.main()
