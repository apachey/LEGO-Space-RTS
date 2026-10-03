#!/usr/bin/env python3
"""DIAGNOSTIC: prove wheel-frame correction; never export an incomplete model."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lego_prepare import read_lxf
from t084_ldraw_library_qa import Library, closure


def rotate(p):
    return [p[2], p[1], -p[0]]  # +90 about Y; observed authored change


def geometric_rows(text):
    return [line.split() for line in text.splitlines() if line.startswith(('1 ', '2 ', '3 ', '4 ', '5 ', '0 BFC '))]


def prove(old, new):
    a, b = geometric_rows(old), geometric_rows(new)
    if len(a) != len(b):
        raise ValueError("wheel topology/BFC count differs")
    for before, after in zip(a, b):
        if before[:2] != after[:2]:
            raise ValueError("wheel primitive/color/BFC order differs")
        if before[0] == '0':
            if before != after:
                raise ValueError("wheel BFC parity differs")
            continue
        values = [float(v) for v in before[2:-1] if before[0] == '1'] if before[0] == '1' else [float(v) for v in before[2:]]
        if before[0] == '1':
            if before[-1] != after[-1]:
                raise ValueError("wheel primitive identity differs")
            p = rotate(values[:3])
            m = [values[3:6], values[6:9], values[9:12]]
            expected = p + m[2] + m[1] + [-v for v in m[0]]
            actual = [float(v) for v in after[2:-1]]
        else:
            expected = sum((rotate(values[i:i+3]) for i in range(0, len(values), 3)), [])
            actual = [float(v) for v in after[2:]]
        # The authored replacement rounds edge coordinates to 3 decimals;
        # polygon/subfile transforms retain their original precision.
        tolerance = .00051 if before[0] == '2' else .00005
        if len(expected) != len(actual) or max(abs(a-b) for a, b in zip(expected, actual)) > tolerance:
            raise ValueError("authored wheel is not an exact frame change")
    return len(a)


def run(args):
    old_path = args.official / 'parts/2573.dat'
    old, new = old_path.read_text(), args.new.read_text()
    count = prove(old, new)
    # Negative control: treating the differently oriented file as a bare alias
    # must fail the exact change-of-frame check.
    try:
        prove(old, old)
    except ValueError:
        pass
    else:
        raise ValueError("negative control failed")
    lib = Library(args.official, False)
    rows, absent = closure(lib, {'parts/2573.dat'}, {})
    if absent:
        raise ValueError("official wheel has missing dependencies")
    mapping = ET.parse(args.mapping).getroot()
    transforms = {e.get('ldraw'): e.attrib for e in mapping.findall('Transformation')
                  if e.get('ldraw') in {'2573.dat', '2573b.dat'}}
    a = {k:v for k,v in transforms['2573.dat'].items() if k != 'ldraw'}
    b = {k:v for k,v in transforms['2573b.dat'].items() if k != 'ldraw'}
    if a != b or abs(float(a['angle']) + math.pi/2) > .00001:
        raise ValueError("converter frame assumptions changed")
    source, _ = read_lxf(args.lxf)
    parts = {p['id'].split(':')[1]: p for p in source['parts']}
    raw = args.raw.read_text()
    provenance_path = args.raw.with_name(args.raw.stem + '-provenance.json')
    provenance = json.loads(provenance_path.read_text())
    fixes = []
    for record in provenance:
        if record['designID'] != '2573':
            continue
        if len(record['rows']) != 1 or not record['rows'][0].endswith(' 2573b.dat'):
            raise ValueError("wheel provenance changed")
        line = record['rows'][0]
        if raw.count(line) != 1:
            raise ValueError("wheel row membership ambiguous")
        values = [float(v) for v in line.split()[2:14]]
        axis = [values[3], values[6], values[9]]  # old wheel axle = local X
        part = parts[record['ref']]
        # Source wheel axle is local Z: opposed wheel pairs have common XY,
        # different Z, and the source-to-LDraw boundary flips Y/Z.
        expected = [part['matrix'][i][2] * (1 if i == 0 else -1) for i in range(3)]
        alignment = abs(sum(x*y for x, y in zip(axis, expected)))
        wrong_axis = [values[5], values[8], values[11]]  # uncorrected b axle
        wrong_alignment = abs(sum(x*y for x, y in zip(wrong_axis, expected)))
        if alignment < .99999 or wrong_alignment > .00001:
            raise ValueError("wheel/source axle frame not established")
        replacement = line.removesuffix('2573b.dat') + '2573.dat'
        raw = raw.replace(line, replacement)
        fixes.append({'source_part': '7699:part:' + record['ref'], 'old_axis_alignment': alignment,
                      'uncorrected_b_axis_alignment': wrong_alignment,
                      'treatment': 'use pinned official old-frame wheel with its existing old-frame converter transform'})
    if len(fixes) != 6:
        raise ValueError("expected all six source wheels")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    report = {'schema':'t084-wheel-orientation-research.v1', 'status':'DIAGNOSTIC_FRAME_CORRECTION_PROVEN',
              'production_authorized':False, 'model_complete':False, 'corrected_placements':fixes,
              'exact_authored_frame_rows':count, 'official_dependency_files':len(rows),
              'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [old_path, args.new, args.mapping, args.lxf, args.raw, provenance_path, args.output]},
              'remaining_model_blocker':'7699:part:618 flexible axle 32199; no complete MPD or GLB export',
              'source_urls':['https://forums.ldraw.org/printthread.php?tid=28179',
                             'https://library.ldraw.org/library/unofficial/parts/2573b.dat']}
    args.output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: exact authored rotation, complete dependency closure, six source axle alignments, bare-alias negative control.')


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ['official','new','mapping','lxf','raw','output']:
        ap.add_argument('--'+name,type=Path,required=True)
    run(ap.parse_args())
