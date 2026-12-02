"""Package verified authoritative traces; no simulation or external dependencies."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-MovementLab-2026-11-05'
CASES = [
    ('six', 'Шість Crew → одна точка', [63, 88, 13, 11], 0, 700),
    ('late', 'Прибуття після зупинки шести Crew', [63, 88, 13, 14], 0, 1100),
    ('representative24', 'Змішані розміри — весь маршрут', [10, 28, 140, 105], 0, 3000),
    ('representative24', 'Змішані розміри — зона прибуття', [30, 96, 26, 23], 800, 4000),
    ('cross', 'Дві групи перетинаються', [63, 88, 14, 9], 0, 700),
    ('harvest', 'Працівники біля приймача', [52, 70, 17, 15], None, None),
    ('worker7', 'Заморожений Worker7', [91, 66, 17, 16], None, None),
    ('retarget', 'Повторні близькі накази', [63, 88, 14, 11], 0, 1000),
    ('close', 'Crew уже біля точки', [63, 88, 13, 11], 0, 1000),
    ('loaders', 'Три Loader Dozer / перешкоди', [65, 58, 27, 33], 0, 1500),
    ('single-open', 'Один Crew — вільний маршрут', [63, 88, 13, 11], 0, 1000),
    ('single', 'Один Crew — нерухомі сусіди', [63, 88, 13, 11], 0, 1000),
    ('stationary', 'Нерухоме скупчення', [58, 70, 11, 10], None, None),
    ('attack', 'Три Loader атакують HQ', [82, 73, 22, 20], None, None),
]
scenes = []
for name, title, roi, begin, end in CASES:
    modes = []
    for mode in ('Baseline', 'A', 'B'):
        folder = ART / 'Comparison' / mode / name
        data = json.loads((folder / 'visual.json').read_text())
        assert data['verified']
        data['metrics'] = json.loads((folder / 'metrics.json').read_text())
        assert data['hash'] == data['metrics']['hash']
        modes.append(data)
    first, last = modes[0]['frames'][0]['tick'], modes[0]['frames'][-1]['tick']
    scenes.append(dict(name=name, title=title, roi=roi, begin=first if begin is None else begin,
                       end=last if end is None else end, modes=modes))
(ART / 'visual-scenes.json').write_text(json.dumps(scenes, separators=(',', ':')))
template = (ROOT / 'tools/MovementLab/comparison.html').read_text()
(ART / 'comparison.html').write_text(template.replace('/*TRACE_DATA*/[]', json.dumps(scenes, separators=(',', ':'))))
print(f'Packaged {len(scenes)} synchronized comparisons, including hash-verified visual replays.')
