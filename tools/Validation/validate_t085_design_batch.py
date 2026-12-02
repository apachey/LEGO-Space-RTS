#!/usr/bin/env python3
"""Read-only T085 roster/provenance/completeness and optional protected-state audit."""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'Docs/Development/M85InfrastructureDesign'
EVIDENCE=ROOT/'Artifacts/T085-Design-Batch-2026-10-12'

def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def require(value,message):
    if not value:raise AssertionError(message)
def generator():
    spec=importlib.util.spec_from_file_location('t085_builder',ROOT/'tools/generate-m85-t085-design-review.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def validate(data=None,check_documents=True):
    data=data or read(PACKAGE/'registry.json');assets=data['assets']
    canonical=read(ROOT/'Content/Presentation/SuperScout/roster_identity_baseline.json')['assets']
    expected={a['stableId']:a for a in canonical if a['kind']=='Infrastructure'}
    content=read(ROOT/'Content/PrototypeEntities.json')
    require(len(assets)==31 and len({p['identity']['stableId'] for p in assets})==31,'Expected31 distinct objects')
    require(set(expected)=={p['identity']['stableId'] for p in assets},'Canonical roster mismatch')
    require(set(expected)=={b['stableId'] for b in content['buildingDefinitions']},'Content roster mismatch')
    require(Counter(p['identity']['faction'] for p in assets)=={'RockRaiders':8,'Astronauts':8,'Aliens':6,'Martians':9},'Faction count mismatch')
    require(data['directorAccepted']==0 and not data['productionAuthorized'] and data['productionModels']==0,'Automated acceptance/production claim')
    for p in assets:
        key=p['identity']['stableId'];require(p['identity']==expected[key],'T082 identity drift: '+key)
        require(p['contentBuilding']==next(b for b in content['buildingDefinitions'] if b['stableId']==key),'Mask/exit/balance drift: '+key)
        require(p['contentEntity']==next(e for e in content['entities'] if e['stableId']==key),'Entity drift: '+key)
        require(p['acceptance']=={'status':'REVIEW_PENDING','directorAccepted':False,'productionAuthorized':False,'productionModels':0},'Automatic design acceptance: '+key)
        require(set(p['states'])=={'idle','active','working','disabled','damaged','destroyed'} and all(p['states'].values()),'Incomplete states: '+key)
        sockets={s['name'] for s in p['sockets']}
        require({'Socket_Selection','Socket_Health'}<=sockets,'Common sockets missing: '+key)
        require(set(p['t082Contract']['sockets'])<=sockets,'Inherited sockets missing: '+key)
        require(len(sockets)==len(p['sockets']) and all(s['anchor'] and s['binding'] for s in p['sockets']),'Invalid sockets: '+key)
        require(all(port[1] in sockets and port[0] in {'in','out','service','connection','effect'} and port[2] for port in p['proposal']['ports']),'Unbound transfer point: '+key)
        require(p['productionInputs']==[v for v in content['productionDefinitions'] if key in v['producers']],'Producer mapping mismatch: '+key)
        require(p['researchBindings']==[v for v in content['researchDefinitions'] if v['sourceBuilding']==key],'Research mismatch: '+key)
        if p['contentBuilding'].get('productionExit'):require(any(s in sockets for s in ['Socket_ProductionExit','Socket_CrewExit']),'Missing production exit: '+key)
        require(all(v['name'] and v['parent'] and v['motion'] and v['driver'] and v['axis'] and v['limit'] for v in p['pivots']),'Incomplete articulation: '+key)
        require(len({v['name'] for v in p['pivots']})==len(p['pivots']),'Duplicate pivot: '+key)
        for ref in p['visualReferences']:require(sha(ROOT/ref['file'])==ref['sha256'],'Reference changed: '+ref['file'])
        for path,digest in p['sourceHashes'].items():require(sha(ROOT/path)==digest,'Source changed: '+path)
        require(len(p['sourceEvidence'])==len(p['identity']['sourceSets']),'Missing source set: '+key)
        for binding in p['eventBindings']:
            require((ROOT/binding['source']).is_file(),'Missing binding source: '+key)
            require(binding['authority'] in {'AVAILABLE_PRESENTATION_SNAPSHOT','EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT'},'Invented gameplay API: '+key)
            if binding['authority'].startswith('EXISTING'):require(binding.get('limitation'),'Concealed binding gap: '+key)
        require(all(v['class'] in {'BLOCKING_NOW','BLOCKING_LATER','DIAGNOSTIC'} for v in p['dependencies']),'Unclassified gate')
        for field in ['purpose','donor','layout','mechanism','idle','disabled','damage','constraint','confusion']:
            require(len(p['proposal'][field])>=60,'Placeholder '+field+': '+key)
    by={p['identity']['stableId']:p for p in assets}
    solar=by['building.ast.solar_energy_array']
    require('completed_composition_review.json' in ' '.join(solar['authorityOverrides']) and 'шість' in solar['proposal']['donor'],'Solar accepted six-panel authority missing')
    require(len(by['building.ali.etx_defense_node']['visualReferences'])==2,'ETX variant visual missing')
    require({'Socket_Link01','Socket_Link05','Socket_Link06'}<={s['name'] for s in by['building.mar.aero_tube_hangar']['sockets']},'Hangar researched channel missing')
    require('Socket_Link04' in {s['name'] for s in by['building.mar.settlement_station']['sockets']},'Settlement researched channel missing')
    require('1×1' in by['building.mar.aero_tube_link']['proposal']['layout'],'Tube variable route extent concealed')
    require('baseline4/expanded6' in json.dumps(by['building.ali.resonance_core']['eventBindings']),'Wrong crystal slot source')
    require(len({p['proposal']['mechanism'] for p in assets})==31,'Universal mechanism template')
    require(len({p['proposal']['diagramKind'] for p in assets})>=25,'Generic mechanism diagrams')
    if check_documents:
        for name,value in generator().outputs().items():
            path=PACKAGE/name;require(path.is_file() and path.read_text()==value,'Stale generated document: '+name)
            if name.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+)\)',value):
                    if not link.startswith(('http:','https:')):require((path.parent/unquote(link)).is_file(),'Broken document link: '+name+' '+link)
            if name.endswith('.svg'):require('NON-AUTHORITATIVE FOR APPEARANCE' in value,'Misrepresented schematic')
        page=(PACKAGE/'review.html').read_text()
        for feature in ['lang="uk"','id="prev"','id="next"','id="accept"','id="problem"','id="comment"','id="progress"','id="compare"','designVersion','beforeunload']:
            require(feature in page,'Missing shared-review feature: '+feature)
        require(not list(PACKAGE.rglob('*.glb')) and not list(PACKAGE.rglob('*.blend')),'Unauthorized production geometry')
    return {'status':'PASS','canonicalObjects':31,'factions':dict(Counter(p['identity']['faction'] for p in assets)),'statePackages':31,'socketPackages':31,'sourceAndContentConsistency':'PASS','directorAccepted':0,'productionModels':0}

