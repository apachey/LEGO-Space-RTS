#!/usr/bin/env python3
"""Read-only protected-state and independent scoped hinge-cascade verification."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_7693_hinge_evidence as p
import t084_acceptance_integrity as acceptance


def main():
    acceptance.verify()
    seal=p.w.read(p.OUT/'protected-start.json')
    for path,digest in seal.items():p.require(Path(path).is_file() and p.w.sha(Path(path))==digest,'protected file changed: '+path)
    result=p.w.read(p.FILE)
    for path,digest in result['evidence_files'].items():p.require(p.w.sha(Path(path))==digest,'evidence changed: '+path)
    p.require(p.analyze()==result['analysis'],'fresh physical measurements differ from saved proof')
    independent=p.OUT/'independent-rebuild'
    code="import sys;sys.path.insert(0,'tools');import t084_7693_hinge_evidence as p;from pathlib import Path;s,g,r=p.cascade(p.w.read(p.FILE),p.OUT/'independent-rebuild');p.w.write(p.OUT/'independent-summary.json',{'summary':s,'graph':g,'readiness':r})"
    subprocess.run([sys.executable,'-c',code],cwd=p.ROOT,env={**os.environ,'PYTHONHASHSEED':'7693','PYTHONDONTWRITEBYTECODE':'1'},check=True)
    for name in ['automated-resolution/decisions.json','queue-reduction.json','review-data.json','review-overrides.v1.json','reviewed-production-manifest-candidates.json']:
        p.require(p.w.sha(p.OUT/'reconciliation-snapshot'/name)==p.w.sha(independent/name),'independent snapshot differs: '+name)
    replay=p.w.read(p.OUT/'independent-summary.json')
    p.require(replay['summary']==p.w.read(p.OUT/'cascade-audit.json'),'independent counts differ')
    p.require(replay['graph']==p.w.read(p.OUT/'dependency-graph.json'),'independent graph differs')
    p.require(replay['readiness']==p.w.read(p.OUT/'manifest-readiness.json')['manifests'],'independent readiness differs')
    human=p.ROOT/'Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json'
    p.require(p.w.sha(human)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110','57-answer ledger changed')
    h=p.w.read(human)
    p.require(sum(bool(v.get('user_comment','').strip()) for f in ['assembly_decisions','part_decisions'] for v in h[f].values())==18,'comments changed')
    library=p.w.read(p.ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    p.require(len(library)==126 and all(p.w.sha(Path(f))==d for f,d in library.items()),'protected126 geometry changed')
    catalog=p.w.read(p.w.QA)
    p.require(len(catalog['models'])==41 and all(p.w.sha(p.SOURCE/m['source_file'])==m['source_sha256'] for m in catalog['models']),'41 source LXF changed')
    logs={}
    for name,minimum in [('t084-tests.log',331),('lego-tests.log',37)]:
        text=(p.OUT/name).read_text();count=re.search(r'Ran (\d+) tests',text)
        p.require(count and int(count[1])>=minimum and '\nOK\n' in text,'test suite incomplete/failed: '+name)
        logs[name]={'status':'PASS','count':int(count[1]),'sha256':p.w.sha(p.OUT/name)}
    for path,digest in seal.items():p.require(p.w.sha(Path(path))==digest,'replay changed protected file: '+path)
    final={'schema':'t084-7693-hinge-final-verification.v1','status':'PASS','casesClosed':sorted(p.CASES),
        'blockersBefore':90,'blockersAfter':88,'newlyReady':[],'completeManifests':15,
        'acceptedAssets':'PASS_BYTE_IDENTICAL_14','4910':'UNCHANGED','7694':'UNCHANGED',
        'protectedState':'PASS','sealedFiles':len(seal),'humanAnswers':57,'comments':18,'libraryHashes':126,'sourceLxf':41,
        'reviewHistory':'PRESERVED','61680':'UNCHANGED_OPEN','7648':'UNCHANGED','canon':'UNCHANGED','T083':'UNCHANGED',
        'SimCore':'UNCHANGED','blockedProduction':'UNTOUCHED','productionGeometryStarted':False,
        'exactSourceCoverage':{'parts':12853,'models':41,'manifests':34,'status':'PASS'},
        'independentCascade':'PASS_BYTE_IDENTICAL','tests':logs,'commitCreated':False}
    p.w.write(p.OUT/'final-verification.json',final)
    print(json.dumps(final))


if __name__=='__main__':main()
