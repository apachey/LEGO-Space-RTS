#!/usr/bin/env python3
"""BLOCKING_NOW: instruction proofs, proxy conservation and immutable history."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_rock_raiders_evidence as rr

class RockRaidersEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e = r.current_evidence()
        cls.rows = {p['id']:p for p in w.read(w.OUT/'review-data.json')['part_cases']}
        cls.human = w.read(w.OUT/'review-overrides.v1.json')

    def validate(self, evidence):
        return list(r.validated_instruction_progress(evidence, self.rows, self.human))

    def test_all_four_sets_and_inventory_units_are_disjoint(self):
        cache=rr.current();allocs=r.materialized_allocations(self.e)
        new=[a for a in allocs if a['id'] in {a['id'] for a in cache['composite_allocations']}]
        self.assertEqual(len(new),9)
        self.assertEqual({a['set'] for a in new},{'4940','4950','4970','4980'})
        self.assertEqual({a['canonical_part'] for a in new},{'30299','30295','30346c01','72040'})
        for a in new:
            self.assertEqual(a['canonical_quantity'],1)
            self.assertEqual(a['source_quantity'],len(set(a['source_parts'])))
            self.assertEqual(a['scope_status'],'OWNED_BY_TARGET')
        self.validate(self.e)
        self.assertFalse(cache['production_authorized'])

    def test_same_case_assigns_each_contributor_its_actual_official_element(self):
        records=self.validate(self.e)
        mixed=[row for row in records if len({p['canonical_part'] for p in row['assignments'].values()})>1]
        self.assertTrue(mixed)
        for row in mixed:
            for pid,proof in row['assignments'].items():
                if proof.get('allocation_id'):
                    a=next(a for a in r.materialized_allocations(self.e) if a['id']==proof['allocation_id'])
                    self.assertIn(pid,a['source_parts'])
                    self.assertEqual(proof['canonical_part'],a['canonical_part'])

    def test_double_spending_and_duplicate_source_members_rejected(self):
        e=copy.deepcopy(self.e)
        a=e['composite_allocations'][-1]
        a['source_parts'].append(e['composite_allocations'][0]['source_parts'][0])
        with self.assertRaises(ValueError):r.materialized_allocations(e)
        e=copy.deepcopy(self.e)
        proof=next(p for row in e['instruction_correspondence_extensions'] for p in row['assignments'].values() if 'inventory_proof' in p)['inventory_proof']
        proof['source_parts'].append(proof['source_parts'][0]);proof['official_quantity']+=1
        with self.assertRaises(ValueError):self.validate(e)
        e=copy.deepcopy(self.e)
        proof=next(p for row in e['instruction_correspondence_extensions'] for p in row['assignments'].values() if 'inventory_proof' in p)['inventory_proof']
        proof['source_parts'].append(e['composite_allocations'][0]['source_parts'][0]);proof['official_quantity']+=1
        with self.assertRaises(ValueError):self.validate(e)

    def test_missing_installation_wrong_identity_and_human_override_rejected(self):
        for field,value in [('instruction_context',''),('canonical_part','unproven')]:
            e=copy.deepcopy(self.e)
            next(iter(e['instruction_part_correspondences'][0]['assignments'].values()))[field]=value
            with self.assertRaises(ValueError):self.validate(e)
        human=copy.deepcopy(self.human)
        human['part_decisions'][self.e['instruction_part_correspondences'][0]['case_id']]={'choice':'UNSURE'}
        with self.assertRaises(ValueError):list(r.validated_instruction_progress(self.e,self.rows,human))

    def test_extensions_correct_members_and_page_locator_without_rewriting_history(self):
        original={a['id']:a for a in self.e['composite_allocations']}
        final={a['id']:a for a in r.materialized_allocations(self.e)}
        for aid,extra in [('4970:instruction:chassis',{'4970:part:49','4970:part:100'}),('4980:instruction:cockpit',{'4980:part:303'})]:
            self.assertEqual(set(final[aid]['source_parts'])-set(original[aid]['source_parts']),extra)
            self.assertEqual(final[aid]['canonical_quantity'],1)
        self.assertTrue(final['4940:instruction:cockpit']['instruction_context'].startswith('p16'))
        self.assertTrue(final['4950:instruction:cockpit']['instruction_context'].startswith('p16'))
        self.assertNotEqual(original['4940:instruction:cockpit']['instruction_context'],final['4940:instruction:cockpit']['instruction_context'])
        self.assertIn(original['4940:instruction:cockpit'],w.read(rr.FOLDER/'expanded-family-evidence.json')['composite_allocations'])
        bad=copy.deepcopy(self.e);bad['instruction_page_errata'][0]['original_context']='different record'
        with self.assertRaises(ValueError):r.materialized_allocations(bad)

    def test_supplemental_proofs_add_without_replacing_old_case_proof(self):
        old=self.e['instruction_correspondence_extensions']
        self.assertEqual(r.merge_instruction_extensions(old,old),old)
        bad=copy.deepcopy(old[0]);bad['rule']='unproven change'
        with self.assertRaises(ValueError):r.merge_instruction_extensions(old,[bad])
        duplicate=copy.deepcopy(self.e)
        duplicate['instruction_correspondence_extensions'].append(copy.deepcopy(duplicate['instruction_part_correspondences'][0]))
        with self.assertRaises(ValueError):self.validate(duplicate)

    def test_prior_records_all_answers_and_geometry_gate_preserved(self):
        before=w.read(rr.FOLDER/'before-decisions.json')
        for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences','composite_allocations','assembly_resolutions']:
            for record in before.get(field,[]):self.assertIn(record,self.e[field])
        self.assertEqual((rr.FOLDER/'before-review-overrides.v1.json').read_bytes(),(w.OUT/'review-overrides.v1.json').read_bytes())
        for row in self.validate(self.e):
            for proof in row['assignments'].values():self.assertTrue(proof['required_appearance_correction'])
        self.assertFalse(self.e['production_authorized'])

if __name__=='__main__':unittest.main()
