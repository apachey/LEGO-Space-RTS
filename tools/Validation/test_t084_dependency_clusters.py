#!/usr/bin/env python3
"""Regression checks for full factory partition, no double spend and terminal routing."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_dependency_cluster_evidence as proof
import t084_dependency_cluster_pass as graph


class FactoryClusterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = w.OUT / 'remaining-closure-pass'
        cls.native = {s:w.read(cls.f / (s+'-native.json')) for s in ['7316','7649','7312']}
        cls.proofs = w.read(proof.FILE)

    def test_complete_rack_ports(self):
        result=proof.racks(self.native['7316'])
        self.assertEqual(len(result),2)
        self.assertTrue(all(abs(x['end_hole_span_studs']-7)<.001 for x in result))

    def test_rack_missing_shared_ring(self):
        n=copy.deepcopy(self.native['7316']);next(g for g in n['rigids'] if g['id']=='11')['members'].remove('part:185')
        with self.assertRaises(ValueError):proof.racks(n)

    def test_rack_wrong_end_host(self):
        n=copy.deepcopy(self.native['7316']);next(p for p in n['parts'] if p['id']=='part:194')['design_id']='6558'
        with self.assertRaises(ValueError):proof.racks(n)

    def test_rack_unattached_endpoint(self):
        n=copy.deepcopy(self.native['7316']);next(j for j in n['mechanical_candidates'] if j['id']=='joint:29')['connection_points_source'][0][0]+=1
        with self.assertRaises(ValueError):proof.racks(n)

    def test_whole_commander(self):
        self.assertEqual(len(proof.commander(self.native['7649'])['parts']),5)

    def test_commander_unexplained_shared_insert(self):
        n=copy.deepcopy(self.native['7649']);next(j for j in n['mechanical_candidates'] if j['id']=='joint:17')['members'].append('part:72')
        with self.assertRaises(ValueError):proof.commander(n)

    def test_commander_missing_lower_slot(self):
        n=copy.deepcopy(self.native['7649']);n['mechanical_candidates']=[j for j in n['mechanical_candidates'] if j['id']!='joint:20']
        with self.assertRaises(ValueError):proof.commander(n)

    def test_canopy_function_difference_retained(self):
        self.assertIn('locking',proof.canopy(self.native['7312'])['functional_difference'])

    def test_canopy_wrong_host_station(self):
        n=copy.deepcopy(self.native['7312']);next(p for p in n['parts'] if p['id']=='part:29')['matrix'][0][3]+=.8
        with self.assertRaises(ValueError):proof.canopy(n)

    def test_canopy_extra_inventory_use(self):
        n=copy.deepcopy(self.native['7312']);p=copy.deepcopy(next(p for p in n['parts'] if p['id']=='part:73'));p['id']='part:999';n['parts'].append(p)
        with self.assertRaises(ValueError):proof.canopy(n)

    def test_exact_whole_allocations(self):
        self.assertEqual(len(proof.validate_allocations(self.proofs)['composite_allocations']),9)

    def test_no_multiple_rack_slot_spend(self):
        v=copy.deepcopy(self.proofs);v['composite_allocations'][0]['canonical_quantity']=2
        with self.assertRaises(ValueError):proof.validate_allocations(v)

    def test_no_independent_figure_insert_consumed(self):
        v=copy.deepcopy(self.proofs);next(a for a in v['composite_allocations'] if a['canonical_part']=='62723pat0001')['source_parts'].append('7649:part:72')
        with self.assertRaises(ValueError):proof.validate_allocations(v)

    def test_duplicate_slot_rejected(self):
        v=copy.deepcopy(self.proofs);v['composite_allocations'].append(copy.deepcopy(v['composite_allocations'][0]))
        with self.assertRaises(ValueError):proof.validate_allocations(v)

    def test_production_false(self):
        v=copy.deepcopy(self.proofs);v['production_authorized']=True
        with self.assertRaises(ValueError):proof.validate_allocations(v)


class DependencyRoutingTests(unittest.TestCase):
    def setUp(self):
        self.v=w.read(graph.CLASSIFICATION);self.ids=set(self.v['cases'])

    def test_all100_exact_classified(self):
        self.assertEqual(len(graph.validate_classification(self.v,self.ids)['cases']),100)

    def test_missing_case_rejected(self):
        self.v['cases'].pop(next(iter(self.ids)))
        with self.assertRaises(ValueError):graph.validate_classification(self.v,self.ids)

    def test_generic_research_rejected(self):
        self.v['cases'][next(iter(self.ids))]['state']='RESEARCHABLE'
        with self.assertRaises(ValueError):graph.validate_classification(self.v,self.ids)

    def test_no_artificial_human_question(self):
        self.v['cases'][next(iter(self.ids))]['state']='HUMAN_ONLY'
        with self.assertRaises(ValueError):graph.validate_classification(self.v,self.ids)

    def test_later_label_cannot_close_unproved_case(self):
        cid=next(c for c,x in self.v['cases'].items() if x['state']=='PRODUCTION_GATE_ONLY')
        with self.assertRaises(ValueError):graph.apply_classification([{'id':cid,'priority':'TECHNICAL_RESEARCH_REQUIRED','source_parts':self.v['cases'][cid]['source_parts']}],[])

    def test_exhaustion_stays_blocking(self):
        cid=next(c for c,x in self.v['cases'].items() if x['state']=='EVIDENCE_EXHAUSTED')
        baseline=w.read(graph.F/'before-queue-reduction.json')
        row=copy.deepcopy(next(r for r in baseline['part_cases']+baseline['assembly_cases'] if r['id']==cid))
        row['priority']='DEFERRED_PRINT'
        graph.apply_classification([row],[])
        self.assertEqual(row['priority'],'EVIDENCE_EXHAUSTED')

    def test_connected_dependencies_no_proximity_edges(self):
        v=w.read(graph.F/'dependency-graph.json')
        self.assertEqual(len(graph.components(v['edges'])),33)
        self.assertTrue(all(a in self.ids and b.startswith('evidence:') for a,b in v['edges']))


if __name__=='__main__':unittest.main()
