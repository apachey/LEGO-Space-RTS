#!/usr/bin/env python3
"""BLOCKING_NOW: installation allocation rejects missing/moved/conflicting evidence."""
from pathlib import Path
from copy import deepcopy
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lego_prepare
import t084_review_workbench as w
import t084_installation_identity_evidence as e
import t084_resolve_review as r
from t084_reconcile_source import load_catalog, inventory_for


class InstallationEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        qa = w.read(w.QA)
        root = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
        cls.native = {s:lego_prepare.read_lxf(root/next(m['source_file'] for m in qa['models'] if m['set']==s))[0]['parts']
                      for s in ['7314','7697']}

    def test_panels_preserve_plain_pair_and_exact_split(self):
        cache = e.current(e.FILE)
        rows = {p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual({p:a['canonical_part'] for p,a in rows.items()}, {
            '7314:part:69':'4150pr0041','7314:part:182':'4150pr0041',
            '7314:part:123':'4150pr0023','7314:part:153':'4150pr0023'})
        self.assertEqual(cache['preserved_plain_source_parts'], ['7314:part:128','7314:part:158'])
        self.assertIs(cache['production_authorized'], False)

    def test_panel_mount_rejects_proximity_without_stud_alignment(self):
        native = deepcopy(self.native['7314'])
        next(p for p in native if p['id']=='part:69')['matrix'][0][3] += .001
        with self.assertRaisesRegex(ValueError, 'stud plane'):
            e.validate_mounts(native)
        native = deepcopy(self.native['7314'])
        next(p for p in native if p['id']=='part:69')['matrix'][1][1] *= -1
        with self.assertRaisesRegex(ValueError, 'stud plane'):
            e.validate_mounts(native)

    def test_panel_missing_member_or_changed_support_rejected(self):
        with self.assertRaisesRegex(ValueError, 'six-disc'):
            e.validate_mounts([p for p in self.native['7314'] if p['id']!='part:128'])
        native = deepcopy(self.native['7314'])
        next(p for p in native if p['id']=='part:70')['design_id'] = '3039'
        with self.assertRaisesRegex(ValueError, 'support'):
            e.validate_mounts(native)

    def test_panel_budget_rejects_surplus_or_missing_print_relationship(self):
        catalog = load_catalog(w.CSV, ['7314'])
        inv = inventory_for('7314', *catalog[:4])[0]
        e.validate_budget(inv, catalog[6])
        changed = deepcopy(inv)
        next(p for p in changed if p['part_num']=='4150pr0041')['quantity'] = 3
        with self.assertRaises(ValueError):
            e.validate_budget(changed, catalog[6])
        with self.assertRaises(ValueError):
            e.validate_budget(inv, {'P':{'4150':{'4150pr0023'}}})

    def test_socket_is_only_one_installed_functional_substitute(self):
        cache = e.current(e.SOCKET_FILE)
        row = cache['instruction_correspondence_extensions'][0]
        self.assertEqual(set(row['assignments']), {'7697:part:131'})
        a = row['assignments']['7697:part:131']
        self.assertEqual((a['canonical_part'],a['canonical_color_id']), ('32174','15'))
        self.assertEqual(a['inventory_proof']['official_quantity'], 1)
        self.assertIn('surfaces differ', a['connection_context'])
        self.assertIn('later', a['required_appearance_correction'])
        self.assertIs(cache['production_authorized'], False)

    def test_socket_rejects_displaced_ball_or_wrong_axle_axis(self):
        e.validate_socket_mount(self.native['7697'])
        native = deepcopy(self.native['7697'])
        next(p for p in native if p['id']=='part:149')['matrix'][0][3] += .001
        with self.assertRaisesRegex(ValueError, 'ball centre'):
            e.validate_socket_mount(native)
        native = deepcopy(self.native['7697'])
        next(p for p in native if p['id']=='part:135')['matrix'][0][0] *= -1
        with self.assertRaisesRegex(ValueError, 'cross axle'):
            e.validate_socket_mount(native)

    def test_instruction_validator_preserves_human_and_single_slot_guards(self):
        evidence = r.current_evidence()
        rows = {p['id']:p for p in w.read(w.OUT/'review-data.json')['part_cases']}
        human = w.read(w.OUT/'review-overrides.v1.json')
        self.assertTrue(list(r.validated_instruction_progress(evidence, rows, human)))
        changed = deepcopy(human)
        changed['part_decisions']['identity:0544'] = {'choice':'UNSURE'}
        with self.assertRaisesRegex(ValueError, 'prior answers'):
            list(r.validated_instruction_progress(evidence, rows, changed))
        changed = deepcopy(evidence)
        row = next(x for x in changed['instruction_correspondence_extensions'] if x.get('id')=='INSTALLATION_SOCKET:identity:0544')
        row['assignments']['7697:part:131']['inventory_proof']['official_quantity'] = 2
        with self.assertRaisesRegex(ValueError, 'exact unconsumed'):
            list(r.validated_instruction_progress(changed, rows, human))

    def test_human_input_and_all_old_proofs_remain_exact(self):
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),
                         (e.FOLDER/'restored-before-review-overrides.v1.json').read_bytes())
        old = w.read(e.FOLDER/'restored-before-decisions.json')
        now = r.current_evidence()
        for field in ['part_resolutions','partial_part_correspondences','composite_allocations',
                      'whole_part_correspondences','instruction_part_correspondences','instruction_correspondence_extensions']:
            self.assertTrue(all(row in now.get(field,[]) for row in old.get(field,[])), field)


if __name__ == '__main__':
    unittest.main()
