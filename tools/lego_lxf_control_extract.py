#!/usr/bin/env python3
"""Make a lossless part-pose LXF subset for bounded Stud.io geometry checks.

The original archive is read only. Relationships to excluded parts are omitted
from the control copy; no part design, material, decoration, or Bone is edited.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

from lego_prepare import read_lxf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--component', type=int)
    group.add_argument('--flex-only', action='store_true')
    args = parser.parse_args()
    source, _ = read_lxf(args.source)
    if args.component is not None:
        if args.component < 0 or args.component >= len(source['connected_candidates']):
            raise ValueError('component index outside LXF')
        selected = set(source['connected_candidates'][args.component])
    else:
        selected = {p['id'] for p in source['parts'] if len(p['bones']) > 1}
    if not selected:
        raise ValueError('empty control selection')
    with zipfile.ZipFile(args.source) as archive:
        names = [name for name in archive.namelist() if name.upper().endswith('.LXFML')]
        if len(names) != 1:
            raise ValueError('expected one LXFML document')
        root = ET.fromstring(archive.read(names[0]))
        thumbnail = archive.read('IMAGE100.PNG') if 'IMAGE100.PNG' in archive.namelist() else None
    bricks = root.find('Bricks')
    if bricks is None:
        raise ValueError('missing Bricks element')
    actual = []
    for brick in list(bricks):
        parts = brick.findall('Part')
        if any('part:' + part.attrib['refID'] in selected for part in parts):
            actual.extend('part:' + part.attrib['refID'] for part in parts)
        else:
            bricks.remove(brick)
    for element in list(root):
        if element.tag in ('RigidSystems', 'GroupSystems', 'BuildingInstructions'):
            root.remove(element)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(names[0], ET.tostring(root, encoding='utf-8', xml_declaration=True))
        if thumbnail is not None:
            archive.writestr('IMAGE100.PNG', thumbnail)
    control, _ = read_lxf(args.output)
    original = {p['id']: p for p in source['parts']}
    if [p['id'] for p in control['parts']] != actual:
        raise ValueError('part order changed')
    for part in control['parts']:
        before = original[part['id']]
        for field in ('design_id', 'materials_raw', 'decoration_raw', 'bones'):
            if part[field] != before[field]:
                raise ValueError(f'part {part["id"]} changed {field}')
    result = {'source_sha256': hashlib.sha256(args.source.read_bytes()).hexdigest(),
              'source_path': str(args.source.resolve()), 'control_path': str(args.output.resolve()),
              'requested_parts': len(selected), 'control_parts': len(actual),
              'additional_same_brick_parts': sorted(set(actual) - selected),
              'source_part_ids_in_control_order': actual,
              'relationships_omitted': True}
    manifest = args.output.with_suffix('.manifest.json')
    manifest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'control_parts': len(actual), 'additional_same_brick_parts': len(result['additional_same_brick_parts']), 'path': str(args.output)}))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('LXF_CONTROL_EXTRACT_FAIL:', exc, file=sys.stderr)
        sys.exit(1)
