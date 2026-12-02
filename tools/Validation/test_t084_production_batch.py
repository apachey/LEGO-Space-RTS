"""Reusable parity, orientation conservation and frozen batch-scope regressions."""
import unittest
from pathlib import Path
import sys
from validate_t084_production_batch import oriented_match,ROOT,read,authorized

class BatchRegression(unittest.TestCase):
    def test_exported_lod_counts_match_validated_editable_mesh(self):
        from validate_m85_asset_pipeline import read_glb,triangle_count
        report=read(ROOT/'Artifacts/T084-Production-Batch/batch-report.json')
        for e in report['entries']:
            if e.get('glbBuild')!='PASS':continue
            folder=ROOT/'Artifacts/T084-Production-Batch'/e['set']
            generated=read(folder/'generation-report.json');g=read_glb(folder/'canonical-components.glb')
            for lod in ['Close','Combat','Strategic']:
                with self.subTest(set=e['set'],lod=lod):
                    node=next(i for i,n in enumerate(g['nodes']) if n['name']=='LOD_'+lod)
                    self.assertEqual(triangle_count(g,node),generated['lods'][lod]['triangles'])
    def test_contact_faces_distinct_but_repeated_outward_shell_rejected(self):
        from validate_t084_production_pilot import check_quality
        a=('Blue',[[0,0,0],[1,0,0],[0,1,0]])
        opposed=('Blue',a[1][::-1])
        check_quality([a,opposed],preserve_opposed_contact_faces=True)
        with self.assertRaises(AssertionError):check_quality([a,('Blue',a[1][1:]+a[1][:1])],preserve_opposed_contact_faces=True)
        # Retention is bounded by the oriented pinned-source check: a new
        # opposite shell absent from that source still cannot pass conservation.
        with self.assertRaises(AssertionError):oriented_match([opposed],[a])
    def test_exact_director_scope(self):
        a=read(ROOT/'Content/Presentation/t084-production-geometry-authorization.json')
        self.assertEqual(len(a['geometryWorkKeys']),14)
        self.assertEqual(sum(authorized(k) for k in a['geometryWorkKeys']),13)
        self.assertFalse(a['globalProductionAuthorized'])
        self.assertFalse(a['blockedManifestsAuthorized'])
    def test_same_target_blocked_donor_rejected(self):
        for key in ['7645:unit.astronauts.mobile_mining_platform','7693:unit.astronauts.mobile_mining_platform','7314:unit.martians.recon_mech_rp']:
            with self.subTest(key=key),self.assertRaises(AssertionError):authorized(key)
    def test_float32_rounding_boundary_preserves_oriented_triangle(self):
        a=[('Blue',[[0,0,0],[1.2344501,0,0],[0,1,0]])]
        b=[('Blue',[[0,1,0],[0,0,0],[1.2344499,0,0]])]
        self.assertLess(oriented_match(a,b),1e-6)
    def test_reversed_mirror_shell_rejected(self):
        a=[('Blue',[[0,0,0],[1,0,0],[0,1,0]])]
        b=[('Blue',[[0,0,0],[0,1,0],[1,0,0]])]
        with self.assertRaises(AssertionError):oriented_match(a,b)
    def test_missing_or_displaced_or_repainted_component_rejected(self):
        a=[('Blue',[[0,0,0],[1,0,0],[0,1,0]])]
        for b in [[],[('Red',a[0][1])],[('Blue',[[0,0,.001],[1,0,0],[0,1,0]])]]:
            with self.subTest(b=b),self.assertRaises(AssertionError):oriented_match(a,b)
    def test_pilot_acceptance_matches_unchanged_bytes(self):
        import hashlib
        a=read(ROOT/'Content/Presentation/t084-production-geometry-authorization.json')
        p=ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
        self.assertEqual(a['acceptedPilot']['status'],'DIRECTOR_VISUAL_ACCEPTED')
        self.assertEqual(a['acceptedPilot']['glbSha256'],hashlib.sha256(p.read_bytes()).hexdigest())
    def test_failed_components_not_marked_production_ready(self):
        report=read(ROOT/'Artifacts/T084-Production-Batch/batch-report.json')
        self.assertEqual(len(report['entries']),13)
        for e in report['entries']:
            if e['blockingGeometryGates']:self.assertNotEqual(e.get('productionQa'),'PASS')
if __name__=='__main__':unittest.main()
