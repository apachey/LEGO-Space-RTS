#!/usr/bin/env python3
"""Append exact director receipts; version only the bounded second inspection."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T087-Correction-2026-10-12-R2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def main():
    feedback=json.loads((OUT/'director-feedback.json').read_text())
    old=json.loads((OUT/'previous-version/Content/Presentation/t087-batch-review.json').read_text())
    records=feedback['records'];accepts=[r for r in records if r['decision']=='ACCEPT'];problems=[r for r in records if r['decision']=='PROBLEM']
    assert len(records)==12 and len(accepts)==2 and len(problems)==2
    assert {r['scope'].split(':')[1] for r in accepts}=={'1277','4920'}
    assert {r['scope'].split(':')[1]:r['comment'] for r in problems}=={'4940':'майже воно: він занадто різко скаче на анімації','7302':'він повинен рухатись саме ногами, зараз як метелик — це неправильно'}
    assert feedback['presentationVersion']==old['presentationVersion']=='5dfe8541171cf5d97ae237ef682b76f7cdfad7c2a6976f4a5da743dd64e45594'
    assert all(r['presentationRevision']=='director-followup-v4' and r['presentationBuild']=='afa48309-9c6d-419d-9718-915b7331ae4d' and r['bindingSha256'].lower()==old['sourceSha256']['GodotClient/Assets/T084Batch/t087-bindings.json'] for r in records)
    write(ROOT/'Content/Presentation/t087-batch-director-acceptance-2026-10-12-R2.json',dict(schema='t087-director-acceptance.v1',presentationVersion=old['presentationVersion'],journalSha256=feedback['sourceSha256'],accepted=accepts,problems=problems,robot7302='Option A rejected by latest inspection; no approval of B or new joint axes'))
    review=json.loads((ROOT/'Content/Presentation/t087-batch-review.json').read_text())
    review['sourceSha256']={p:sha(ROOT/p) for p in review['sourceSha256']}
    review['presentationVersion']=hashlib.sha256(json.dumps(review['sourceSha256'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    review['exportAssemblySha256']=sha(ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll')
    review['presentationRevision']=review['reviewRevision']='director-followup-v5'
    review['previousReview']=dict(presentationVersion=old['presentationVersion'],decision='2 ACCEPT / 2 PROBLEM appended; previous nine ACCEPT retained',preservedCatalog='Artifacts/T087-Correction-2026-10-12-R2/previous-version/Content/Presentation/t087-batch-review.json',feedback='Artifacts/T087-Correction-2026-10-12-R2/director-feedback.json',priorReview=old['previousReview'])
    review['batchReadiness']='12 TECHNICALLY READY / 11 EXACT VERSION ACCEPTED / 4940 PENDING / 7302 ARCHITECTURE REVIEW REQUIRED'
    review['blockingProblem']='7302: latest director rejects lateral-glide A; accepted Z-axis hinges cannot articulate a forward step; B is not approved'
    review['diagnosticOnly']=[];review['acceptanceCandidates']=[]
    for c in review['candidates']:
        receipt=next((r for r in accepts if r['scope']=='T087:'+c['key']),None)
        if receipt:
            c.update(decision='T087 PRESENTATION ACCEPTED / EXACT PREVIOUS VERSION',acceptedPresentationVersion=old['presentationVersion'],acceptedReceipt=receipt,currentUnitProfileAndBinding='UNCHANGED / regression required')
        if c['key'].startswith('7302:'):
            c.update(decision='ARCHITECTURE REVIEW REQUIRED',technicalReadiness='BLOCKED',latestProblemReceipt=next(r for r in problems if ':7302:' in r['scope']))
            review['diagnosticOnly'].append(c['key'])
        elif c['key'].startswith('4940:'):
            c.update(decision='PENDING',technicalReadiness='READY',latestProblemReceipt=next(r for r in problems if ':4940:' in r['scope']))
            review['acceptanceCandidates'].append(c['key'])
    review['decisions']='Eleven director ACCEPTs retained at exact inspected versions; 4940 correction pending; 7302 diagnostic only. No automatic acceptance.'
    write(ROOT/'Content/Presentation/t087-batch-review.json',review)
    print('Recorded 1277/4920 exact-version ACCEPT; 4940 pending;7302 isolated; version',review['presentationVersion'])
if __name__=='__main__':main()
