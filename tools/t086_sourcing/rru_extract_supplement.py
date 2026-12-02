"""Inspect remaining beta infrastructure in the supplied archives, read-only.

Only data is decoded. Never execute external Blender content or extract archive
paths as filesystem paths. Legacy IO uses Studio's fixed format key, not website
credentials. Existing primary-building inventory and source originals are retained.
"""
import hashlib
import io
import json
from pathlib import Path
import zipfile
from rru_inventory import ROOT, ART, save


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    extracted = json.loads((ART/'Evidence/extracted-building-files.json').read_text())
    seen = {(r['archive'], r['entry']) for r in extracted}
    index = []
    for archive in json.loads((ART/'Evidence/archive-directory-inventory.json').read_text()):
        path = Path(archive['originalPath'])
        assert sha(path.read_bytes()) == archive['sha256']
        with zipfile.ZipFile(path) as outer:
            for info in outer.infolist():
                assert not info.filename.startswith('/') and '..' not in Path(info.filename).parts
                if not info.filename.lower().endswith('.io'):
                    continue
                assert info.file_size < 20_000_000
                data = outer.read(info)  # validates original entry CRC
                with zipfile.ZipFile(io.BytesIO(data)) as inner:
                    assert sum(z.file_size for z in inner.infolist()) < 80_000_000
                    payload = inner.read('model.ldr', pwd=b'soho0909')
                    metadata = json.loads(inner.read('.info', pwd=b'soho0909'))
                    index.append({'archive':str(path.relative_to(ROOT)), 'entry':info.filename,
                                  'ioSha256':sha(data), 'modelSha256':sha(payload),
                                  'physicalPartCount':metadata.get('total_parts'),
                                  'hasAssembledType1Rows':any(l.startswith(b'1 ') for l in payload.splitlines()),
                                  'members':inner.namelist()})
                    family = None
                    # These supplemental files are then visually inspected, not
                    # certified as suitable buildings merely from their names.
                    if "/Baraklava's Prototypes/" in info.filename and Path(info.filename).stem in ['TeleportPad','ToolStation']:
                        family = 'baraklava24-prototypes'
                    if "/Brian's Beta and Prototypes/" in info.filename and Path(info.filename).stem in ['Beta HQ','Beta_TeleportPad','Beta_ToolStation','Canteen','Full Beta HQ']:
                        family = 'baraklava24-brianbetas'
                    if '/Tools/Electric Fence.io' in info.filename:
                        family = 'thomkok100-tools'
                    if family is None or (str(path.relative_to(ROOT)),info.filename) in seen:
                        continue
                    dest = ART/'Quarantine'/family/'Buildings'/Path(info.filename).name
                    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
                    decoded = dest.parent.parent/'Decoded'/dest.stem
                    decoded.mkdir(parents=True,exist_ok=True)
                    allowed = ['model.ldr','modelv1.ldr','model2.ldr','model.ins','thumbnail.png','.info','errorPartList.err']
                    for name in allowed:
                        if name in inner.namelist():
                            (decoded/name).write_bytes(inner.read(name,pwd=b'soho0909'))
                    extracted.append({'collection':family,'archive':str(path.relative_to(ROOT)),
                                      'entry':info.filename,'local':str(dest.relative_to(ROOT)),
                                      'bytes':len(data),'sha256':sha(data)})
    save(ART/'Evidence/extracted-building-files.json',extracted)
    save(ART/'Evidence/all-studio-payload-index.json',index)
    print('All',len(index),'IO payloads CRC-read; primary/beta/fence infrastructure records:',len(extracted))


if __name__=='__main__':main()
