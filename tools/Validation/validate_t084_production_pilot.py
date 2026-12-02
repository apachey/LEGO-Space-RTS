"""Independent physical/coverage checks for the scoped4910 production pilot."""
import collections
import hashlib
import json
import math
import itertools
import struct
from pathlib import Path
from validate_m85_asset_pipeline import read_glb,descendants
from validate_t084_hover_scout import RECORD,ROOT,local,mul,validate

OUT=ROOT/'Artifacts/T084-Production-Pilot/4910'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def accessor(g,blob,index):
    a=g['accessors'][index];v=g['bufferViews'][a['bufferView']]
    formats={5121:'B',5123:'H',5125:'I',5126:'f'}
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    fmt='<'+formats[a['componentType']]*size;n=struct.calcsize(fmt)
    off=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',n)
    return [struct.unpack_from(fmt,blob,off+i*stride) for i in range(a['count'])]

def triangles(g,blob,root):
    rows=[]
    def visit(i,parent):
        node=g['nodes'][i];matrix=mul(parent,local(node))
        if 'mesh' in node:
            for p in g['meshes'][node['mesh']]['primitives']:
                positions=accessor(g,blob,p['attributes']['POSITION']);normals=accessor(g,blob,p['attributes']['NORMAL'])
                assert len(positions)==len(normals)
                assert all(math.isfinite(v) for a in positions+normals for v in a)
                assert all(.98<sum(v*v for v in a)<1.02 for a in normals)
                ind=[v[0] for v in accessor(g,blob,p['indices'])]
                assert len(ind)%3==0 and min(ind)>=0 and max(ind)<len(positions)
                points=[[sum(matrix[r][c]*(*a,1)[c] for c in range(4)) for r in range(3)] for a in positions]
                material=g['materials'][p['material']]['name']
                for k in range(0,len(ind),3):rows.append((material,[points[j] for j in ind[k:k+3]]))
        for c in node.get('children',[]):visit(c,matrix)
    visit(root,[[int(i==j) for j in range(4)] for i in range(4)])
    return rows

def key(material,points):return material,tuple(sorted(tuple(round(x,4) for x in p) for p in points))
def check_quality(rows,preserve_opposed_contact_faces=False):
    keys=[]
    for material,(a,b,c) in rows:
        u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
        cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        assert sum(x*x for x in cross)>1e-20,'Degenerate exported triangle'
        # Exact exported coincidence, not near coplanar legitimate ink layers.
        corners=[tuple(round(x,8) for x in p) for p in (a,b,c)]
        keys.append((material,min(tuple(corners[k:]+corners[:k]) for k in range(3)) if preserve_opposed_contact_faces else tuple(sorted(corners))))
    assert len(keys)==len(set(keys)),'Exact duplicate surface triangle'

def check_source_facing(surfaces):
    for p in surfaces['parts']:
        for sf in p['surfaces']:
            v,n=sf['vertices'],sf['normals']
            for j in range(0,len(v),9):
                a,b,c=[v[k:k+3] for k in range(j,j+9,3)]
                u=[b[i]-a[i] for i in range(3)];w=[c[i]-a[i] for i in range(3)]
                cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
                assert sum(cross[i]*sum(n[k+i] for k in range(j,j+9,3)) for i in range(3))>=-1e-8,('Reflected source winding lost',p['sourcePart'])

