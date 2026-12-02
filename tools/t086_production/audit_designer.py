"""Read-only native-part contact/bounds and accepted-Worker fit for this batch."""
import json
import math
import sys
from pathlib import Path
from mathutils import Matrix,Euler,Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Designer-Continuation-2026-10-16'
sys.path.insert(0,str(ROOT/'tools/t086_geometry_audit'))
sys.path.insert(0,str(Path(__file__).parent))
from contacts import scan
from fit_modular_units import unit_triangles,obstacles
from stud_grid import inspect as stud_grid


def rotation(p):
    return Matrix(p['basis']) if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']),'XYZ').to_matrix()


def classify_contacts(report,rows,cat):
    """Keep raw BVH evidence; undo common panel tilt before depth diagnosis.

    AABB depth in global Z is not clutch depth for an inclined panel. Native
    hinges/axles are classified only with their actual axis/pivot registration.
    This remains a surface diagnostic, not a tolerance/manufacturing certificate.
    """
    vertices={};transforms=[rotation(p) for p in rows];bounds_cache={}
    def bounds(index,frame):
        key=(index,tuple(round(v,7) for row in frame for v in row))
        if key not in bounds_cache:
            p=rows[index];name=p['mould']
            if name not in vertices:
                v=cat[name]['vertices'];vertices[name]=[Vector((v[k]/20,v[k+2]/20,-v[k+1]/20)) for k in range(0,len(v),3)]
            points=[frame@(transforms[index]@(v-Vector(p['datum']))+Vector(p['position'])) for v in vertices[name]]
            bounds_cache[key]=([min(v[k] for v in points) for k in range(3)],[max(v[k] for v in points) for k in range(3)])
        return bounds_cache[key]
    report['rawDeepAabbContacts']=[p.copy() for p in report['pairs'] if min(p['overlapStuds'])>.25]
    report['nativeInterfaceContacts']=[];report['rotatedClutchContacts']=[];report['deepContacts']=[]
    for hit in report['rawDeepAabbContacts']:
        i,j=hit['a'],hit['b'];a,b=rows[i],rows[j];ma,mb=a['mould'],b['mould']
        frame=transforms[i].transposed();la,ha=bounds(i,frame);lb,hb=bounds(j,frame)
        depth=[min(ha[k],hb[k])-max(la[k],lb[k]) for k in range(3)]
        hit['partLocalFrameOverlapStuds']=depth
        if min(depth)<=.25001:
            hit['classification']='NORMAL_NATIVE_CLUTCH_IN_COMMON_RIGID_FRAME';report['rotatedClutchContacts'].append(hit);continue
        proof=None
        if {ma,mb}=={'3937','3938'}:
            pa=Vector(a['position'])+transforms[i]@Vector((0,0,-.5))
            pb=Vector(b['position'])+transforms[j]@Vector((0,0,-.5))
            error=(pa-pb).length;alignment=abs((transforms[i]@Vector((1,0,0))).dot(transforms[j]@Vector((1,0,0))))
            if error<.0001 and alignment>.99999:proof=dict(interface='3937/3938 factory hinge',pivotErrorStuds=error,axisAlignment=alignment)
        if {ma,mb}=={'3403','3404'} and (Vector(a['position'])-Vector(b['position'])).length<.0001:
            if max(abs(v) for row in transforms[i]-transforms[j] for v in row)<.0001:
                proof=dict(interface='3403/3404 factory same-origin bearing',source='Retained4990 source assembly, identical origin/basis')
        if '32062' in (ma,mb) and (ma in ('6143','3960') or mb in ('6143','3960')):
            axle,receiver=(i,j) if ma=='32062' else (j,i)
            delta=Vector(rows[axle]['position'])-Vector(rows[receiver]['position'])
            axis=transforms[axle]@Vector((1,0,0));receiver_axis=transforms[receiver]@Vector((0,0,1))
            radial=(delta-receiver_axis*delta.dot(receiver_axis)).length
            if radial<.0001 and abs(axis.dot(receiver_axis))>.99999:
                proof=dict(interface='Native2L axle / original7317 central collar or dish bore',radialErrorStuds=radial,
                    source='7317 p43-44 axle/collar/dish load path; short native axle adaptation')
        if proof:
            hit['classification']='REGISTERED_NATIVE_MECHANICAL_INTERFACE';hit['interfaceProof']=proof;report['nativeInterfaceContacts'].append(hit)
        else:report['deepContacts'].append(hit)
    report['contactMethod']='Raw BVH intersections retained. Deep-AABB screening repeated in a real part frame; exact-axis factory interfaces separately evidenced. No general intersection exemption.'


