"""Verify the authorized movement repair against its existing-tree baseline."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T075-Movement-2026-11-04'
ALLOWED = {
    'Builds/macOS/Play T075 AI Match.command',
    'Docs/Development/PROJECT_STATE.md',
    'Docs/Development/TECH_DECISION_LOG.md',
    'GodotClient/Scripts/Client/T075MatchRoot.cs',
    'SimCore/Runtime/Simulation/SimulationSystems.cs',
    'SimCore/Runtime/Simulation/ContactCombatSystem.cs',
    'SimCore/Runtime/Simulation/ProductionSystem.cs',
}
def main():
    spec = importlib.util.spec_from_file_location('original_protection', ROOT / 'tools/Validation/validate_t075_protection.py')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    historical = json.loads((ROOT / 'Artifacts/T075-Basic-AI-2026-10-19/protected-start.json').read_text())
    frozen = {p: sha for p, sha in historical.items() if p.startswith(('Artifacts/T084','Artifacts/T085','Artifacts/T086','Artifacts/T087'))}
    for p, sha in frozen.items():
        assert module.sha(ROOT / p) == sha, p
    baseline = json.loads((ART / 'source-start.json').read_text())
    (ART / 'protected-start.json').write_text(json.dumps(baseline, indent=2)+'\n')
    module.ART = ART; module.ALLOWED = ALLOWED
    with contextlib.redirect_stdout(io.StringIO()): module.main()
    result = json.loads((ART / 'protected-result.json').read_text())
    acceptance = json.loads((ROOT / 'Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json').read_text())
    assert module.sha(ROOT / 'Artifacts/T086-4990-Reconstruction-2026-10-18/Review/Models/retail4990-reconstructed.glb') == acceptance['glbSha256']
    for p, sha in baseline.items():
        if p.startswith(('Docs/Canon/','SimCore/Runtime/AI/','SimCore/Runtime/Scenarios/','SimCore/Runtime/Serialization/','SimCore/Runtime/Replay/','Content/')):
            assert module.sha(ROOT / p) == sha, p
    result.pop('canonChange',None)
    result.update(canonUnchanged=True,aiAndMapUnchanged=True,replayContractUnchanged=True,
                  frozenArtReviewFiles=len(frozen),scope='DIRECTOR_AUTHORIZED_MOVEMENT_QUALITY')
    (ART / 'protected-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__': main()
