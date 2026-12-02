# T087 — second Oct12 inspection, bounded correction

Current working tree on `codex/m85-t084-hover-scout`; no commit/merge/stash/reset/clean.
The refreshed upstream remains older than the accepted T083/T084 task evidence.
Current PROJECT_STATE and director receipts control this bounded presentation task.
No geometry acceptance, canon change or full-roster authorization is implied.

## Exact feedback recovered

The Godot JSONL journal extends the frozen Oct12 correction snapshot byte-for-byte.
Only twelve appended receipts are new: eight DRAFTs, two ACCEPTs, two PROBLEMs.
The exact raw copy and parsed records are preserved in
`Artifacts/T087-Correction-2026-10-12-R2/director-review-original.jsonl` and
`director-feedback.json`. All previous snapshots and acceptance records remain intact.

All twelve receipts reference `director-followup-v4`, build
`afa48309-9c6d-419d-9718-915b7331ae4d`, binding SHA
`581d6c48d50d2e1efca703efe90446130a7dcb7d8ff708ecf5b6e2ebfc964ff1`, and
source version `5dfe8541171cf5d97ae237ef682b76f7cdfad7c2a6976f4a5da743dd64e45594`.
No T084 comments are imported. Missing comments do not imply approval.

| Unit | New final decision | Exact comment | UTC receipt |
|---|---|---|---|
|1277|ACCEPT|empty|2026-10-12T12:09:09.8192580Z|
|4920|ACCEPT|empty|2026-10-12T12:09:25.1878340Z|
|4940|PROBLEM|майже воно: він занадто різко скаче на анімації|2026-10-12T12:09:55.1138650Z|
|7302|PROBLEM|він повинен рухатись саме ногами, зараз як метелик — це неправильно|2026-10-12T12:10:29.7565800Z|

New ACCEPTs are recorded separately in
`Content/Presentation/t087-batch-director-acceptance-2026-10-12-R2.json` at the
inspected version. Eleven batch presentations plus4910 are now director accepted.
Their exact historical receipts and their unchanged unit profiles/bindings stay
protected. Neither4940 nor7302 is automatically accepted.

##4940: causes and correction

1. Switching supporting side multiplied the maximum transverse beam deflection
   by a discontinuous sign. The entire bridge/cockpit jumped sideways by
   **0.174606m** at each handover, despite constant legal travel.
2. The triangular ski stroke reversed velocity instantly. A rounded stroke
   retains constant fore/aft support speed through its middle, slows before
   reversal, and allows both sliding skis to hand over continuously.
3. Reading T065's distance-throttled wheel phase quantized the exposed linkage.
   Only4940 now reads distance from its existing legally interpolated view
   transform; no speed, command, acceleration, physics or simulation is added.

The bridge remains level with no lateral sign flip or vertical bob. Both skis
still follow the real32065 crossbeam endpoints on vertical2460 pins. Their small
transverse arcs follow that physical linkage. All actual LOD groups, source parts,
neutral operator, drill installation and lamp mappings remain unchanged.
The previous1.6m cycle length and deliberate speed remain unchanged.

The old contact check sampled only the interior of one stroke and asserted
complete XYZ foot immobility. That implied the discontinuous body transfer it
failed to sample. The corrected sliding mechanism checks fore/aft support in the
linear stroke, flat ground contact, rigid foot installation, all pin connections,
full-cycle continuity and bounded reversal velocity. Lateral skid arc is the
actual source mechanism, not an invented humanoid foot plant.

The finite `MechanicalSlide` primitive only applies to4940. Existing accepted
hover/wheel/air/special profiles and4910's driver are unchanged. The full-cycle
geometry test samples actual mesh vertices and pin endpoints across three LODs
at240Hz, plus30/60/144Hz legal-travel regression. The Metal review captures120
consecutive gait frames per gameplay distance and explicit idle/start/turn/stop,
tool and independent lamp states.

##7302: ARCHITECTURE REVIEW REQUIRED

The latest comment rejects the visible result of previously selected optionA.
It does not approve optionB or an unsupported sagittal joint. The rejected
“butterfly” branch has been removed from execution.7302 is excluded from the
acceptance candidates and retains a static diagnostic with writable PROBLEM
comments and disabled ACCEPT.

Independent accepted-source rows for parts20/25 establish longitudinalZ hip and
ankle hinge axes (localX maps to worldZ). These hinges move a rigid0.64m leg in
the transverse X/Y plane. No compatible fore/aft foot stroke can be demonstrated
from the existing geometry; it stays zero for all rotations on those axes.
The accepted T083 target is source-locked, with no visible adaptations approved.
There have already been two unsuccessful unsupported walking attempts; no third
unsupported rotation is authorized. No blocked model is read or altered.

