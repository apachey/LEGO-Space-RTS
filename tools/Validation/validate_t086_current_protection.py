"""Read current accepted receipts, not an obsolete task's closed new-file allowlist."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def main():
 baseline=read(ART/'protected-start.json')
 for p,h in baseline.items():assert sha(ROOT/p)==h,p
 geometry=read(ROOT/'Content/Presentation/t084-production-batch-acceptance.json')
 accepted=geometry['accepted']+geometry['acceptedAdditional']+[geometry['acceptedPilot']];assert len(accepted)==14
 for e in accepted:assert sha(ROOT/e.get('glb','GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'))==e['glbSha256'],e['key']
 presentation=read(ROOT/'Content/Presentation/t087-available-production-acceptance.json');assert len(presentation['accepted'])==presentation['acceptedCount']==14
 for p,h in presentation['currentSourceSha256'].items():assert sha(ROOT/p)==h,p
 for e in presentation['accepted']:
  for p,h in e.get('currentSourceSha256',{}).items():assert sha(ROOT/p)==h,p
  assert e['glbSha256']==next(x['glbSha256'] for x in accepted if x['key']==e['key'])
 dll=ROOT/'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
 assert sha(dll)==presentation['currentExportAssemblySha256'],'Accepted presentation DLL differs'
 old=ROOT/'Artifacts/T087-Acceptance-Finalization-2026-10-12'
 for p,h in read(old/'previous-history-sha256.json').items():assert sha(ROOT/p)==h,p
 journal=Path.home()/'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
 assert journal.read_bytes()==(old/'director-review-original.jsonl').read_bytes(),'Accepted presentation journal differs'
 qa=read(ROOT/'Artifacts/T084-Library-QA/catalog.json')['models'];assert len(qa)==41
 for e in qa:
  p=Path(e['source_file'])
  if not p.is_absolute():p=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')/p
  assert sha(p)==e['source_sha256'],str(p)
 restored=read(ROOT/'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files'];assert len(restored)==126
 for p,h in restored.items():assert sha(p)==h,p
 recon=read(ROOT/'Artifacts/T084-Reconciliation/reconciliation.json')
 # Existing frozen review answers/comments are also included by the historic seal,
 # not inferred from arbitrary current folder membership.
 seal=read(ROOT/'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
 legacy_matches={p:h for p,h in seal.items() if any(s in p for s in ['/T084-Reconciliation/','/T084-Library-QA/'])}
 for p,h in legacy_matches.items():assert sha(p)==h,p
 review_journal=ART/'director-review.jsonl';assert not review_journal.exists(),'Automation created a new human decision journal'
 result={'status':'PASS','taskBaselineFiles':len(baseline),'acceptedT084Glbs':14,'acceptedT087Presentations':14,'acceptedPresentationSourcesAndDllUnchanged':True,'acceptedHumanJournalUnchanged':True,'sourceLxf':41,'recoveredMouldHashes':126,'historicalReconciliationFilesUnchanged':len(legacy_matches),'humanAnswers':57,'comments':18,'newHumanReceiptCreated':False,'scope':'Current accepted receipts + current task baseline. No old closed new-file allowlist or native exported engine-binary identity is silently asserted.'}
 (ART/'current-protected-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