def check_scoped_input(inp,surfaces):
    assert inp['key']=='4910:unit.rock_raiders.hover_scout' and inp['geometryWorkAuthorized'] is True
    assert inp['globalProductionAuthorized'] is False and inp['productionAccepted'] is False
    assert {p['sourcePart'] for p in surfaces['parts']}=={f'4910:part:{i}' for i in range(29)}
    assert len(surfaces['parts'])==29 and len(inp['excludedSourceParts'])==19
    assert surfaces['parts'][0]['file']=='973paj.dat','Wrong Jet torso print'
    assert surfaces['parts'][8]['file']=='3626b.dat' and surfaces['parts'][8]['canonicalIdentity']=='3626bpr0104'
    assert surfaces['parts'][10]['file']=='2447b.dat'
    adaptation=inp['directorPresentationAdaptation']
    assert adaptation['suppressedSourceParts']==['4910:part:28'] and not adaptation['teamMarkerIncluded']
    assert adaptation['sourceAndReconciliationUnchanged']
    assert all(p['runtimeVisible']==(p['sourcePart']!='4910:part:28') for p in inp['parts'])
    for p,q in zip(inp['parts'],surfaces['parts']):
        assert p['sourcePart']==q['sourcePart'] and p['row']==q['row'],'Loader used a different pose'
    def frame(i):
        n=list(map(float,inp['parts'][i]['row'].split()[2:14]));return n[:3],[n[3+j*3:6+j*3] for j in range(3)]
    def vec(r,v):return [sum(r[i][j]*v[j] for j in range(3)) for i in range(3)]
    def point(f,v):t,r=f;return [t[i]+x for i,x in enumerate(vec(r,v))]
    def close(a,b,reason,tol=1e-5):assert max(abs(x-y) for x,y in zip(a,b))<tol,reason
    def axis(f,j):return [f[1][i][j] for i in range(3)]
    hips=frame(5);torso=frame(0);head=frame(8)
    close(head[0],[hips[0][0],hips[0][1]-56,hips[0][2]],'Head not seated on torso')
    for i in (0,5,8,9):close(sum(frame(i)[1],[]),[1,0,0,0,1,0,0,0,1],'Pilot must face vehicle forward')
    close(torso[0],[hips[0][0],hips[0][1]-32,hips[0][2]],'Torso hip registration')
    # Rounded hip underside tangent to the physical rear slope y+z+22=0.
    assert abs(hips[0][1]+12+hips[0][2]+22+8.75*math.sqrt(2))<1e-5,'Floating/intersecting seated hips'
    for i in (6,7):
        f=frame(i);close(f[0],[hips[0][0],hips[0][1]+12,hips[0][2]],'Leg hinge misregistered; source half-LDU offset is invalid')
        close(sum(f[1],[]),[1,0,0,0,0,1,0,-1,0],'Leg must be seated at canonical hinge')
    for arm,hand,base,lever,sign in [(1,3,18,19,-1),(2,4,16,17,1)]:
        af,hf,bf,lf=map(frame,(arm,hand,base,lever))
        close(af[0],[60+sign*15.552,hips[0][1]-23,hips[0][2]],'Wrong shoulder factory origin')
        close(hf[0],point(af,[sign*5,18.9,-9.9]),'Hand floating above sleeve')
        close(axis(hf,2),vec(af[1],[0,-math.sqrt(.5),math.sqrt(.5)]),'Wrist post must enter cuff axis')
        close(bf[0],[60+sign*18,-62,-30],'Control must remain seated on console')
        close(lf[0],bf[0],'Lever not seated on base axle')
        close(axis(lf,0),axis(bf,0),'Lever/base hinge axes differ')
        grip=point(hf,[0,-.8229,-9.8948]);ball=point(lf,[0,-34,0])
        close(grip,ball,'Hand must hold control end ball')
        close(axis(bf,1),[-sign,0,0],'Control mounting stud detached')
        grip_axis=vec(hf[1],[0,.96814764,.25038]);rod=axis(lf,1)
        assert abs(sum(x*y for x,y in zip(grip_axis,rod)))>.99999,'Hand grip and control rod axes differ'
    for i in range(29):
        t,r=frame(i)
        assert all(math.isfinite(x) for x in t+sum(r,[]))
        for j in range(3):
            assert abs(sum(r[k][j]**2 for k in range(3))-1)<1e-4,'Part rescaled'
    baseline=OUT/'winding-fix/before/input.json'
    if baseline.exists():
        frozen=json.loads(baseline.read_text())
        assert [p['row'] for p in inp['parts']]==[p['row'] for p in frozen['parts']],'Root-cause fix must not alter pose'
    check_source_facing(surfaces)
    for p,h in inp['inputHashes'].items():assert sha(p)==h,('Protected input changed',p)
    for p,d in surfaces['dependencies'].items():
        assert p in inp['expectedDependencies'] and sha(p)==inp['expectedDependencies'][p]==d['sha256']
    readiness=json.loads((OUT/'before/manifest-readiness.json').read_text())['manifests'][inp['key']]
    assert readiness['reconciliation_stage']=='RECONCILIATION_COMPLETE' and readiness['ready_for_production_geometry_work']
    review=json.loads((OUT/'before/reviewed-production-manifest-candidates.json').read_text())
    current=json.loads((ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json').read_text())
    assert review==current,'Pilot must not rewrite any reconciliation or blocked manifest'

def run():
    inp=json.loads((OUT/'input.json').read_text());s=json.loads((OUT/'surfaces.json').read_text());check_scoped_input(inp,s)
    record=json.loads(RECORD.read_text());g=read_glb(ROOT/record['runtimeGlb']);counts=validate(record,g)
    data=(ROOT/record['runtimeGlb']).read_bytes();length=struct.unpack_from('<I',data,12)[0]
    bin_length,bin_type=struct.unpack_from('<II',data,20+length);assert bin_type==0x004e4942
    blob=data[28+length:28+length+bin_length]
    assert not any('TeamTile' in m['name'] for m in g['materials']),'Removed floating marker reappeared'
    assert not any('Scanner_' in n['name'] for n in g['nodes']),'Removed binocular mesh reappeared'
    nodes={n['name']:i for i,n in enumerate(g['nodes'])};qualities={}
    for lod in ['Close','Combat','Strategic']:
        rows=triangles(g,blob,nodes['LOD_'+lod]);check_quality(rows);qualities[lod]=len(rows)
    # All raw canonical triangles must still exist in the Close asset. This
    # independently rejects an accidentally missing part, print region or hole.
    expected=[]
    ground=max(v['vertices'][i+1] for p in s['parts'] for v in p['surfaces'] for i in range(0,len(v['vertices']),3))
    for p in s['parts']:
        if p['sourcePart']=='4910:part:28':continue # Explicit director removal only; other28 are fully conserved.
        for surface in p['surfaces']:
            name=surface['colour'].strip().replace('_','');alpha=surface['linearRGBA'][3]
            role='Glass' if alpha<1 else 'Body' if name in ('Blue','DarkTurquoise') else 'Accent' if name in ('Yellow','TeamTile') else 'Neutral'
            material=role+'_LEGO_'+name
            for i in range(0,len(surface['vertices']),9):
                points=[[(60-surface['vertices'][j])*.016,(ground-surface['vertices'][j+1])*.016,surface['vertices'][j+2]*.016] for j in range(i,i+9,3)]
                expected.append((material,points))
    actual=triangles(g,blob,nodes['LOD_Close']);buckets=collections.defaultdict(list)
    for i,(m,p) in enumerate(actual):buckets[key(m,p)].append(i)
    used=set();float_error=0
    for material,points in expected:
        candidates=[i for i in buckets[key(material,points)] if i not in used]
        if not candidates:
            # Float32 export can cross a decimal bucket boundary. Require actual
            # point equality within1e-6world, not equality of rounded keys.
            centre=[sum(p[k] for p in points)/3 for k in range(3)]
            candidates=[i for i,(m,q) in enumerate(actual) if i not in used and m==material and
                        max(abs(sum(p[k] for p in q)/3-centre[k]) for k in range(3))<.000001]
        best=None
        for i in candidates:
            error=min(max(max(abs(a[k]-b[k]) for k in range(3)) for a,b in zip(points,perm)) for perm in (actual[i][1],actual[i][1][1:]+actual[i][1][:1],actual[i][1][2:]+actual[i][1][:2]))
            if best is None or error<best[0]:best=(error,i)
        assert best is not None and best[0]<.000001,('Canonical surface disappeared, moved or winding reversed',material,points)
        float_error=max(float_error,best[0]);used.add(best[1])
    assert all(m!='Accent_LEGO_Yellow' for i,(m,_) in enumerate(actual) if i not in used),'Buried gold wrist surface reappeared'
    assert record['studWorldUnits']==.32 and record['footprintClass']=='Small'
    assert record['productionGeometryAuthorization']['scope']==inp['key']
    assert record['review']['gameDirectorAcceptance'] in ('PENDING_VISUAL_REVIEW','DIRECTOR_VISUAL_ACCEPTED')
    r=json.loads((OUT/'build/generation-report.json').read_text())
    assert r['generator_sha256']==sha(ROOT/record['generator'])
    assert r['input_sha256']==sha(OUT/'input.json') and r['surfaces_sha256']==sha(OUT/'surfaces.json')
    assert r['displayed_source_parts']==28 and r['director_suppressed_source_parts']==['4910:part:28'] and not r['team_marker_included']
    assert r['lods']['Close']['maximum_vertex_surface_error_world']==0
    assert max(v['maximum_vertex_surface_error_world'] for v in r['lods'].values())<=.008
    result={'status':'PASS','scope':inp['key'],'source_components':29,'displayed_source_components':28,'suppressed_by_director':['4910:part:28'],'marker_present':False,'neutral_joint_registration':'PASS','reflected_winding':'PASS','full_canonical_wrist_posts_preserved':True,'excluded_station_components':19,'canonical_triangles_preserved_close':len(expected),'maximum_float_export_drift_world':float_error,'lod_triangles':qualities,'degenerate_triangles':0,'exact_duplicate_triangles':0,'missing_surfaces':0,'root_scale':1,'stud_world_units':.32,'footprint':'Small unchanged','global_production_authorized':False,'visual_acceptance':record['review']['gameDirectorAcceptance']}
    (OUT/'asset-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result)

if __name__=='__main__':run()