```mermaid
flowchart LR
    H["Реальні шарніри: вісь Z"] --> P["Нога рухається боком / вгору: X/Y"]
    F["Потрібен крок уперед: Z"] --> D["Немає такого ступеня свободи"]
```

Smallest director decision: authorize previously unapproved **B — paired short
forward hops powered by the existing leg motion**, accepting that it reads as
hopping rather than alternating walking; or authorize a separately bounded
motion-design adaptation that permits fore/aft articulation. The latter conflicts
with the present source-locked joint constraint and GLB preservation boundary,
so it is not implemented here. No gameplay decision is silently made.

## Review and verification

One existing Ukrainian launcher:
`Builds/macOS/Review T087 Accepted Batch.command`.
Default candidate4940; optional7302 static diagnostic. Eleven accepted models are
excluded from repeat acceptance and exercised by regression fixtures instead.
Idle/move/start/stop/turn, tool, independent lamp, rotate and24/44/72 controls stay
available. New records use `director-followup-v5`, exact DLL build and binding SHA;
PROBLEM is durable even when ACCEPT is disabled.

Verification evidence is under `Artifacts/T087-Correction-2026-10-12-R2/`.
Gate classifications: ready-model runtime/export, real geometry/contact,
rendered states, exact-version journal and protected-state checks are
**BLOCKING_NOW**;7302's unsupported mechanism is **BLOCKING_NOW for7302 only**;
director judgement of corrected4940 is **BLOCKING_LATER**;7302's static view is
**DIAGNOSTIC**, never an acceptance candidate.

Final source version: `11856dacfb13fc9af29746a77329fd8563649fcca02ea929c1342e441ded84a3`; final macOS DLL build:
`a1c2dbc2-df67-49e9-b142-3ebb4fd8e833`. Earlier captures before the diagnostic-label spacing correction
remain in `render-before-ui-spacing/` and `before-ui-spacing/`; final fresh captures
use `render-validated/`. The UI overlap was corrected before handoff.

Executed checks:

- `./tools/build-mac.sh`: final C# build/import, macOS export/signature and ordinary
  PrototypeRTS/M7/T081 exported smokes PASS (`build-mac-final.log`).
- `./tools/verify.sh --targeted core`: PASS,317 NUnit tests, deterministic content,
  HeadlessSim and Godot host smoke (`nunit-core.log`).
- Bundled Python `-B -m unittest discover -s tools/Validation -p 'test_t084*.py'`:
 345 PASS; `test_lego*.py`:37 PASS. Local test-server sandbox restrictions required
 the routine permitted escalation; no product failure or relaxed gate.
- `bash tools/test-t087-batch.sh` and its exported-executable argument: final
 12/12 ready models at24/44/72 PASS; actual geometry, mechanical pins, ground,
 forward/up, states, lights versus firing impulses, repeatability, normal-game
 selection/footprints and simulation hash checks. Separate7302 negative fixture
 verifies all3 real LOD bindings, static legs, and expected readiness exit2.
- Accepted4910 source/export equivalent pilot checks: all six distance cases PASS,
 with outputs redirected into this new evidence directory rather than historical
 pilot records. Its implementation and T065 driver remain byte-identical.
- Final actual Metal capture, full image regression and consecutive-gait checks:
 see `render-validation.log`, `render-result.json`, `gait-render-validation.log`
 and `gait-render-result.json`. No automated foreground window or editor launch.
- `python3 -B tools/Validation/validate_t087_second_inspection.py`: strict protected
 current-tree and historical review seal;14 accepted GLBs,41 LXF,4627 historical
 sealed files,11737 earlier T087 evidence files, SimCore/T083/canon,7648/19 blocked
 manifests and57 answers/18 comments/126 hashes preserved. Human journal bytes are
 unchanged by the automated checks. No geometry regeneration or auto-acceptance.
- `git diff --check`: PASS. Current-task differences against the frozen dirty
 starting tree are saved in `task-source.diff`; preexisting T084 changes remain
 intact. Historical snapshot-specific validators stay preserved; this new
 validator enforces the current receipt/readiness authority without rewriting them.

Ready correction: **1/2 affected units** (4940). Overall technical readiness:
**12/13**; eleven exact-version director accepts preserved.7302 remains the isolated
architecture decision above. The human launcher opens4940 directly; test its
Спокій → рух → стоп control, turn, lamps and24/44/72. No full repeat batch or static
geometry acceptance is requested.
