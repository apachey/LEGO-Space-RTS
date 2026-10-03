#!/usr/bin/env python3
"""BLOCKING_NOW: mixed subfamily and later appearance gate safety."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_catalog_closure_evidence as c
import t084_review_workbench as w
import t084_resolve_review as r

class CatalogEvidence(unittest.TestCase):
    def test_mixed_cheese_case_stays_open(self):
        e=c.current();p=next(p for p in e['partial_part_correspondences'] if p['family']=='50746')
        self.assertEqual(len(p['source_parts']),37)
        self.assertEqual(len(p['remaining_source_parts']),2)
        self.assertEqual(set(p['canonical_part_by_set']),{'7645','7649','7695'})
        self.assertFalse(any(x['family']=='50746' for x in e['part_resolutions']))
        row=next(row for row in w.read(w.OUT/'queue-reduction.json')['part_cases'] if row['id']==p['case_id'])
        self.assertNotEqual(row['priority'],'MACHINE_RESOLVED_CORRESPONDENCE')

    def test_palette_budget_print_and_external_allocation_guards(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'parts').mkdir();file=root/'parts/a.dat';file.write_text('0 !LDRAW_ORG Part UPDATE 2026-01\n')
            row={'id':'case','category':'INVENTORY_DELTA','source_ldraw':'a.dat','sets':['s'],'source_parts':['s:part:0']}
            part={'source_part':'s:part:0','source_decoration':'0'}
            recon={'models':{'s':{'parts':[part]}}};qa={'placements':{'s:part:0':{'chosen_ldraw':'a.dat'}}}
            inv={'s':[{'part_num':'a','color_id':'red','quantity':1}]}
            record=c.palette_proof(row,recon,qa,inv,root,[])
            self.assertIsNotNone(record);self.assertNotIn('canonical_color_by_set',record)
            self.assertEqual(record['canonical_colour_assignment_status'],'UNRESOLVED_APPEARANCE_GATE_NO_COLOUR_GUESSED')
            inv['s'][0]['quantity']=2;self.assertIsNone(c.palette_proof(row,recon,qa,inv,root,[]))
            inv['s'][0]['quantity']=1;part['source_decoration']='123';self.assertIsNone(c.palette_proof(row,recon,qa,inv,root,[]))
            part['source_decoration']='0';self.assertIsNone(c.palette_proof(row,recon,qa,inv,root,[{'source_part':'s:part:extra','canonical_identity':'a'}]))

    def test_unique_print_cannot_choose_between_patterns_or_accept_blank(self):
        with tempfile.TemporaryDirectory() as folder:
            pattern=Path(folder)/'tilep.dat';pattern.write_text('actual pattern')
            row={'source_parts':['s:part:0'],'canonical_candidates':['tilepr1']};recon={'models':{'s':{'parts':[{'source_part':'s:part:0'}]}}}
            qa={'placements':{'s:part:0':{'chosen_ldraw':'tile.dat'}}};relations={'P':{'tilepr1':{'tile'},'tile':{'tilepr1','tilepr2'}}}
            inv={'s':[{'part_num':'tilepr1','color_id':'red','quantity':1}]}
            args=(row,'s',recon,qa,inv,relations,{'tilepr1':[pattern]})
            self.assertIsNotNone(c.physical_pattern_proof(*args))
            for other in ['tile','tilepr2']:
                inv['s'].append({'part_num':other,'color_id':'red','quantity':1})
                self.assertIsNone(c.physical_pattern_proof(*args));inv['s'].pop()
            qa['placements']['s:part:0']['chosen_ldraw']='other.dat'
            self.assertIsNone(c.physical_pattern_proof(*args))

    def test_friction_variant_is_a_real_required_replacement(self):
        p=next(p for p in c.current()['part_resolutions'] if p['family']=='6562')
        self.assertEqual(p['relationship'],'TRUE_DIGITAL_SUBSTITUTE_NOT_MODERN_MOLD_ALIAS')
        self.assertEqual(p['canonical_part'],'43093')
        self.assertEqual({p['set']:p['official_quantity'] for p in p['inventory_proof']},{'7644':8,'7649':20,'7694':2})
        self.assertIn('7644:part:386',p['inventory_proof'][0]['counted_source_parts'])
        self.assertTrue(p['required_appearance_correction'])

    def test_partial_catalog_rejects_bad_quantity(self):
        evidence=copy.deepcopy(r.current_evidence())
        p=next(p for p in evidence['partial_part_correspondences'] if p.get('evidence_kind')=='EXACT_CATALOG_INVENTORY_SUBSET')
        p['inventory_proof'][0]['official_quantity']+=1
        with patch.object(r,'current_evidence',return_value=evidence),self.assertRaises(ValueError):
            r.apply(w.read(w.ENRICH),w.read(w.OUT/'review-data.json'),w.read(w.OUT/'review-overrides.v1.json'))

    def test_no_old_decisions_replaced_and_all_sources_retained(self):
        before=w.read(c.FOLDER/'before-decisions.json');now=r.current_evidence()
        for field in ['part_resolutions','partial_part_correspondences','assembly_resolutions','composite_allocations']:
            for p in before.get(field,[]):self.assertIn(p,now[field])
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),(c.FOLDER/'before-review-overrides.v1.json').read_bytes())
        manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')['manifests'];self.assertEqual(len(manifests),34)
        e=w.read(w.ENRICH)
        for m in manifests.values():
            parts=m['included_source_parts']+m['excluded_or_pending_source_parts'];ids=[p['source_part'] for p in parts]
            self.assertEqual(len(ids),len(set(ids)));self.assertEqual(set(ids),{p['source_part'] for p in e['models'][m['set']]['parts']})
            self.assertFalse(m['production_authorized'])

if __name__=='__main__':unittest.main()
