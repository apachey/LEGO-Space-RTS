#!/usr/bin/env python3
"""BLOCKING_NOW: full-run identity, partial-case safety and source conservation."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lego_prepare
import t084_ribbed_hose_evidence as h
import t084_resolve_review as r
import t084_review_workbench as w

class HoseEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=h.current()
        cls.manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')['manifests']

    def test_physical_runs_not_segment_quantity(self):
        self.assertEqual(len(self.e['family_signatures']),16)
        self.assertEqual(len(self.e['composite_allocations']),14)
        self.assertEqual(self.e['target_end_placements_applied'],28)
        self.assertEqual(len(self.e['rules']),5)
        self.assertEqual({a['canonical_part'] for a in self.e['family_signatures']},{'78c04','78c10','78c13','78c14'})
        self.assertTrue(all(a['canonical_quantity']==1 and a['required_appearance_correction'] and not a['production_authorized'] for a in self.e['family_signatures']))

    def test_cross_set_lengths_are_not_blanket_alias(self):
        record=next(x for x in self.e['part_resolutions'] if x['case_id']=='identity:0088')
        self.assertEqual(r.canonical_for(record,'4970:part:315'),'78c14')
        self.assertEqual(r.canonical_for(record,'7694:part:57'),'78c04')
        bad=copy.deepcopy(record);del bad['canonical_part_by_set']['7694']
        with self.assertRaises(ValueError):r.canonical_for(bad,'4970:part:315')

    def test_coaxial_length_rejects_gap_and_wrong_axis(self):
        path=next(Path(p) for p in self.e['evidence_files'] if p.endswith('7694.lxf'))
        parts={p['id']:p for p in lego_prepare.read_lxf(path)[0]['parts']}
        a,b,axle=[parts['part:'+str(i)] for i in [57,58,50]]
        self.assertEqual(h.sleeve_length(a,b,axle),4)
        bad=copy.deepcopy(b);bad['matrix'][0][3]+=.1
        with self.assertRaises(ValueError):h.sleeve_length(a,bad,axle)
        bad=copy.deepcopy(b)
        for i in range(3):bad['matrix'][i][2]=a['matrix'][i][0]
        with self.assertRaises(ValueError):h.sleeve_length(a,bad,axle)

    def test_split_scope_is_not_promoted_or_removed(self):
        split=[a for a in self.e['family_signatures'] if a['set']=='7316']
        self.assertEqual(len(split),2)
        self.assertTrue(all(a['scope_status']=='UNRESOLVED_SPLIT_SCOPE' for a in split))
        self.assertFalse(any(a['set']=='7316' for a in self.e['composite_allocations']))
        allocated={p for a in self.e['composite_allocations'] for p in a['source_parts']}
        self.assertFalse(allocated & {'7316:part:514','7316:part:515','7692:part:458','7692:part:459'})
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),(h.FOLDER/'before-review-overrides.v1.json').read_bytes())

    def test_partial_correspondence_keeps_case_blocking(self):
        progress=self.e['partial_part_correspondences'][0]
        self.assertEqual(len(progress['source_parts']),12)
        self.assertEqual(len(progress['remaining_source_parts']),4)
        row=next(p for p in w.read(w.OUT/'queue-reduction.json')['part_cases'] if p['id']==progress['case_id'])
        self.assertNotEqual(row['priority'],'MACHINE_RESOLVED_CORRESPONDENCE')
        parts={p['source_part']:p for m in self.manifests.values() for p in m['included_source_parts']}
        for pid in progress['source_parts']:
            self.assertEqual(parts[pid]['canonical_identity'],'78c04')
            self.assertEqual(parts[pid]['decision_status'],'RESEARCH_PARTIAL_CORRESPONDENCE_CASE_STILL_OPEN')
        for pid in progress['remaining_source_parts']:
            self.assertNotEqual(parts[pid].get('decision_status'),'RESEARCH_PARTIAL_CORRESPONDENCE_CASE_STILL_OPEN')

    def test_partial_cannot_override_human_or_claim_full_case(self):
        data=w.read(w.OUT/'review-data.json');enriched=w.read(w.ENRICH);overrides=w.read(w.OUT/'review-overrides.v1.json')
        e=copy.deepcopy(r.current_evidence());progress=e['partial_part_correspondences'][0]
        overrides['part_decisions'][progress['case_id']]={'choice':'SOURCE_OFFICIAL'}
        with patch.object(r,'current_evidence',return_value=e),self.assertRaises(ValueError):r.apply(enriched,data,overrides)
        overrides=w.read(w.OUT/'review-overrides.v1.json');progress['remaining_source_parts']=[]
        with patch.object(r,'current_evidence',return_value=e),self.assertRaises(ValueError):r.apply(enriched,data,overrides)

    def test_prior_research_retained_and_owned_allocations_complete(self):
        old=w.read(h.FOLDER/'before-decisions.json');current=r.current_evidence()
        for field in ['part_resolutions','assembly_resolutions','composite_allocations']:
            for record in old.get(field,[]):self.assertIn(record,current[field])
        records=[(m,a) for m in self.manifests.values() for a in m['research_composite_allocations'] if a['family']=='ribbed-hose']
        owned=[(m,a) for m,a in records if a['scope_status']=='OWNED_BY_TARGET']
        shared=[(m,a) for m,a in records if a['scope_status']=='SHARED_INTEGRAL_ALLOCATION']
        self.assertEqual(len(owned),14)  # original evidence still intact
        self.assertEqual({a['id'] for m,a in shared},{'7316:installed13L:0','7316:installed13L:1'})
        r.validate_shared_integral_allocations(current)
        for m,a in shared:
            self.assertEqual(len(a['included_endpoint_source_parts']),2)
            self.assertEqual(len(a['excluded_diagnostic_source_parts']),17)
            self.assertTrue(set(a['included_endpoint_source_parts']) <= {p['source_part'] for p in m['included_source_parts']})
            self.assertTrue(set(a['excluded_diagnostic_source_parts']) <= {p['source_part'] for p in m['excluded_or_pending_source_parts']})
            self.assertFalse(m['production_authorized'])
        for m,a in owned:
            self.assertTrue(set(a['source_parts'])<={p['source_part'] for p in m['included_source_parts']})
            self.assertFalse(m['production_authorized'])
        silver=[a for a in self.e['composite_allocations'] if a['source_colour']=='179']
        self.assertTrue(all(a['canonical_color_id']=='135' and 'UNBRIDGED' in a['colour_relationship'] for a in silver))

if __name__=='__main__':unittest.main()
