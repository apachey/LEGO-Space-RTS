"""Promote complete candidates only after a hash-matched real Godot smoke.

Incomplete entries remain isolated. No director acceptance is generated.
"""
import argparse,re,subprocess,sys
from prepare import ROOT,OUT,read,write,sha
from build import stage_review

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--godot-log',type=str,required=True);a=ap.parse_args()
    path=ROOT/a.godot_log;text=path.read_text();report=read(OUT/'batch-report.json')
    assert 'T084 BATCH SMOKE: PASS' in text and 'T084 BATCH REVIEW ROUTING: PASS' in text
    assert not re.search(r'T084 BATCH IMPORT: .* FAIL',text)
    imports={}
    for entry in report['entries']:
        if entry['blockingGeometryGates']:continue
        assert entry['componentQa']['status']=='PASS' and entry['deterministicRebuild']=='PASS'
        digest=sha(OUT/entry['set']/'canonical-components.glb')
        assert re.search(r'T084 BATCH IMPORT: '+re.escape(entry['key'])+r' PASS parses=2 editor=identical sha256=[0-9a-f]{64} glbSha256='+digest,text,re.I)
        imports[entry['key']]=digest
    assert imports,'No complete imported candidates'
    write(OUT/'godot-complete-import-receipt.json',{'schema':'t084-complete-import-receipt.v1','status':'PASS','log':str(path.relative_to(ROOT)),'logSha256':sha(path),'imports':imports,'directorAcceptanceGenerated':False})
    validation=[sys.executable,str(ROOT/'tools/Validation/validate_t084_production_batch.py')]
    if report.get('secondReviewSets'):validation.extend(['--sets',','.join(report['secondReviewSets'])])
    result=subprocess.run(validation,cwd=ROOT)
    assert result.returncode in [0,2]
    final=read(OUT/'batch-report.json')
    assert all(e['productionQa']=='PASS' for e in final['entries'] if not e['blockingGeometryGates'])
    stage_review(final)
    print('Second review candidates',len(final.get('secondReviewSets',[])),'; locked accepted',len(final.get('acceptedLockedSets',[])),'; imports',len(imports),'; director acceptance pending')
if __name__=='__main__':main()
