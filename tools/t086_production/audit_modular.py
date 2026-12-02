"""Bounded real-triangle diagnostics for the three modular candidates (Blender)."""
import collections
import json
import math
import sys
from pathlib import Path
from mathutils import Matrix, Euler

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'Artifacts/T086-Modular-Engineering-2026-10-15'
sys.path.insert(0, str(ROOT/'tools/t086_geometry_audit'))
from contacts import scan


def main():
    args = sys.argv[sys.argv.index('--')+1:]
    build = ART/(args[0] if args else 'BuildV1')
    cat = json.loads((ART/'mould-catalog-v3.json').read_text())['moulds']
    summary = {}
    for folder in sorted(build.iterdir()):
        if not (folder/'assembly.json').exists(): continue
        rows = json.loads((folder/'assembly.json').read_text())
        report = scan(rows, cat)
        report['belowGround'] = [p for p in report['partBounds'] if p['low'][2]<-.001]
        signatures = [json.dumps({k:p.get(k) for k in ['mould','position','basis','rotation','datum']},sort_keys=True) for p in rows]
        report['duplicatedWholeParts'] = len(signatures)-len(set(signatures))
        report['nonRigidParts'] = []
        for i, p in enumerate(rows):
            m = Matrix(p['basis']) if 'basis' in p else Euler(tuple(math.radians(v) for v in p['rotation']), 'XYZ').to_matrix()
            if abs(abs(m.determinant())-1)>.0001 or any(abs(m.col[j].length-1)>.0001 for j in range(3)):
                report['nonRigidParts'].append(i)
        report['overlapGroups'] = dict(collections.Counter(' / '.join(sorted((
            rows[p['a']]['semantic'].split('__')[0], rows[p['b']]['semantic'].split('__')[0]))) for p in report['pairs']))
        c = json.loads((folder/'candidate.json').read_text())
        half = [len(c['footprintMask'][0])/.32, len(c['footprintMask'])/.32]
        report['outsideFootprint'] = [p for p in report['partBounds'] if any(p['low'][i]<-half[i]-.001 or p['high'][i]>half[i]+.001 for i in (0,1))]
        report['unclassifiedDeepCustomContacts'] = [p for p in report['pairs']
            if min(p['overlapStuds'])>.25 and not all('__' in rows[p[k]]['semantic'] for k in ['a','b'])]
        # Minimum obstruction-free central rectangular lane below overhead tools.
        # Dimensions come from actual canonical triangles, never a display scale.
        if folder.name.endswith('vehicle_service_bay'):
            obstacles = [p for p in report['partBounds'] if
                         (p['semantic'].startswith('Widened4990Pier') or p['semantic'] in ['BondedPierExtension','PierExtensionCap'])]
            inner_left = max(p['high'][0] for p in obstacles if p['position'][0]<0)
            inner_right = min(p['low'][0] for p in obstacles if p['position'][0]>0)
            overhead = min(p['low'][2] for p in report['partBounds'] if p['semantic']=='LowerBridgeLaminate')
            floor_top = max(p['high'][2] for p in report['partBounds'] if p['semantic']=='SmoothOperatingSurface')
            axis=c['sockets']['Socket_ProductionExit'][0]*.32
            report['vehicleAccommodation'] = dict(
                clearWidthStuds=inner_right-inner_left, clearWidthWorld=(inner_right-inner_left)*.32,
                floorBodyTopWorld=floor_top*.32, overheadUndersideWorld=overhead*.32,
                clearHeightWorld=(overhead-floor_top)*.32, clearFloorLengthWorld=24*.32,
                clearLeftWorld=inner_left*.32,clearRightWorld=inner_right*.32,
                canonicalProductionAxisWorld=axis,
                canonicalMediumPlanWorld=[6,6], sourceLoaderMeshAccepted=False,
                canonicalMediumLeftWorkingMarginWorld=axis-3-inner_left*.32,
                canonicalMediumRightWorkingMarginWorld=inner_right*.32-(axis+3),
                source4950SceneHeightWorld=3.8891500133566614,
                source4950HeightMarginWorld=(overhead-floor_top)*.32-3.8891500133566614,
                geometryRole='Actual part bounds; unaccepted4950 geometry not imported')
            for key in ['hover_scout', 'rapid_rider']:
                asset=json.loads((ROOT/'Content/Presentation/Assets'/('unit.rock_raiders.'+key+'.asset.json')).read_text())
                b=asset['lodBounds']['Close']
                size=[b['max'][i]-b['min'][i] for i in range(3)]
                report['vehicleAccommodation'][key] = dict(actualAcceptedSizeWorld=size,
                    leftClearanceWorld=axis-size[0]/2-inner_left*.32,
                    rightClearanceWorld=inner_right*.32-(axis+size[0]/2),
                    headroomWorld=(overhead-floor_top)*.32-size[1], glbSha256=asset['glbSha256'])
        if folder.name.endswith('settlement_station'):
            bounds=[p for p in report['partBounds'] if p['semantic'] in ['SettlementBondedPier','StanchionSeat','Settlement4476UpperStanchion']]
            left=max(p['high'][0] for p in bounds if p['position'][0]<0)*.32
            right=min(p['low'][0] for p in bounds if p['position'][0]>0)*.32
            unit=json.loads((ROOT/'Content/Presentation/Assets/unit.martians.worker_robot.asset.json').read_text())
            b=unit['lodBounds']['Close'];axis=c['sockets']['Socket_ProductionExit'][0]*.32
            overhead=min(p['low'][2] for p in report['partBounds'] if p['semantic']=='JunctionRoofGirder')*.32
            report['workerAccommodation']=dict(clearLeftWorld=left,clearRightWorld=right,clearWidthWorld=right-left,
                canonicalProductionAxisWorld=axis,acceptedWorkerWidthWorld=b['max'][0]-b['min'][0],
                acceptedWorkerHeightWorld=b['max'][1]-b['min'][1],
                conservativeLeftMarginWorld=axis+b['min'][0]-left,
                conservativeRightMarginWorld=right-axis-b['max'][0],
                headroomWorld=overhead-1.4*.32-(b['max'][1]-b['min'][1]),
                criterion='Conservative full stanchion AABB width, even above the robot head; actual triangle poses checked separately')
        (folder/'physical-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        summary[folder.name] = dict(parts=len(rows), buried=len(report['belowGround']),
            outsideFootprint=len(report['outsideFootprint']), duplicates=report['duplicatedWholeParts'],
            nonRigid=len(report['nonRigidParts']), surfaceContacts=report['surfacePairs'],
            deepCustomContacts=len(report['unclassifiedDeepCustomContacts']),
            accommodation=report.get('vehicleAccommodation',report.get('workerAccommodation')))
    (ART/('physical-summary-'+build.name+'.json')).write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))


if __name__=='__main__': main()
