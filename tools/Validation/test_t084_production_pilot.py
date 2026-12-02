"""Negative coverage for pilot scope and actual mesh conservation."""
import copy
import json
import unittest
from validate_t084_production_pilot import OUT,check_quality,check_scoped_input,check_source_facing

class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.input=json.loads((OUT/'input.json').read_text());cls.surfaces=json.loads((OUT/'surfaces.json').read_text())
    def test_actual_scoped_components(self):check_scoped_input(self.input,self.surfaces)
    def test_blocked_model_cannot_build(self):
        x=copy.deepcopy(self.input);x['key']='7313:unit.martians.red_planet_protector'
        with self.assertRaises(AssertionError):check_scoped_input(x,self.surfaces)
    def test_global_authorization_rejected(self):
        x=copy.deepcopy(self.input);x['globalProductionAuthorized']=True
        with self.assertRaises(AssertionError):check_scoped_input(x,self.surfaces)
    def test_unauthorized_or_accepted_candidate_rejected(self):
        for field,value in [('geometryWorkAuthorized',False),('productionAccepted',True)]:
            x=copy.deepcopy(self.input);x[field]=value
            with self.assertRaises(AssertionError):check_scoped_input(x,self.surfaces)
    def test_missing_source_component_rejected(self):
        x=copy.deepcopy(self.surfaces);x['parts'].pop()
        with self.assertRaises(AssertionError):check_scoped_input(self.input,x)
    def test_wrong_print_rejected(self):
        x=copy.deepcopy(self.surfaces);x['parts'][0]['file']='973p8g.dat'
        with self.assertRaises(AssertionError):check_scoped_input(self.input,x)
    def test_non_neutral_factory_frame_rejected(self):
        for i in (1,3,4,6,7,8,17,19):
            x=copy.deepcopy(self.input);p=x['parts'][i];p['row']=p['sourceReferenceRow']
            y=copy.deepcopy(self.surfaces);y['parts'][i]['row']=p['row']
            with self.subTest(part=i),self.assertRaises(AssertionError):check_scoped_input(x,y)
    def test_binocular_or_marker_return_rejected(self):
        for field,value in [('suppressedSourceParts',[]),('teamMarkerIncluded',True)]:
            x=copy.deepcopy(self.input);x['directorPresentationAdaptation'][field]=value
            with self.subTest(field=field),self.assertRaises(AssertionError):check_scoped_input(x,self.surfaces)
    def test_reflected_limb_winding_rejected(self):
        for i in (2,6):
            x=copy.deepcopy(self.surfaces);sf=x['parts'][i]['surfaces'][0];sf['vertices'][3:6],sf['vertices'][6:9]=sf['vertices'][6:9],sf['vertices'][3:6]
            with self.subTest(part=i),self.assertRaises(AssertionError):check_source_facing(x)
    def test_affine_bake_regressions(self):
        import subprocess
        from validate_t084_production_pilot import ROOT
        subprocess.run(['/opt/homebrew/bin/node',str(ROOT/'tools/Validation/test_t084_surface_bake.mjs')],check=True,capture_output=True)
    def test_degenerate_geometry_rejected(self):
        with self.assertRaises(AssertionError):check_quality([('body',[[0,0,0],[0,0,0],[1,0,0]])])
    def test_exact_duplicate_geometry_rejected(self):
        t=('body',[[0,0,0],[1,0,0],[0,1,0]])
        with self.assertRaises(AssertionError):check_quality([t,t])
    def test_protected_asset_exemption_cannot_cover_other_asset(self):
        from audit_t084_blocker_resolution import PILOT_ASSET,verified_pilot_exception
        self.assertFalse(verified_pilot_exception('GodotClient/Assets/blocked.glb','invalid',True))
        self.assertFalse(verified_pilot_exception(PILOT_ASSET,'invalid',False))
    def test_protected_asset_exemption_requires_preserved_original(self):
        from audit_t084_blocker_resolution import PILOT_ASSET,verified_pilot_exception
        with self.assertRaises(AssertionError):verified_pilot_exception(PILOT_ASSET,'invalid',True)

if __name__=='__main__':unittest.main()
