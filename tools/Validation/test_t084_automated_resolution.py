#!/usr/bin/env python3
"""BLOCKING_NOW: conservative research rules and real 34-manifest integrity."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import t084_resolve_review as resolve
import t084_review_workbench as w
import t084_reduce_review_queue as reduce


class Resolution(unittest.TestCase):
    def test_reuse_requires_identical_candidate_set_no_scope_no_print(self):
        a={'id':'old','source_design_id':'85861','source_ldraw':'85861.dat',
           'canonical_candidates':['6141'],'source_parts':['x:part:0'],'category':'SINGLE_PART_SUBSTITUTE'}
        b={**a,'id':'new','source_parts':['x:part:1']}
        o={'part_decisions':{'old':{'choice':'WRONG_SINGLE_PART_PROXY','canonical_part':'6141'}}}
        self.assertEqual(resolve.reusable(b,[a,b],o)['canonical_part'],'6141')
        self.assertIsNone(resolve.reusable({**b,'canonical_candidates':['6141','other']},[a,b],o))
        self.assertIsNone(resolve.reusable({**b,'category':'PRINT_AMBIGUITY'},[a,b],o))
        o['part_decisions']['old']['set_scope']='x'
        self.assertIsNone(resolve.reusable(b,[a,b],o))

    def test_reuse_never_majority_votes_conflicts(self):
        a={'id':'a','source_design_id':'d','source_ldraw':'d.dat','canonical_candidates':['c'],
           'category':'SINGLE_PART_SUBSTITUTE','source_parts':['x:p']}
        b={**a,'id':'b'};new={**a,'id':'new'}
        o={'part_decisions':{'a':{'choice':'SOURCE_OFFICIAL','canonical_part':'d'},
                             'b':{'choice':'WRONG_SINGLE_PART_PROXY','canonical_part':'c'}}}
        self.assertIsNone(resolve.reusable(new,[a,b,new],o))

    def test_only_identity_alias_or_explicit_catalog_label(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'parts').mkdir()
            path=root/'parts/old.dat'
            path.write_text('0 !LDRAW_ORG Part Alias UPDATE 2024-01\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 new.dat\n')
            self.assertEqual(resolve.catalog_ids('old.dat',root),{'old','new'})
            path.write_text(path.read_text().replace('0 0 0 1 0 0','0 0 0 0 -1 0'))
            self.assertEqual(resolve.catalog_ids('old.dat',root),{'old'})

    def test_alias_quantity_color_print_and_double_spend_guards(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'parts').mkdir()
            (root/'parts/new.dat').write_text('0 !LDRAW_ORG Part UPDATE 2024-01\n')
            p={'source_part':'x:part:0','source_design_id':'old','source_material':'1','source_decoration':'0'}
            row={'id':'case','category':'UNMAPPED_OR_PROXY','source_design_id':'old','source_ldraw':'new.dat',
                 'source_material':'1','sets':['x'],'source_parts':['x:part:0']}
            # Numeric canonical names are not a prerequisite when an explicit
            # catalog identity and exact set/color quantity are present.
            r={'models':{'x':{'parts':[p]}}};qa={'placements':{'x:part:0':{'chosen_ldraw':'new.dat'}}}
            inv={'x':[{'part_num':'new','color_id':'white','quantity':1}]}
            args=(row,r,qa,inv,{'1':{'white'}},{'old':{'new.dat'}},root)
            self.assertIsNotNone(resolve.alias_resolution(*args))
            inv['x'][0]['quantity']=2
            self.assertIsNone(resolve.alias_resolution(*args))
            inv['x'][0]['quantity']=1;p['source_decoration']='123'
            self.assertIsNone(resolve.alias_resolution(*args))
            p['source_decoration']='0';r['models']['x']['parts'].append({**p,'source_part':'x:part:1','source_design_id':'new'})
            qa['placements']['x:part:1']={'chosen_ldraw':'new.dat'}
            self.assertIsNone(resolve.alias_resolution(*args))

    def test_stale_research_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(w,'OUT',Path(temp)):
            path=w.OUT/'automated-resolution/decisions.json';path.parent.mkdir()
            path.write_text(json.dumps({'schema':'t084-automated-review-evidence.v1','production_authorized':False,
                                       'input_sha256':{'review_data':'stale'}}))
            (w.OUT/'review-data.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'stale'):
                resolve.current_evidence()

    def test_real_human_preservation_and_manifest_exact_membership(self):
        baseline=(w.OUT/'automated-resolution/before-review-overrides.v1.json').read_bytes()
        self.assertEqual((w.OUT/'review-overrides.v1.json').read_bytes(),baseline)
        o=json.loads(baseline);data=w.read(w.OUT/'review-data.json');e=w.read(w.ENRICH)
        m=w.read(w.OUT/'reviewed-production-manifest-candidates.json')
        self.assertEqual(len(m['manifests']),34);self.assertIs(m['production_authorized'],False)
        applied=set(m['applied_decisions'])
        for key,decision in (o['assembly_decisions']|o['part_decisions']).items():
            if decision['choice']!='UNSURE':self.assertIn(key,applied)
        for manifest in m['manifests'].values():
            records=manifest['included_source_parts']+manifest['excluded_or_pending_source_parts']
            ids=[p['source_part'] for p in records]
            expected={p['source_part'] for p in e['models'][manifest['set']]['parts']}
            self.assertEqual(len(ids),len(set(ids)));self.assertEqual(set(ids),expected)
            self.assertIs(manifest['production_authorized'],False)
            for p in manifest['excluded_or_pending_source_parts']:self.assertTrue(p['reason'])
            for p in records:
                source=next(x for x in e['models'][manifest['set']]['parts'] if x['source_part']==p['source_part'])
                self.assertEqual(p['semantic_assembly'],source['semantic_assembly'])
        research=resolve.current_evidence()
        self.assertTrue(research)
        self.assertFalse({p['case_id'] for p in research['part_resolutions']} & o['part_decisions'].keys())
        self.assertTrue(all(o['assembly_decisions'].get(a['assembly_id'],{}).get('choice') in (None,'UNSURE')
                            for a in research['assembly_resolutions']))


    def test_official_palette_explicit_aliases_and_ambiguous_names(self):
        with tempfile.TemporaryDirectory() as temp:
            config=Path(temp)/'LDConfig.ldr'
            config.write_text('0 // LEGOID 25 - Earth Orange\n0 !COLOUR Brown CODE 6 VALUE #000000\n'
                              '0 // LEGOID 1 / 426 - White\n0 !COLOUR White CODE 15 VALUE #FFFFFF\n'
                              '0 // LEGOID 194 - Gray\n0 !COLOUR Light_Bluish_Grey CODE 71 VALUE #AAAAAA\n')
            colors={'brown':{'name':'Brown'},'white':{'name':'White'},'gray':{'name':'Light Bluish Gray'}}
            bridge=resolve.official_colour_bridge(config,colors)
            self.assertEqual(bridge,{'25':{'brown'},'1':{'white'},'426':{'white'},'194':{'gray'}})
            colors['duplicate']={'name':'Brown'}
            self.assertEqual(resolve.official_colour_bridge(config,colors)['25'],{'brown','duplicate'})

    def test_unique_full_inventory_palette_rejects_ambiguity_and_double_allocation(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'parts').mkdir()
            (root/'parts/part.dat').write_text('0 !LDRAW_ORG Part UPDATE 2024-01\n')
            p={'source_part':'x:part:0','source_design_id':'old','source_material':'wrong','source_decoration':'0,0'}
            row={'id':'case','category':'INVENTORY_DELTA','source_design_id':'old','source_ldraw':'part.dat',
                 'source_material':'wrong','sets':['x'],'source_parts':['x:part:0']}
            recon={'models':{'x':{'parts':[p]}}};qa={'placements':{'x:part:0':{'chosen_ldraw':'part.dat'}}}
            inv={'x':[{'part_num':'part','color_id':'white','quantity':1}]}
            args=(row,recon,qa,inv,{'old':{'part.dat'}},root)
            result=resolve.uniform_inventory_palette(*args)
            self.assertEqual(result['canonical_color_by_set'],{'x':'white'})
            self.assertEqual(p['source_material'],'wrong')
            inv['x'].append({'part_num':'part','color_id':'blue','quantity':1})
            self.assertIsNone(resolve.uniform_inventory_palette(*args))
            inv['x'].pop();inv['x'][0]['quantity']=2
            self.assertIsNone(resolve.uniform_inventory_palette(*args))
            inv['x'][0]['quantity']=1;p['source_decoration']='0,17'
            self.assertIsNone(resolve.uniform_inventory_palette(*args))
            p['source_decoration']='0';qa['placements']['x:part:0']['effective_mapping_status']='BLOCKED'
            self.assertIsNone(resolve.uniform_inventory_palette(*args))
            qa['placements']['x:part:0'].pop('effective_mapping_status')
            recon['models']['x']['parts'].append({**p,'source_part':'x:part:1','source_design_id':'other'})
            qa['placements']['x:part:1']={'chosen_ldraw':'part.dat'}
            self.assertIsNone(resolve.uniform_inventory_palette(*args))

    def test_exact_colour_bridge_does_not_guess_ambiguous_material(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'parts').mkdir()
            (root/'parts/p.dat').write_text('0 !LDRAW_ORG Part UPDATE 2024-01\n')
            p={'source_part':'x:part:0','source_design_id':'p','source_material':'25','source_decoration':'0'}
            row={'id':'c','category':'INVENTORY_DELTA','source_design_id':'p','source_ldraw':'p.dat',
                 'source_material':'25','sets':['x'],'source_parts':['x:part:0']}
            recon={'models':{'x':{'parts':[p]}}};qa={'placements':{'x:part:0':{'chosen_ldraw':'p.dat'}}}
            inv={'x':[{'part_num':'p','color_id':'brown','quantity':1}]}
            args=(row,recon,qa,inv)
            self.assertIsNotNone(resolve.official_colour_correspondence(*args,{'25':{'brown'}},{},root))
            self.assertIsNone(resolve.official_colour_correspondence(*args,{'25':{'brown','orange'}},{},root))
            self.assertIsNone(resolve.official_colour_correspondence(*args,{'25':{'orange'}},{},root))

    def test_pattern_label_must_match_every_selected_source_placement(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'parts').mkdir()
            (root/'parts/pattern.dat').write_text('0 !LDRAW_ORG Part UPDATE 2024-01\n0 !KEYWORDS Rebrickable patternpr01\n')
            p={'source_part':'x:part:0','source_design_id':'pattern','source_material':'1','source_decoration':'17'}
            row={'id':'c','category':'PRINT_AMBIGUITY','source_ldraw':'pattern.dat',
                 'canonical_candidates':['patternpr01'],'sets':['x'],'source_parts':['x:part:0']}
            recon={'models':{'x':{'parts':[p]}}};qa={'placements':{'x:part:0':{'chosen_ldraw':'pattern.dat'}}}
            inv={'x':[{'part_num':'patternpr01','color_id':'white','quantity':1}]}
            args=(row,recon,qa,inv,{'1':{'white'}},root)
            self.assertIsNotNone(resolve.printed_catalog_correspondence(*args))
            qa['placements']['x:part:0']['chosen_ldraw']='different.dat'
            recon['models']['x']['parts'].append({**p,'source_part':'x:part:1'})
            qa['placements']['x:part:1']={'chosen_ldraw':'pattern.dat'}
            self.assertIsNone(resolve.printed_catalog_correspondence(*args))

    def test_inventory_pattern_requires_full_unique_family_and_real_shape(self):
        with tempfile.TemporaryDirectory() as temp:
            file=Path(temp)/'basep01.dat';file.write_text('official test geometry')
            p={'source_part':'x:part:0','source_design_id':'base','source_material':'1','source_decoration':'17'}
            row={'id':'c','category':'PRINT_AMBIGUITY','canonical_candidates':['basepr01'],
                 'sets':['x'],'source_parts':['x:part:0']}
            recon={'models':{'x':{'parts':[p]}}};qa={'placements':{'x:part:0':{'chosen_ldraw':'basep99.dat'}}}
            inv={'x':[{'part_num':'basepr01','color_id':'white','quantity':1}]}
            relations={'P':{'basepr01':{'base'},'base':{'basepr01','basepr02'}}}
            args=(row,recon,qa,inv,relations)
            result=resolve.unique_inventory_pattern(*args,{'basepr01':[file]})
            self.assertEqual(result['required_appearance_correction']['status'],'NOT_APPLIED_TO_GEOMETRY')
            self.assertIsNone(resolve.unique_inventory_pattern(*args,{}))
            qa['placements']['x:part:0']['chosen_ldraw']='otherp99.dat'
            self.assertIsNone(resolve.unique_inventory_pattern(*args,{'basepr01':[file]}))
            qa['placements']['x:part:0']['chosen_ldraw']='basep99.dat'
            inv['x'].append({'part_num':'basepr02','color_id':'white','quantity':1})
            self.assertIsNone(resolve.unique_inventory_pattern(*args,{'basepr01':[file]}))

    def test_effective_scope_human_exclusion_beats_original_and_research(self):
        source={'x:part:0':{'production_target':'old','semantic_assembly':'x:a'},
                'x:part:1':{'production_target':None,'semantic_assembly':'x:b'}}
        data={'part_cases':[{'id':'c','source_parts':['x:part:1']}]}
        human={'assembly_decisions':{'x:a':{'choice':'SOURCE_ARTIFACT','target':'old'},
                                    'x:b':{'choice':'UNSURE','target':None}},'part_decisions':{}}
        research={'assembly_resolutions':[{'assembly_id':'x:a','target':'wrong'},
                                          {'assembly_id':'x:b','target':'new'}]}
        owners=reduce.effective_part_targets(source,data,human,[],research)
        self.assertEqual(owners,{'x:part:0':None,'x:part:1':'new'})
        human['part_decisions']['c']={'choice':'SOURCE_ARTIFACT','set_scope':'x'}
        self.assertIsNone(reduce.effective_part_targets(source,data,human,[],research)['x:part:1'])

    def test_research_ownership_cannot_revive_human_excluded_child(self):
        part={'source_part':'x:part:0','semantic_assembly':'x:a','production_target':None,
              'substitution_decision':'SOURCE_ARTIFACT','exclusion_reason':'human exclusion'}
        enriched={'models':{'x':{'parts':[part],'semantic_assemblies':[{'id':'x:a'}]}}}
        research={'part_resolutions':[], 'assembly_resolutions':[{'assembly_id':'x:a',
                  'source_parts':['x:part:0'],'role':'EQUIPMENT_INCLUDED_WITH_UNIT','target':'target'}]}
        with patch.object(resolve,'current_evidence',return_value=research):
            resolve.apply(enriched,{'part_cases':[]},{'assembly_decisions':{},'part_decisions':{'c':{'choice':'SOURCE_ARTIFACT'}}})
        self.assertIsNone(part['production_target'])
        self.assertEqual(part['exclusion_reason'],'human exclusion')


if __name__=='__main__':
    unittest.main()
