#!/usr/bin/env python3
"""BLOCKING_NOW: explicit instruction scope and immutable accepted boundaries."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_ownership_instruction_evidence as owner
import t084_resolve_review as resolver


class InstructionOwnership(unittest.TestCase):
    def test_every_closure_has_complete_chain_and_exact_source_context(self):
        cache = owner.current()
        human = w.read(w.OUT/'review-overrides.v1.json')
        self.assertEqual(len(cache['assembly_resolutions']), 19)
        for a in cache['assembly_resolutions']:
            self.assertNotIn(a['assembly_id'], human['assembly_decisions'])
            chain = a['ownership_chain']
            self.assertEqual(chain['source_group'], a['source_parts'])
            self.assertEqual(chain['t083_target'], a['target'])
            self.assertTrue(chain['official_instruction_steps'])
            self.assertTrue(chain['official_subassembly'])
            self.assertEqual(chain['final_construction'], a['attachment_owner'])
            self.assertTrue(a['connection_context'])
            accepted = human['assembly_decisions'].get(a['attachment_owner'])
            if accepted:
                self.assertEqual(a['target'], accepted['target'])

    def test_hose_exclusion_only_known_core_not_included_endpoints(self):
        cache = owner.current()
        rows = [a for a in cache['assembly_resolutions'] if a['role'] == 'SOURCE_ARTIFACT']
        self.assertEqual(len(rows), 8)
        parts = {p for a in rows for p in a['source_parts']}
        self.assertEqual(parts, {f'7316:part:{i}' for i in [520,521,522,536,537,538,539,553]})
        self.assertTrue(parts.isdisjoint({'7316:part:464','7316:part:511','7316:part:512','7316:part:513'}))
        for a in rows:
            self.assertIsNone(a['target'])
            self.assertTrue(set(a['source_parts']) <= set(a['known_run_source_parts']))
            self.assertIn('endpoints', a['exclusion_reason'])

    def test_capture_substitute_not_blanket_mold_alias_or_crew_exclusion(self):
        cache = owner.current(owner.PAYLOAD_FILE)
        assignments = {p:a for row in cache['instruction_correspondence_extensions'] for p,a in row['assignments'].items()}
        self.assertEqual(set(assignments), {'7692:part:4','7692:part:296','7693:part:83'})
        for a in assignments.values():
            self.assertEqual(a['relationship'], 'SINGLE_PART_DIGITAL_SUBSTITUTE')
            self.assertEqual((a['canonical_part'],a['canonical_color_id']), ('58843','15'))
            self.assertIn('later geometry gate', a['required_appearance_correction'])
        human = w.read(w.OUT/'review-overrides.v1.json')
        rows = {a['id']:a for a in w.read(w.OUT/'review-data.json')['part_cases']}
        checked = list(resolver.validated_instruction_progress(resolver.current_evidence(), rows, human))
        self.assertTrue({'identity:0091','identity:0484'} <= {a['case_id'] for a in checked})

    def test_all_original_questions_remain_auditable(self):
        audit = w.read(owner.FOLDER/'full-ownership-audit.json')
        self.assertEqual((audit['examined'],audit['closed'],audit['remaining']), (63,19,44))
        self.assertEqual(len({a['assembly_id'] for a in audit['rows']}), 63)
        for a in audit['rows']:
            if not a['closed']:
                self.assertTrue(a['unresolved_reason'])
                self.assertEqual(a['instruction_chain_status'], 'INCOMPLETE_EXPLICIT_OPEN')

    def test_human_bytes_and_all_sources_preserved(self):
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),
                         (owner.FOLDER/'before-review-overrides.v1.json').read_bytes())
        audit = w.read(owner.FOLDER/'closure-audit.json')
        self.assertEqual(audit['status'], 'PASS')
        self.assertEqual(audit['unique_source_parts_preserved'], 12853)
        self.assertEqual(audit['source_models_unchanged'], 41)
        self.assertFalse(audit['production_authorized'])
        self.assertFalse(audit['new_blocking_case_ids'])
        for m in audit['manifest_reports'].values():
            self.assertTrue(m['exact_source_coverage'])

    def test_low_yield_is_recorded_not_converted_to_human_questions(self):
        audit = w.read(owner.FOLDER/'low-yield-family-research.json')
        self.assertEqual([x['closures'] for x in audit['passes']], [0,0])
        routes = w.read(owner.FOLDER/'remaining-classification.json')
        self.assertEqual(routes['remaining'], routes['automatic_or_researchable'] + routes['technical_evidence_blocked'])
        self.assertEqual(routes['confirmed_genuinely_human_only'], 0)


if __name__ == '__main__':
    unittest.main()
