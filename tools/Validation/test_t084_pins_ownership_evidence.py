#!/usr/bin/env python3
"""BLOCKING_NOW: no friction alias, unproved closure or source loss."""
from pathlib import Path
import copy
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_pins_ownership_evidence as pins
import t084_pin_followup_evidence as follow

class PinsOwnershipEvidence(unittest.TestCase):
    def test_friction_substitute_and_nonfriction_mold_are_distinct(self):
        cache=pins.current();rows={p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual(len(rows),8)
        for pid,a in rows.items():
            self.assertTrue(a['instruction_context'] and a['connection_context'])
            if pid.startswith(('7644:','7649:')):
                self.assertEqual(a['canonical_part'],'6558')
                self.assertEqual(a['relationship'],'SINGLE_PART_DIGITAL_SUBSTITUTE_FUNCTIONAL_CORRECTION')
            else:
                self.assertEqual(a['canonical_part'],'32556a')
                self.assertEqual(a['relationship'],'MODERN_MOLD_SAME_FUNCTIONAL_LOGICAL_PART')
        self.assertTrue(set(cache['unresolved_pin_source_parts']).isdisjoint(rows))
        self.assertEqual(len(cache['unresolved_pin_source_parts']),7)

    def test_pin_case_not_closed_by_partial_inventory_budget(self):
        e=r.current_evidence();data=w.read(w.OUT/'review-data.json');h=w.read(w.OUT/'review-overrides.v1.json')
        # The original partial proof must still leave gaps. A later, independent
        # p41 engine-installation proof closes 0103; do not require it to stay open.
        original_evidence=copy.deepcopy(e)
        original_evidence['instruction_correspondence_extensions']=[row for row in e.get('instruction_correspondence_extensions',[]) if row.get('id')!='IDENTITY_ENGINE_PIN:identity:0103']
        coverage=r.whole_target_coverage(original_evidence,data,h)
        for cid in ['identity:0103','identity:0195']:
            original=next(p for p in data['part_cases'] if p['id']==cid)
            self.assertLess(coverage[cid],set(original['source_parts']))
        coverage=r.whole_target_coverage(e,data,h)
        self.assertEqual(coverage['identity:0103'],set(next(p for p in data['part_cases'] if p['id']=='identity:0103')['source_parts']))
        self.assertLess(coverage['identity:0195'],set(next(p for p in data['part_cases'] if p['id']=='identity:0195')['source_parts']))

    def test_attachment_inherits_existing_director_owner(self):
        e=pins.current();h=w.read(w.OUT/'review-overrides.v1.json')
        for a in e['assembly_resolutions']:
            self.assertNotIn(a['assembly_id'],h['assembly_decisions'])
            self.assertTrue(a['connection_context'])
            if a['rule']=='INSTRUCTION_CONTAINED_CARGO_INHERITS_ACCEPTED_OWNER':
                self.assertEqual(a['target'],h['assembly_decisions'][a['attachment_owner']]['target'])
            else:
                self.assertEqual(a['target'],'unit.rock_raiders.loader_dozer')
                self.assertEqual(a['attachment_owner'],'4950:figure:0')

    def test_factory_budget_and_members_are_preserved(self):
        cache=follow.current();e=r.current_evidence();all_alloc=r.materialized_allocations(e)
        ids=[p for a in all_alloc for p in a['source_parts']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(cache['composite_allocations']),6)
        self.assertEqual({a['canonical_part'] for a in cache['composite_allocations']},{'3829c01','3403c01'})
        for a in cache['composite_allocations']:
            self.assertEqual(a['source_quantity'],2)
            self.assertEqual(a['canonical_quantity'],1)

    def test_duplicate_references_excluded_without_deleting_source(self):
        cache=follow.current();manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')
        m=next(m for m in manifests['manifests'].values() if m['set']=='7697')
        excluded={p['source_part']:p for p in m['excluded_or_pending_source_parts']}
        for a in cache['assembly_resolutions']:
            self.assertIsNone(a['target']);self.assertEqual(a['role'],'SOURCE_ARTIFACT')
            for pid in a['source_parts']:
                self.assertIn(pid,excluded);self.assertTrue(excluded[pid]['reason'])
        self.assertFalse(manifests['production_authorized'])

    def test_unique_print_rules_do_not_extend_to_mixed_or_surplus_cases(self):
        rounds=follow.current(follow.PRINT_FILE);tiles=follow.current(follow.TILE_FILE)
        self.assertEqual(len(rounds['print_inventory_budgets']),5)
        self.assertEqual({b['canonical_part'] for b in rounds['print_inventory_budgets']},{'4150pr0040','4150pr0043','4150pr0031','4150pr0042'})
        self.assertTrue({'7313','7314'}.isdisjoint({b['set'] for b in rounds['print_inventory_budgets']}))
        self.assertTrue({'7310','7316','7699'}.isdisjoint({b['set'] for b in tiles['print_inventory_budgets']}))
        for cache in [rounds,tiles]:
            for row in cache['instruction_correspondence_extensions']:
                for a in row['assignments'].values():
                    self.assertIn('not certified',a['instruction_context'])
                    self.assertIn('later',a['required_appearance_correction'])
        e=r.current_evidence();data=w.read(w.OUT/'review-data.json');h=w.read(w.OUT/'review-overrides.v1.json')
        coverage=r.whole_target_coverage(e,data,h)
        original=next(p for p in data['part_cases'] if p['id']=='identity:0175')
        self.assertLess(coverage.get('identity:0175',set()),set(original['source_parts']))

    def test_installation_cannot_replace_human_decision(self):
        e=r.current_evidence();data={p['id']:p for p in w.read(w.OUT/'review-data.json')['part_cases']}
        human=copy.deepcopy(w.read(w.OUT/'review-overrides.v1.json'))
        human['part_decisions']['identity:0103']={'choice':'UNSURE'}
        with self.assertRaises(ValueError):list(r.validated_instruction_progress(e,data,human))

if __name__=='__main__':unittest.main()
