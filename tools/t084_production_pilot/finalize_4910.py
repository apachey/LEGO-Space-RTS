"""Install one validated pilot candidate, never authorize other manifests."""
from pathlib import Path
import json
import hashlib
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Validation'))
from validate_m85_asset_pipeline import read_glb,triangle_count,descendants
from validate_t084_hover_scout import bounds

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T084-Production-Pilot/4910'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    inp=json.loads((OUT/'input.json').read_text())
    for p,h in inp['inputHashes'].items():assert sha(p)==h,('protected input changed',p)
    glb=OUT/'build/hover_scout.glb';blend=OUT/'build/hover_scout.blend';report=json.loads((OUT/'build/generation-report.json').read_text())
    assert report['source_parts']==29 and report['excluded_station_parts']==19
    assert report['generator_sha256']==sha(ROOT/'tools/blender/generate_t084_hover_scout_pilot.py'), 'stale generation must not install'
    assert report['input_sha256']==sha(OUT/'input.json') and report['surfaces_sha256']==sha(OUT/'surfaces.json')
    g=read_glb(glb);names={n['name']:i for i,n in enumerate(g['nodes'])}
    record=json.loads((OUT/'before/unit.rock_raiders.hover_scout.asset.json').read_text())
    record['generator']='tools/blender/generate_t084_hover_scout_pilot.py'
    record['productionGeometryAuthorization']={'scope':'4910:unit.rock_raiders.hover_scout','authorized':True,'date':'2026-10-05','pilotVisualAcceptance':'PENDING','remaining13':'WAIT_FOR_PILOT_ACCEPTANCE','blockedManifestsAuthorized':False}
    record['sourceTarget']='Official4910 vehicle; director2026-10-05 neutral driving presentation adaptation'
    record['directorPresentationAdaptation']=inp['directorPresentationAdaptation']
    record['retiredPivots']={'reason':'Director removed held binoculars; reserved stable names carry no geometry or motion','logicalNames':['Pivot_ScannerYaw','Pivot_ToolPitch']}
    record['crewScaleReference']='Existing1.45world-unit Crew proxy; unchanged. Canonical LEGO model retains accepted.32world/stud; no import rescale.'
    record['texturePlan']='Pinned973paj vector colour regions; Jet face project-authored flat vector ink from catalog photograph and official figure inset. No source photo baked into runtime.'
    record['provenance']='Pinned official LDraw2026-08 geometry underCC BY4.0 with full dependency/author attribution; existing preserved30038 LDD shape underCCAL2.0; project-authored Jet face ink with director-authorized neutral seated pose; no team marker or held binoculars.'
    record['unknowns']=['30038 has no pinned official root; the exact preserved LDD shape is retained and technically checked; final appearance requires director acceptance.','Jet face vector artwork reproduces the evidenced print role; authenticated LDraw print is absent and exact ink artwork is pending visual acceptance.','Final animation/damage/wreck and mixed battle performance remain laterT087/T086 gates.']
    record['visualBoundsWorldUnits']={'maximumWidth':1.98,'maximumHeight':2.0,'maximumLength':2.38}
    record['lodBounds']={}
    # New budgets reflect the authenticated parts (including printed surfaces),
    # replacing the earlier approximate-box model. Surface ceiling is unchanged.
    ceilings={'Close':24000,'Combat':22000,'Strategic':19000}
    for lod in record['lods']:
        n=lod['name'];idx=names['LOD_'+n];ns=descendants(g,idx);t=triangle_count(g,idx)
        assert t<ceilings[n],('canonical geometry exceeds assigned pilot budget',n,t)
        meshes=[x for x in ns if 'mesh' in x];surfaces=sum(len(g['meshes'][x['mesh']]['primitives']) for x in meshes)
        assert len(meshes)<=16 and surfaces<=16
        lod.update({'minimumTriangles':t,'maximumTriangles':ceilings[n],'triangles':t,'meshes':len(meshes),'surfaces':surfaces})
        record['lodBounds'][n]=bounds(g,idx)
    record['materialBindings']={m['name']:{'role':m['name'].split('_')[0],'teamOnly':'TeamTile' in m['name'],'sourceColorLinear':m['pbrMetallicRoughness']['baseColorFactor']} for m in g['materials']}
    record['materialRoles']=sorted({x['role'] for x in record['materialBindings'].values()})
    record['glbSha256']=sha(glb)
    record['geometryEvidence']={'manifest':str(OUT/'before/reviewed-production-manifest-candidates.json'),'manifestSha256':sha(OUT/'before/reviewed-production-manifest-candidates.json'),
                               'input':str(OUT/'input.json'),'surfacesSha256':sha(OUT/'surfaces.json'),'attribution':'ArtSource/M85/unit.rock_raiders.hover_scout/LDRAW_ATTRIBUTION.md','sourceParts':29,'displayedSourceParts':28,'suppressedSourceParts':['4910:part:28'],'excludedStationParts':19,'rootScale':1,'worldUnitsPerLdu':.016,'sourceForward':'-Z','sourceUp':'-Y','productionAccepted':False}
    record['requiredStates']=['neutral-rest','low-hover','brief-vehicle-signal']
    record['geometryEvidence']['affineBake']='Reflected loader nodes bake determinant parity into winding, inverse-transpose normals; all28 displayed canonical parts conserved, full wrist posts retained'
    record['geometryEvidence']['limbNodes']={'ArmRight':'4910:part:1','ArmLeft':'4910:part:2','HandRight':'4910:part:3','HandLeft':'4910:part:4','LegRight':'4910:part:6','LegLeft':'4910:part:7'}
    record['review']['gameDirectorAcceptance']='PENDING_VISUAL_REVIEW'
    target=ROOT/record['runtimeGlb'];shutil.copy2(glb,target)
    shutil.copy2(blend,ROOT/record['sourceBlend'])
    (ROOT/'Content/Presentation/Assets/unit.rock_raiders.hover_scout.asset.json').write_text(json.dumps(record,indent=2)+'\n')
    surfaces=json.loads((OUT/'surfaces.json').read_text())
    lines=['# Hover Scout4910 pilot geometry attribution','','Candidate awaiting director acceptance. Only4910 is built; original LXF and reconciliation are preserved.','',
           'Official LDraw2026-08 archive SHA256: `d2a695868ed2b3957c45b022a6451908edab22cc043179dd61d18dd382b35e11`.','Source: https://library.ldraw.org/library/updates/complete.zip . CC BY4.0: https://creativecommons.org/licenses/by/4.0/ .',
           'Geometry is transformed, tessellated by the existing official Three.js LDrawLoader0.186.1 and assembled in Blender4.4.0. Lower LODs remove coplanar tessellation and apply a bounded20% support reduction. Root scale and material regions remain authored.',
           '30038 is the preserved Studio UnOfficial LDD shape, not an official LDraw root. Its CCAL2.0 header and exact hash are retained. Degenerate/exact duplicate triangles are removed; no unrelated helmet replacement.',
           '973paj is the evidenced Jet torso (the old973p8g safety-stripe torso is not used). Jet face is project-authored vector ink from the official figure inset and catalog photo, not a photo texture or an official pattern authority.',
           'BrickLink reference: https://img.bricklink.com/ItemImage/PN/3/3626pb0106.png ; SHA256 `'+inp['printReference']['sha256']+'`.','', '| Dependency | Author / license | Exact SHA256 |','|---|---|---|']
    for p,d in sorted(surfaces['dependencies'].items()):
        lines0=Path(p).read_text(errors='replace').splitlines()
        attribution='; '.join(x.removeprefix('0 ') for x in lines0 if x.startswith(('0 Author:','0 !LICENSE')))
        name=p.split('/ldraw/')[-1]
        lines.append('| '+name+' | '+attribution.replace('|','/')+' | '+d['sha256']+' |')
    (ROOT/'ArtSource/M85/unit.rock_raiders.hover_scout/LDRAW_ATTRIBUTION.md').write_text('\n'.join(lines)+'\n')
    print('PASS: installed4910 only; scoped authorization, authenticated meshes/colours, no acceptance')
    print([(l['name'],l['triangles'],l['surfaces']) for l in record['lods']])

if __name__=='__main__':main()
