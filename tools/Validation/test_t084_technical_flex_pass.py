#!/usr/bin/env python3
"""Reject count-only closure, wrong wheel frames and undeformed flex templates."""
import copy
import os
import subprocess
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_technical_flex_pass as p
import t084_review_workbench as w
import t084_resolve_review as resolver
import t084_connection_frames as frames
from t084_reconcile_source import load_catalog,inventory_for


class TechnicalFlexProofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = {s:w.read(p.HISTORY/'remaining-closure-pass'/f'{s}-native.json') for s in ['7692','7694','7312','7313']}
        cls.placements = w.read(w.CONVERTED/'7694-provenance.json')
        cls.evidence = resolver.current_evidence()
        c=load_catalog(w.CSV,['7692','7694'])
        cls.invs={s:inventory_for(s,*c[:4])[0] for s in ['7692','7694']}

    def test_three_functionally_distinct_stations(self):
        r=p.validate_rotors(self.native['7694'],self.placements,p.OFFICIAL,{},self.invs['7694'])
        self.assertEqual([(x['source_part'],x['canonical_part']) for x in r],
                         [('7694:part:39','2723'),('7694:part:61','3736'),('7694:part:62','3736')])
        self.assertTrue(all(x['axle_registration']['radial_residual_ldu']<.002 for x in r))

    def test_axle_axis_misalignment_rejected(self):
        rows=copy.deepcopy(self.placements)
        row=next(x for x in rows if x['ref']=='61')
        f=row['rows'][0].split();f[3]=str(float(f[3])+1);row['rows'][0]=' '.join(f)
        with self.assertRaises(ValueError):p.validate_rotors(self.native['7694'],rows,p.OFFICIAL,{},self.invs['7694'])

    def test_wrong_central_functional_host_rejected(self):
        n=copy.deepcopy(self.native['7694']);p.part(n,32)['design_id']='3705'
        with self.assertRaises(ValueError):p.validate_rotors(n,self.placements,p.OFFICIAL,{},self.invs['7694'])

    def test_count_three_without_wheel_joint_rejected(self):
        n=copy.deepcopy(self.native['7694']);n['mechanical_candidates']=[j for j in n['mechanical_candidates'] if j['id']!='joint:28']
        with self.assertRaises((ValueError,StopIteration)):p.validate_rotors(n,self.placements,p.OFFICIAL,{},self.invs['7694'])

    def test_rotor_budget_extra_slot_rejected(self):
        inv=copy.deepcopy(self.invs['7694']);next(i for i in inv if i['part_num']=='2723')['quantity']=2
        with self.assertRaises(ValueError):p.validate_rotors(self.native['7694'],self.placements,p.OFFICIAL,{},inv)

    def test_installed_lime_slot_proofs_allow_only_surplus_templates(self):
        self.assertEqual(len(p.validate_installed_lime(self.native['7692'],self.evidence,self.invs['7692'])),2)

    def test_missing_one_installed_run_rejected(self):
        e=copy.deepcopy(self.evidence)
        e['composite_allocations']=[a for a in e['composite_allocations'] if a['id']!='7692:family:ribbed-hose:1']
        with self.assertRaises(ValueError):p.validate_installed_lime(self.native['7692'],e,self.invs['7692'])

    def test_changed_physical_endpoint_rejected(self):
        n=copy.deepcopy(self.native['7692']);p.part(n,426)['matrix'][0][3]+=.1
        with self.assertRaises(ValueError):p.validate_installed_lime(n,self.evidence,self.invs['7692'])

    def test_attached_template_cannot_be_discarded(self):
        n=copy.deepcopy(self.native['7692']);n['mechanical_candidates'].append({'members':['part:458','part:425']})
        with self.assertRaises(ValueError):p.detached(n,'71923',[458,459])

    def test_flex_nominal_mismatches_are_not_rescaled(self):
        long=p.measured_flex(self.native['7312'],74);short=p.measured_flex(self.native['7313'],0)
        self.assertAlmostEqual(long['bone_polyline_studs'],19,places=3)
        self.assertAlmostEqual(short['bone_polyline_studs'],8.525,places=3)
        self.assertFalse(long['closure']);self.assertFalse(short['closure'])
        self.assertEqual(long['official_length_studs'],12)

    def test_connector_coaxiality_does_not_accept_proximity(self):
        a={'datum':[0,0,0],'axis':[0,1,0]};b={'datum':[1,0,0],'axis':[0,1,0]}
        self.assertEqual(frames.coaxial(a,b)['radial_residual_ldu'],1)

    def test_native_roundoff_does_not_hide_transform_change(self):
        self.assertTrue(p.same_native({'x':[1.0]},{'x':[1.0+1e-15]}))
        self.assertFalse(p.same_native({'x':[1.0]},{'x':[1.0+1e-8]}))
        self.assertFalse(p.same_native({'x':[1.0]},{'x':[1.0],'extra':False}))

    def test_nineteen_cases_exhaustively_accounted_no_generic_research(self):
        result=w.read(p.OUT/'technical-flex-evidence.json')
        self.assertEqual(len(result['cases']),19)
        self.assertTrue(all(x.get('finding') and x['after'] in p.STATES|{'PRODUCTION_GATE_ONLY'} for x in result['cases'].values()))
        self.assertFalse(result['production_authorized'])

    def test_cascade_keeps_old_evidence_and_human_answers(self):
        shadow=w.read(p.SNAPSHOT/'automated-resolution/decisions.json')
        for key in ['part_resolutions','assembly_resolutions','composite_allocations','instruction_correspondence_extensions']:
            self.assertTrue(all(x in shadow[key] for x in self.evidence.get(key,[])))
        self.assertEqual((p.SNAPSHOT/'review-overrides.v1.json').read_bytes(),(p.HISTORY/'review-overrides.v1.json').read_bytes())
        audit=w.read(p.OUT/'cascade-audit.json')
        self.assertEqual(audit['after']['unresolved'],90)
        self.assertEqual(audit['newly_reconciliation_complete'],['7694:unit.astronauts.t3_trike'])
        self.assertEqual(audit['new_production_authorizations'],0)

    def test_all_34_manifests_exact_coverage_and_later_gates(self):
        manifest=w.read(p.SNAPSHOT/'reviewed-production-manifest-candidates.json')
        self.assertEqual(len(manifest['manifests']),34)
        self.assertTrue(all(m['coverage'] and m['production_authorized'] is False for m in manifest['manifests'].values()))
        rotor=manifest['manifests']['7694:unit.astronauts.t3_trike']
        self.assertEqual(len(rotor['technical_followup_gates']),3)
        self.assertTrue(all(g['classification']=='BLOCKING_LATER' and g['fit_pose']=='OPEN' for g in rotor['technical_followup_gates']))

    def test_independent_hashseed_preserves_report_bytes(self):
        #Fresh process/set iteration order must not change the static graph or
        #readiness bytes. The audit replays only the new derived snapshot.
        command=Path(__file__).with_name('audit_t084_technical_flex_pass.py')
        args=[sys.executable,str(command),'--verify-only']
        if (w.ROOT/'Artifacts/T084-7694-Decoration-Correction/director-authority.json').exists():args.append('--current-review-receipts')
        subprocess.run(args,check=True,capture_output=True,
                       env={**os.environ,'PYTHONHASHSEED':'173','PYTHONDONTWRITEBYTECODE':'1'})


if __name__=='__main__':unittest.main()