def protect():
    before=read(EVIDENCE/'protected-start.json');bootstrap=read(EVIDENCE/'bootstrap.json');changed=[]
    allowed=set(bootstrap['allowedExistingEdits'])
    for path,digest in before.items():
        if path not in allowed and (not (ROOT/path).is_file() or sha(ROOT/path)!=digest):changed.append(path)
    require(not changed,'Protected files changed: '+str(changed))
    tracked=set(filter(None,subprocess.check_output(['git','ls-files','-c','-o','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')))
    new=tracked-set(before);allowedFiles=set(bootstrap['allowedNewFiles'])
    require(all(p in allowedFiles or any(p.startswith(prefix) for prefix in bootstrap['allowedNewPrefixes']) for p in new),'Unexpected new tracked/untracked file: '+str(new-allowedFiles))
    require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()==bootstrap['head'],'HEAD changed')
    require(subprocess.check_output(['git','branch','--show-current'],cwd=ROOT).decode().strip()==bootstrap['branch'],'Branch changed')
    human=ROOT/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json'
    require(sha(human)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110','Frozen57-answer ledger changed')
    h=read(human);require(sum(bool(v.get('user_comment','').strip()) for f in ['assembly_decisions','part_decisions'] for v in h[f].values())==18,'18 comments changed')
    library=read(ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    require(len(library)==126 and all(sha(Path(p))==digest for p,digest in library.items()),'126 protected hashes changed')
    catalog=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models'];source=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
    require(len(catalog)==41 and all(sha(source/p['source_file'])==p['source_sha256'] for p in catalog),'41 source LXF changed')
    geom=read(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
    geometry=geom['accepted']+geom['acceptedAdditional']+[geom['acceptedPilot']]
    require(len(geometry)==14,'Accepted production count changed')
    for e in geometry:
        path=e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        require(sha(ROOT/path)==e['glbSha256'],'Accepted GLB changed: '+path)
    acceptance=read(ROOT/'Content/Presentation/t087-available-production-acceptance.json')
    require(acceptance['acceptedCount']==14 and not acceptance['fullRosterT087Complete'] and not acceptance['m85Complete'],'T087 acceptance drift')
    for path,digest in acceptance['currentSourceSha256'].items():require(sha(ROOT/path)==digest,'Accepted animation changed: '+path)
    return {'status':'PASS','protectedFiles':len(before),'geometry':14,'acceptedPresentation':14,'humanAnswers':57,'humanComments':18,'protectedLibraryHashes':126,'sourceLxf':41,'7302':'7302-walk-v6 unchanged','canonImpact':'NONE','headUnchanged':True}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--protected',action='store_true');args=parser.parse_args();result=validate()
    if args.protected:result['protectedState']=protect()
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
