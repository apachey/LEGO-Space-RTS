"""Stage only the director-authorized Hover Scout from immutable evidence."""
from pathlib import Path
import hashlib
import json
import math
import shutil
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T084-Production-Pilot/4910'
KEY='4910:unit.rock_raiders.hover_scout'
OFFICIAL=Path('/private/tmp/t084-ldraw-official-2026-08/ldraw')
PRIVATE=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())

def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,b):return [sum(a[i][j]*b[j] for j in range(3)) for i in range(3)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(a):return [x/math.sqrt(sum(v*v for v in a)) for x in a]
def rx(t):return [[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]
def rz(t):return [[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]]
def posed(row,t,r):
    result=row.copy();result[2:14]=[f'{v:.9f}' for v in t+sum(r,[])];return result

def neutral_rows(rows,visor):
    # Fixed factory-joint registration, not a runtime IK subsystem. LDraw HELP
    # gives shoulder, cuff, grip and leg hinge frames. Both grips are seated at
    # the 4593 end-ball centres, with the 4592 bases clocked about their studs.
    # Hip cylinder touches the existing 3048 front45 slope; no invented seat.
    identity=[[1,0,0],[0,1,0],[0,0,1]]
    hz=10.06455037035096;hy=-46.37436867076458-hz
    frames={0:([60,hy-32,hz],identity),5:([60,hy,hz],identity),
            6:([60,hy+12,hz],rx(-math.pi/2)),7:([60,hy+12,hz],rx(-math.pi/2)),
            8:([60,hy-56,hz],identity),9:([60,hy-56,hz],identity)}
    # Undo the original head yaw on the calibrated modern2447b visor, retaining
    # its native relative origin/hinge. The old2447 origin is incompatible.
    n=list(map(float,visor[2:14]));head=list(map(float,rows[8][2:14]))
    oldr=[head[3+i*3:6+i*3] for i in range(3)];inverse=list(map(list,zip(*oldr)))
    frames[10]=(add(frames[8][0],mv(inverse,[n[i]-head[i] for i in range(3)])),mm(inverse,[n[3+i*3:6+i*3] for i in range(3)]))
    wrist=[[1,0,0],[0,math.sqrt(.5),-math.sqrt(.5)],[0,math.sqrt(.5),math.sqrt(.5)]]
    for arm,hand,base,lever,sign in [(1,3,18,19,-1),(2,4,16,17,1)]:
        ar=mm(rz(math.radians(-sign*9.782)),rx(-1.4221788912988897))
        at=[60+sign*15.552,hy-23,hz]
        ht=add(at,mv(ar,[sign*5,18.9,-9.9]));hr=mm(mm(ar,wrist),rz(sign*.17381717345710423))
        frames[arm]=(at,ar);frames[hand]=(ht,hr)
        grip=add(ht,mv(hr,[0,-.8229,-9.8948]));bt=[60+sign*18,-62,-30]
        direction=unit([grip[i]-bt[i] for i in range(3)]);mount=[-sign,0,0]
        hinge=unit(cross(mount,direction));ly=[-x for x in direction]
        def columns(x,y,z):return [[x[i],y[i],z[i]] for i in range(3)]
        frames[base]=(bt,columns(hinge,mount,cross(hinge,mount)))
        frames[lever]=(bt,columns(hinge,ly,cross(hinge,ly)))
    return {i:posed(rows[i],t,r) for i,(t,r) in frames.items()}

def prepare():
    manifest=ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json'
    readiness=ROOT/'Artifacts/T084-Reconciliation/workbench/dependency-cluster-pass/manifest-readiness.json'
    m=read(manifest)['manifests'][KEY];stage=read(readiness)['manifests'][KEY]
    assert stage['reconciliation_stage']=='RECONCILIATION_COMPLETE'
    assert stage['readiness_classification']=='READY_FOR_PRODUCTION_GEOMETRY_WORK'
    assert m['coverage'] and not m['production_gates']
    assert {p['source_part'] for p in m['included_source_parts']}=={f'4910:part:{i}' for i in range(29)}
    assert len(m['excluded_or_pending_source_parts'])==19
    source=PRIVATE/'Rock_Raiders/4910 - Hover Scout/4910.lxf'
    assert sha(source)==m['source_file_sha256']
    lock=read(ROOT/'tools/t084-ldraw-library-lock.json')
    archive=PRIVATE/'Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip'
    assert sha(archive)==lock['official_archive_sha256']
    # Every exact official library byte we use must equal the pinned archive.
    # The full restored baseline is independently checked by the final audit.
    expected={}
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if n.startswith('ldraw/') and not n.endswith('/'):
                expected[str(OFFICIAL/n.removeprefix('ldraw/'))]=hashlib.sha256(z.read(n)).hexdigest()
    trusted=ROOT/'Artifacts/T084-Library-QA/converted/4910-trusted.mpd'
    assert sha(trusted)=='0af632afc31fb4597eefc753a38a4abd62d7e14d24cab44d842ebf55b154eb8a'
    rows=[l.split() for l in trusted.read_text(encoding='utf-8-sig').splitlines() if l.startswith('1 ')]
    assert len(rows)==48
    # Explicit source-ref-preserving choices, not filenames inferred from order.
    # Trusted reference's source-ref correspondence is already audited 48/48.
    names={0:'973paj.dat',5:'3815b.dat',6:'3816c.dat',7:'3817c.dat',8:'3626b.dat',10:'2447b.dat',24:'3049c.dat'}
    native=read(ROOT/'Artifacts/T084-Library-QA/converted/4910-provenance.json')
    visor=next(x for x in native if x['ref']=='10')['rows'][0].split()
    parts=[]
    neutral=neutral_rows(rows,visor)
    for i,row in enumerate(rows[:29]):
        reference_row=' '.join(row)
        old=row[14];row[14]=names.get(i,old)
        if i in neutral:
            row[2:14]=neutral[i][2:14]
        # Logical 3048c inventory has LDraw number3048b (explicit file keyword).
        part=m['included_source_parts'][i]
        assert part['source_part']==f'4910:part:{i}'
        parts.append({'sourcePart':part['source_part'],'canonicalIdentity':part['canonical_identity'],
                      'file':row[14],'sourceReferenceFile':old,'row':' '.join(row),
                      'sourceReferenceRow':reference_row,
                      'semanticAssembly':part['semantic_assembly'],'assembly':'scanner' if i==28 else 'pilot' if i<11 else 'chassis',
                      'runtimeVisible':i!=28,
                      'moldChoiceEvidence':'pinned official logical mold; canonical neutral joint frames where director-authorized',
                      'appearance':'pinned973paj Jet torso; project vector Jet face on verified3626b' if i in (0,8) else 'official inventory colour'})
    helmet=Path('/Applications/Studio 2.0/ldraw/UnOfficial/parts/30038.dat')
    # No official30038 root exists in the pinned release. Retain the preserved
    # LDD physical helmet, not an unrelated mining/UFO helmet replacement.
    qa=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')
    candidates=[x for x in qa['files'] if x.endswith('/30038.dat')]
    assert len(candidates)==1
    entry=qa['files'][candidates[0]]
    helmet_hash=sha(helmet)
    assert helmet_hash==entry['installed']['sha256']
    # Catalog is protected input; its selected file byte hash certifies this
    # existing nonofficial shape. No new unofficial reconstruction is fetched.
    expected[str(helmet)]=helmet_hash
    before=OUT/'before';before.mkdir(parents=True,exist_ok=True)
    protected=[manifest,readiness,ROOT/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json',source]
    for p in protected:
        dest=before/p.name
        if not dest.exists():shutil.copy2(p,dest)
    payload={'schema':'t084-4910-production-geometry-input.v1','key':KEY,'geometryWorkAuthorized':True,
             'authorization':'Director2026-10-05: completed+ready manifests only;4910 pilot first; no expansion before visual acceptance',
             'productionAccepted':False,'globalProductionAuthorized':False,'official':str(OFFICIAL),
             'verifiedFallbackFiles':{'parts/30038.dat':str(helmet)},'expectedDependencies':expected,
             'inputHashes':{str(p):sha(p) for p in protected+[trusted,archive,ROOT/'tools/t084-ldraw-library-lock.json']},
             'parts':parts,'excludedSourceParts':[p['source_part'] for p in m['excluded_or_pending_source_parts']],
             'directorPresentationAdaptation':{'date':'2026-10-05','instruction':'Rejected pilot: neutral seated pilot, head forward, both hands on controls, remove binoculars and floating identification marker',
                 'suppressedSourceParts':['4910:part:28'],'sourceAndReconciliationUnchanged':True,'teamMarkerIncluded':False},
             'poseCorrections':[{'sourceParts':[f'4910:part:{i}' for i in sorted(neutral)],
                 'operation':'Canonical neutral seated driving pose and registered control hinges',
                 'evidence':'Pinned3818/3819 shoulder+cuff HELP;3820 grip HELP;3815b hips and3816c/3817c hinge;4592/4593 common axle and end-ball;3048b45 slope',
                 'scope':'Director-authorized presentation pose only; unchanged source Parts and reconciliation identities; no animation acceptance'}],
             'printReference':{'url':'https://img.bricklink.com/ItemImage/PN/3/3626pb0106.png',
                'file':str(OUT/'evidence/jet-head-bricklink.png'),'sha256':sha(OUT/'evidence/jet-head-bricklink.png'),
                'use':'Reference only. Runtime face is project-authored vector ink, not a photograph texture or official mesh claim.'}}
    (OUT/'input.json').write_text(json.dumps(payload,indent=2)+'\n')
    print('PASS: scoped4910 authorization,29included+19excluded, source and official archive pinned')

if __name__=='__main__':prepare()
