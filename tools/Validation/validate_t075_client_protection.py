"""Read-only protection for the authorized T075 actual-input repair."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-Input-2026-11-04'
ALLOWED = {
    'Builds/macOS/Play T075 AI Match.command',
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/TECH_DECISION_LOG.md',
    'Docs/Development/T075_CREW_NAVIGATION_REPAIR_2026-10-19.md',
    'GodotClient/Scripts/Client/T075MatchRoot.cs',
    'GodotClient/Scripts/Client/InputBindings.cs',
    'GodotClient/Scripts/Presentation/GodotSimBridge.cs',
    'GodotClient/Scripts/Presentation/RtsCameraController.cs',
    'GodotClient/Scripts/Presentation/RtsInputController.cs',
    'GodotClient/Scripts/Presentation/SelectionController.cs',
    'GodotClient/Scripts/UI/BasicHud.cs',
    'GodotClient/Scripts/UI/HudView.cs',
}

def main():
    spec = importlib.util.spec_from_file_location('historical_t075_protection', ROOT / 'tools/Validation/validate_t075_protection.py')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    # Every frozen art/reconciliation/review artifact stays byte-identical to the
    # original T075 baseline; no new exception is allowed within this corpus.
    historical = json.loads((ROOT / 'Artifacts/T075-Basic-AI-2026-10-19/protected-start.json').read_text())
    frozen = {p: sha for p, sha in historical.items() if p.startswith(('Artifacts/T084', 'Artifacts/T085', 'Artifacts/T086', 'Artifacts/T087'))}
    for name, expected in frozen.items():
        assert module.sha(ROOT / name) == expected, name
    baseline = json.loads((ART / 'source-start.json').read_text())
    (ART / 'protected-start.json').write_text(json.dumps(baseline, indent=2) + '\n')
    module.ART = ART; module.ALLOWED = ALLOWED
    with contextlib.redirect_stdout(io.StringIO()): module.main()
    result = json.loads((ART / 'protected-result.json').read_text())
    assert not any(p.startswith('SimCore/') or p.startswith('Docs/Canon/') for p in result['authorizedExistingChanges'])
    acceptance = json.loads((ROOT / 'Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json').read_text())
    assert module.sha(ROOT / 'Artifacts/T086-4990-Reconstruction-2026-10-18/Review/Models/retail4990-reconstructed.glb') == acceptance['glbSha256']
    result.pop('canonChange', None)
    result.update(canonUnchanged=True, simCoreAiAndNavigationUnchanged=True, frozenArtReviewFiles=len(frozen),
                  scope='DIRECTOR_AUTHORIZED_T075_CLIENT_INPUT_REPAIR')
    (ART / 'protected-result.json').write_text(json.dumps(result, indent=2) + '\n'); print(json.dumps(result))

if __name__ == '__main__': main()
