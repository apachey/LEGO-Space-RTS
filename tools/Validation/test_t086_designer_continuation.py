"""Regression of quality/version gates and specific observed construction defects."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16'
PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
sys.path.insert(0,str(ROOT/'tools/t086_production'))
from functional_quality import FACETS,ready_for_geometry
from stud_grid import inspect as stud_grid
read=lambda p:json.loads(Path(p).read_text())


class DesignerContinuationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.entries={e['stableId']:e for e in read(PROJECT/'manifest.json')}

    def test_every_facet_and_exact_version_remain_required(self):
        for e in self.entries.values():
            if not e.get('designContinuationCandidate'):continue
            g=e['functionalQuality'];self.assertTrue(ready_for_geometry(e,g))
            for field in FACETS:
                bad=copy.deepcopy(g);bad[field]='NOT_VERIFIED';self.assertFalse(ready_for_geometry(e,bad))
            for field in ['assetVersion','glbSha256']:
                bad=copy.deepcopy(g);bad[field]='stale';self.assertFalse(ready_for_geometry(e,bad))
            self.assertFalse(e['directorAccepted']);self.assertFalse(e['globalIntegrationAuthorized'])

    def test_new_station_worker_fit_binds_current_geometry_and_both_routes(self):
        fit=read(ART/'worker-fit-BuildGridFinal.json');e=self.entries['building.mar.settlement_station']
        self.assertEqual(fit['buildingGlbSha256'],e['glbSha256']);self.assertEqual(fit['status'],'PASS')
        self.assertEqual(len(fit['poses']),14)
        self.assertEqual({p['route'] for p in fit['poses']},{'FRONT_REAR','LEFT_RIGHT'})
        self.assertTrue(all(not p['crossings'] for p in fit['poses']))
        self.assertEqual(fit['canonicalProductionAxisWorld'],-1)

    def test_actual_penetrations_are_fixed_without_hiding_native_diagnostics(self):
        for sid in ['building.mar.settlement_station','building.mar.routing_laboratory']:
            p=read(ART/'BuildGridFinal'/sid/'physical-audit.json')
            self.assertFalse(p['deepContacts']);self.assertTrue(p['nativeInterfaceContacts'])
            self.assertTrue(p['rawDeepAabbContacts'])
            self.assertEqual(p['duplicatedWholeParts'],0)
        lab=read(ART/'BuildGridFinal/building.mar.routing_laboratory/assembly.json')
        bearing=[r for r in lab if r['semantic'] in ['RouteDrumBearing','RouteDrumTop']]
        self.assertEqual(len(bearing),2);self.assertEqual(bearing[0]['position'],bearing[1]['position'])

    def test_rotated_panel_aabb_is_not_misreported_as_clutch_depth(self):
        p=read(ART/'BuildGridFinal/building.ast.solar_energy_array/physical-audit.json')
        self.assertFalse(p['deepContacts']);self.assertEqual(len(p['nativeInterfaceContacts']),12)
        self.assertEqual(len(p['rotatedClutchContacts']),148)
        self.assertTrue(all(min(h['partLocalFrameOverlapStuds'])<=.25001 for h in p['rotatedClutchContacts']))

    def test_geometry_approval_does_not_clear_known_pump_or_passenger_blockers(self):
        for sid in ['building.mar.pressure_generator','building.mar.aero_tube_link']:
            e=self.entries[sid];self.assertFalse(e['ready']);self.assertFalse(ready_for_geometry(e,e['functionalQuality']))

    def test_real_clutch_lattice_rejects_old_between_stud_placements(self):
        expected={'building.mar.settlement_station':2,'building.rock_raiders.crystal_vault':19}
        for sid,count in expected.items():
            old=read(ART/'BuildFinal'/sid/'assembly.json')
            self.assertEqual(len(stud_grid(old)['failures']),count)
        for e in self.entries.values():
            if e.get('designContinuationCandidate'):
                rows=read(ART/'BuildGridFinal'/e['stableId']/'assembly.json')
                result=stud_grid(rows)
                self.assertGreater(result['checkedOrdinaryUprightParts'],0)
                self.assertFalse(result['failures'])

    def test_accepted_bay_eagle_and_original_human_journal_are_preserved(self):
        old={e['stableId']:e for e in read(ART/'Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json')}
        for sid in ['building.ast.mb01_eagle_command_base','building.rock_raiders.vehicle_service_bay']:
            e=self.entries[sid];self.assertEqual(e['version'],old[sid]['version']);self.assertEqual(e['glbSha256'],old[sid]['glbSha256'])
            self.assertEqual(hashlib.sha256((PROJECT/e['glb'][6:]).read_bytes()).hexdigest(),e['glbSha256'])
        self.assertEqual((ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/director-review.jsonl').read_bytes(),
                         (ROOT/'Artifacts/T086-Review-Intake-2026-10-16/director-review-original.jsonl').read_bytes())


if __name__=='__main__':unittest.main()
