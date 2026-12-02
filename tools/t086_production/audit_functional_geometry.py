"""Actual canonical triangles and protected unit sizes; no geometry generation."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    sys.path.insert(0,str(ROOT/'tools/t086_geometry_audit'));from contacts import scan
    sid='building.mar.aero_tube_link';folder=ART/'Build'/sid
    parts=json.loads((folder/'assembly.json').read_text());cat=json.loads((ART/'mould-catalog-v3.json').read_text())['moulds']
    report=scan(parts,cat)
    report['belowGround']=[p for p in report['partBounds'] if p['low'][2]<-.001]
    signatures=[json.dumps({k:p.get(k) for k in ['mould','position','rotation','basis']},sort_keys=True) for p in parts]
    report['duplicatedWholeParts']=len(signatures)-len(set(signatures))
    report['tube']={'canonicalPart':'23221','nativeLengthStuds':32.4,'endInsertionStuds':1.65,
        'tubeBoreAxisStuds':[0,0,4.8],'joinerBoreAxisStuds':[0,0,6.4-1.6],
        'method':'Native whole hollow mould and source-supported terminal stud grids; no solid proxy or scaled tube.'}
    (folder/'physical-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    bay=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/BuildFinal/building.rock_raiders.vehicle_service_bay/physical-audit.json'
    b=json.loads(bay.read_text());posts=[p for p in b['partBounds'] if p['mould']=='4476']
    gap=(min(p['low'][0] for p in posts if p['position'][0]>0)-max(p['high'][0] for p in posts if p['position'][0]<0))*.32
    rapid=ROOT/'Content/Presentation/Assets/unit.rock_raiders.rapid_rider.asset.json';r=json.loads(rapid.read_text());bounds=r['lodBounds']['Close']
    unit=ROOT/r['runtimeGlb'];assert sha(unit)==r['glbSha256']
    access=dict(bayGlbSha256='7666fdbbcdc99075e44839fa4a49a3cc8073eeacef615a2688cc403093374652',
        actualSupportGapWorld=gap,rapidRiderActualWidthWorld=bounds['max'][0]-bounds['min'][0],
        rapidRiderActualHeightWorld=bounds['max'][1]-bounds['min'][1],rapidRiderGlbSha256=sha(unit),
        canonicalSmallFootprintWorld=4,canonicalMediumFootprintWorld=6,foundationStepWorld=1.2*.32,
        result='FAIL_VEHICLE_INGRESS',source='Actual native4476 bounds + accepted1195 LOD bounds/current GLB hash; canonical cell2world, Small2x2/Medium3x3; no Loader Dozer accepted mesh fabricated')
    assert access['rapidRiderActualWidthWorld']>gap
    (ART/'service-bay-access.json').write_text(json.dumps(access,indent=2)+'\n')
    print('LINK physical',len(parts),'parts;',len(report['belowGround']),'buried;',report['surfacePairs'],'diagnostic contact pairs; Bay ingress FAIL',gap,access['rapidRiderActualWidthWorld'])

if __name__=='__main__':main()
