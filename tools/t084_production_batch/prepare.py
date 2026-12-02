"""Fail-closed staging of the thirteen authorized, frozen reconciliation inputs.

No source, human decision, library baseline or reconciliation record is rewritten.
Unproven replacements never silently retain their digital proxy in a candidate.
"""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import re
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T084-Production-Batch'
PRIVATE=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
LIBRARY=Path('/private/tmp/t084-production-pinned-2026-08/ldraw')
AUTH=ROOT/'Content/Presentation/t084-production-geometry-authorization.json'
MANIFEST=ROOT/'Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json'
READINESS=ROOT/'Artifacts/T084-Reconciliation/workbench/dependency-cluster-pass/manifest-readiness.json'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,a):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')

def authorized(key):
    a=read(AUTH);r=read(READINESS)['manifests'].get(key,{})
    assert sha(READINESS)==a['readinessSha256']
    assert a['globalProductionAuthorized'] is False and a['blockedManifestsAuthorized'] is False
    assert key in a['geometryWorkKeys'] and r.get('ready_for_production_geometry_work') is True
    assert r['reconciliation_stage']=='RECONCILIATION_COMPLETE'
    return key!='4910:unit.rock_raiders.hover_scout'

def normalize(n):return n.lower().replace('_',' ').replace('-',' ').replace('grey','gray')
def colour_table():
    with gzip.open(ROOT/'Artifacts/T084-Reconciliation/source-data/colors.csv.gz','rt') as f:
        colours={r['id']:normalize(r['name']) for r in csv.DictReader(f)}
    ld={}
    for line in (LIBRARY/'LDConfig.ldr').read_text().splitlines():
        if line.startswith('0 !COLOUR '):
            t=line.split();ld[normalize(t[2])]=t[t.index('CODE')+1]
    return {k:ld[v] for k,v in colours.items() if v in ld}

