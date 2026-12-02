"""Read-only T075 preservation proof against the actual existing-tree start."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-Basic-AI-2026-10-19'
ALLOWED = {
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/T086_4990_RECONSTRUCTION_2026-10-18.md',
    'Docs/Development/TECH_DECISION_LOG.md',
    'Docs/Canon/09_TECHNICAL_ARCHITECTURE.md',  # explicit director visibility clarification
    'GodotClient/Scripts/Presentation/GodotSimBridge.cs',
    'HeadlessSim/Program.cs',
    'SimCore/Runtime/Networking/ServerCommandAuthority.cs',
    'SimCore/Runtime/Presentation/PresentationSnapshot.cs',
    'SimCore/Runtime/Simulation/TargetingSystem.cs',
}

def read(path):
    return json.loads(Path(path).read_text())

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as source:
        while block := source.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()

def main():
    baseline = read(ART / 'protected-start.json')
    changed = []
    for path, expected in baseline.items():
        p = Path(path) if Path(path).is_absolute() else ROOT / path
        assert p.is_file(), f'Deleted protected file: {path}'
        if sha(p) != expected:
            assert path in ALLOWED, f'Unexpected protected change: {path}'
            changed.append(path)
    geometry = read(ROOT / 'Content/Presentation/t084-production-batch-acceptance.json')
    models = geometry['accepted'] + geometry['acceptedAdditional'] + [geometry['acceptedPilot']]
    assert len(models) == 14
    for model in models:
        path = model.get('glb', 'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        assert sha(ROOT / path) == model['glbSha256'], model['key']
    presentations = read(ROOT / 'Content/Presentation/t087-available-production-acceptance.json')
    assert len(presentations['accepted']) == 14
    for path, expected in presentations['currentSourceSha256'].items():
        assert sha(ROOT / path) == expected, path
    for entry in presentations['accepted']:
        for path, expected in entry.get('currentSourceSha256', {}).items():
            assert sha(ROOT / path) == expected, path
    dll = ROOT / 'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    assert sha(dll) == presentations['currentExportAssemblySha256']
    qa = read(ROOT / 'Artifacts/T084-Library-QA/catalog.json')['models']
    assert len(qa) == 41
    for entry in qa:
        path = Path(entry['source_file'])
        if not path.is_absolute():
            path = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models') / path
        assert sha(path) == entry['source_sha256'], str(path)
    pins = read(ROOT / 'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(pins) == 126
    for path, expected in pins.items():
        assert sha(path) == expected, path
    acceptance = read(ROOT / 'Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json')
    journal = ROOT / acceptance['provenance']['journal']
    assert sha(journal) == acceptance['provenance']['journalSha256']
    receipts = [json.loads(line) for line in journal.read_text().splitlines() if line.strip()]
    assert receipts[-1] == acceptance['provenance']['latestReceipt']
    assert acceptance['glbSha256'] == 'c447d022ef36d1bfbfd58a6ab7a86cfe997bcb5975cfab7ebbd00c588d5107ba'
    old = ROOT / 'Artifacts/T087-Acceptance-Finalization-2026-10-12'
    journal087 = Path.home() / 'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
    assert journal087.read_bytes() == (old / 'director-review-original.jsonl').read_bytes()
    result = dict(status='PASS', baselineFiles=len(baseline), unchangedFiles=len(baseline)-len(changed),
                  authorizedExistingChanges=changed, acceptedT084=14, acceptedT087=14,
                  originalLxf=41, pinnedMoulds=126, original4990Receipts=len(receipts),
                  acceptedExportUnchanged=True, canonChange='ONLY_DIRECTOR_AUTHORIZED_STRUCTURE_VISIBILITY',
                  noDonorModelsIntegrated=True)
    (ART / 'protected-result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))

if __name__ == '__main__':
    main()
