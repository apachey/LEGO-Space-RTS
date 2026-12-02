"""Actual unscaled accepted-unit triangles through canonical production axes.

Read-only GLB imports. This is an offline presentation-geometry fit check, never
gameplay collision authority or a fabricated accepted4950 mesh.
"""
import hashlib
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Modular-Engineering-2026-10-15'
STUD=.32


def unit_triangles(stable_id):
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    asset=json.loads((ROOT/'Content/Presentation/Assets'/(stable_id+'.asset.json')).read_text())
    file=ROOT/asset['runtimeGlb']
    assert hashlib.sha256(file.read_bytes()).hexdigest()==asset['glbSha256']
    bpy.ops.import_scene.gltf(filepath=str(file))
    bpy.context.view_layer.update()
    vertices=[];faces=[]
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        parents=[];p=obj
        while p:parents.append(p.name);p=p.parent
        if not any(n.startswith('LOD_Close') for n in parents):continue
        base=len(vertices);vertices.extend(obj.matrix_world@v.co/STUD for v in obj.data.vertices)
        obj.data.calc_loop_triangles()
        faces.extend(tuple(base+i for i in tri.vertices) for tri in obj.data.loop_triangles)
    assert vertices and faces
    actual=[(max(v[k] for v in vertices)-min(v[k] for v in vertices))*STUD for k in range(3)]
    bounds=asset['lodBounds']['Close'];godot_size=[bounds['max'][k]-bounds['min'][k] for k in range(3)]
    assert max(abs(a-b) for a,b in zip(actual,[godot_size[0],godot_size[2],godot_size[1]]))<.0001,('Unit transformed incorrectly',actual,godot_size)
    return vertices,faces,asset


def obstacles(folder,cat):
    rows=json.loads((folder/'assembly.json').read_text());out=[]
    ground={'FloorLowerBond','FloorCrossBond','SmoothOperatingSurface','GroundAccessRamp',
            'CommonBayBaseplate','CommonSettlementBaseplate','OffsetExitFloorExtension'}
    for i,p in enumerate(rows):
        if p['semantic'] in ground:continue
        raw=cat[p['mould']]['vertices']
        matrix=Matrix(p['basis']) if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']),'XYZ').to_matrix()
        vv=[matrix@(Vector((raw[k]/20,raw[k+2]/20,-raw[k+1]/20))-Vector(p['datum']))+Vector(p['position']) for k in range(0,len(raw),3)]
        low=[min(v[k] for v in vv) for k in range(3)];high=[max(v[k] for v in vv) for k in range(3)]
        out.append((i,p['semantic'],low,high,BVHTree.FromPolygons(vv,[(k,k+1,k+2) for k in range(0,len(vv),3)])))
    return out


def main():
    args=sys.argv[sys.argv.index('--')+1:];build=ART/(args[0] if args else 'BuildFinalR6')
    cat=json.loads((ART/'mould-catalog-v3.json').read_text())['moulds'];results=[]
    cases=[('building.rock_raiders.vehicle_service_bay','unit.rock_raiders.rapid_rider',[-12,-6,0,6,12],'PRODUCTION_AXIS'),
           ('building.rock_raiders.vehicle_service_bay','unit.rock_raiders.hover_scout',[-12,-6,0,6,12],'PRODUCTION_AXIS'),
           ('building.mar.settlement_station','unit.martians.worker_robot',[-18,-12,-6,0,6,12,18],'FRONT_REAR'),
           ('building.mar.settlement_station','unit.martians.worker_robot',[-18,-12,-6,0,6,12,18],'LEFT_RIGHT')]
    for sid,unit,distances,route in cases:
        folder=build/sid;c=json.loads((folder/'candidate.json').read_text());obs=obstacles(folder,cat)
        vv,faces,asset=unit_triangles(unit);axis=c['sockets']['Socket_ProductionExit'][0]
        poses=[]
        for distance in distances:
            centre=Vector((distance,0,1.4) if route=='LEFT_RIGHT' else (axis,distance,1.4))
            rotation=Matrix.Rotation(math.pi/2 if route=='LEFT_RIGHT' else 0,3,'Z')
            points=[rotation@v+centre for v in vv]
            low=[min(v[k] for v in points) for k in range(3)];high=[max(v[k] for v in points) for k in range(3)]
            tree=BVHTree.FromPolygons(points,faces);hits=[]
            for i,name,lo,hi,obstacle in obs:
                if any(min(high[k],hi[k])-max(low[k],lo[k])<.00001 for k in range(3)):continue
                crossing=tree.overlap(obstacle)
                if crossing:hits.append(dict(index=i,part=name,trianglePairs=len(crossing)))
            poses.append(dict(centreStuds=list(centre),yawDegrees=90 if route=='LEFT_RIGHT' else 0,structuralCrossings=hits))
        result=dict(building=sid,buildingGlbSha256=c['glbSha256'],unit=unit,
             acceptedUnitGlbSha256=asset['glbSha256'],nativeScalePreserved=True,
             canonicalProductionAxisWorld=axis*STUD,route=route,poses=poses,
             status='PASS' if all(not p['structuralCrossings'] for p in poses) else 'FAIL')
        results.append(result);print(unit,result['status'],flush=True)
    report=dict(status='PASS' if all(r['status']=='PASS' for r in results) else 'FAIL',
        cases=results,actualUnitPoses=sum(len(r['poses']) for r in results),
        scope='Actual accepted GLB triangles against all building obstacles. Floor/native ramp surfaces audited separately; no new gameplay collisions or4950 acceptance.',
        loaderDozer=dict(acceptedMesh=False,canonicalPlanWorld=[6,6],
            source4950SceneHeightWorld=3.8891500133566614,sourceSceneOnly=True))
    (ART/'accepted-unit-triangle-fit.json').write_text(json.dumps(report,indent=2)+'\n')
    if report['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
