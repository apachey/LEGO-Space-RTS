"""Independent batch geometry QA; completeness is separate from component import."""
from pathlib import Path
import hashlib
import json
import math
import struct
import itertools
from collections import defaultdict
import sys
from validate_t084_production_pilot import accessor,check_quality,check_source_facing,triangles
from validate_t084_hover_scout import local,bounds
from validate_m85_asset_pipeline import read_glb,triangle_count

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T084-Production-Batch'
sys.path.insert(0,str(ROOT/'tools/t084_production_batch'))
from prepare import authorized,read,sha,write

def oriented_match(source,exported,tolerance=1e-6):
    """Float32 export tolerance, preserving cyclic orientation and material.

    Rounded decimal set keys falsely reject vertices straddling a rounding
    boundary (observed7302 drift3.43e-7 world). Compare the actual coordinates.
    Reversed triangles or an omitted noncoincident shell cannot pass this test.
    """
    bins=defaultdict(list);step=.0001
    def cell(p):return tuple(math.floor(x/step) for x in p)
    for colour,pts in exported:
        for corner in range(3):bins[(colour,cell(pts[corner]))].append(pts[corner:]+pts[:corner])
    maximum=0
    for colour,pts in source:
        found=False;grid=cell(pts[0])
        for offset in itertools.product((-1,0,1),repeat=3):
            for candidate in bins.get((colour,tuple(a+b for a,b in zip(grid,offset))),[]):
                error=max(abs(pts[i][j]-candidate[i][j]) for i in range(3) for j in range(3))
                if error<=tolerance:maximum=max(maximum,error);found=True;break
            if found:break
        assert found,('Missing/reversed/changed canonical triangle',colour,pts)
    return maximum

