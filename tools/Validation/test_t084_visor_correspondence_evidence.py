"""Identity/mesh separation and rejection of displaced or double-used slots."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
import t084_visor_correspondence_evidence as visor
from audit_t084_correspondence_gates import case_layers


class VisorCorrespondenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native=w.read(visor.FOLDER/'7645-native-read.json')
        cls.converted=w.read(w.ROOT/'Artifacts/T084-Library-QA/converted/7645-provenance.json')
        cls.old=w.read(visor.FOLDER/'before-decisions.json')
        cls.selected={f'7645:part:{n}' for g in visor.GROUPS for n in g[:3]}
        cls.inventory=[{'part_num':'57702','color_id':'15','quantity':6,'figure':None}]

    def test_six_distinct_installed_slots_without_57702_mesh(self):
        measurements=visor.validate_installations(self.native,self.converted)
        self.assertEqual(len(measurements),6)
        self.assertEqual({(m['hub'],m['hub_slot']) for m in measurements},
            {(f'7645:part:{h}',i) for h in [266,288] for i in range(3)})
        self.assertEqual(len({p for m in measurements for p in m['source_parts']}),18)
        visor.validate_budget(self.inventory,self.old,self.selected)

    def test_source_facing_change_rejected(self):
        native=deepcopy(self.native)
        p=next(p for p in native if p['id']=='part:261');p['matrix'][0][0]*=-1
        with self.assertRaisesRegex(ValueError,'orientation'):visor.validate_installations(native,self.converted)

    def test_source_axle_displacement_rejected(self):
        native=deepcopy(self.native)
        p=next(p for p in native if p['id']=='part:264');p['matrix'][0][3]+=.02
        with self.assertRaisesRegex(ValueError,'attachment position'):visor.validate_installations(native,self.converted)

    def test_converted_bore_offset_rejected(self):
        converted=deepcopy(self.converted);p=next(p for p in converted if p['ref']=='263')
        row=p['rows'][0].split();row[2]=str(float(row[2])+.1);p['rows'][0]=' '.join(row)
        with self.assertRaisesRegex(ValueError,'off its documented axle'):visor.validate_installations(self.native,converted)

    def test_bush_displaced_from_shaft_rejected(self):
        native=deepcopy(self.native)
        p=next(p for p in native if p['id']=='part:265');p['matrix'][0][3]+=.02
        with self.assertRaisesRegex(ValueError,'bush is off'):visor.validate_installations(native,self.converted)

    def test_quantity_or_colour_change_rejected(self):
        for change in [{'quantity':5},{'color_id':'0'}]:
            inventory=[self.inventory[0]|change]
            with self.assertRaisesRegex(ValueError,'inventory slots'):visor.validate_budget(inventory,self.old,self.selected)

    def test_other_inventory_use_rejected(self):
        old=deepcopy(self.old)
        old['instruction_correspondence_extensions'].append({'assignments':{
            '7645:part:999':{'canonical_part':'57702'}}})
        with self.assertRaisesRegex(ValueError,'another installation'):visor.validate_budget(self.inventory,old,self.selected)

    def test_contributor_reuse_rejected(self):
        old=deepcopy(self.old)
        old['partial_part_correspondences'].append({'source_parts':['7645:part:262'],'canonical_part':'other'})
        with self.assertRaisesRegex(ValueError,'already allocated'):visor.validate_budget(self.inventory,old,self.selected)

    def test_missing_mesh_is_preserved_as_later_gate(self):
        evidence=w.read(visor.FILE)
        gates=r.validated_production_gates(evidence)
        self.assertEqual(gates[0]['id'],'PRODUCTION_GEOMETRY_MISSING_57702')
        self.assertFalse(gates[0]['canonical_mesh_available'])
        self.assertFalse(gates[0]['production_authorized'])
        self.assertEqual(gates[0]['fit_pose'],'OPEN')
        self.assertEqual(gates[0]['appearance'],'OPEN')

    def test_gate_cannot_drop_contributors_or_approve_fit(self):
        for change in [{'source_parts':[]},{'fit_pose':'PASS'},{'production_authorized':True}]:
            evidence=deepcopy(w.read(visor.FILE));evidence['production_gates'][0].update(change)
            with self.assertRaises(ValueError):r.validated_production_gates(evidence)

    def test_partial_identity_cannot_hide_unallocated_remainder(self):
        row=next(p for p in w.read(visor.FOLDER/'technical-before.json') if p['id']=='identity:0046')
        proof=next(p for p in self.old['partial_part_correspondences'] if p['case_id']==row['id'])
        report=case_layers(row,set(proof['source_parts']),row)
        self.assertEqual(len(report['unproven_current_target_contributors']),4)
        self.assertEqual(report['identity_correspondence']['status'],'PARTIAL_ALLOCATION')
        with self.assertRaises(ValueError):case_layers(row,set(proof['source_parts']),row|{'priority':'MACHINE_RESOLVED_TARGET_CORRESPONDENCE'})


if __name__=='__main__':unittest.main()
