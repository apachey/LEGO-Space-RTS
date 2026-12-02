#!/usr/bin/env python3
"""BLOCKING_NOW: composite evidence cannot lose/double-spend source or inventory."""
from pathlib import Path
import copy
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import t084_family_evidence as f
import t084_resolve_review as r
import t084_review_workbench as w


def part(pid, design, pos, mat='40'):
    return {'id': pid, 'design_id': design, 'materials_raw': mat,
            'matrix': [[1,0,0,pos[0]],[0,1,0,pos[1]],[0,0,1,pos[2]],[0,0,0,1]]}


class FamilyEvidence(unittest.TestCase):
    def test_rigid_signature_rejects_nearby_wrong_layout_or_colour(self):
        template = [('32064',[0,0,0]),('6091',[.8,1.6,0])]
        good = [part('a','32064',[0,0,0]), part('b','6091',[.8,1.6,0])]
        self.assertEqual(len(f.rigid_matches(good,template)),1)
        bad=copy.deepcopy(good);bad[1]['matrix'][0][3]+=.1
        self.assertEqual(f.rigid_matches(bad,template),[])
        bad=copy.deepcopy(good);bad[1]['materials_raw']='182'
        self.assertEqual(f.rigid_matches(bad,template),[])
        bad=copy.deepcopy(good);bad[1]['decoration_raw']='1234'
        self.assertEqual(f.rigid_matches(bad,template),[])

    def test_omission_is_only_named_internal_brick(self):
        template=[('32064',[0,0,0]),('32064',[0,0,-1.6]),('6091',[.8,1.6,0])]
        p=[part('a','32064',[0,0,0]),part('b','6091',[.8,1.6,0])]
        self.assertEqual(f.rigid_matches(p,template),[])
        self.assertEqual(len(f.rigid_matches(p,template,True)),1)
        self.assertEqual(f.rigid_matches(p[:1],template,True),[])

    def test_same_origins_with_wrong_rotation_are_not_a_signature(self):
        rotation=[[1,0,0],[0,1,0],[0,0,1]]
        template=[('32064',[0,0,0],rotation),('6091',[.8,1.6,0],rotation)]
        p=[part('a','32064',[0,0,0]),part('b','6091',[.8,1.6,0])]
        self.assertEqual(len(f.rigid_matches(p,template)),1)
        p[1]['matrix'][0][0]=-1;p[1]['matrix'][2][2]=-1
        self.assertEqual(f.rigid_matches(p,template),[])

    def test_close_parallel_runs_are_not_a_seam(self):
        a=part('a','4185',[0,0,0]);b=part('b','4185',[0,0,.8])
        self.assertTrue(f.axial_bridge(a,b))
        b['matrix'][0][3]=.8;b['matrix'][2][3]=0
        self.assertFalse(f.axial_bridge(a,b))
        b['matrix'][0][3]=0;b['matrix'][2][3]=1.5
        self.assertFalse(f.axial_bridge(a,b))

    def test_contact_requires_directed_port_and_axis(self):
        anchor=part('a','32064',[0,0,0]);ring=part('r','4185',[.4,.58,.8])
        self.assertTrue(f.port_contact(ring,anchor))
        ring['matrix'][2][3]=-.8
        self.assertFalse(f.port_contact(ring,anchor))
        ring['matrix'][2][3]=.8;ring['matrix'][2][2]=0
        self.assertFalse(f.port_contact(ring,anchor))

    def test_composite_quantity_is_not_source_part_count(self):
        a={'source_parts':['p1','p2'], 'canonical_part':'23221','canonical_color_id':'182','canonical_quantity':1}
        self.assertEqual(f.checked_allocations([a],{('23221','182'):1})[('23221','182')],1)
        with self.assertRaises(ValueError):f.checked_allocations([a,a],{('23221','182'):2})
        b=a|{'source_parts':['p3']}
        with self.assertRaises(ValueError):f.checked_allocations([a,b],{('23221','182'):1})
        with self.assertRaises(ValueError):f.checked_allocations([a],{('23221','40'):1})

    def test_real_family_port_counts_and_variant_conflict(self):
        evidence=f.current()
        self.assertFalse(evidence['production_authorized'])
        self.assertTrue(all(len(t)==3 for t in evidence['rigid_joiner_template']))
        runs=[s for s in evidence['family_signatures'] if s.get('kind')=='tube_run']
        self.assertEqual(len(runs),11) # twelve old spatial groups -> eleven physical runs
        for sid,count in [('7317',6),('7690',4),('7691',1)]:
            rows=[s for s in runs if s['set']==sid]
            self.assertEqual(len(rows),count)
            self.assertTrue(all(len(s['contacts'])==2 for s in rows))
            self.assertTrue(all(len(s['source_path'])==len(s['source_parts']) for s in rows))
            ports=[c['anchor'] for s in rows for c in s['contacts']]
            self.assertEqual(len(ports),len(set(ports)))
        joins=[s for s in evidence['family_signatures'] if s.get('kind')=='joiner' and s['set']=='7317']
        self.assertEqual(sum(s['canonical_part']=='30585a' for s in joins),9)
        self.assertEqual(sum(s['canonical_part']=='30585b' for s in joins),4)
        self.assertTrue(all(s['status'].startswith('UNRESOLVED') for s in runs if s['set']=='7317'))
        self.assertTrue(any(c['source_seating_requires_correction'] for s in runs if s['set']=='7690' for c in s['contacts']))

    def test_real_decisions_preserved_and_only_whole_cases_closed(self):
        old=w.read(f.FOLDER/'before-decisions.json');new=r.current_evidence()
        for record in old['part_resolutions']:self.assertIn(record,new['part_resolutions'])
        for record in old['assembly_resolutions']:self.assertIn(record,new['assembly_resolutions'])
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),(f.FOLDER/'before-review-overrides.v1.json').read_bytes())
        cases={p['id']:p for p in w.read(w.OUT/'review-data.json')['part_cases']}
        for record in f.current()['part_resolutions']:
            self.assertEqual(set(record['source_parts']),set(cases[record['case_id']]['source_parts']))
            self.assertTrue(record['required_appearance_correction'])
            self.assertIn(record,new['part_resolutions'])

    def test_real_manifest_composites_do_not_approve_or_drop_parts(self):
        from t084_grabber_pair_evidence import validate_allocations as validate_grabber_pairs
        paired_ids=validate_grabber_pairs(r.current_evidence())
        manifest=w.read(w.OUT/'reviewed-production-manifest-candidates.json')
        before=w.read(f.FOLDER/'before-reviewed-production-manifest-candidates.json')
        self.assertEqual(len(manifest['manifests']),34)
        for key,m in manifest['manifests'].items():
            self.assertFalse(m['production_authorized'])
            ids=[p['source_part'] for p in m['included_source_parts']+m['excluded_or_pending_source_parts']]
            old=before['manifests'][key]
            previous=[p['source_part'] for p in old['included_source_parts']+old['excluded_or_pending_source_parts']]
            self.assertEqual(set(ids),set(previous));self.assertEqual(len(ids),len(set(ids)))
            allocated=[]
            for a in m['research_composite_allocations']:
                self.assertFalse(a['production_authorized'])
                self.assertEqual(a['canonical_quantity'],2 if a['id'] in paired_ids else 1)
                if a['id'] in paired_ids:
                    self.assertEqual(a['official_quantity'],2)
                    self.assertEqual(len(a['individual_slots']),2)
                    self.assertEqual(len(a['shared_interface_source_parts']),1)
                if a['scope_status']=='SHARED_INTEGRAL_ALLOCATION':
                    self.assertIn(a['id'],{'7316:installed13L:0','7316:installed13L:1'})
                    included={p['source_part'] for p in m['included_source_parts']}
                    excluded={p['source_part'] for p in m['excluded_or_pending_source_parts']}
                    self.assertEqual(set(a['target_source_parts']),set(a['included_endpoint_source_parts']))
                    self.assertTrue(set(a['included_endpoint_source_parts']) <= included)
                    self.assertTrue(set(a['excluded_diagnostic_source_parts']) <= excluded)
                    self.assertEqual(set(a['source_parts']),set(a['included_endpoint_source_parts'])|set(a['excluded_diagnostic_source_parts']))
                    r.validate_shared_integral_allocations(r.current_evidence())
                else:
                    self.assertEqual(a['scope_status'],'OWNED_BY_TARGET')
                allocated.extend(a['source_parts'])
            self.assertEqual(len(allocated),len(set(allocated)))
        tread=next(m for m in manifest['manifests'].values() if m['set']=='7697')
        allids={p['source_part'] for p in tread['included_source_parts']+tread['excluded_or_pending_source_parts']}
        self.assertTrue({'7697:part:479','7697:part:480'} <= allids)


if __name__=='__main__':unittest.main()
