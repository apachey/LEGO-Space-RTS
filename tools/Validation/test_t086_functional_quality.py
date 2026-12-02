"""Readiness rejects authentic-but-unsuitable assemblies and stale version evidence."""
import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/t086_production'))
from functional_quality import ready_for_geometry,FACETS

class FunctionGate(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((ROOT/'GodotClient/InfrastructureReview/ProductionBatch/manifest.json').read_text())
    def row(self,suffix):return next(x for x in self.rows if x['stableId'].endswith(suffix))
    def historical_module(self,suffix):
        # The former current models are now superseded by explicitly authorized
        # engineering. Preserve the original failure regression on its EXACT
        # frozen geometry and matching four-facet audit, rather than asserting
        # that every future completed building must fail forever.
        art=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14'
        entries=json.loads((art/'Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json').read_text())
        e=next(x for x in entries if x['stableId'].endswith(suffix))
        g=next(x for x in json.loads((art/'functional-audit.json').read_text())['assets'] if x['stableId']==e['stableId'])
        e['functionalQuality']=g
        return e
    def test_current_source_gantry_cannot_be_accepted_as_vehicle_bay(self):
        e=self.historical_module('vehicle_service_bay');self.assertTrue(e['hasGeometry'])
        self.assertEqual(e['functionalQuality']['architecturalCompleteness'],'PASS')
        self.assertFalse(ready_for_geometry(e,e['functionalQuality']))
    def test_whole_tube_is_not_complete_when_accepted_passenger_cannot_fit(self):
        e=self.row('aero_tube_link');self.assertEqual(e['parts'],11)
        self.assertEqual(e['functionalQuality']['architecturalCompleteness'],'PASS')
        self.assertEqual(e['functionalQuality']['functionalCredibility'],'FAIL')
        self.assertFalse(ready_for_geometry(e,e['functionalQuality']))
    def test_habitat_fragment_cannot_be_promoted_by_source_validity(self):
        e=self.historical_module('settlement_station');g=copy.deepcopy(e['functionalQuality'])
        g['assemblyValidity']='PASS';g['classification']='COMPLETE_BUILDING'
        self.assertFalse(ready_for_geometry(e,g))
    def test_any_single_failed_facet_blocks_otherwise_complete_candidate(self):
        e=self.row('vehicle_service_bay');g=dict(e['functionalQuality'],classification='COMPLETE_BUILDING')
        g.update({k:'PASS' for k in FACETS});self.assertTrue(ready_for_geometry(e,g))
        for field in FACETS:
            bad=dict(g);bad[field]='FAIL';self.assertFalse(ready_for_geometry(e,bad),field)
    def test_stale_source_or_geometry_evidence_fails_closed(self):
        e=self.row('mb01_eagle_command_base');g=dict(e['functionalQuality'])
        self.assertTrue(ready_for_geometry(e,g))
        for field in ['assetVersion','glbSha256']:
            stale=dict(g);stale[field]='wrong';self.assertFalse(ready_for_geometry(e,stale))
    def test_director_acceptance_cannot_transfer_to_another_building(self):
        eagle=self.row('mb01_eagle_command_base');e=dict(eagle,stableId='building.rock_raiders.hq')
        self.assertFalse(ready_for_geometry(e,eagle['functionalQuality']))

if __name__=='__main__':unittest.main()
