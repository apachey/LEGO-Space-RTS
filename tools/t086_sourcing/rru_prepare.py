"""Snapshot exact native mould dependency closure for two unchanged donor layouts."""
import json
import hashlib
from pathlib import Path
from rru_inventory import ROOT, ART, LIBRARIES

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    selected = [('PowerStation', 'building.rock_raiders.power_station'),
                ('OreRefinery', 'building.rock_raiders.ore_processing_plant')]
    source = ART/'Quarantine/baraklava24/Decoded'
    names = sorted({r['mould'] for name,_ in selected
                    for r in json.loads((source/name/'resolved-world-rows.json').read_text())})
    closure = ART/'Quarantine/LDraw'; expected = {}; authors = {}
    def locate(key):
        for lib in LIBRARIES:
            for prefix in ['', 'UnOfficial/', 'Unofficial/']:
                path = lib/(prefix+key)
                if path.is_file(): return path
        raise FileNotFoundError(key)
    def copy(key):
        key=key.replace('\\','/').lower()
        if key in expected: return
        path=locate(key); data=path.read_bytes(); text=data.decode('utf-8-sig')
        dest=closure/key;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        expected[key]=sha(path)
        authors[key]={'source':str(path),'sha256':expected[key],
                     'author':[l for l in text.splitlines() if l.startswith('0 Author:')],
                     'licence':[l for l in text.splitlines() if l.startswith('0 !LICENSE')]}
        for line in text.splitlines():
            if not line.startswith('1 '): continue
            ref=line.split(maxsplit=14)[14].replace('\\','/').lower()
            candidates=[ref,'parts/'+ref,'p/'+ref]
            for candidate in candidates:
                try:locate(candidate)
                except FileNotFoundError:continue
                copy(candidate);break
            else:raise FileNotFoundError((key,ref))
    copy('LDConfig.ldr')
    for name in names:copy('parts/'+name)
    cfg=json.loads((ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13/catalog-input-v3.json').read_text())
    cfg.update(official=str(closure),sourceOverrides={},expected=expected,
               moulds=[n[:-4] for n in names])
    (ART/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
    (ART/'Evidence/native-dependencies.json').write_text(json.dumps(authors,indent=2)+'\n')
    (ART/'Evidence/selected.json').write_text(json.dumps([
        {'sourceCollection':'baraklava24','sourceName':n,'canonicalId':sid,
         'adaptation':'Rigid centring and grounding only. All parts, relative transforms, colours and submodels retained. No architecture rebuilt.',
         'shippingUseAuthorized':False,'rightsStatus':'PERMISSION_REQUIRED'}
        for n,sid in selected],indent=2)+'\n')
    print('Prepared',len(names),'native root moulds;',len(expected),'dependency files; no source edits.')

if __name__=='__main__':main()
