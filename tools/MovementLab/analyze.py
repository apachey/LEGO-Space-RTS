"""Summarize all receipts, preserving failures and measurement limitations."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-MovementLab-2026-11-05'
MODES = ('Baseline', 'A', 'B')
names = sorted(p.name for p in (ART / 'Comparison/Baseline').iterdir() if p.is_dir())
rows, details = [], []
for name in names:
    inputs = set()
    for mode in MODES:
        folder = ART / 'Comparison' / mode / name
        m = json.loads((folder / 'metrics.json').read_text())
        inputs.add((m['inputHash'], m['initialHash']))
        units = m['units']
        ds = [u['Distance'] for u in units if u['Distance'] is not None]
        total = lambda key: sum(u[key] for u in units)
        row = dict(case=name, mode=mode, ticks=m['ticks'], distanceMean=sum(ds) / len(ds) if ds else '',
                   distanceMax=max(ds) if ds else '', travel=total('Travel'), directLowerBound=total('DirectLowerBound'),
                   settledTravel=total('SettledTravel'), restarts=total('Restarts'), reversals=total('Reversals'),
                   blockedPeakTicks=max(u['PeakLocalStall'] for u in units), unfinished=total('Unfinished'),
                   deliveries=total('Delivered'), shots=total('Shots'), collisions=m['hardOverlaps'],
                   terrainViolations=m['terrainViolations'], compressedPairTicksAfter30=m['expiredCompression'],
                   meanMs=m['meanMs'], p95Ms=m['p95Ms'], maxMs=m['maxMs'],
                   replay=m['replayMatches'], continuation=m['snapshotMatches'],
                   infeasible=m['infeasibleSets'], goalChanges=m['goalChanges'],
                   stockDiagnosticFailures=m['conservationFailures'])
        rows.append(row)
        tracked = {u['Id']: dict(firstComplete=None, reversals=[], goalChanges=0) for u in units}
        previous, delta_previous = {}, {}
        for line in (folder / 'positions.jsonl').open():
            frame = json.loads(line)
            if frame['kind'] != 'tick':
                continue
            for u in frame['units']:
                state = tracked[u['id']]
                old = previous.get(u['id'])
                if not u['HasTarget'] and state['firstComplete'] is None:
                    state['firstComplete'] = frame['tick']
                if old:
                    delta = u['x'] - old['x'], u['y'] - old['y']
                    prior = delta_previous.get(u['id'], (0, 0))
                    if delta[0] * prior[0] + delta[1] * prior[1] < 0 and len(state['reversals']) < 12:
                        state['reversals'].append(dict(tick=frame['tick'], x=u['x'] / 65536, y=u['y'] / 65536))
                    if delta != (0, 0):
                        delta_previous[u['id']] = delta
                    if u['HasTarget'] and old['HasTarget'] and (u['tx'], u['ty']) != (old['tx'], old['ty']):
                        state['goalChanges'] += 1
                previous[u['id']] = u
        details.append(dict(case=name, mode=mode, units=tracked))
    assert len(inputs) == 1, f'Inputs differ: {name}'
with (ART / 'comparison.csv').open('w') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
(ART / 'trace-diagnostics.json').write_text(json.dumps(details, indent=2) + '\n')
assert len(rows) == 51
assert all(r['replay'] and r['continuation'] for r in rows)
print('51 measured runs / 17 identical input pairs per mode / all replay and midpoint continuations match.')
print('Hard overlaps', sum(r['collisions'] for r in rows), '/ terrain violations', sum(r['terrainViolations'] for r in rows))
print('Stock diagnostic contact-occupied requires lifecycle/cost interpretation; never advertised as an accounting PASS.')
