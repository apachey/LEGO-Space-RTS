"""Boundaries, inventory exhaustion and endpoint evidence cannot be dropped."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_remaining_identity_evidence as families
import t084_installed_alternate_evidence as alternate
import t084_grabber_band_evidence as band
import t084_surplus_template_evidence as templates
from audit_t084_blocker_resolution import manifest_part_blockers
from t084_reconcile_source import load_catalog,inventory_for


class RemainingClosure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat=load_catalog(w.CSV,['7314','7316','7692'])
        cls.invs={sid:inventory_for(sid,*cls.cat[:4])[0] for sid in ['7314','7316','7692']}
    def native(self,sid):return deepcopy(w.read(families.FOLDER/(sid+'-native.json')))
    def test_whole_factory_creature_boundary(self):
        self.assertEqual(len(families.validate_creature(self.native('4950'))['parts']),4)
    def test_creature_arm_rewire_rejected(self):
        n=self.native('4950');n['mechanical_candidates'][1]['members']=['part:0','part:2']
        with self.assertRaises(ValueError):families.validate_creature(n)
    def test_complete_alternate_installations(self):
        self.assertEqual([len(alternate.validate_native(self.native(s),s)) for s in ['7316','7311','4950','4970']],[5,1,1,1])
    def test_repeated_foot_context_required(self):
        n=self.native('7316');next(p for p in n['parts'] if p['id']=='part:219')['design_id']='3004'
        with self.assertRaises(ValueError):alternate.validate_native(n,'7316')
    def test_unallocated_extra_wedge_rejected(self):
        n=self.native('7316');p=deepcopy(n['parts'][3]);p['id']='part:9999';n['parts'].append(p)
        with self.assertRaises(ValueError):alternate.validate_native(n,'7316')
    def test_foot_host_signature_required(self):
        n=self.native('7311');next(p for p in n['parts'] if p['id']=='part:37')['design_id']='3001'
        with self.assertRaises(ValueError):alternate.validate_native(n,'7311')
    def test_chain_both_endpoint_hosts_required(self):
        n=self.native('4970');next(j for j in n['mechanical_candidates'] if j['id']=='joint:100')['members']=['part:231']
        with self.assertRaises(ValueError):alternate.validate_native(n,'4970')
    def test_chain_displaced_endpoint_rejected(self):
        n=self.native('4950');next(j for j in n['mechanical_candidates'] if j['id']=='joint:94')['connection_points_source'][0][0]+=.02
        with self.assertRaises(ValueError):alternate.validate_native(n,'4950')
    def test_chain_incomplete_bones_rejected(self):
        n=self.native('4950');next(p for p in n['parts'] if p['id']=='part:180')['bones'].pop()
        with self.assertRaises(ValueError):alternate.validate_native(n,'4950')
    def test_historical_relationship_chain_required(self):
        rel=deepcopy(self.cat[6]);rel['A']['48933'].discard('6069')
        with self.assertRaises(ValueError):alternate.validate_relationships(rel)
    def test_chain_pose_gates_reject_invented_slot_and_approval(self):
        e=deepcopy(alternate.current(alternate.FILE));self.assertEqual(len(r.validated_production_gates(e)),2)
        e['production_gates'][0]['source_parts']=['4950:part:181']
        with self.assertRaises(ValueError):r.validated_production_gates(e)
    def test_unique_claw_band(self):
        pair=next(a for a in band.current(band.grabber.FILE)['composite_allocations'] if a['set']=='7314')
        band.validate_slot(self.native('7314'),self.invs['7314'],self.cat[4],pair)
        inv=deepcopy(self.invs['7314']);next(i for i in inv if i['part_num']=='23229')['quantity']=2
        with self.assertRaises(ValueError):band.validate_slot(self.native('7314'),inv,self.cat[4],pair)
    def test_band_ownership_requires_proven_claw_owner(self):
        pair=deepcopy(next(a for a in band.current(band.grabber.FILE)['composite_allocations'] if a['set']=='7314'));pair['production_target']='invented'
        with self.assertRaises(ValueError):band.validate_slot(self.native('7314'),self.invs['7314'],self.cat[4],pair)
    def test_surplus_requires_all_installed_slots(self):
        e=deepcopy(r.current_evidence());templates.validate_installed(e,self.invs)
        e['composite_allocations']=[a for a in e['composite_allocations'] if a['id']!='7316:installed13L:1']
        with self.assertRaises(ValueError):templates.validate_installed(e,self.invs)
    def test_additional_inventory_slot_prevents_exclusion(self):
        inv=deepcopy(self.invs);next(i for i in inv['7692'] if i['part_num']=='58843')['quantity']=3
        with self.assertRaises(ValueError):templates.validate_installed(r.current_evidence(),inv)
    def test_attached_template_cannot_be_excluded(self):
        n=self.native('7316');n['mechanical_candidates'].append({'members':['part:514','part:463']})
        with self.assertRaises(ValueError):templates.validate_detached(n,'71923',['part:514','part:515'])
    def test_missing_carried_sled_proof_prevents_exclusion(self):
        e=deepcopy(r.current_evidence())
        for x in e['instruction_correspondence_extensions']:x['assignments'].pop('7692:part:296',None)
        with self.assertRaises(ValueError):templates.validate_installed(e,self.invs)
    def test_no_production_authority_in_any_new_rule(self):
        for module in [families,alternate,band,templates]:self.assertFalse(module.current(module.FILE)['production_authorized'])
    def test_proven_manifest_subset_does_not_inherit_other_set_gap(self):
        q={'part_cases':[{'id':'x','source_parts':['a:part:1','b:part:2'],'priority':'DEFERRED_PRINT'}]}
        self.assertEqual(manifest_part_blockers(q,{'a:part:1'},{'x':{'a:part:1'}}),[])
        self.assertEqual(manifest_part_blockers(q,{'b:part:2'},{'x':{'a:part:1'}}),['x'])
    def test_local_unallocated_member_remains_blocking(self):
        q={'part_cases':[{'id':'x','source_parts':['a:part:1','a:part:2'],'priority':'DEFERRED_PRINT'}]}
        self.assertEqual(manifest_part_blockers(q,{'a:part:1','a:part:2'},{'x':{'a:part:1'}}),['x'])
    def test_identity_or_same_colour_without_coverage_cannot_close_manifest(self):
        q={'part_cases':[{'id':'x','source_parts':['a:part:1'],'priority':'DEFERRED_PRINT'}]}
        self.assertEqual(manifest_part_blockers(q,{'a:part:1'},{}),['x'])
    def test_existing_partial_tile_budgets_are_validated_for_local_coverage(self):
        e=deepcopy(r.current_evidence());data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
        coverage=r.whole_target_coverage(e,data,human)
        self.assertTrue({'7300:part:16','7302:part:17','7311:part:53'}<=coverage['identity:0175'])
        self.assertNotIn('7316:part:118',coverage['identity:0175'])
        p=next(p for p in e['partial_part_correspondences'] if p['case_id']=='identity:0175')
        p['inventory_proof'][0]['official_quantity']+=1
        with self.assertRaises(ValueError):r.whole_target_coverage(e,data,human)


if __name__=='__main__':unittest.main()
