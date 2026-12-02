"""Verify the explicit current-hash7694 acceptance, preserving historical seals."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Artifacts/T084-61680-Focused-Pass-2026-10-06'

def read(path):
    return json.loads(Path(path).read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify():
    receipt = read(OUT / '7694-acceptance-receipt.json')
    assert receipt['decision'] == 'ACCEPT'
    assert receipt['glbSha256'] == '58029d3320384b79bb0fd9f6c69a59d4d1877fe920e8345d0a08454a883264a4'
    assert sha(ROOT / receipt['glb']) == receipt['glbSha256']
    assert receipt['receiptKey'] == receipt['key'] + '@' + receipt['glbSha256']
    snapshot = ROOT / receipt['snapshot']
    assert sha(snapshot) == sha(receipt['source']) == receipt['sourceSha256']
    decisions = read(snapshot)
    assert decisions[receipt['receiptKey']] == 'ACCEPT'
    previous = read(ROOT / 'Artifacts/T084-7694-Decoration-Correction/director-review-start.json')
    assert all(decisions[k] == value for k, value in previous.items())
    assert set(decisions) - set(previous) == {receipt['receiptKey']}
    authority = read(ROOT / 'Content/Presentation/t084-production-batch-acceptance.json')
    before = read(OUT / 'before-t084-production-batch-acceptance.json')
    old = copy.deepcopy(authority)
    for key in ['acceptedAdditional', 'acceptedProductionCount', 'additionalAcceptanceAuthority']:
        old.pop(key)
    old['acceptedIncludingPilotCount'] = before['acceptedIncludingPilotCount']
    old['historicalProblemReceiptsPreserved'] = before['historicalProblemReceiptsPreserved']
    assert old == before, 'original batch authority changed'
    assert authority['acceptedIncludingPilotCount'] == authority['acceptedProductionCount'] == 14
    assert len(authority['accepted']) == 12 and len(authority['acceptedAdditional']) == 1
    extra = authority['acceptedAdditional'][0]
    for key in ['key', 'glb', 'glbSha256', 'receiptKey', 'decision', 'source', 'sourceSha256', 'snapshot']:
        assert extra[key] == receipt[key], key
    assert extra['status'] == 'DIRECTOR_VISUAL_ACCEPTED' and extra['visualReviewRequired'] is False
    for asset in authority['accepted'] + authority['acceptedAdditional']:
        assert sha(ROOT / asset['glb']) == asset['glbSha256']
        assert decisions[asset['receiptKey']] == 'ACCEPT'
    pilot = ROOT / 'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'
    assert sha(pilot) == authority['acceptedPilot']['glbSha256']
    # Permit only acceptance metadata; compare all remaining vehicle/QA fields.
    path = ROOT / 'Content/Presentation/Assets/unit.astronauts.t3_trike.asset.json'
    asset = read(path)
    baseline = read(OUT / 'before-unit.astronauts.t3_trike.asset.json')
    assert asset['directorVisualAccepted'] is True
    assert asset['directorAcceptance']['receiptKey'] == receipt['receiptKey']
    original = copy.deepcopy(asset)
    original.pop('directorAcceptance')
    original['directorVisualAccepted'] = baseline['directorVisualAccepted']
    original['productionGeometryQa']['unitForwardSeatingFootprintAppearance'] = baseline['productionGeometryQa']['unitForwardSeatingFootprintAppearance']
    original['runtimeValidation']['directorVisualAcceptance'] = baseline['runtimeValidation']['directorVisualAcceptance']
    assert original == baseline, 'geometry/runtime metadata changed beyond acceptance'
    ledger = read(ROOT / 'GodotClient/Assets/T084Batch/review-7694.json')
    original = copy.deepcopy(ledger)
    assert len(ledger) == 1 and ledger[0]['ReviewEligible'] is False
    assert ledger[0]['DirectorVisualAccepted'] and ledger[0]['DirectorDecision'] == 'ACCEPT'
    original[0].pop('DirectorVisualAccepted'); original[0].pop('DirectorDecision')
    original[0]['ReviewEligible'] = True
    assert original == read(OUT / 'before-review-7694.json')
    return receipt

def effective_protected_seal(historical):
    """Adapt only explicitly authorized later receipts/metadata, never rewrite seals."""
    receipt = verify()
    seal = dict(historical)
    changes = read(OUT / 'authorized-acceptance-metadata-changes.json')
    for path, change in changes.items():
        assert sha(path) == change['after']
        if path in seal:
            assert seal[path] == change['before'], 'unrecognized previous metadata baseline'
            seal[path] = change['after']
    path = receipt['source']
    if path in seal and seal[path] != receipt['sourceSha256']:
        snapshots = [ROOT / 'Artifacts/T084-7694-Decoration-Correction/director-review-start.json',
                     ROOT / 'Artifacts/T084-Production-Batch/director-review-final-41c173232650.json']
        baseline = next(p for p in snapshots if sha(p) == seal[path])
        previous, current = read(baseline), read(path)
        assert all(current[k] == value for k, value in previous.items())
        allowed = {receipt['receiptKey'], '7694:unit.astronauts.t3_trike@4854e258484bdfd83a5d75517036e5f4bb552d3c66c6e8d63a3f72a4a012fd51'}
        assert set(current) - set(previous) <= allowed
        seal[path] = receipt['sourceSha256']
    return seal

if __name__ == '__main__':
    receipt = verify()
    print('PASS:14 current accepted GLBs unchanged;7694 exact-hash ACCEPT; previous PROBLEM/history intact.')
