"""Placement/contact diagnostics plus explicit source-derived seating checks."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/t086_geometry_audit'))
from contacts import scan
ART = ROOT/'Artifacts/T086-Production-2026-10-14'


def main():
    cat = json.loads((ART/'mould-catalog-v3.json').read_text())['moulds']
    reports = {}
    folders=[p for p in sorted((ART/'Build').iterdir()) if p.is_dir()]
    if (ART/'BuildSourceVariant/building.mar.pressure_generator').exists():
        folders=[p for p in folders if not p.name.endswith('pressure_generator')]
        folders.append(ART/'BuildSourceVariant/building.mar.pressure_generator')
    for folder in folders:
        if not folder.is_dir():
            continue
        rows = json.loads((folder/'assembly.json').read_text())
        report = scan(rows, cat)
        report['belowGround'] = [p for p in report['partBounds'] if p['low'][2]<-.001]
        identities = [json.dumps({k:p.get(k) for k in ('mould','position','rotation','basis','datum','parent')},sort_keys=True) for p in rows]
        report['duplicatedWholeParts'] = len(identities)-len(set(identities))
        if folder.name == 'building.mar.pressure_generator':
            named = {p['semantic']:p for p in rows}
            report['nativeSeating'] = {
                'pumpFoot': named['FactoryPumpBase']['position'][2]-6,
                'receiverBodyBottom': named['PumpReceiver']['position'][2]-3.6,
                'baseStudPlane': named['FactoryPumpBase']['position'][2],
                'capBottom': named['ReceiverCap']['position'][2]-.4,
                'receiverStudPlane': named['PumpReceiver']['position'][2],
            }
            s=report['nativeSeating']
            assert abs(s['pumpFoot'])<1e-6
            assert abs(s['receiverBodyBottom']-s['baseStudPlane'])<1e-6
            assert abs(s['capBottom']-s['receiverStudPlane'])<1e-6
        (folder/'physical-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        reports[folder.name] = {'parts':report['parts'],'belowGround':len(report['belowGround']),
                              'duplicatedWholeParts':report['duplicatedWholeParts'],
                              'surfaceContactsDiagnostic':report['surfacePairs']}
    (ART/'physical-summary.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports))


if __name__=='__main__':
    main()