def prepare():
    archive=PRIVATE/'Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip'
    assert sha(archive)==read(ROOT/'tools/t084-ldraw-library-lock.json')['official_archive_sha256']
    expected={}
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if not name.startswith('ldraw/') or name.endswith('/'):continue
            rel=Path(name[6:]);assert '..' not in rel.parts
            p=LIBRARY/rel;content=z.read(name);digest=hashlib.sha256(content).hexdigest()
            if p.exists():assert sha(p)==digest
            else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content)
            expected[str(p)]=digest
    colours=colour_table();qa=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')
    manifest=read(MANIFEST)['manifests']; auth=read(AUTH)
    frozen=[MANIFEST,READINESS,ROOT/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json',ROOT/'Artifacts/T084-Library-QA/catalog.json',ROOT/'Docs/Development/M85UnitDesign/registry.json']
    write(OUT/'protected-inputs.json',{str(p):sha(p) for p in frozen})
    entries=[]
    for key in auth['geometryWorkKeys']:
        if not authorized(key):continue
        m=manifest[key];sid=m['set'];folder=OUT/sid
        model=next(v for v in qa['models'] if v['set']==sid)
        source=PRIVATE/model['source_file'];assert sha(source)==m['source_file_sha256']
        provenance=ROOT/f'Artifacts/T084-Library-QA/converted/{sid}-provenance.json'
        native={p['ref']:p for p in read(provenance)}
        parts=[];gates=[];suppressed=[]
        # Readiness authorizes work, not the final combined design or seating.
        # Excluded crew are not silently reallocated into a unit presentation.
        excluded_crew=[p['source_part'] for p in m['excluded_or_pending_source_parts'] if p.get('semantic_role')=='PILOT_OR_CREW']
        if excluded_crew:
            gates.append({'gate':'OPERATOR_INSTALLATION_REQUIRED','sourceParts':excluded_crew,
                'reason':'Frozen manifest excludes these separate crew: target attachment not evidenced. Production operator placement/appearance must be established separately; no source ownership is rewritten.'})
        if sid=='1195':gates.append({'gate':'UNIT_SUBASSEMBLY_REGISTRATION_REQUIRED','reason':'Included source spans the Martian craft and a separate rover construction. Accepted Aero Skiff is one symmetric craft, not both source templates at their detached coordinates.'})
        if sid=='7648':gates.append({'gate':'COMBINED_UNIT_TARGET_REQUIRED','reason':'7648 is the Ore Drill donor. Accepted Mining Platform has shared tracked chassis, docked upper module and two manipulators, also sourced from blocked7645. Donor alone cannot certify that whole unit; blocked donor is not authorized.'})
        composites={p for a in m['research_composite_allocations'] for p in a['source_parts']}
        if composites:
            gates.append({'gate':'COMPOSITE_FACTORY_REGISTRATION_REQUIRED','allocations':[
                {'id':a['id'],'canonical':a['canonical_part'],'sourceParts':a['source_parts'],'sourceAnchor':a.get('source_anchor')}
                for a in m['research_composite_allocations']],
                'reason':'Identity is complete; the source anchor alone is not a verified canonical replacement frame. Proxy geometry is omitted from the staged output.'})
        for p in m['included_source_parts']:
            pid=p['source_part'];ref=pid.split(':')[-1];n=native.get(ref)
            if not n:gates.append({'gate':'NATIVE_ROW_REQUIRED','sourcePart':pid});continue
            if pid in composites:suppressed.append(pid);continue
            rows=n['rows'];correction=p.get('required_appearance_correction');cid=p['canonical_identity']
            if len(rows)!=1:
                gates.append({'gate':'FLEX_PROFILE_AND_PATH_REQUIRED','sourcePart':pid,'canonical':cid,'reason':'Converter segment chain is diagnostic, not a verified factory hose profile.'});suppressed.append(pid);continue
            t=rows[0].split();original=t.copy();file=t[14]
            pattern=None
            if isinstance(correction,dict):pattern=correction.get('ldraw_file') or correction.get('pattern_files',{}).get(sid)
            if pattern:t[14]=pattern
            elif 'pr' in cid or 'pat' in cid:
                gates.append({'gate':'VERIFIED_DECORATION_REQUIRED','sourcePart':pid,'canonical':cid,'currentFile':file,'reason':'No verified canonical pattern file assignment in the frozen evidence. Blank/wrong converter decoration is omitted.'});suppressed.append(pid);continue
            elif p['substitution_decision']=='RESEARCH_COMPOSITE_PROXY':
                gates.append({'gate':'FACTORY_REPLACEMENT_FRAME_REQUIRED','sourcePart':pid,'canonical':cid});suppressed.append(pid);continue
            elif correction and (LIBRARY/'parts'/f'{cid}.dat').exists():t[14]=f'{cid}.dat'
            # Canonical historical molds share their documented element origin;
            # use exact physical root where available instead of diagnostic mold.
            elif (LIBRARY/'parts'/f'{cid}.dat').exists() and not p.get('proxy_cluster'):t[14]=f'{cid}.dat'
            if p.get('canonical_color_id') is not None:
                c=str(p['canonical_color_id'])
                if c not in colours:gates.append({'gate':'OFFICIAL_COLOUR_REQUIRED','sourcePart':pid,'colour':c});suppressed.append(pid);continue
                t[1]=colours[c]
            if not (LIBRARY/'parts'/t[14]).exists():
                gates.append({'gate':'PINNED_CANONICAL_MESH_REQUIRED','sourcePart':pid,'file':t[14]});suppressed.append(pid);continue
            parts.append({'sourcePart':pid,'canonicalIdentity':cid,'file':t[14],'row':' '.join(t),
                'normalPolicy':'BFC_FACE_FOR_OPPOSED_SMOOTH_NORMALS' if t[14]=='47844.dat' else 'PRESERVE_VERIFIED_SMOOTH_NORMALS',
                'sourceReferenceRow':' '.join(original),'semanticAssembly':p['semantic_assembly'],'assembly':p['semantic_assembly'],
                'runtimeVisible':True,'proxyCluster':p.get('proxy_cluster'),'appearance':'Pinned official physical root and frozen approved pattern/colour mapping'})
        # Figures whose identity is a factory torso/legs need a verified neutral
        # assembly, not the source pose or missing individual proxy shell.
        figure_parts=[p['sourcePart'] for p in parts if ':figure:' in p['semanticAssembly']]
        if figure_parts:gates.append({'gate':'NEUTRAL_FIGURE_ASSEMBLY_REQUIRED','sourceParts':figure_parts,'reason':'Factory-neutral seated/operating registration and complete verified printed shells required. Source figure pose is not production authority.'})
        payload={'schema':'t084-production-batch-input.v1','key':key,'geometryWorkAuthorized':True,
            'globalProductionAuthorized':False,'productionAccepted':False,'official':str(LIBRARY),
            'expectedDependencies':expected,'verifiedFallbackFiles':{},'parts':parts,
            'inputHashes':{str(q):sha(q) for q in frozen+[source,provenance,archive,AUTH]},
            'includedSourceParts':[p['source_part'] for p in m['included_source_parts']],
            'excludedSourceParts':[p['source_part'] for p in m['excluded_or_pending_source_parts']],
            'omittedUnverifiedSourceParts':suppressed,'blockingGeometryGates':gates,
            'buildPurpose':'ISOLATED_CANONICAL_COMPONENT_DIAGNOSTIC' if gates else 'PRODUCTION_CANDIDATE'}
        write(folder/'input.json',payload)
        entries.append({'key':key,'set':sid,'target':m['target'],'name':model['name'],'status':'STAGED',
            'sourceParts':len(m['included_source_parts']),'canonicalComponentsStaged':len(parts),'blockingGeometryGates':gates})
    assert len(entries)==13 and len({e['key'] for e in entries})==13
    write(OUT/'batch-report.json',{'schema':'t084-production-batch-report.v1','entries':entries,'globalProductionAuthorized':False,'acceptedPilot':auth['acceptedPilot']})
    print('STAGED13: frozen source ledgers; explicit unresolved production gates; exact pinned archive in separate read-only baseline root')
if __name__=='__main__':prepare()
