#!/usr/bin/env python3
"""BLOCKING_NOW: bounded identity budgets, functional distinctions, conservation."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_part_identity_evidence as identity
import t084_review_workbench as w
import t084_resolve_review as resolver


class PartIdentityEvidence(unittest.TestCase):
    def test_unique_budget_rejects_mixed_prints_and_surplus_source_copies(self):
        recon={'models':{'set':{'parts':[{'source_part':'a','source_design_id':'3626'}]}}}
        inv=[{'part_num':'3626bpr1','color_id':'14','quantity':1}]
        self.assertEqual(identity.unique_budget('set','3626','3626bpr1','14',['a'],recon,inv)['official_quantity'],1)
        with self.assertRaises(ValueError):
            identity.unique_budget('set','3626','3626bpr1','14',['a'],recon,inv+[{'part_num':'3626bpr2','color_id':'14','quantity':1}])
        recon['models']['set']['parts'].append({'source_part':'b','source_design_id':'3626'})
        with self.assertRaises(ValueError):
            identity.unique_budget('set','3626','3626bpr1','14',['a'],recon,inv)

    def test_seven_heads_have_unique_prints_and_unchanged_owners(self):
        cache=identity.current();assignments={p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual(len(assignments),7)
        self.assertEqual(len(cache['reusable_rules']),5)
        self.assertEqual({p.split(':')[0] for p in assignments},{'4910','4920','4940','4950','4970','1277','7310'})
        self.assertFalse(cache.get('assembly_resolutions'))
        for a in assignments.values():
            self.assertEqual(a['inventory_proof']['official_quantity'],1)
            self.assertEqual(a['canonical_color_id'],'14')
            self.assertIn('later',a['required_appearance_correction'])

    def test_joiner_rule_does_not_close_unproved_engine_pair(self):
        cache=identity.current(identity.JOINER_FILE)
        assignments={p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual(len(assignments),8)
        self.assertNotIn('7644:part:409',assignments)
        self.assertNotIn('7644:part:417',assignments)
        self.assertEqual(assignments['7691:part:418']['canonical_part'],'75535')
        self.assertEqual(assignments['7644:part:382']['canonical_part'],'62462')

    def test_fixed_engine_pins_are_functional_substitutes_not_mold_aliases(self):
        cache=identity.current(identity.PIN_FILE)
        assignments=cache['instruction_correspondence_extensions'][0]['assignments']
        self.assertEqual(set(assignments),{f'7644:part:{i}' for i in [380,384,393,397]})
        for a in assignments.values():
            self.assertEqual(a['canonical_part'],'6558')
            self.assertEqual(a['relationship'],'SINGLE_PART_DIGITAL_SUBSTITUTE_FUNCTIONAL_CORRECTION')
            self.assertEqual(a['inventory_proof']['official_quantity'],8)

    def test_mixed_round_panels_use_installation_not_source_colour(self):
        cache=identity.current(identity.SPLIT_FILE)
        assignments={p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual(assignments['7313:part:107']['canonical_part'],'4150pr0023')
        self.assertEqual(assignments['7313:part:121']['canonical_part'],'4150pr0023')
        self.assertEqual(assignments['7313:part:173']['canonical_part'],'4150pr0042')
        self.assertEqual({a['canonical_color_id'] for a in assignments.values()},{'7','8'})
        self.assertTrue(all(a['instruction_context'] and a['connection_context'] for a in assignments.values()))

    def test_prior_answers_and_contributor_proofs_are_immutable(self):
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),(identity.FOLDER/'before-review-overrides.v1.json').read_bytes())
        old=w.read(identity.FOLDER/'before-decisions.json');now=resolver.current_evidence()
        for field in ['part_resolutions','composite_allocations','instruction_correspondence_extensions']:
            self.assertTrue(all(row in now.get(field,[]) for row in old.get(field,[])))
        rows={row['id']:row for row in w.read(w.OUT/'review-data.json')['part_cases']}
        self.assertTrue(list(resolver.validated_instruction_progress(now,rows,w.read(w.OUT/'review-overrides.v1.json'))))
        for path in [identity.FILE,identity.PRINT_FILE,identity.JOINER_FILE,identity.PIN_FILE,identity.SPLIT_FILE]:
            self.assertIs(identity.current(path)['production_authorized'],False)


if __name__=='__main__':unittest.main()
