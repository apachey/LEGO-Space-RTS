#!/usr/bin/env python3
"""Version the bounded Oct12 follow-up; import only actual director receipts."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-Correction-2026-10-12'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def main():
    feedback=json.loads((OUT/'director-feedback.json').read_text())
    old=json.loads((OUT/'previous-version/Content/Presentation/t087-batch-review.json').read_text())
    accepted=[r for r in feedback['records'] if r['decision']=='ACCEPT']
    assert len(accepted)==9 and len({r['scope'] for r in accepted})==9
    authority=next(r for r in feedback['records'] if r['decision']=='PROBLEM' and ':7302:' in r['scope'])
    assert authority['comment']=='A' and authority['presentationRevision']=='director-correction-v3'
    receipt=dict(schema='t087-director-acceptance.v1',presentationVersion=feedback['presentationVersion'],
                 journalSha256=feedback['sourceSha256'],accepted=accepted,
                 motionAuthority7302=dict(receipt=authority,choice='A',
                     label='Почергове бокове перенесення опори + ковзання вперед',
                     acceptance='PENDING / motion choice only'))
    write(ROOT/'Content/Presentation/t087-batch-director-acceptance-2026-10-12.json',receipt)
    review=json.loads((ROOT/'Content/Presentation/t087-batch-review.json').read_text())
    review['sourceSha256']['GodotClient/Assets/T084Batch/t087-review-scope.json']=sha(ROOT/'GodotClient/Assets/T084Batch/t087-review-scope.json')
    review['sourceSha256']={p:sha(ROOT/p) for p in review['sourceSha256']}
    review['presentationVersion']=hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assembly=ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    review['exportAssemblySha256']=sha(assembly)
    review['presentationRevision']=review['reviewRevision']='director-followup-v4'
    review['previousReview']=dict(presentationVersion=old['presentationVersion'],decision='9 ACCEPT / 3 PROBLEM / 4920 NO NEW DECISION',
                                 preservedCatalog='Artifacts/T087-Correction-2026-10-12/previous-version/Content/Presentation/t087-batch-review.json',
                                 feedback='Artifacts/T087-Correction-2026-10-12/director-feedback.json',priorReview=old['previousReview'])
    review['batchReadiness']='13 TECHNICALLY READY / 4 PENDING REVIEW / 9 EXACT PREVIOUS VERSION ACCEPTED'
    review['blockingProblem']=None
    review['diagnosticOnly']=[]
    review['acceptanceCandidates']=[]
    for c in review['candidates']:
        c['technicalReadiness']='READY'
        r=next((r for r in accepted if r['scope']=='T087:'+c['key']),None)
        if r:
            c['decision']='T087 PRESENTATION ACCEPTED / EXACT PREVIOUS VERSION'
            c['acceptedPresentationVersion']=old['presentationVersion']
            c['acceptedReceipt']=r
            c['currentUnitProfileAndBinding']='UNCHANGED / regression required'
        else:
            c['decision']='PENDING';review['acceptanceCandidates'].append(c['key'])
    review['decisions']='Historical nine ACCEPT receipts preserved at exact old version; four pending candidates; no automatic acceptance'
    write(ROOT/'Content/Presentation/t087-batch-review.json',review)
    print('Recorded 9 exact-version ACCEPT receipts; choiceA authority; 4 pending candidates; version',review['presentationVersion'])
if __name__=='__main__':main()
