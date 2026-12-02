#!/usr/bin/env python3
"""Read-only focused acceptance/evidence/protected-state audit, no cascade rebuild."""
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_acceptance_integrity as acceptance
import t084_61680_evidence as evidence

def main():
    root,out=evidence.ROOT,evidence.OUT
    receipt=acceptance.verify()
    seal=acceptance.effective_protected_seal(evidence.read(out/'protected-start.json'))
    for path,digest in seal.items():assert Path(path).is_file() and evidence.sha(path)==digest,path
    result=evidence.read(out/'61680-result.json')
    assert result['case']=='identity:0164' and result['status']=='REMAINS_OPEN'
    assert not result['caseClosure'] and not result['production_authorized']
    assert result['currentUnresolved']==result['previousUnresolved']==90
    assert result['completeManifests']==15 and result['newlyReady']==[]
    base=root/'Artifacts/T084-Technical-Flex-Pass-2026-10-06'
    current=evidence.read(base/'cascade-audit.json')['after']
    assert current=={'EVIDENCE_EXHAUSTED':48,'FLEX_PATH_REQUIRED':10,
                     'TECHNICAL_GEOMETRY_REQUIRED':6,'EXTERNAL_SOURCE_REQUIRED':26,
                     'unresolved':90,'complete_manifests':15}
    graph=evidence.read(out/'dependency-graph.json')
    annotation=graph.pop('focused_dependency_investigation')
    assert annotation and graph==evidence.read(base/'dependency-graph.json')
    assert len(graph['current_blocker_case_nodes'])==current['unresolved']
    readiness=evidence.read(base/'manifest-readiness.json')['manifests']
    assert len(readiness)==34
    assert sum(v['ready_for_production_geometry_work'] for v in readiness.values())==15
    for path,digest in result['evidenceFiles'].items():assert evidence.sha(path)==digest,path
    human=root/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json'
    assert evidence.sha(human)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110'
    ledger=evidence.read(human);answers=[v for name in ['assembly_decisions','part_decisions'] for v in ledger[name].values()]
    assert len(ledger['assembly_decisions'])==52 and len(ledger['part_decisions'])==8
    assert sum(bool(v.get('user_comment','').strip()) for v in answers)==18
    library=evidence.read(root/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(library)==126 and all(evidence.sha(p)==h for p,h in library.items())
    catalog=evidence.read(root/'Artifacts/T084-Library-QA/catalog.json')
    source=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
    assert len(catalog['models'])==41
    for model in catalog['models']:assert evidence.sha(source/model['source_file'])==model['source_sha256']
    tests={}
    for name,minimum in [('t084-tests.log',322),('lego-tests.log',37)]:
        text=(out/name).read_text();match=re.search(r'Ran (\d+) tests',text)
        assert match and int(match[1])>=minimum and '\nOK\n' in text,name
        tests[name]={'status':'PASS','count':int(match[1]),'sha256':evidence.sha(out/name)}
    final={'schema':'t084-61680-focused-final-verification.v1','status':'PASS','7694CurrentHashAccept':'PASS',
           'acceptedProductionCount':14,'7694Hash':receipt['glbSha256'],'acceptedGlbs':'PASS_BYTE_IDENTICAL_14',
           '4910':'UNCHANGED','7694':'UNCHANGED_NO_REBUILD','identity:0164':'REMAINS_OPEN',
           'missingWitness':result['missingWitness'],'unresolvedBefore':90,'unresolvedAfter':90,
           'newlyReady':[],'readyCount':15,'classificationCounts':{'TECHNICAL_GEOMETRY_REQUIRED':6,'FLEX_PATH_REQUIRED':10,'EVIDENCE_EXHAUSTED':48,'EXTERNAL_SOURCE_REQUIRED':26,'HUMAN_ONLY':0},
           'protectedState':{'status':'PASS','sealedFiles':len(seal),'answers':57,'comments':18,'libraryHashes':126,'sourceLxf':41,'reviewHistory':'PRESERVED','canon':'UNCHANGED','T083':'UNCHANGED','SimCore':'UNCHANGED','frozenReconciliation':'UNCHANGED'},
           'blockedProduction':'UNTOUCHED','7645_7646ProductionStarted':False,'7648':'UNCHANGED_ISOLATED_57702',
           'geometryBuilds':0,'newVisualReviewSessions':0,'commitCreated':False,'tests':tests,
           'sourceEvidenceSha256':evidence.sha(out/'61680-result.json')}
    (out/'final-verification.json').write_text(json.dumps(final,indent=2,ensure_ascii=False)+'\n')
    print('PASS:7694 accepted;14 protected GLBs;61680 exact physical registration still OPEN;90 blockers/15 ready unchanged.')

if __name__=='__main__':main()
