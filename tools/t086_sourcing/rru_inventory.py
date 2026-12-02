"""Resolve actual local Studio building assemblies; never edit source archives.

Studio's legacy IO wrapper uses its fixed application-format ZIP key. This is
format decoding of director-supplied files, not a website/authentication bypass.
Only data files are read; archive code, Blender projects and executables never run.
"""
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T086-RRU-Import-2026-10-18'
sys.path.insert(0, str(ROOT / 'tools/t084_production_batch'))
from world_rows import mm, mv, add, IDENTITY

LIBRARIES = [Path('/private/tmp/t084-ldraw-official-2026-08/ldraw'),
             Path('/Applications/Studio 2.0/ldraw')]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def norm(name):
    return name.replace('\\', '/').lower()


def sections(text):
    result = {}; current = '__root__'; first = None
    result[current] = []
    for line in text.splitlines():
        if line.startswith('0 FILE '):
            current = norm(line[7:]); first = first or current
            assert current not in result, ('DUPLICATE_SECTION', current)
            result[current] = []
        else:
            result[current].append(line)
    return result, first or '__root__'


def flatten(text):
    blocks, root = sections(text); rows = []
    def walk(name, position, rotation, colour, chain):
        assert name not in [x['section'] for x in chain], ('CYCLIC_SOURCE', name)
        for index, line in enumerate(blocks[name]):
            if not line.startswith('1 '):
                continue
            values = line.split(maxsplit=14)
            assert len(values) == 15, line
            nums = list(map(float, values[2:14]))
            assert all(math.isfinite(x) for x in nums)
            p = add(position, mv(rotation, nums[:3]))
            basis = mm(rotation, [nums[3+i*3:6+i*3] for i in range(3)])
            c = int(values[1]); c = colour if c == 16 else c
            file = norm(values[14]); path = chain + [{'section': name, 'row': index}]
            if file in blocks:
                walk(file, p, basis, c, path)
            else:
                rows.append(dict(mould=file, colourCode=c, positionLdu=p, basis=basis,
                                 sourceRow=line, sourceHierarchy=path))
    walk(root, [0., 0., 0.], IDENTITY, 16, [])
    return rows, blocks


def resolve(file):
    n = norm(file)
    for root in LIBRARIES:
        for prefix in ['', 'parts/', 'p/', 'UnOfficial/parts/', 'Unofficial/parts/']:
            path = root / (prefix + n)
            if path.is_file():
                return path
    return None


def main():
    inventory = []
    for source in json.loads((ART / 'Evidence/extracted-building-files.json').read_text()):
        path = ROOT / source['local']; folder = path.parent.parent / 'Decoded' / path.stem
        model = folder / 'model.ldr'
        text = model.read_text(encoding='utf-8-sig')
        rows, blocks = flatten(text)
        missing = sorted({r['mould'] for r in rows if resolve(r['mould']) is None})
        authors = sorted({line[10:].strip() for line in text.splitlines()
                          if line.startswith('0 Author: ') and line[10:].strip()})
        info = json.loads((folder / '.info').read_text())
        entry = dict(source, decodedModel=str(model.relative_to(ROOT)),
                     authorHeaders=authors, studioPhysicalPartCount=info.get('total_parts'),
                     resolvedNativeInstances=len(rows), assemblySections=len(blocks)-1,
                     colourCounts=dict(collections.Counter(r['colourCode'] for r in rows)),
                     missingMoulds=missing, completeCoordinateAssembly=True,
                     rootMouldsAvailable=not missing,
                     fullTransitiveGeometryAudit='SELECTED_MODELS_ONLY_IN_NATIVE_DEPENDENCY_EVIDENCE',
                     payloadSha256=hashlib.sha256(model.read_bytes()).hexdigest(),
                     rowsPath=str((folder/'resolved-world-rows.json').relative_to(ROOT)),
                     technicalStatus='ASSEMBLY_RESOLVED' if not missing else 'MISSING_GEOMETRY')
        save(folder/'resolved-world-rows.json', rows)
        inventory.append(entry)
        print(source['collection'], path.stem, info.get('total_parts'), len(rows), 'missing', missing)
    save(ART / 'Evidence/resolved-building-inventory.json', inventory)


if __name__ == '__main__':
    main()
