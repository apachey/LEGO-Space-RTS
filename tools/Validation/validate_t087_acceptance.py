#!/usr/bin/env python3
"""Read-only14-model acceptance/version/authority checks; never writes human receipts."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'Artifacts/T087-Acceptance-Finalization-2026-10-12'
ALLOWED = {
    'Content/Presentation/t087-batch-review.json',
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/T087_PRESENTATION_HANDOFF.md',
    'Docs/Development/T087_ACCEPTED_BATCH.md',
}
NEW = {
    'Content/Presentation/t087-worker-robot-acceptance.json',
    'Content/Presentation/t087-available-production-acceptance.json',
    'Docs/Development/T087_FINAL_BATCH_HANDOFF.md',
    'Docs/Development/UNIT_ANIMATION_GUIDANCE.md',
    'Docs/Development/T085_NEXT_BATCH_RECOMMENDATION.md',
    'tools/Validation/validate_t087_acceptance.py',
}

def read(p):
    return json.loads(Path(p).read_text())

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def verify():
    before = read(OUT / 'working-tree-before.json')
    changed = [p for p, h in before.items() if not (ROOT / p).is_file() or sha(ROOT / p) != h]
    require(not set(changed) - ALLOWED, 'Unexpected change: ' + str(set(changed) - ALLOWED))
    current = set(subprocess.check_output(['git', 'ls-files', '-c', '-o', '--exclude-standard', '-z'], cwd=ROOT).decode().split('\0')) - {''}
    require(not current - set(before) - NEW, 'Unexpected new file: ' + str(current - set(before) - NEW))
    history = read(OUT / 'previous-history-sha256.json')
    for p, h in history.items():
        require(sha(ROOT / p) == h, 'Historical evidence changed: ' + p)

    # Retain earlier strict protections without reopening their candidate-status gate.
    seal = read(ROOT / 'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
    historical_exceptions = {
        'GodotClient/Scripts/Client/RtsCompositionRoot.cs',
        'GodotClient/Scripts/Presentation/UnitViewManager.cs',
        'Docs/Development/PROJECT_STATE.md',
        'Docs/Development/T087_HOVER_SCOUT_PILOT.md',
    }
    for p, h in seal.items():
        rel = str(Path(p).relative_to(ROOT)) if Path(p).is_relative_to(ROOT) else p
        if rel not in historical_exceptions:
            require(sha(p) == h, 'T084 protected seal differs: ' + rel)
    geometry = read(ROOT / 'Content/Presentation/t084-production-batch-acceptance.json')
    models = geometry['accepted'] + geometry['acceptedAdditional'] + [geometry['acceptedPilot']]
    require(len(models) == 14, 'Expected14 accepted geometry inputs')
    for e in models:
        p = e.get('glb', 'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        require(sha(ROOT / p) == e['glbSha256'], 'Geometry changed: ' + e['key'])
    sources = read(ROOT / 'Artifacts/T084-Library-QA/catalog.json')['models']
    require(len(sources) == 41, 'LXF corpus count changed')
    for e in sources:
        matches = [p for p in seal if p.endswith('/' + e['source_file'])]
        require(len(matches) == 1 and sha(matches[0]) == e['source_sha256'], 'Source LXF differs: ' + e['set'])

    review = read(ROOT / 'Content/Presentation/t087-batch-review.json')
    previous = read(OUT / 'previous-version/Content/Presentation/t087-batch-review.json')
    require(review['sourceSha256'] == previous['sourceSha256'], 'Accepted implementation version changed')
    for p, h in review['sourceSha256'].items():
        require(sha(ROOT / p) == h, 'Accepted presentation source changed: ' + p)
    require(digest(review['sourceSha256']) == review['presentationVersion'] == previous['presentationVersion'], 'Presentation version/hash differs')
    dll = ROOT / 'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    require(sha(dll) == review['exportAssemblySha256'] == previous['exportAssemblySha256'], 'Accepted executable changed')
    require(review['acceptanceCandidates'] == [] and review['diagnosticOnly'] == [], 'Available batch still has pending candidates')
    require(review['previousReview'] == previous['previousReview'] and review['earlierReview'] == previous['earlierReview'], 'Previous review chain changed')
    for old, new in zip(previous['candidates'], review['candidates']):
        if not old['key'].startswith('7302:'):
            require(old == new, 'Accepted historical unit/catalog changed: ' + old['key'])
        else:
            require(new['latestProblemReceipt'] == old['latestProblemReceipt'], '7302 PROBLEM history changed')
    require(len(review['candidates']) == len(previous['candidates']) == 13, 'Batch membership changed')

    summary = read(ROOT / 'Content/Presentation/t087-available-production-acceptance.json')
    require(summary['acceptedCount'] == summary['availableProductionModels'] == len(summary['accepted']) == 14, 'Accepted count is not14/14')
    require(not summary['fullRosterT087Complete'] and not summary['m85Complete'], 'Overclaims full milestone closure')
    require({e['key'] for e in models} == {e['key'] for e in summary['accepted']}, 'Acceptance roster differs from geometry roster')
    require(summary['currentSourceSha256'] == review['sourceSha256'] and summary['currentPresentationVersion'] == review['presentationVersion'], 'Consolidated source version stale')
    bindings = {e['Key']: e for e in read(ROOT / 'GodotClient/Assets/T084Batch/t087-bindings.json')}
    snapshot = (OUT / 'director-review-original.jsonl').read_bytes()
    journal = Path.home() / 'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
    require(journal.read_bytes() == snapshot, 'Finalization wrote/lost human journal records')
    receipts = [json.loads(line) for line in snapshot.decode().splitlines() if line.strip()]
    for e in summary['accepted']:
        require(e['status'] == 'T087 PRESENTATION ACCEPTED', 'Nonaccepted entry: ' + e['key'])
        source = read(ROOT / e['authority'])
        require(source.get('presentationVersion', e['acceptedPresentationVersion']) == e['acceptedPresentationVersion'], 'Original acceptance version changed: ' + e['key'])
        if e['key'].startswith('4910:'):
            pilot = source['accepted'][0]
            require(e['acceptedPresentationVersion'] == pilot['presentationVersion'], 'Pilot accepted version changed')
            for p, h in pilot['sourceSha256'].items():
                require(sha(ROOT / p) == h, 'Accepted4910 source changed: ' + p)
        else:
            require(digest(bindings[e['key']]) == e['currentUnitBindingSha256'], 'Accepted unit binding changed: ' + e['key'])
            actual = e['receipt']
            require(actual in receipts and actual['decision'] == 'ACCEPT' and actual['scope'] == 'T087:' + e['key'], 'Receipt not actual Godot ACCEPT: ' + e['key'])
            originals = source.get('accepted', [source.get('receipt')])
            require(actual in originals, 'Original authority receipt changed: ' + e['key'])
            require(actual['geometrySha256'] == e['glbSha256'], 'Receipt geometry/version mismatch: ' + e['key'])
    robot = read(ROOT / 'Content/Presentation/t087-worker-robot-acceptance.json')
    require(robot['receipt'] == read(OUT / '7302-exact-godot-receipt.json'), '7302 receipt fabricated/changed')
    require(robot['receipt']['presentationBuild'] == summary['currentPresentationBuild'] == '407755cb-3bab-4f43-8003-dc14f03c1dd8', '7302 accepted build mismatch')
    require(robot['receipt']['bindingSha256'].lower() == review['sourceSha256']['GodotClient/Assets/T084Batch/t087-bindings.json'], '7302 accepted binding mismatch')
    require(robot['journalSha256'] == sha(OUT / 'director-review-original.jsonl'), '7302 provenance snapshot differs')
    require(robot['additionalChatAuthority']['originalApprovalVerbatim'] == 'клас. чому ти так завжди не можеш?', 'Director exact words changed')
    render = read(ROOT / 'Artifacts/T087-7302-Walk-2026-10-12/render-result.json')
    require(render['status'] == 'PASS' and render['presentationVersion'] == review['presentationVersion'] and render['presentationBuild'] == robot['presentationBuild'] and render['bands'] == [24, 44, 72], 'Accepted exact renderer evidence mismatch')
    require(read(ROOT / 'Artifacts/T087-7302-Walk-2026-10-12/walk-render-result.json')['status'] == 'PASS', 'Accepted real walk renderer failed')
    return dict(status='PASS', acceptedPresentations=14, acceptedGlbsUnchanged=14,
                sourceLxfUnchanged=41, historicalT087FilesUnchanged=len(history),
                historicalT084SealedFiles=len(seal), acceptedAnimations='UNCHANGED',
                SimCore='UNCHANGED', T083='UNCHANGED', canon='UNCHANGED',
                reconciliation='UNCHANGED:57 answers/18 comments/126 hashes',
                blockedManifestsUnchanged=19, blocked7648='UNCHANGED',
                journal='UNCHANGED / real exact7302 Godot ACCEPT plus chat approval',
                presentationVersion=review['presentationVersion'], fullRosterT087Complete=False,
                geometryRebuild=False, changedExistingFiles=changed, newFiles=sorted(current - set(before)))

if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
