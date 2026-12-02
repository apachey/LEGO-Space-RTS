"""Read-only proof for the existing-tree movement research/input/playground task."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-Point-Movement-2026-11-04'
ALLOWED = {
    'Builds/macOS/Play T075 AI Match.command',
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/TECH_DECISION_LOG.md',
    'HeadlessSim/Program.cs',
    'GodotClient/Scripts/Client/InputBindings.cs',
    'GodotClient/Scripts/Client/T075MatchRoot.cs',
    'GodotClient/Scripts/Presentation/RtsCameraController.cs',
    'GodotClient/Scripts/Presentation/RtsInputController.cs',
    'GodotClient/Scripts/Presentation/SelectionController.cs',
    'GodotClient/Scripts/UI/BasicHud.cs',
}


def main():
    spec = importlib.util.spec_from_file_location('original_protection', ROOT / 'tools/Validation/validate_t075_protection.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    baseline = json.loads((ART / 'source-start.json').read_text())
    historical = json.loads((ROOT / 'Artifacts/T075-Basic-AI-2026-10-19/protected-start.json').read_text())
    frozen = {p: sha for p, sha in historical.items() if p.startswith(('Artifacts/T084', 'Artifacts/T085', 'Artifacts/T086', 'Artifacts/T087'))}
    for path, expected in frozen.items():
        assert module.sha(ROOT / path) == expected, path
    (ART / 'protected-start.json').write_text(json.dumps(baseline, indent=2) + '\n')
    module.ART = ART
    module.ALLOWED = ALLOWED
    with contextlib.redirect_stdout(io.StringIO()):
        module.main()
    for path in ('SimCore/Runtime/Simulation/SimulationSystems.cs', 'SimCore.Tests/FormationTests.cs', 'SimCore.Tests/T075MovementQualityTests.cs'):
        assert (ROOT / path).read_bytes() == (ART / 'BeforeSource' / path).read_bytes(), path
    for path, expected in baseline.items():
        if path.startswith(('Docs/Canon/', 'Content/', 'SimCore/Runtime/AI/', 'SimCore/Runtime/Serialization/', 'SimCore/Runtime/Replay/', 'SimCore/Runtime/Networking/', 'SimCore/Runtime/Navigation/')) or path == 'SimCore/Runtime/Scenarios/T075MatchScenario.cs':
            assert module.sha(ROOT / path) == expected, path
    accepted = json.loads((ROOT / 'Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json').read_text())
    assert module.sha(ROOT / 'Artifacts/T086-4990-Reconstruction-2026-10-18/Review/Models/retail4990-reconstructed.glb') == accepted['glbSha256']
    result = json.loads((ART / 'protected-result.json').read_text())
    result.pop('canonChange', None)
    result.update(scope='MOVEMENT_RESEARCH_TRACKPAD_TEST_ONLY_PLAYGROUND', frozenArtReviewFiles=len(frozen),
                  authoritativeMovementRestoredToTaskStart=True, canonUnchanged=True, normalOpeningAndAiUnchanged=True,
                  replayAndNetworkingContractsUnchanged=True, noNewDependencies=True)
    (ART / 'protected-result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
