"""Regress R6 failures against its exact frozen review contract.

The director authorized a later Settlement redesign on2026-10-16. R6 triangle
fit/rebuild receipts certify R6, not every future model. Current continuation
has separate exact-version/live-manifest regression coverage.
"""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Modular-Engineering-2026-10-15'
PROJECT=ROOT/'GodotClient/InfrastructureReview/ProductionBatch'
sys.path.insert(0,str(ROOT/'tools/t086_production'))
from functional_quality import ready_for_geometry,FACETS

read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


class ModularEngineeringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        frozen=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16/Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json'
        cls.entries={e['stableId']:e for e in read(frozen)}
        cls.folder=ART/'BuildFinalR6'

    def physical(self,suffix):
        return read(self.folder/('building.'+suffix)/'physical-audit.json')

    def test_real_unit_triangles_use_exact_accepted_glbs_and_canonical_axes(self):
        report=read(ART/'accepted-unit-triangle-fit.json')
        self.assertEqual(report['status'],'PASS');self.assertEqual(report['actualUnitPoses'],24)
        self.assertEqual({c['route'] for c in report['cases'] if c['building'].endswith('settlement_station')},{'FRONT_REAR','LEFT_RIGHT'})
        for c in report['cases']:
            e=self.entries[c['building']]
            self.assertEqual(c['buildingGlbSha256'],e['glbSha256'])
            self.assertEqual(c['canonicalProductionAxisWorld'],e['sockets']['Socket_ProductionExit'][0]*.32)
            self.assertTrue(c['nativeScalePreserved'])
            original=read(ROOT/'Content/Presentation/Assets'/(c['unit']+'.asset.json'))
            self.assertEqual(c['acceptedUnitGlbSha256'],original['glbSha256'])
            self.assertTrue(all(not p['structuralCrossings'] for p in c['poses']))

    def test_medium_floor_and_workspace_fit_actual_off_centre_exit(self):
        p=self.physical('rock_raiders.vehicle_service_bay')['vehicleAccommodation']
        self.assertEqual(p['canonicalProductionAxisWorld'],-1)
        self.assertGreater(p['canonicalMediumLeftWorkingMarginWorld'],0)
        self.assertGreater(p['canonicalMediumRightWorkingMarginWorld'],0)
        self.assertGreater(p['clearFloorLengthWorld'],6)
        self.assertGreater(p['source4950HeightMarginWorld'],0)
        self.assertFalse(p['sourceLoaderMeshAccepted'])
        for key in ['rapid_rider','hover_scout']:
            self.assertGreater(p[key]['leftClearanceWorld'],0)
            self.assertGreater(p[key]['rightClearanceWorld'],0)
            self.assertGreater(p[key]['headroomWorld'],0)

    def test_worker_has_occupied_space_and_clear_access_on_canonical_axis(self):
        p=self.physical('mar.settlement_station')['workerAccommodation']
        self.assertEqual(p['canonicalProductionAxisWorld'],-1)
        self.assertGreater(p['conservativeLeftMarginWorld'],0)
        self.assertGreater(p['conservativeRightMarginWorld'],0)
        self.assertGreater(p['headroomWorld'],0)
        a=read(self.folder/'building.mar.settlement_station/assembly.json')
        self.assertTrue(any(p['semantic']=='RearOccupationWindow' for p in a))
        self.assertTrue(any(p['semantic']=='ServiceConsole' for p in a))
        self.assertTrue(any(p['semantic']=='OccupiedPavilionRoof' for p in a))

    def test_no_buried_duplicate_stretched_or_outside_parts(self):
        for suffix in ['rock_raiders.hq','rock_raiders.vehicle_service_bay','mar.settlement_station']:
            p=self.physical(suffix)
            self.assertFalse(p['belowGround']);self.assertFalse(p['outsideFootprint'])
            self.assertEqual(p['duplicatedWholeParts'],0);self.assertFalse(p['nonRigidParts'])
            for pair in p['unclassifiedDeepCustomContacts']:
                self.assertEqual(set([pair['ma'],pair['mb']]),{'2653','32028'})
                self.assertIn('4990OperatorCarriage',pair['sa']+' '+pair['sb'])
                self.assertLess(pair['overlapStuds'][1],.451)

    def test_loader_diagnostic_cannot_claim_accepted_geometry(self):
        e=self.entries['building.rock_raiders.vehicle_service_bay']
        d=e['diagnosticVariants'][2]
        self.assertFalse(d['acceptedUnitMesh']);self.assertNotIn('glb',d)
        self.assertEqual(d['planWorld'],[6,6])
        self.assertEqual(sha(ROOT/d['sourceReport']),d['sourceReportSha256'])
        gd=(PROJECT/'review.gd').read_text()
        self.assertIn('SHADOW_CASTING_SETTING_OFF',gd)

    def test_rebuild_keeps_glb_and_native_assembly_identity(self):
        report=read(ART/'deterministic-final.json')
        self.assertEqual(report['status'],'PASS')
        for sid,files in report['files'].items():
            self.assertTrue(all(files.values()),sid)
            self.assertEqual(sha(self.folder/sid/(sid+'.glb')),self.entries[sid]['glbSha256'])

    def test_all_four_facets_and_version_binding_still_required(self):
        for sid in ['building.rock_raiders.hq','building.rock_raiders.vehicle_service_bay','building.mar.settlement_station']:
            e=self.entries[sid];g=e['functionalQuality']
            self.assertTrue(ready_for_geometry(e,g))
            self.assertFalse(e['directorAccepted']);self.assertFalse(e['globalIntegrationAuthorized'])
            for field in FACETS:
                bad=copy.deepcopy(g);bad[field]='NOT_VERIFIED';self.assertFalse(ready_for_geometry(e,bad))
            bad=dict(g,assetVersion='other-version');self.assertFalse(ready_for_geometry(e,bad))
        tube=self.entries['building.mar.aero_tube_link']
        self.assertFalse(ready_for_geometry(tube,tube['functionalQuality']))


if __name__=='__main__':unittest.main()
