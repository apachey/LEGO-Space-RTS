#!/usr/bin/env python3
"""BLOCKING_NOW: whole allocation identity, conservation and scope regressions."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_whole_substitution_evidence as pump
import t084_factory_cannon_evidence as cannon
import t084_aero_guide_evidence as guide

class WholeSubstitutionEvidence(unittest.TestCase):
    def setUp(self):
        self.e=r.current_evidence();self.data=w.read(w.OUT/'review-data.json');self.human=w.read(w.OUT/'review-overrides.v1.json')
        self.rows={p['id']:p for p in self.data['part_cases']}

    def test_pump_exact_variants_do_not_absorb_joiners_or_alien_hull(self):
        cache=pump.current();allocations=cache['composite_allocations']
        self.assertEqual({a['set']:len(a['source_parts']) for a in allocations},{'7691':182,'7690':182,'7317':181})
        self.assertEqual({a['set']:a['canonical_color_id'] for a in allocations},{'7691':'15','7690':'15','7317':'373'})
        occupied={p for a in w.read(pump.FOLDER/'before-decisions.json')['composite_allocations'] for p in a['source_parts']}
        for a in allocations:
            self.assertEqual(a['canonical_quantity'],1);self.assertFalse(set(a['source_parts'])&occupied)
            self.assertEqual(a['canonical_part'],'30584c01');self.assertTrue(a['instruction_context'])
        self.assertEqual(allocations[0]['production_target'],'unit.aliens.alien_mothership')
        self.assertIsNone(allocations[1]['production_target']);self.assertIsNone(allocations[2]['production_target'])
        self.assertIn('7691:part:223',allocations[0]['source_parts'])
        self.assertNotIn('7691:part:243',allocations[0]['source_parts'])
        native={p['id']:p for p in w.read(pump.FOLDER/'native-parts-7691.json')}
        self.assertFalse(any(native[p.split(':',1)[1]]['design_id']=='58846' for p in allocations[0]['source_parts']))

    def test_deleted_or_moved_pump_member_rejects_rigid_reuse(self):
        cache=pump.current();native=w.read(pump.FOLDER/'native-parts-7691.json')
        self.assertEqual(len(pump.match_template(native,cache['template'],'part:257')),182)
        missing=[p for p in native if p['id']!='part:304']
        with self.assertRaises(ValueError):pump.match_template(missing,cache['template'],'part:257')
        moved=copy.deepcopy(native);next(p for p in moved if p['id']=='part:304')['matrix'][0][3]+=.2
        with self.assertRaises(ValueError):pump.match_template(moved,cache['template'],'part:257')

    def test_factory_cannon_quantity_and_projectile_separation(self):
        allocations=cannon.current()['composite_allocations']+cannon.current(cannon.GREY_FILE)['composite_allocations']
        self.assertEqual(len(allocations),4)
        for a in allocations:
            self.assertEqual(len(a['source_parts']),2);self.assertEqual(a['canonical_quantity'],1)
            self.assertEqual(a['canonical_part'],'57796')
        self.assertEqual(allocations[-1]['canonical_color_id'],'72')
        for p in ['7691:part:676','7692:part:252','7649:part:489','7644:part:357']:
            self.assertFalse(any(p in a['source_parts'] for a in allocations))
        self.assertIn('geometry_gate',allocations[0]['required_appearance_correction'])

    def test_unproven_members_human_answers_and_duplicate_quantity_rejected(self):
        evidence=copy.deepcopy(self.e);record=evidence['whole_part_correspondences'][0];cid=record['case_id']
        human=copy.deepcopy(self.human);human['part_decisions'][cid]={'choice':'UNSURE'}
        with self.assertRaises(ValueError):list(r.validated_whole_progress(evidence,self.rows,human))
        allocation=next(a for a in evidence['composite_allocations'] if a['id']==record['composite_allocation_ids'][0])
        allocation['canonical_quantity']=2
        with self.assertRaises(ValueError):list(r.validated_whole_progress(evidence,self.rows,self.human))
        evidence=copy.deepcopy(self.e);record=evidence['whole_part_correspondences'][0]
        evidence['composite_allocations']=[a for a in evidence['composite_allocations'] if a['id'] not in record['composite_allocation_ids']]
        with self.assertRaises(KeyError):list(r.validated_whole_progress(evidence,self.rows,self.human))

    def test_one_tube_extension_preserves_old_evidence_and_never_spends_second_slot(self):
        original=next(a for a in self.e['composite_allocations'] if a['id']=='7691:family:aero-run:0')
        materialized=next(a for a in r.materialized_allocations(self.e) if a['id']==original['id'])
        self.assertEqual(len(original['source_parts']),52);self.assertEqual(len(materialized['source_parts']),54)
        self.assertEqual(materialized['canonical_quantity'],1)
        self.assertEqual(set(materialized['source_parts'])-set(original['source_parts']),{'7691:part:137','7691:part:165'})
        self.assertEqual(original,next(a for a in w.read(pump.FOLDER/'before-decisions.json')['composite_allocations'] if a['id']==original['id']))
        bad=copy.deepcopy(self.e);bad['composite_allocation_extensions'][0]['source_parts'].append(original['source_parts'][0])
        with self.assertRaises(ValueError):r.materialized_allocations(bad)
        bad=copy.deepcopy(self.e);bad['composite_allocation_extensions'][0]['official_quantity']=2
        with self.assertRaises(ValueError):r.materialized_allocations(bad)
        cache=guide.current();self.assertLess(cache['composite_allocation_extensions'][0]['max_ring_centreline_distance'],.005)

    def test_mixed_cheese_proofs_and_later_integral_hose_closure_preserved(self):
        coverage=r.whole_target_coverage(self.e,self.data,self.human)
        self.assertEqual(len(coverage['identity:0020']),39)
        old=next(p for p in self.e['partial_part_correspondences'] if p['case_id']=='identity:0020')
        new=next(p for p in self.e['whole_part_correspondences'] if p['case_id']=='identity:0020')
        self.assertEqual(len(old['source_parts']),37);self.assertEqual(len(new['source_parts']),2)
        self.assertFalse(set(old['source_parts'])&set(new['source_parts']))
        self.assertEqual(new['canonical_part'],'30584c01')
        self.assertNotIn('7316:part:unknown',coverage['identity:0020'])
        q=w.read(w.OUT/'queue-reduction.json');hose=next(p for p in q['part_cases'] if p['id']=='identity:0046')
        frozen=w.read(w.OUT/'partial-hose-pass/before-queue-reduction.json')
        prior=next(p for p in frozen['part_cases'] if p['id']=='identity:0046')
        self.assertNotIn(prior['priority'],{'MACHINE_RESOLVED_CORRESPONDENCE','MACHINE_RESOLVED_TARGET_CORRESPONDENCE'})
        self.assertEqual(hose['priority'],'MACHINE_RESOLVED_TARGET_CORRESPONDENCE')
        self.assertEqual(len(coverage['identity:0046']),16)
        r.validate_shared_integral_allocations(self.e)
        gate=next(g for g in r.validated_production_gates(self.e) if g['id']=='PRODUCTION_FLEX_POSE_OPEN_7316_78c13')
        self.assertEqual(gate['fit_pose'],'OPEN');self.assertFalse(gate['production_authorized'])

    def test_history_and_all_57_answers_preserved(self):
        old=w.read(pump.FOLDER/'before-decisions.json')
        for field in ['part_resolutions','partial_part_correspondences','assembly_resolutions','composite_allocations']:
            for record in old.get(field,[]):self.assertIn(record,self.e[field])
        self.assertEqual((pump.FOLDER/'before-review-overrides.v1.json').read_bytes(),(w.OUT/'review-overrides.v1.json').read_bytes())
        self.assertEqual(len(self.human['assembly_decisions']) + len({p['reusable_group'] for p in self.human['part_decisions'].values()}),57)  # five reusable buttons fan out to eight stored part-case records
        self.assertFalse(self.e['production_authorized'])

if __name__=='__main__':unittest.main()
