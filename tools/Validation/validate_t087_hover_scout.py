#!/usr/bin/env python3
"""Read-only scope/protected-state check against this pilot's initial working tree."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'Artifacts/T087-4910-Pilot'
ALLOWED = {
    'GodotClient/Scripts/Presentation/HoverScoutProductionView.cs',
    'GodotClient/Scripts/Presentation/UnitViewManager.cs',
    'GodotClient/Scripts/Client/RtsCompositionRoot.cs',
    'Docs/Development/PROJECT_STATE.md',
}
NEW_ALLOWED = {
    'Docs/Development/T087_HOVER_SCOUT_PILOT.md',
    'GodotClient/Scripts/Client/T087HoverScoutReview.cs',
    'GodotClient/Scripts/Client/T087HoverScoutReview.cs.uid',
    'GodotClient/Scripts/Client/T087HoverScoutChecks.cs',
    'GodotClient/Scripts/Client/T087HoverScoutChecks.cs.uid',
    'tools/Validation/validate_t087_hover_scout.py',
    'tools/test-t087-pilot.sh',
    'tools/write-t087-launcher.sh',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    baseline = json.loads((OUT / 'working-tree-before.json').read_text())
    changed = [path for path, digest in baseline.items() if not (ROOT / path).is_file() or sha(ROOT / path) != digest]
    assert not set(changed) - ALLOWED, 'Unexpected working-tree changes: ' + str(set(changed) - ALLOWED)
    current = set(subprocess.check_output(['git', 'ls-files', '-c', '-o', '--exclude-standard', '-z'], cwd=ROOT).decode().split('\0')) - {''}
    assert not current - set(baseline) - NEW_ALLOWED, 'Unexpected new source files: ' + str(current - set(baseline) - NEW_ALLOWED)
    # Existing final seal covers frozen reconciliation, source ownership, library,
    # all T083 artifacts and production inputs. Do not rerun its cascade/export.
    seal = json.loads((ROOT / 'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json').read_text())
    for path, digest in seal.items():
        relative = str(Path(path).relative_to(ROOT)) if Path(path).is_relative_to(ROOT) else path
        if relative in ALLOWED:
            continue
        assert sha(path) == digest, 'Protected seal differs: ' + relative
    acceptance = json.loads((ROOT / 'Content/Presentation/t084-production-batch-acceptance.json').read_text())
    assets = acceptance['accepted'] + acceptance['acceptedAdditional'] + [acceptance['acceptedPilot']]
    assert len(assets) == 14
    for asset in assets:
        path = asset.get('glb', 'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        assert sha(ROOT / path) == asset['glbSha256'], asset['key']
    sources = json.loads((ROOT / 'Artifacts/T084-Library-QA/catalog.json').read_text())['models']
    assert len(sources) == 41
    for source in sources:
        paths = [p for p in seal if p.endswith('/' + source['source_file'])]
        assert len(paths) == 1 and sha(paths[0]) == source['source_sha256'], source['set']
    result = dict(status='PASS', acceptedGlbs=14, sourceLxf=len(sources), sealedFiles=len(seal),
                  changedExistingFiles=changed, SimCore='UNCHANGED', T083='UNCHANGED',
                  boundsAndSelection='UNCHANGED', reconciliation='UNCHANGED', geometryRebuild=False,
                  presentationAcceptance='PENDING', geometryAcceptance='UNCHANGED')
    (OUT / 'protected-result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