def main():
    args=sys.argv[sys.argv.index('--')+1:];build=ART/(args[0] if args else 'BuildV1')
    cat=json.loads((ART/'mould-catalog-v3.json').read_text())['moulds'];summary={}
    for folder in sorted(build.iterdir()):
        if not (folder/'assembly.json').exists():continue
        rows=json.loads((folder/'assembly.json').read_text());c=json.loads((folder/'candidate.json').read_text())
        report=scan(rows,cat);bounds=report['partBounds'];half=[len(c['footprintMask'][0])/.32,len(c['footprintMask'])/.32]
        report['belowGround']=[p for p in bounds if p['low'][2]<-.001]
        report['outsideFootprint']=[p for p in bounds if any(p['low'][k]<-half[k]-.001 or p['high'][k]>half[k]+.001 for k in (0,1))]
        signatures=[json.dumps({k:p.get(k) for k in ['mould','position','basis','rotation','datum']},sort_keys=True) for p in rows]
        report['duplicatedWholeParts']=len(signatures)-len(set(signatures));report['nonRigidParts']=[]
        for i,p in enumerate(rows):
            m=Matrix(p['basis']) if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']),'XYZ').to_matrix()
            if abs(abs(m.determinant())-1)>.0001 or any(abs(m.col[k].length-1)>.0001 for k in range(3)):report['nonRigidParts'].append(i)
        classify_contacts(report,rows,cat)
        report['ordinaryStudGrid']=stud_grid(rows)
        report['buildingGlbSha256']=c['glbSha256']
        (folder/'physical-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        summary[folder.name]=dict(parts=len(rows),buried=len(report['belowGround']),outside=len(report['outsideFootprint']),
            duplicates=report['duplicatedWholeParts'],nonRigid=len(report['nonRigidParts']),deepContacts=len(report['deepContacts']),
            registeredNativeInterfaces=len(report['nativeInterfaceContacts']),rotatedNormalClutches=len(report['rotatedClutchContacts']))
        print('PARTS',folder.name,summary[folder.name],flush=True)
    folder=build/'building.mar.settlement_station';c=json.loads((folder/'candidate.json').read_text());axis=c['sockets']['Socket_ProductionExit'][0]
    obs=obstacles(folder,cat);vv,faces,unit=unit_triangles('unit.martians.worker_robot');results=[]
    for side in [False,True]:
        rotation=Matrix.Rotation(math.pi/2 if side else 0,3,'Z')
        for distance in [-18,-12,-6,0,6,12,18]:
            centre=Vector((distance,0,1.4) if side else (axis,distance,1.4));points=[rotation@v+centre for v in vv]
            low=[min(v[k] for v in points) for k in range(3)];high=[max(v[k] for v in points) for k in range(3)]
            tree=BVHTree.FromPolygons(points,faces);hits=[]
            for i,name,lo,hi,bvh in obs:
                if any(min(high[k],hi[k])-max(low[k],lo[k])<.00001 for k in range(3)):continue
                pairs=tree.overlap(bvh)
                if pairs:hits.append(dict(part=i,semantic=name,trianglePairs=len(pairs)))
            results.append(dict(route='LEFT_RIGHT' if side else 'FRONT_REAR',centreStuds=list(centre),yawDegrees=90 if side else 0,crossings=hits))
    fit=dict(status='PASS' if all(not p['crossings'] for p in results) else 'FAIL',buildingGlbSha256=c['glbSha256'],
        acceptedWorkerGlbSha256=unit['glbSha256'],nativeScalePreserved=True,canonicalProductionAxisWorld=axis*.32,poses=results,
        scope='Actual accepted Worker close-LOD triangles;14 static poses through four approaches. Floor/ramp surfaces checked separately; not gameplay collision authority or complete animation certification.')
    (ART/('worker-fit-'+build.name+'.json')).write_text(json.dumps(fit,indent=2)+'\n')
    (ART/('physical-summary-'+build.name+'.json')).write_text(json.dumps(summary,indent=2)+'\n')
    print('WORKER',fit['status'],flush=True)


if __name__=='__main__':main()
