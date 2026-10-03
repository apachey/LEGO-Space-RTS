#!/usr/bin/env python3
"""Small regressions for the corrected 7647/7317 catalogue handoff."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lego_prepare import read_lxf
from lego_geometry_diagnostic import mpd_root_rows
from lego_catalog_corrected import build_rows, LDRAW
from lego_suggest_groups import suggest

ROOT=Path.home()/'Documents/LEGO-Space-RTS-Source-Models'
BASE=ROOT/'Preparation/T084-controls'


class CorrectedCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=read_lxf(ROOT/'Life_on_Mars/7317 - Aero Tube Hangar/7317.lxf')[0]
        cls.control=BASE/'7317/geometry-diagnosis'

    def test_305_is_identity_alias_not_a_new_flag_shape(self):
        lines=(LDRAW/'parts/305.dat').read_text(errors='replace').splitlines()
        geometry=[line.strip().lower() for line in lines if line.lstrip().startswith(('1 ','2 ','3 ','4 ','5 '))]
        self.assertEqual(geometry,['1 16 0 0 0 1 0 0 0 1 0 0 0 1 2335.dat'])

    def test_4150_14769_have_different_underside_geometry(self):
        cross=(LDRAW/'parts/s/4150s01.dat').read_text(errors='replace').lower()
        round_stud=(LDRAW/'parts/s/14769s01.dat').read_text(errors='replace').lower()
        self.assertIn('stud12.dat',cross)
        self.assertIn('stud4.dat',round_stud)
        self.assertIn('8 0 0 0 -1 0 0 0 8 4-4disc.dat',cross)
        self.assertIn('6 0 0 0 -1 0 0 0 6 4-4disc.dat',round_stud)

    def test_control_rows_aliases_and_unverified_parts(self):
        rows,provenance=build_rows(self.source,None,
            self.control/'7317-large-module-control.lxf',
            self.control/'7317-large-module-studio.mpd')
        self.assertEqual(len(rows),1591)
        lookup={p['id']:i for i,p in enumerate(self.source['parts'])}
        control_ids=[p['id'] for p in read_lxf(self.control/'7317-large-module-control.lxf')[0]['parts']]
        control_rows=mpd_root_rows(self.control/'7317-large-module-studio.mpd')[0]
        self.assertEqual([rows[lookup[pid]] for pid in control_ids],control_rows)
        self.assertEqual(rows[lookup['part:314']][-1],'299.dat')  # exact 4589 alias
        self.assertEqual(rows[lookup['part:431']][-1],'3749.dat') # exact 6562 alias + repeated rule
        self.assertEqual({p['design_id'] for p in provenance['provisional_parts']},{'3794','48183'})
        self.assertEqual(len(provenance['provisional_parts']),10)

    def test_private_overrides_partition_without_split_buildings(self):
        for set_id,source in [('7647',ROOT/'Mars_Mission/7647 - MX-41 Switch Fighter/7647.lxf'),
                              ('7317',ROOT/'Life_on_Mars/7317 - Aero Tube Hangar/7317.lxf')]:
            with self.subTest(set_id=set_id):
                data=read_lxf(source)[0]
                override=json.loads((BASE/set_id/'catalog-corrected/overrides.json').read_text())
                component=data['connected_candidates'];selected=[]
                for group in override['review_groups']:
                    ids=list(dict.fromkeys(pid for ref in group['component_refs']
                                            for pid in component[int(ref.split(':')[1])]))
                    if group.get('only_part_ids'):ids=[pid for pid in ids if pid in group['only_part_ids']]
                    if group.get('exclude_part_ids'):ids=[pid for pid in ids if pid not in group['exclude_part_ids']]
                    selected+=ids
                self.assertEqual(len(selected),len(set(selected)))
                self.assertEqual(set(selected),{p['id'] for p in data['parts']})
                if set_id=='7317':
                    self.assertEqual(len([g for g in override['review_groups'] if g['relationship']=='module_of_linked_tube_system']),5)
                    rider=next(g for g in override['review_groups'] if g['id']=='transport-rider')
                    self.assertEqual(len(rider['only_part_ids']),5)

    def test_one_set_suggestion_reports_semantic_exceptions(self):
        source=ROOT/'Life_on_Mars/7317 - Aero Tube Hangar/7317.lxf'
        proposal=suggest(source)
        self.assertEqual(len(proposal['review_groups']),14)
        self.assertTrue(proposal['classification_exceptions'])
        self.assertTrue(all(g['relationship']=='unknown' for g in proposal['review_groups']))
        self.assertEqual(proposal['production_status'],'REVIEW_REQUIRED')


if __name__=='__main__':unittest.main()
