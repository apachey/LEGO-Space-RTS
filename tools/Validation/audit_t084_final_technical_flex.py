#!/usr/bin/env python3
"""Read-only final13 evidence replay, independent cascade and integrity audit."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_final_technical_flex as p
import t084_acceptance_integrity as acceptance


def main():
    acceptance.verify()
    seal=p.w.read(p.OUT/'protected-start.json')
    for path,digest in seal.items():p.require(p.w.sha(Path(path))==digest,'protected file changed: '+path)
    result=p.w.read(p.FILE)
    for path,digest in result['evidence_files'].items():p.require(p.w.sha(Path(path))==digest,'evidence bytes changed: '+path)
    p.require(p.analyze()==result,'independent source/physical measurement replay differs')
    code="import sys;sys.path.insert(0,'tools');import t084_final_technical_flex as p;s,g,r=p.cascade(p.w.read(p.FILE),p.OUT/'independent-rebuild');p.w.write(p.OUT/'independent-summary.json',{'summary':s,'graph':g,'readiness':r})"
    subprocess.run([sys.executable,'-c',code],cwd=p.ROOT,
                   env={**os.environ,'PYTHONHASHSEED':'73127649','PYTHONDONTWRITEBYTECODE':'1'},check=True)
    for name in ['automated-resolution/decisions.json','queue-reduction.json','review-data.json','review-overrides.v1.json','reviewed-production-manifest-candidates.json']:
        p.require(p.w.sha(p.OUT/'reconciliation-snapshot'/name)==p.w.sha(p.OUT/'independent-rebuild'/name),
                  'independent cascade bytes differ: '+name)
    replay=p.w.read(p.OUT/'independent-summary.json')
    p.require(replay['summary']==p.w.read(p.OUT/'cascade-audit.json'),'independent counts differ')
    p.require(replay['graph']==p.w.read(p.OUT/'dependency-graph.json'),'independent graph differs')
    p.require(replay['readiness']==p.w.read(p.OUT/'manifest-readiness.json')['manifests'],'independent readiness differs')
    for name in ['queue-reduction.json','reviewed-production-manifest-candidates.json','review-overrides.v1.json']:
        p.require(p.w.sha(p.OUT/'reconciliation-snapshot'/name)==p.w.sha(p.PRIOR/name),'prior source/manifest/ownership bytes differ')
    human=p.ROOT/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json'
    p.require(p.w.sha(human)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110','frozen57-answer ledger changed')
    h=p.w.read(human)
    p.require(sum(bool(v.get('user_comment','').strip()) for f in ['assembly_decisions','part_decisions'] for v in h[f].values())==18,'18 comments changed')
    library=p.w.read(p.ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    p.require(len(library)==126 and all(p.w.sha(Path(f))==d for f,d in library.items()),'protected126 hashes differ')
    catalog=p.w.read(p.w.QA)
    p.require(len(catalog['models'])==41 and all(p.w.sha(p.SOURCE/m['source_file'])==m['source_sha256'] for m in catalog['models']),'41 source LXF differ')
    logs={}
    for name,minimum in [('t084-tests.log',345),('lego-tests.log',37)]:
        text=(p.OUT/name).read_text();count=re.search(r'Ran (\d+) tests',text)
        p.require(count and int(count[1])>=minimum and '\nOK\n' in text,'test suite failed/incomplete: '+name)
        logs[name]={'status':'PASS','count':int(count[1]),'sha256':p.w.sha(p.OUT/name)}
    workflow=(p.OUT/'workflow.log').read_text()
    p.require('VERIFICATION: PASS' in workflow and 'Blocking failures: 0' in workflow,
              'targeted workflow failed/incomplete')
    logs['workflow.log']={'status':'PASS','profile':'targeted workflow','sha256':p.w.sha(p.OUT/'workflow.log')}
    for path,digest in seal.items():p.require(p.w.sha(Path(path))==digest,'verification changed protected file: '+path)
    final={'schema':'t084-final-13-technical-flex-verification.v1','status':'PASS',
        'investigatedCases':13,'closedCases':[],'blockersBefore':88,'blockersAfter':88,
        'technicalGeometryBefore':4,'technicalGeometryAfter':4,'flexBefore':10,'flexAfter':10,
        'newlyReady':[],'completeManifests':15,'acceptedAssets':'PASS_BYTE_IDENTICAL_14','4910':'UNCHANGED','7694':'UNCHANGED',
        'protectedState':'PASS','sealedFiles':len(seal),'humanAnswers':57,'comments':18,'libraryHashes':126,'sourceLxf':41,
        'reviewHistory':'PRESERVED','61680':'UNCHANGED_NOT_REINVESTIGATED','7648':'UNCHANGED_NOT_REINVESTIGATED',
        'canon':'UNCHANGED','T083':'UNCHANGED','SimCore':'UNCHANGED','blockedProduction':'UNTOUCHED',
        'productionGeometryStarted':False,'visualReviewStarted':False,
        'exactSourceCoverage':{'parts':12853,'models':41,'manifests':34,'status':'PASS'},
        'independentMeasurements':'PASS','independentCascade':'PASS_BYTE_IDENTICAL',
        'tests':logs,'commitCreated':False}
    p.w.write(p.OUT/'final-verification.json',final);print(json.dumps(final))


if __name__=='__main__':main()
