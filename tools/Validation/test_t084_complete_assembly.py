"""Complete-target regressions, separate from preserved reconciliation accounting."""
import json,math,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import read,sha,OUT
from world_rows import frame,mv,add
class CompleteAssemblyRegression(unittest.TestCase):
    def test_inherited_torso_world_frame_not_local_converter_frame(self):
        world=read(OUT/'1277/world-rows.json')
        at,_=frame(world['0'][0]['row']);local,_=frame(world['0'][0]['localRow'])
        self.assertAlmostEqual(at[1],-60.6247581244,places=6)
        self.assertAlmostEqual(at[2],58.125013113,places=6)
        self.assertNotEqual(at,local)
    def test_world_row_ledger_retains_every_native_source_reference(self):
        for e in read(OUT/'batch-report.json')['entries']:
            world=read(OUT/e['set']/'world-rows.json');native=read(ROOT/f'Artifacts/T084-Library-QA/converted/{e["set"]}-provenance.json')
            self.assertEqual(set(world),{str(p['ref']) for p in native})
            for p in native:self.assertEqual([r['localRow'] for r in world[str(p['ref'])]],p['rows'])
    def test_exact_factory_parts_replace_whole_proxy_groups_once(self):
        s=read(OUT/'4940/input.json');refs=[]
        for p in s['parts']:refs.extend(p['sourceReferences'])
        self.assertEqual(len(refs),len(set(refs)))
        for f in ['30298.dat','30299.dat','72040.dat']:
            self.assertEqual(sum(p['file']==f for p in s['parts']),1)
        self.assertFalse(any(p['file']=='30304.dat' for p in s['parts']))
    def test_martian_grips_reach_actual_control_shaft(self):
        for sid in ['1195','7300','7302','7303','7311']:
            s=read(OUT/sid/'input.json');a=next(a for a in s['productionAssembly']['allocations'] if a.get('controlGrip'))
            grip=a['controlGrip'];target=grip['centre']
            for p in s['parts']:
                if p['file']!='30377.dat' or p['semanticAssembly']!=a['id'] or (sid=='7302' and p['sourcePart'].endswith(':19')):continue
                pos,rot=frame(p['row']);point=add(pos,mv(rot,grip['physicalLocalClip']))
                self.assertLess(math.hypot(point[1]-target[1],point[2]-target[2]),.012)
                self.assertLess(abs(point[0]-target[0]),32)
    def test_visor_registered_relative_to_neutral_head_not_old_location(self):
        for sid in ['4940','7301','7695']:
            s=read(OUT/sid/'input.json');head=next(p for p in s['parts'] if p['file']=='3626b.dat' and ':figure:' in p['semanticAssembly']);hp,_=frame(head['row'])
            visors=[p for p in s['parts'] if p['file'].startswith('2447') or p['file']=='71016.dat']
            self.assertEqual(len(visors),1)
            vp,_=frame(visors[0]['row']);self.assertLess(math.dist(vp,hp),12)
    def test_incomplete_assets_have_no_carousel_resource(self):
        ledger=read(ROOT/'GodotClient/Assets/T084Batch/review-ledger.json')
        self.assertEqual(len(ledger),13)
        for e in ledger:
            if not e['Ready']:self.assertEqual((e['Glb'],e['RawGlb']),('',''))
        code=(ROOT/'GodotClient/Scripts/Client/T084BatchReview.cs').read_text()
        self.assertNotIn('Показати доступні деталі',code)
        self.assertIn('_allEntries.Where(e=>e.Ready)',code)
    def test_prints_do_not_add_geometry_or_coincident_decal_shells(self):
        for e in read(OUT/'batch-report.json')['entries']:
            if e['blockingGeometryGates']:continue
            s=read(OUT/e['set']/'surfaces.json')
            for p in s['parts']:
                if 'productionPrint' not in p:continue
                self.assertEqual(p['productionPrintTrace']['coincidentDecalShells'],0)
                textured=[x for x in p['surfaces'] if 'texture' in x]
                self.assertTrue(textured)
                for surface in textured:
                    self.assertEqual(sha(surface['texture']),surface['textureSha256'])
                    self.assertEqual(len(surface['uv'])*3,len(surface['vertices'])*2)

    def test_director_operator_forward_is_chest_forward(self):
        for sid in ['1195','7300','7302','7303','7311']:
            parts=read(OUT/sid/'input.json')['parts']
            head=next(p for p in parts if p['file'].startswith('30529'))
            _,head_frame=frame(head['row'])
            forward=mv(head_frame,[0,0,-1]);self.assertGreater(-forward[2]/math.hypot(forward[0],forward[2]),.99) # Forward yaw; canonical seated neck may pitch.
            body=next(p for p in parts if p['file']=='30375.dat')
            _,r=frame(body['row']);self.assertLess(mv(r,[0,0,1])[2],0)
    def test_lever_bases_preserve_stud_axis_and_shared_hinge(self):
        for sid,pairs in [('1277',[('17','18'),('22','23')]),('4940',[('205','206'),('200','201')])]:
            parts={p['sourcePart']:p for p in read(OUT/sid/'input.json')['parts']}
            for base,lever in pairs:
                at,br=frame(parts[sid+':part:'+base]['row']);lp,lr=frame(parts[sid+':part:'+lever]['row'])
                self.assertLess(math.dist(at,lp),1e-8)
                self.assertLess(math.dist(mv(br,[0,1,0]),[0,1,0]),1e-8)
                self.assertLess(math.dist(mv(br,[1,0,0]),mv(lr,[1,0,0])),1e-8)
    def test_rapid_rider_default_cargo_empty_with_frozen_donor_trace(self):
        data=read(OUT/'4920/input.json');ids={p['sourcePart'] for p in data['parts']}
        cargo={'4920:part:'+str(i) for i in range(3)}
        self.assertTrue(cargo.isdisjoint(ids))
        self.assertTrue(cargo<={p['sourcePart'] for p in data['productionAssembly']['donorOnly']})
    def test_chrome_blue_large_visor_uses_pinned_helmet_help(self):
        data=read(OUT/'7301/input.json')['parts'];v=next(p for p in data if p['file']=='71016.dat')
        self.assertEqual(v['row'].split()[1],'61')
        head=next(p for p in data if p['file']=='3626b.dat');hp,_=frame(head['row']);vp,_=frame(v['row'])
        self.assertLess(math.dist(vp,add(hp,[0,8,.7])),1e-8)
        self.assertIn('y= 8, z= 0.7',(Path('/private/tmp/t084-production-pinned-2026-08/ldraw/parts/71016.dat')).read_text())
    def test_mothership_five_operators_unique_real_seat_stations(self):
        data=read(OUT/'7691/input.json');alloc=[a for a in data['productionAssembly']['allocations'] if a.get('kind')=='production-only official Alien operator']
        self.assertEqual(len(alloc),5)
        self.assertEqual({a['attachmentSourcePart'] for a in alloc},{'7691:part:'+r for r in ['604','621','647','694','433']})
        files=[p['file'] for p in data['parts']]
        self.assertEqual(files.count('58844.dat'),5);self.assertEqual(files.count('58845.dat'),5)
    def test_mothership_side_crews_are_prone_on_actual_bar_sockets(self):
        data=read(OUT/'7691/input.json');parts={p['sourcePart']:p for p in data['parts']}
        for a in data['productionAssembly']['allocations']:
            if not a.get('backSocketRegistration'):continue
            slot=a['id'].split(':')[-1];c=a['backSocketRegistration']
            bp,br=frame(parts['7691:part:alien-body-'+slot]['row'])
            lp,lr=frame(parts['7691:part:alien-legs-'+slot]['row'])
            self.assertLess(math.dist(add(bp,mv(br,c['bodyLocalRearMouth'])),c['worldMouth']),1e-7)
            self.assertLess(math.dist(add(lp,mv(lr,[10,-46.5,3])),bp),1e-7)
            barp,barr=frame(parts[c['barSourcePart']]['row'])
            self.assertLess(math.dist(add(barp,mv(barr,c['barLocalEnd'])),add(bp,mv(br,c['bodyLocalInnerRing']))),1e-7)
            self.assertLess(mv(br,[0,0,1])[1],-.9) # Rear socket faces up; chest down.
            self.assertLess(abs(mv(br,[0,-1,0])[2]),1e-7) # Head points outward along disc.
    def test_fighter_leg_rotation_not_reclined_twice(self):
        parts=read(OUT/'7695/input.json')['parts']
        for p in parts:
            if p['file'] in ['3816c.dat','3817c.dat']:
                _,r=frame(p['row']);self.assertLess(math.dist(mv(r,[0,1,0]),[0,0,-1]),1e-8)
    def test_fighter_official_sticker_slots_present_with_exact_sheet_hash(self):
        parts=read(OUT/'7695/input.json')['parts'];decor=[p for p in parts if p.get('productionPrint',{}).get('part','').startswith('7695stk01-')]
        self.assertEqual({p['file'] for p in decor},{'43720.dat','43721.dat','2431.dat','44661.dat'})
        for p in decor:self.assertEqual(sha(p['productionPrint']['file']),p['productionPrint']['sha256'])

    def test_chrome_visor_glb_material_is_metallic_not_matte_plastic(self):
        from validate_m85_asset_pipeline import read_glb
        g=read_glb(OUT/'7301/canonical-components.glb')
        material=next(m for m in g['materials'] if 'ChromeBlue' in m['name'])
        pbr=material['pbrMetallicRoughness']
        # glTF2 omits the default metallicFactor=1. The explicit
        # roughness and canonical ChromeBlue name are checked independently.
        self.assertEqual(pbr.get('metallicFactor',1),1)
        self.assertLess(pbr['roughnessFactor'],.2)

    def test_ambiguous_welded_contacts_have_geometry_defined_normals(self):
        report=read(OUT/'7691/generation-report.json')
        contact_count=0
        for lod in ['Close','Combat','Strategic']:
            q=report['lods'][lod]
            self.assertIn('geometryDefinedContactFaces',q)
            self.assertGreaterEqual(q['invalidTessellatedFaceNormalsCorrected'],q['geometryDefinedContactFaces'])
            contact_count+=q['geometryDefinedContactFaces']
        self.assertGreater(contact_count,0)

    def test_exported_normal_regression_rejects_zero_and_opposed_corners(self):
        from unittest.mock import patch
        from validate_t084_production_batch import check_exported_normals
        g={'meshes':[{'name':'contact','primitives':[{'attributes':{'POSITION':0,'NORMAL':1},'indices':2}]}]}
        values=[[(0,0,0),(1,0,0),(0,1,0)],[(0,0,1)]*3,[(0,),(1,),(2,)]]
        with patch('validate_t084_production_batch.accessor',side_effect=lambda g,b,i:values[i]):
            check_exported_normals(g,b'')
            values[1]=[(0,0,0)]*3
            with self.assertRaises(AssertionError):check_exported_normals(g,b'')
            values[1]=[(0,0,-1)]*3
            with self.assertRaises(AssertionError):check_exported_normals(g,b'')

    def test_cruiser_fold_is_rigid_and_not_applied_twice(self):
        sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
        from configuration import apply
        from world_rows import frame
        folder=ROOT/'Artifacts/T084-Production-Batch/7311'
        before=(folder/'input.json').read_bytes();allocation=(folder/'production-assembly.json').read_bytes()
        try:
            apply();once=(folder/'input.json').read_bytes();apply()
            self.assertEqual(once,(folder/'input.json').read_bytes())
            spec=read(folder/'input.json')['productionAssembly']['configuration']
            self.assertAlmostEqual(math.dist(spec['upperHingeLdraw'],spec['footHingeBeforeLdraw']),math.dist(spec['upperHingeLdraw'],spec['footHingeAfterLdraw']),places=8)
            self.assertLess(spec['footHingeAfterLdraw'][1],spec['footHingeBeforeLdraw'][1])
        finally:
            (folder/'input.json').write_bytes(before);(folder/'production-assembly.json').write_bytes(allocation)

if __name__=='__main__':unittest.main()
