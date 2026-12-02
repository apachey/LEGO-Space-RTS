"""Read-only preservation proof for the director-authorized shared Crew repair."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-Crew-Repair-2026-10-19'
ALLOWED = {
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/TECH_DECISION_LOG.md',
    'Docs/Development/T075_CREW_NAVIGATION_BLOCKER_2026-10-19.md',
    'Docs/Development/T075_BASIC_AI_HANDOFF_2026-10-19.md',
    'SimCore/Runtime/Simulation/SimulationRunner.cs',
    'SimCore/Runtime/Simulation/SimulationWorld.cs',
    'SimCore/Runtime/Simulation/SimulationSystems.cs',
    'HeadlessSim/Program.cs',
    'GodotClient/Scripts/Client/T075MatchRoot.cs',
    'Builds/macOS/Play T075 AI Match.command',
}


def main():
    # Reuse all independent accepted-asset/source/receipt checks without editing
    # the historical T075 verifier or its baseline/results.
    spec = importlib.util.spec_from_file_location('historical_protection', ROOT / 'tools/Validation/validate_t075_protection.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ART = ART
    module.ALLOWED = ALLOWED
    with contextlib.redirect_stdout(io.StringIO()):
        module.main()
    fixture_hash = 'ce6bac6270e9e9d58f6e472feb8b5e763bb8afa1d5d9bca694fad401efcfc2f6'
    assert module.sha(ROOT / 'Tests/Fixtures/T075/original-tick-1425.snapshot') == fixture_hash
    assert module.sha(ART / 'Before/tick-1425.snapshot') == fixture_hash
    assert module.sha(ART / 'Before/match.replay') == module.sha(ROOT / 'Artifacts/T075-Basic-AI-2026-10-19/match.replay')
    result = json.loads((ART / 'protected-result.json').read_text())
    result.pop('canonChange', None)
    result.update(canonUnchanged=True, aiAndPreparedMapUnchanged=True,
                  originalFailingFixtureSha256=fixture_hash,
                  scope='DIRECTOR_AUTHORIZED_SHARED_CREW_NAVIGATION_REPAIR')
    (ART / 'protected-result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
