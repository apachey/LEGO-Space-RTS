#!/usr/bin/env python3
"""BLOCKING_NOW: whole cab allocation, immutable decisions and conservative gates."""
import copy
from pathlib import Path
import sys
import unittest
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lego_prepare
import t084_family_evidence as f
import t084_cockpit_evidence as c
import t084_review_workbench as w
import t084_resolve_review as r

class CabEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = c.current()
        cls.source = next(Path(p) for p in cls.evidence['evidence_files'] if p.endswith('4940.lxf'))
        cls.parts = lego_prepare.read_lxf(cls.source)[0]['parts']

    def test_wrong_colour_missing_member_and_print_rejected(self):
        members,_ = c.frame_members(self.parts)
        for field,value in [('materials_raw','21'),('decoration_raw','123')]:
            bad = copy.deepcopy(members);bad[0][field] = value
            with self.assertRaises(ValueError): c.frame_members(bad)
        with self.assertRaises(ValueError): c.frame_members(members[:-1])

    def test_counts_alone_cannot_accept_moved_connection(self):
        bad = copy.deepcopy(self.parts)
        pin = next(p for p in bad if p['design_id']=='3673' and p['materials_raw'].split(',')[0]=='25')
        pin['matrix'][0][3] += .1
        with self.assertRaises(ValueError): c.frame_members(bad)

    def test_existing_decision_or_allocation_cannot_be_replaced(self):
        for key in ['case_id','id']:
            a={key:'fixed','value':'human/old evidence'}
            self.assertEqual(c.merge_records([a],[a],key),[a])
            with self.assertRaises(ValueError):c.merge_records([a],[a|{'value':'new interpretation'}],key)

    def test_four_whole_frames_are_four_elements_not_164(self):
        allocations=self.evidence['composite_allocations']
        self.assertEqual({a['set'] for a in allocations},set(c.SETS))
        self.assertEqual(sum(a['canonical_quantity'] for a in allocations),4)
        members=[p for a in allocations for p in a['source_parts']]
        self.assertEqual(len(members),164);self.assertEqual(len(set(members)),164)
        self.assertTrue(all(a['canonical_part']=='30298' and a['canonical_color_id']=='6' and len(a['source_parts'])==41 for a in allocations))
        self.assertTrue(all(a['mold_relationship'].startswith('COMPOSITE_PROXY') for a in allocations))

    def test_all_members_owned_and_retained_with_appearance_gate(self):
        manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')['manifests']
        cages=[(m,a) for m in manifests.values() for a in m['research_composite_allocations'] if a['rule']==c.RULE]
        self.assertEqual(len(cages),4)
        for m,a in cages:
            self.assertEqual(a['scope_status'],'OWNED_BY_TARGET')
            self.assertFalse(m['production_authorized']);self.assertFalse(a['production_authorized'])
            self.assertTrue(a['required_appearance_correction'])
            self.assertTrue(set(a['source_parts'])<={p['source_part'] for p in m['included_source_parts']})

    def test_refreshing_either_cache_preserves_both_families(self):
        before = r.current_evidence()
        with tempfile.TemporaryDirectory(prefix='t084-cab-test-') as folder:
            output = Path(folder)/'decisions.json'
            with patch.object(r, 'DECISIONS', output):
                for refresh in [f.extend_research, c.extend_research]:
                    refresh()
                    result = w.read(output)
                    self.assertEqual(result['composite_allocations'], before['composite_allocations'])
                    self.assertEqual(result['part_resolutions'], before['part_resolutions'])
                    self.assertEqual(result['assembly_resolutions'], before['assembly_resolutions'])

    def test_human_and_previous_evidence_byte_exact(self):
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),(c.FOLDER/'before-review-overrides.v1.json').read_bytes())
        old=w.read(c.FOLDER/'before-decisions.json');new=r.current_evidence()
        for field in ['part_resolutions','assembly_resolutions','composite_allocations']:
            for record in old.get(field,[]):self.assertIn(record,new[field])
        rows={x['id']:x for x in w.read(w.OUT/'review-data.json')['part_cases']}
        for record in self.evidence['part_resolutions']:
            self.assertEqual(record['source_parts'],rows[record['case_id']]['source_parts'])

if __name__=='__main__':unittest.main()
