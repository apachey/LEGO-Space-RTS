"""Bounded native-geometry inspection of already decoded RRU donor alternatives.

This copies data-only dependency closure, not architecture. Previous source and
review evidence are immutable. No external source BLEND or script is executed.
"""
import hashlib
import json
from pathlib import Path
from rru_inventory import ROOT, LIBRARIES, ART as PREVIOUS

ART=ROOT/'Artifacts/T086-RRU-Batch-2026-10-18'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def main():
    inventory=json.loads((PREVIOUS/'Evidence/resolved-building-inventory.json').read_text())
    wanted=[('baraklava24-brianbetas','Beta HQ','hq-beta','building.rock_raiders.hq'),
            ('baraklava24-brianbetas','Full Beta HQ','hq-full','building.rock_raiders.hq'),
            ('baraklava24','MiningLaser','mast-baraklava','building.rock_raiders.cutter_mast'),
            ('thomkok100','Mining Laser Level 1','mast-thomkok1','building.rock_raiders.cutter_mast'),
            ('thomkok100','Mining Laser Level 2','mast-thomkok2','building.rock_raiders.cutter_mast'),
            ('baraklava24','UpgradeStation','workshop-baraklava','building.rock_raiders.engineering_workshop'),
            ('thomkok100','Upgrade Station','workshop-thomkok','building.rock_raiders.engineering_workshop'),
            ('baraklava24','SupportStation','vault-baraklava','building.rock_raiders.crystal_vault'),
            ('thomkok100','Support Station','vault-thomkok','building.rock_raiders.crystal_vault'),
            ('baraklava24','ToolStore','tools-baraklava','building.rock_raiders.crystal_vault'),
            ('thomkok100','Tool Store','tools-thomkok','building.rock_raiders.crystal_vault')]
    sources=[]
    for family,name,key,target in wanted:
        record=next(r for r in inventory if r['collection']==family and Path(r['local']).stem==name)
        sources.append(dict(record,key=key,canonicalId=target,sourceName=name,
                            status='INSPECTION_ONLY_NOT_SELECTED',shippingAuthorized=False))
    names=sorted({r['mould'] for s in sources for r in json.loads((ROOT/s['rowsPath']).read_text())})
    closure=ART/'Quarantine/LDraw';expected={};evidence={}
    def locate(key):
        for lib in LIBRARIES:
            for prefix in ['', 'UnOfficial/', 'Unofficial/']:
                p=lib/(prefix+key)
                if p.is_file():return p
        raise FileNotFoundError(key)
    def copy(key):
        key=key.replace('\\','/').lower()
        assert '..' not in Path(key).parts and not Path(key).is_absolute()
        if key in expected:return
        p=locate(key);data=p.read_bytes();text=data.decode('utf-8-sig')
        dest=closure/key;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        expected[key]=sha(p)
        evidence[key]={'source':str(p),'sha256':expected[key],
                       'author':[l for l in text.splitlines() if l.startswith('0 Author:')],
                       'licence':[l for l in text.splitlines() if l.startswith('0 !LICENSE')]}
        for line in text.splitlines():
            if not line.startswith('1 '):continue
            ref=line.split(maxsplit=14)[14].replace('\\','/').lower()
            for candidate in [ref,'parts/'+ref,'p/'+ref]:
                try:locate(candidate)
                except FileNotFoundError:continue
                copy(candidate);break
            else:raise FileNotFoundError((key,ref))
    copy('LDConfig.ldr')
    for name in names:copy('parts/'+name)
    cfg=json.loads((PREVIOUS/'catalog-input.json').read_text())
    cfg.update(official=str(closure),sourceOverrides={},expected=expected,moulds=[n[:-4] for n in names])
    save(ART/'catalog-input.json',cfg);save(ART/'Evidence/native-dependencies.json',evidence)
    save(ART/'inspection-sources.json',sources)
    print(len(sources),'actual source alternatives;',len(names),'native moulds;',len(expected),'dependency files.')

if __name__=='__main__':main()
