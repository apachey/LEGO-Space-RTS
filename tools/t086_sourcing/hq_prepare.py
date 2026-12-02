"""Isolated HQ source comparison; originals and previous reviews are immutable."""
import json,shutil,sys,zipfile,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from rru_inventory import ROOT, LIBRARIES, flatten
from rru_batch_prepare import sha,save
ART=ROOT/'Artifacts/T086-HQ-Selection-2026-10-18'
PREVIOUS=ROOT/'Artifacts/T086-RRU-Batch-2026-10-18'
SID='building.rock_raiders.hq'
LXF=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Rock_Raiders/4990 - Rock Raiders HQ/4990.lxf')
MPD=ROOT/'Artifacts/T084-Library-QA/converted/4990.mpd'

def main():
    q=ART/'Quarantine';q.mkdir(exist_ok=True)
    for p in [LXF,MPD,MPD.with_name('4990-provenance.json'),MPD.with_name('4990-cache.json')]:shutil.copy2(p,q/p.name)
    rows,blocks=flatten(MPD.read_text())
    control=[dict(r,flattenedIndex=i) for i,r in enumerate(rows) if r['mould']=='ls01.dat']
    render=[dict(r,flattenedIndex=i) for i,r in enumerate(rows) if r['mould']!='ls01.dat']
    save(q/'4990-renderable-rows.json',render);save(q/'4990-unmaterialized-flex-controls.json',control)
    prov=json.loads(MPD.with_name('4990-provenance.json').read_text())
    save(ART/'Evidence/local4990-version.json',dict(lxf=str(LXF),lxfSha256=sha(LXF),mpd=str(MPD),mpdSha256=sha(MPD),
        sourceLddParts=len(prov),allConvertedRows=len(rows),renderableRows=len(render),unmaterializedControls=len(control),
        flexibleSourceParts=[{'ref':r['ref'],'designID':r['designID'],'rowCount':len(r['rows'])} for r in prov if len(r['rows'])>1],
        conversionStatus='DIAGNOSTIC_INCOMPLETE_FLEX_SURFACES',sourceClass='FAN_LDD_RECONSTRUCTION_OF_FINAL_RETAIL_1999_SET',
        author='UNVERIFIED_LOCAL_LXF_AUTHOR',rightsStatus='PERMISSION_REQUIRED',physicalRetailIdentityCertified=False,
        sourceDesignCounts=dict(collections.Counter(r['designID'] for r in prov)),
        notes=['Complete assembly scene, not official LEGO CAD or a parts inventory.',
               'Brick-built terrain and laser substitutions already exist in original LXF.',
               'ls01 is a control marker, never physical geometry. No invisible substitute is generated.',
               'Original flex data retained; incomplete surface is explicit and blocks qualified replacement.']))
    names=sorted({r['mould'] for r in render})
    expected={};evidence={};closure=q/'LDraw'
    def locate(key):
        for lib in LIBRARIES:
            for prefix in ['', 'UnOfficial/', 'Unofficial/']:
                p=lib/(prefix+key)
                if p.is_file():return p
        raise FileNotFoundError(key)
    def copy(key):
        key=key.replace('\\','/').lower();assert '..' not in Path(key).parts
        if key in expected:return
        p=locate(key);data=p.read_bytes();t=data.decode('utf-8-sig');d=closure/key;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(data)
        expected[key]=sha(p);evidence[key]={'source':str(p),'sha256':sha(p),'author':[l for l in t.splitlines() if l.startswith('0 Author:')],'license':[l for l in t.splitlines() if l.startswith('0 !LICENSE')]}
        for line in t.splitlines():
            if not line.startswith('1 '):continue
            ref=line.split(maxsplit=14)[14].replace('\\','/').lower()
            for candidate in [ref,'parts/'+ref,'p/'+ref]:
                try:locate(candidate)
                except FileNotFoundError:continue
                copy(candidate);break
            else:raise FileNotFoundError((key,ref))
    copy('LDConfig.ldr')
    for name in names:copy('parts/'+name)
    cfg=json.loads((PREVIOUS/'catalog-input.json').read_text());cfg.update(official=str(closure),sourceOverrides={},expected=expected,moulds=[n[:-4] for n in names])
    save(ART/'catalog-input.json',cfg);save(ART/'Evidence/native-dependencies.json',evidence)
    refs=ART/'References';refs.mkdir(exist_ok=True)
    pages=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13/InstructionPages/4990'
    for n in [1,34,35,36,37,38,39,40,41,42,43]:shutil.copy2(pages/f'page-{n:02}.png',refs/f'official4990-page-{n:02}.png')
    shutil.copy2(ROOT/'Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_rock_raiders_hq.png',refs/'canonical-T082.png')
    with zipfile.ZipFile(LXF) as z:(refs/'original-LXF-thumbnail.png').write_bytes(z.read('IMAGE100.PNG'))
    print(len(render),'renderable native rows;',len(control),'explicit unmaterialized flex controls;',len(expected),'dependency files')
if __name__=='__main__':main()