def check_exported_normals(g,blob):
    """Every exported face must agree with its outward normals before import."""
    for mesh in g['meshes']:
        for surface in mesh['primitives']:
            vertices=accessor(g,blob,surface['attributes']['POSITION'])
            normals=accessor(g,blob,surface['attributes']['NORMAL'])
            indices=accessor(g,blob,surface['indices'])
            assert all(all(math.isfinite(v) for v in n) and abs(sum(v*v for v in n)-1)<.02 for n in normals),'Non-unit/zero exported normals'
            for offset in range(0,len(indices),3):
                ids=[int(x[0] if isinstance(x,tuple) else x) for x in indices[offset:offset+3]]
                a,b,c=[vertices[i] for i in ids]
                u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
                cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
                average=[sum(normals[j][i] for j in ids) for i in range(3)]
                assert sum(x*y for x,y in zip(cross,average))>=-1e-7,('Exported winding/normals disagree',mesh.get('name'),offset//3)

def validate_component(folder):
    source=read(folder/'input.json');assert authorized(source['key'])
    frozen=read(ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json')['manifests'][source['key']]
    assert source['includedSourceParts']==[p['source_part'] for p in frozen['included_source_parts']]
    assert source['excludedSourceParts']==[p['source_part'] for p in frozen['excluded_or_pending_source_parts']]
    assert source['globalProductionAuthorized'] is False and source['productionAccepted'] is False
    for p,h in source['inputHashes'].items():assert sha(p)==h,('Protected input changed',p)
    surfaces=read(folder/'surfaces.json');check_source_facing(surfaces)
    for p,e in surfaces['dependencies'].items():assert sha(p)==e['sha256']==source['expectedDependencies'][p]
    ids=[p['sourcePart'] for p in source['parts']]
    assert len(ids)==len(set(ids)) and [p['sourcePart'] for p in surfaces['parts']]==ids
    assembly=source.get('productionAssembly');assert assembly,'Full production allocation required'
    assert assembly['frozenSourceOwnershipChanged'] is False if 'frozenSourceOwnershipChanged' in assembly else True
    represented=[]
    for p in source['parts']:
        refs=p.get('sourceReferences');assert refs and len(refs)==len(set(refs))
        represented.extend(refs)
        assert p['file'] not in {'ls01.dat','stud.dat','4-4cyli.dat'},'Diagnostic primitive/control point as a unit component'
    assert len(represented)==len(set(represented)),'Duplicate source + replacement / double-spent production contribution'
    donor={p['sourcePart'] for p in assembly['donorOnly']}
    assert donor.isdisjoint(represented)
    assert set(represented)|donor <= set(source['includedSourceParts'])|set(source['excludedSourceParts'])
    if assembly['completeTarget']:
        assert not source['blockingGeometryGates']
        assert set(source['includedSourceParts']) <= set(represented)|donor,'Missing frozen body contributor in complete target'
        assert len(source['parts'])>=15,'Isolated components cannot qualify as complete units'
        operators=[a for a in assembly['allocations'] if 'operator' in a.get('kind','') or 'pilot' in a.get('kind','')]
        assert operators,'Required installed operator missing'
        for operator in operators:
            refs=set(operator['sourceReferences']);actual=[p for p in source['parts'] if refs.intersection(p['sourceReferences'])]
            if any(p['file'].startswith('3626') for p in actual):
                files=[p['file'] for p in actual]
                for file in ['973.dat','3815b.dat','3816c.dat','3817c.dat','3818.dat','3819.dat']:
                    assert sum(f==file or (file=='973.dat' and f=='973pal.dat') for f in files)==1,('Incomplete/duplicated human operator',source['key'],file)
                assert files.count('3820.dat')==2 and sum(f.startswith('3626') for f in files)==1
            elif any(p['file']=='30530.dat' for p in actual):
                assert sum(p['file']=='30375.dat' for p in actual)==1
                assert sum(p['file'].startswith('30529') for p in actual)==1
                assert sum(p['file']=='30530.dat' for p in actual)==1
                assert sum(p['file']=='30377.dat' for p in actual)==(3 if source['key'].startswith('7302:') else 2)
            elif any(p['file']=='58844.dat' for p in actual):
                assert sum(p['file']=='58844.dat' for p in actual)==1 and sum(p['file']=='58845.dat' for p in actual)==1
        if source['key'].startswith('1195:'):assert len(operators)==1 and len(donor)==18
        if source['key'].startswith('4940:'):assert {'30298.dat','30299.dat','72040.dat'}<=set(p['file'] for p in source['parts'])
        for p in surfaces['parts']:
            if p.get('productionPrint'):assert p.get('productionPrintTrace',{}).get('paintedTriangles',0)>0,'Missing required decoration'
            if p.get('coMoldReference'):assert p.get('productionCoMoldTrace',{}).get('referenceSha256')==p['coMoldReference']['sha256'],'Blank co-mold shell'
    for p in source['parts']:
        nums=list(map(float,p['row'].split()[2:14]));assert all(math.isfinite(x) for x in nums)
        r=[nums[3:6],nums[6:9],nums[9:12]]
        for i in range(3):
            for j in range(3):assert abs(sum(r[k][i]*r[k][j] for k in range(3))-(i==j))<1e-4,'Invalid inherited/repeated transform'
    source['productionAssembly']['qaAccounting']='Production allocations and frozen source coverage separate'
    g=read_glb(folder/'canonical-components.glb');raw=(folder/'canonical-components.glb').read_bytes();size=struct.unpack_from('<I',raw,12)[0];blob=raw[28+size:]
    check_exported_normals(g,blob)
    report=read(folder/'generation-report.json')
    assert report['generatorSha256']==sha(ROOT/'tools/blender/generate_t084_batch.py'),'Generator changed since component build'
    for f in ['input.json','surfaces.json','canonical-components.glb']:assert sha(folder/f)==report[f+'Sha256']
    names={n['name']:i for i,n in enumerate(g['nodes'])};assert len(names)==len(g['nodes'])
    assert len(g['meshes'])==3 and len([n for n in g['nodes'] if 'mesh' in n])==3
    for n in g['nodes']:
        mat=local(n);a,b,c=[mat[i][:3] for i in range(3)]
        det=a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
        assert abs(det-1)<1e-5,'Negative/singular or repeated scaling'
        if 'mesh' in n:assert n['extras']['source_parts']==ids,'Duplicate source+replacement ledger'
    root=g['nodes'][names[report['root']]]
    assert root.get('translation',[0,0,0])==[0,0,0] and root.get('scale',[1,1,1])==[1,1,1]
    assert root['extras']['world_units_per_stud']==.32
    counts={};lod_bounds={}
    for lod in ['Close','Combat','Strategic']:
        i=names['LOD_'+lod];rows=triangles(g,blob,i);check_quality(rows,preserve_opposed_contact_faces=True)
        counts[lod]=triangle_count(g,i)
        assert counts[lod]==report['lods'][lod]['triangles'],('GLB triangle count differs from authored mesh',lod,counts[lod],report['lods'][lod]['triangles'])
        assert report['lods'][lod]['maximumSurfaceErrorWorld']<=.008
        lod_bounds[lod]=bounds(g,i)
    assert counts['Close']>counts['Combat']>counts['Strategic']>0
    # Independent source-to-GLB triangle conservation retains orientation;
    # unordered vertex matching would hide a reversed mirrored shell.
    def signature(col,pts):
        v=[tuple(round(x,4) for x in p) for p in pts]
        return col,min(tuple(v[k:]+v[:k]) for k in range(3))
    origin=report['originLdraw'];expected=[]
    for p in surfaces['parts']:
        for s in p['surfaces']:
            col=s['colour'].strip().replace('_','')
            for j in range(0,len(s['vertices']),9):
                v=[s['vertices'][i:i+3] for i in range(j,j+9,3)]
                pts=[[-(a[0]-origin[0])*.016,-(a[1]-origin[1])*.016,(a[2]-origin[2])*.016] for a in v]
                u=[pts[1][i]-pts[0][i] for i in range(3)];w=[pts[2][i]-pts[0][i] for i in range(3)]
                # Conservation covers renderable surfaces, not a requirement
                # to retain source numerical slivers forbidden by check_quality.
                if sum(x*x for x in [u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]])<=1e-20:continue
                expected.append((col,pts))
    got=[(m.split('_LEGO_',1)[1],p) for m,p in triangles(g,blob,names['LOD_Close'])]
    float_error=max(oriented_match(expected,got),oriented_match(got,expected))
    for m in g['materials']:
        rgba=m['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1]);assert all(math.isfinite(x) and 0<=x<=1 for x in rgba)
        assert 'TeamTile' not in m['name']
    return {'status':'PASS','lodTriangles':counts,'lodBounds':lod_bounds,'closeCanonicalTriangles':len(expected),'maximumFloat32DriftWorld':float_error,
        'authoredLodProductionContract':'PASS' if counts['Close']>counts['Combat']>counts['Strategic'] else 'FAIL',
        'sourceCoverage':'PASS','reflectedWinding':'PASS','finiteUnitNormals':'PASS','duplicateGeometry':'PASS',
        'scale':.32,'completeness':'FAIL' if source['blockingGeometryGates'] else 'PASS',
        'unitForwardSeatingFootprintAppearance':'BLOCKED_NOT_CERTIFIED' if source['blockingGeometryGates'] else 'PENDING_RUNTIME_QA'}

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--sets');args=ap.parse_args()
    r=read(OUT/'batch-report.json')
    for e in r['entries']:
        if args.sets and e['set'] not in args.sets.split(','):continue
        folder=OUT/e['set']
        if e.get('blockingGeometryGates') and not read(folder/'input.json').get('productionAssembly',{}).get('completeTarget'):
            e['componentQa']={'status':'NOT_RUN_INCOMPLETE_TARGET','reason':'Incomplete donor geometry is not production QA evidence'}
            e['productionQa']='FAIL';e['godotImport']='NOT_RUN_INCOMPLETE_TARGET';e['status']='ISOLATED_PRODUCTION_INCOMPLETE'
            write(folder/'component-qa.json',e['componentQa']);print(e['set'],'ISOLATED_INCOMPLETE_TARGET');continue
        if e.get('glbBuild')!='PASS':e['componentQa']={'status':'NOT_RUN_BUILD_FAILED'};continue
        try:e['componentQa']=validate_component(folder)
        except (AssertionError,ValueError,KeyError) as error:e['componentQa']={'status':'FAIL','reason':str(error)}
        print(e['set'],e['componentQa']['status'])
        e['blockingGeometryGates']=[x for x in e['blockingGeometryGates'] if x['gate'] not in {'CANONICAL_COMPONENT_QA_FAILED','AUTHORED_LOD_CONTRACT_REQUIRED'}]
        if e['componentQa']['status']!='PASS':
            e['blockingGeometryGates'].append({'gate':'CANONICAL_COMPONENT_QA_FAILED','reason':e['componentQa'].get('reason','Component QA did not run')})
        elif e['componentQa']['authoredLodProductionContract']!='PASS':
            e['blockingGeometryGates'].append({'gate':'AUTHORED_LOD_CONTRACT_REQUIRED','reason':'The required three strictly decreasing authored LOD counts are not met.'})
        e['productionQa']='FAIL' if e['blockingGeometryGates'] or e['componentQa']['status']!='PASS' else 'PENDING_GODOT_QA'
        receipt_path=OUT/'godot-complete-import-receipt.json'
        if e['productionQa']=='PENDING_GODOT_QA' and receipt_path.exists():
            receipt=read(receipt_path);log=ROOT/receipt['log']
            if receipt.get('status')=='PASS' and sha(log)==receipt['logSha256'] and receipt['imports'].get(e['key'])==sha(folder/'canonical-components.glb'):
                assert 'T084 BATCH SMOKE: PASS' in log.read_text()
                e['productionQa']='PASS';e['godotImport']='PASS'
        e['status']='ISOLATED_PRODUCTION_INCOMPLETE' if e['productionQa']=='FAIL' else 'COMPLETE_CANDIDATE_AWAITING_DIRECTOR' if e['productionQa']=='PASS' else 'PENDING_GODOT_QA'
        write(folder/'component-qa.json',e['componentQa'])
    r['summary']={'scopedManifests':len(r['entries']),
        'canonicalComponentGlbsBuilt':sum(e.get('glbBuild')=='PASS' for e in r['entries']),
        'deterministicRebuildPass':sum(e.get('deterministicRebuild')=='PASS' for e in r['entries']),
        'godotImportPass':sum(e.get('godotImport')=='PASS' for e in r['entries']),
        'componentQaPass':sum(e.get('componentQa',{}).get('status')=='PASS' for e in r['entries']),
        'completeProductionAssets':sum(not e['blockingGeometryGates'] for e in r['entries']),
        'productionQaPass':sum(e.get('productionQa')=='PASS' for e in r['entries']),
        'failedOrIncompleteIsolated':sum(e.get('status')=='ISOLATED_PRODUCTION_INCOMPLETE' for e in r['entries']),
        'readyForHumanAcceptance':sum(e.get('productionQa')=='PASS' and (not r.get('secondReviewSets') or e['set'] in r['secondReviewSets']) for e in r['entries']),
        'directorAcceptedLocked':len(r.get('acceptedLockedSets',[])),
        'blocked20Started':0,'acceptanceCriteriaRelaxed':False}
    write(OUT/'batch-report.json',r)
    # A targeted pass gates only its explicit scope. The full report retains
    # external/incomplete failures, and unscoped QA still fails on them.
    scoped=[e for e in r['entries'] if not args.sets or e['set'] in args.sets.split(',')]
    assert scoped and (not args.sets or set(args.sets.split(','))<={e['set'] for e in r['entries']}),'Unknown/empty verification scope'
    if any(e.get('productionQa')!='PASS' for e in scoped):raise SystemExit(2)
if __name__=='__main__':main()
