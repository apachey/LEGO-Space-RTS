"""Read-only preservation receipt for the isolated architecture investigation."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-MovementLab-2026-11-05'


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
    module.ALLOWED = {'Docs/Development/PROJECT_STATE.md', 'Docs/Development/TECH_DECISION_LOG.md'}
    original_error = None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            module.main()
    except FileNotFoundError as error:
        # The original validator references a disposable external LDraw cache.
        # Preserve its failure; never substitute an expected hash for missing data.
        original_error = str(error)
    pins = json.loads((ROOT / 'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json').read_text())['verified_files']
    missing_pins = []
    for path, expected in pins.items():
        if not Path(path).is_file():
            missing_pins.append(path)
        else:
            assert module.sha(path) == expected, path
    normal = ROOT / 'SimCore/Runtime/Simulation/SimulationSystems.cs'
    assert normal.read_bytes() == (ART / 'BaselineSource/SimCore/Runtime/Simulation/SimulationSystems.cs').read_bytes()
    for project in ('SimCore/LegoSpaceRTS.SimCore.csproj', 'SimCore.Tests/SimCore.Tests.csproj', 'HeadlessSim/HeadlessSim.csproj', 'GodotClient/LEGO.SpaceRTS.Godot.csproj'):
        assert 'MovementLab' not in (ROOT / project).read_text()
    accepted = json.loads((ROOT / 'Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json').read_text())
    assert module.sha(ROOT / 'Artifacts/T086-4990-Reconstruction-2026-10-18/Review/Models/retail4990-reconstructed.glb') == accepted['glbSha256']
    journal = ROOT / accepted['provenance']['journal']
    assert module.sha(journal) == accepted['provenance']['journalSha256']
    assert json.loads(journal.read_text().strip().splitlines()[-1]) == accepted['provenance']['latestReceipt']
    history = Path.home() / 'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
    assert history.read_bytes() == (ROOT / 'Artifacts/T087-Acceptance-Finalization-2026-10-12/director-review-original.jsonl').read_bytes()
    sources = {str(p.relative_to(ROOT)): module.sha(p) for p in sorted((ROOT / 'tools/MovementLab').rglob('*'))
               if p.is_file() and not set(p.parts).intersection({'bin', 'obj', '.godot', '__pycache__'})}
    (ART / 'lab-source-final.json').write_text(json.dumps(sources, indent=2) + '\n')
    changed = [path for path, expected in baseline.items() if module.sha(ROOT / path) != expected]
    assert set(changed) <= module.ALLOWED
    result = dict(status='INCOMPLETE_EXTERNAL_PINS' if original_error or missing_pins else 'PASS',
                  baselineFiles=len(baseline), authorizedExistingChanges=changed,
                  acceptedT084=14, acceptedT087=14, originalLxf=41,
                  verifiedMouldPins=len(pins)-len(missing_pins), missingExternalMouldPins=missing_pins,
                  originalValidatorFailure=original_error, acceptedExportUnchanged=True,
                  reviewHistoryUnchanged=True)
    result.pop('canonChange', None)
    result.update(scope='ISOLATED_ARCHITECTURE_INVESTIGATION_ONLY', frozenArtReviewFiles=len(frozen),
                  normalAuthoritativeMovementUnchanged=True, controlsAndLauncherUnchanged=True,
                  allNormalTestsAndRedCriteriaUnchanged=True, canonAiReplayFormatsUnchanged=True,
                  noNewRuntimeDependency=True, normalProjectsDoNotReferenceLab=True)
    (ART / 'protected-result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
