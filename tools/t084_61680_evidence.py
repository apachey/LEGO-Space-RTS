#!/usr/bin/env python3
"""One-case read-only geometry/dependency investigation; never a batch resolver."""
import hashlib
import json
import math
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Artifacts/T084-61680-Focused-Pass-2026-10-06'
BASE = ROOT / 'Artifacts/T084-Technical-Flex-Pass-2026-10-06'
HISTORY = ROOT / 'Artifacts/T084-Reconciliation/workbench'
TARGET = re.compile(r'(?<![\d.])(?:61680|4525870)(?!\d)')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

def local_search():
    roots = [Path('/private/tmp/t084-ldraw-official-2026-08/ldraw'),
             Path('/private/tmp/t084-production-pinned-2026-08/ldraw'),
             Path('/Applications/Studio 2.0/ldraw'),
             Path('/Applications/Studio 2.0/data'),
             ROOT / 'Artifacts/T084-Library-QA',
             Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Preparation')]
    records = []
    for root in roots:
        files = sorted(p for p in root.rglob('*') if p.is_file() and p.suffix.lower() in {'.dat','.mpd','.ldr','.xml','.conn','.col'})
        matches = []
        for path in files:
            # DAT/MPD/XML names and references, not false matches inside UV floats.
            text = path.read_text(errors='replace') if path.suffix not in {'.conn','.col'} else ''
            lines = [line[:500] for line in text.splitlines() if TARGET.search(line)]
            if TARGET.search(path.stem) or lines:
                matches.append({'path':str(path),'sha256':sha(path),'lines':lines[:12]})
        records.append({'root':str(root),'present':root.is_dir(),'filesChecked':len(files),'matches':matches})
    archive = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip')
    with zipfile.ZipFile(archive) as z:
        entries = [p for p in z.namelist() if p.lower().endswith(('.dat','.xml','.ldr','.mpd'))]
        matches = [p for p in entries if TARGET.search(Path(p).stem) or TARGET.search(z.read(p).decode(errors='replace'))]
    records.append({'archive':str(archive),'sha256':sha(archive),'entriesChecked':len(entries),'matches':matches})
    for name, key in [('biopack-archive-index.json','name'),('ldd-github-tree.json','path')]:
        path = ROOT/'Artifacts/T084-57702-Recovery-2026-10-06/external'/name
        data = read(path); entries = data if isinstance(data,list) else data['tree']
        records.append({'cachedArchiveIndex':str(path),'sha256':sha(path),'entriesChecked':len(entries),
                        'matches':[x for x in entries if TARGET.search(Path(x[key]).stem)],
                        'geometryForOtherPartsConsulted':False})
    for path in [Path('/Applications/Studio 2.0/data/elementInfoList.json'),Path('/Applications/Studio 2.0/data/old/elementInfoList.json')]:
        records.append({'metadata':str(path),'sha256':sha(path),'matches':[v for v in read(path) if v.get('blItemNo')=='61680'],
                        'establishes':'Element4525870 / BL61680 / BL colour86 only; no connector dimensions'})
    (OUT/'local-source-search.json').write_text(json.dumps(records,indent=2)+'\n')
    return records

def main():
    search = local_search()
    baseline = read(BASE/'technical-flex-evidence.json')
    rods = [r for r in baseline['investigations']['installed-rod-frames']['rods'] if r['source_part'].split(':')[0] in {'7645','7646'}]
    assert len(rods)==7
    files = {str(BASE/'technical-flex-evidence.json'):sha(BASE/'technical-flex-evidence.json')}
    stations = []
    for rod in rods:
        sid, pid = rod['source_part'].split(':',1)
        path = HISTORY/'remaining-closure-pass'/f'{sid}-native.json'
        files[str(path)] = sha(path)
        native = read(path); parts = {p['id']:p for p in native['parts']}; part = parts[pid]
        assert part['matrix']==rod['matrix'] and part['design_id']=='63965'
        joints = []
        for old in rod['joints']:
            joint = next(j for j in native['mechanical_candidates'] if j['id']==old['id'])
            assert all(joint[k]==old[k] for k in old)
            host = next(h for h in rod['host_boundaries'] if h['joint']==joint['id'])
            joints.append({'joint':joint['id'],'authoredJointGapLdd':math.dist(*joint['connection_points_source']),
                           'axes':joint['axes_source_candidate'],
                           'hostMembers':[{ 'sourcePart':sid+':'+p,'design':parts[p]['design_id']} for p in host['members'] if p!=pid]})
        stations.append({'sourcePart':rod['source_part'],'sourceDesign':'63965','worldFrameLdd':part['matrix'],
                         'authoredJointDatumsLdu':[ [x*25 for x in point] for point in rod['joint_points_in_rod_frame']],
                         'jointWitnesses':joints,'canonicalOriginKnown':False,'uniquePhysicalRegistrationProved':False})
    pdfs = [ROOT/'Artifacts/T084-Reconciliation/workbench/ownership-instruction-pass/references/7645-book1.pdf',
            ROOT/'Artifacts/T084-Reconciliation/workbench/ownership-instruction-pass/references/7645-book2.pdf',
            ROOT/'Artifacts/T084-Reconciliation/source-data/7646-official-instructions.pdf']
    for path in pdfs:files[str(path)]=sha(path)
    requests = read(OUT/'external-requests.json') + read(OUT/'external-followup-requests.json')
    for record in requests:
        if record.get('file'):files[str(ROOT/record['file'])]=record['sha256']
    current_tree = read(OUT/'external/ldd-current-tree.json')
    assert current_tree['truncated'] is False
    assert not any(TARGET.search(Path(x['path']).stem) for x in current_tree['tree'])
    compat=(OUT/'external/bricklink-compatible.js').read_text()
    assert compat.startswith('var brickList') and not re.search(r'"61680"\s*:',compat)
    arrow=(OUT/'external/ldraw-arrow15303.dat').read_text()
    assert 'Name: 15303.dat' in arrow and 'Bar  1 x  8 with Round End' in arrow
    result={'schema':'t084-61680-focused-physical-registration.v1','case':'identity:0164','status':'REMAINS_OPEN',
        'classification':'TECHNICAL_GEOMETRY_REQUIRED','production_authorized':False,'caseClosure':False,
        'previousUnresolved':90,'currentUnresolved':90,'completeManifests':15,'newlyReady':[],
        'sevenSourceStations':stations,
        'officialSlotLedger':[
            {'set':'7645','book':1,'printedPage':56,'step':'31','canonicalPart':'61680','quantity':3,
             'roles':{'launcher61185c01':1,'spareClipRacks':2},'tip':'three separate transparent-blue cones retained; cap of61680 is not the cone'},
            {'set':'7646','printedPage':58,'step':'27/sub11','canonicalPart':'61680','quantity':2,'role':'two stored arrows on one wing'},
            {'set':'7646','printedPage':65,'step':'28/sub12','canonicalPart':'61680','quantity':2,'roles':{'launcher61185c01':1,'spareClipRack':1},
             'note':'the other already-installed spare remains visible; box2x adds one new spare plus one load, not two new spare slots'}],
        'evidenceFound':['Studio element4525870 identity metadata','exact BrickLink photo showing round cap, flat shaft region and retention feature',
                         'BrickLink explicit61680/61185c01 compatibility relation','official three-plus-four installed slot/role ledger'],
        'externalGeometryResult':{'LDrawExactOfficial':'404','LDrawExactUnofficial':'404','LDrawExactSearch':'None',
                                 'BrickLink3dCompatibleIndex':'61680 absent','LddCurrentTree':'61680/4525870/61185 absent; complete6647-entry tree'},
        'rejectedCandidates':[
            {'part':'63965a','reason':'circular bar with thick flange; no partially-flat/latch section. The source proxy cannot certify the target interface.'},
            {'part':'15303','reason':'official8L spring-shooter projectile from2014, not the6L61680 launcher arrow. No rescaling/mold equivalence authorized.'},
            {'part':'61680 catalog photo','reason':'undimensioned perspective photo establishes shape/identity but not cross-section, latch datum, insertion depth or canonical origin.'}],
        'missingWitness':'One independently dimensioned61680/61185c01 mating section (flat-shaft width/thickness, latch/stop position from round-cap datum and loaded insertion depth), tied to a reproducible local frame; then register it to all seven preserved source stations and the three spare/one loaded7646 plus two spare/one loaded7645 slots.',
        'boreCompatibility':'catalogue relationship only; exact keyed cross-section and latch seating UNPROVED',
        'insertionAxis':'official diagrams establish direction; no calibrated canonical origin or loaded depth',
        'capStop':'round front cap and shaft retention feature distinct; do not import63965 flange as61680 stop',
        'nextRecoveryTrigger':'new dimensioned physical interface or attributable exact CAD with independent mating-dimension validation; do not repeat this same search',
        'evidenceFiles':files,'productionAssetsGenerated':0,'acceptedAssetsRegenerated':0,'frozenReconciliationModified':False,
        'otherTechnicalFlexCasesInvestigated':0,'7648Or57702Investigated':False}
    (OUT/'61680-result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    # Additive graph view: retain every active case and edge from the current overlay.
    graph=read(BASE/'dependency-graph.json')
    graph['focused_dependency_investigation']={'case':'identity:0164','result':'REMAINS_OPEN','evidence':'Artifacts/T084-61680-Focused-Pass-2026-10-06/61680-result.json','case_nodes_removed':[]}
    (OUT/'dependency-graph.json').write_text(json.dumps(graph,indent=2,ensure_ascii=False)+'\n')
    print('61680 focused investigation complete; seven frames retained; exact keyed/latch mating datum remains unproved;90 blockers /15 ready unchanged.')

if __name__=='__main__':main()
