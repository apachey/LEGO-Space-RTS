# T085/T086 — handoff bounded 31-object 3D batch

2026-10-12 · existing `codex/m85-t084-hover-scout` working tree · unmerged.

**31/31 actual LEGO models assembled; 30/31 complete visual candidates; 0 director ACCEPT.**
One candidate (ETX Reconfiguration Dock) remains incomplete because its Combat LOD fails
strict winding/normal validation. All 31 remain navigable; that candidate cannot receive ACCEPT.
This is the director-authorized 3D prototyping batch, not full T086/T087/M8.5 closure or
approval to integrate infrastructure into normal gameplay. The prior text review is historical.

One current director launcher: `Builds/macOS/Review T085-T086 Infrastructure 3D.command`.
Actual installed Godot 4.7.1, standalone project, Metal Forward+, M7 screen-space outline.
Drag/right-side mouse rotation, wheel zoom, 24/44/72, previous/next (arrow keys), work/idle/stop,
lamps, Ground/Air for the two existing defense configurations. The main area shows actual GLBs;
T082 imagery and official donor photographs are labelled separately beside them. Technical
information and canonical mask/exit lines are optional. Review comments and decisions append
against the exact geometry + Air geometry + mechanisms + design + render-runtime version.
The sticky footer keeps navigation, comment and ACCEPT/PROBLEM accessible.

## Authority and construction

The latest director correction explicitly authorizes the bounded 31-object 3D batch and
removes text-only approval as a prerequisite. Canonical roster remains 8 RockRaiders,
8 Astronauts, 6 Aliens, 9 Martians, derived from the existing T085 registry and T082 contracts.
T082 identities/footprints, later six-panel Solar and ETX configuration decisions, faction
roles, costs, outputs, research and gameplay bindings are preserved. No new building IDs.

20 `ADAPTED_LEGO_CONSTRUCTION`; 11 `ORIGINAL_LEGO_CONSTRUCTION`.
0 `OFFICIAL_RECONSTRUCTION`; 0 `FAN_DERIVED_CONSTRUCTION`. Official donor motifs inform
adaptations; these assemblies do not claim exact instruction reconstruction. Original builds
have official visual references without falsely inheriting an entire official assembly.
No downloaded fan CAD is used. Future/blocked set IDs below are reference motifs only;
no blocked unit GLB, LXF, reconciliation manifest or source-owned subassembly was imported.

All hard pieces use independently obtained pinned canonical LDraw mould dimensions;
77 moulds with 371-file source closure, headers and attribution retained under
`ArtSource/M85/InfrastructureParts/LDraw`. Sources are hash-checked against the pinned archive;
mirrored mould traversal corrects winding and normals. Editable `.blend` retains individually
placed pieces; `.ldr` and `assembly.json` preserve placements, colours, source IDs and pivots.
Project-authored console/photovoltaic surface decoration is explicitly labelled as such;
it is not an authenticated official print. T082 source raster bytes remain unchanged.

Primary official construction witnesses inspected visually: 4990 industrial tower/crane/
gantry/conveyor; 7317 platform/tube/gantry; 7315 flat power/service assemblies; 7690 Eagle
command-base modules. Exact PDF URLs, page ranges and hashes are in each manifest entry's
`sourceEvidence`, inherited from repository research. Covers in the review are source material,
not renders of these new assets. Original/adapted construction is intentional, not missing-part
reconciliation for an allegedly exact official model.

## All 31 buildings — construction and machinery

ADAPTED = `ADAPTED_LEGO_CONSTRUCTION`; ORIGINAL = `ORIGINAL_LEGO_CONSTRUCTION`.
Each row names the actual built mechanisms and selected visual source motifs.

| Building | Faction | Approach | Reference set motifs | Actual moving mechanisms | Internal status |
|---|---|---|---|---|---|
| Штаб Rock Raiders | RockRaiders | ADAPTED | 4990 | CraneYaw, CraneBoom, CraneHook | Complete visual candidate |
| Рудопереробний завод | RockRaiders | ADAPTED | 4990 | Crusher, IntakeGate, Conveyor | Complete visual candidate |
| Електростанція | RockRaiders | ADAPTED | 4990 | Generator, CoolingFanLeft, CoolingFanRight | Complete visual candidate |
| Майданчик обслуговування машин | RockRaiders | ADAPTED | 4990 | GantryTravel, RepairArmLeft, RepairArmRight, RepairArmRightElbow | Complete visual candidate |
| Інженерна майстерня | RockRaiders | ADAPTED | 4940, 4970, 4990 | HeavyGantry, LiftRig, ToolRig, ToolRigElbow | Complete visual candidate |
| Сховище кристалів | RockRaiders | ADAPTED | 4970, 4990 | TransferHatch, ClampSet | Complete visual candidate |
| Бар’єр-подрібнювач | RockRaiders | ORIGINAL | 4950 | CrusherFace, BraceLeft, BraceRight | Complete visual candidate |
| Щогла різального променя | RockRaiders | ORIGINAL | 4910, 4990 | CutterYaw, CutterPitch | Complete visual candidate |
| Командна база MB-01 Eagle | Astronauts | ADAPTED | 7690 | CommandArray, TransferArm, TransferArmElbow | Complete visual candidate |
| Гараж польових систем | Astronauts | ADAPTED | 7301, 7312, 7315 | FieldArmLeft, FieldArmLeftElbow, FieldArmRight, FieldArmRightElbow | Complete visual candidate |
| Складальний майданчик місій | Astronauts | ADAPTED | 7645, 7647, 7697, 7699 | AssemblyLift, ModuleArm, ModuleArmElbow | Complete visual candidate |
| Платформа польотних операцій | Astronauts | ADAPTED | 5619, 7644, 7692, 7695 | ServiceArmLeft, ServiceArmLeftElbow, ServiceArmRight, ServiceArmRightElbow, Beacon | Complete visual candidate |
| Центр ремонту й переоснащення | Astronauts | ADAPTED | 7315, 7690 | RefitTable, RefitArmLeft, RefitArmLeftElbow, RefitArmRight, RefitArmRightElbow | Complete visual candidate |
| Сонячна енергетична батарея | Astronauts | ADAPTED | 7315 | PanelLeft, PanelRight | Complete visual candidate |
| Прикордонна видобувна станція | Astronauts | ADAPTED | 7691, 7648 | HandlingArm, HandlingArmElbow, ReceiverGate, BellowsPump | Complete visual candidate |
| Модульна оборонна установка Sentinel | Astronauts | ORIGINAL | 7690, 7695 | SentinelYaw, SentinelPitch | Complete visual candidate |
| Командне ядро ETX | Aliens | ORIGINAL | 7691, 7646 | Hull0, Hull1, Hull2, ServitorGate | Complete visual candidate |
| Резонансне ядро | Aliens | ORIGINAL | 7691, 7646 | ChargeRing, CrystalDrawer | Complete visual candidate |
| Фабрикатор ETX | Aliens | ORIGINAL | 7691, 7690 | FeedArmLeft, FeedArmLeftElbow, FeedArmRight, FeedArmRightElbow | Complete visual candidate |
| Док переконфігурації | Aliens | ORIGINAL | 7646, 7693, 7691 | DockShellLeft, DockShellRight, Cradle, TransformArm, TransformArmElbow | INCOMPLETE: Combat normals |
| Енергетичний сполучник | Aliens | ORIGINAL | 7691, 7646 | CouplerLeft, CouplerRight | Complete visual candidate |
| Оборонний вузол ETX | Aliens | ORIGINAL | 5617, 7692, 7697 | NodeYaw, NodePitch | Complete visual candidate |
| Ангар Aero Tube | Martians | ADAPTED | 7317 | CraneYaw, CraneBoom, CraneHook, TubeGate | Complete visual candidate |
| Поселенська станція | Martians | ADAPTED | 7317 | JunctionVane, WorkerGate | Complete visual candidate |
| Механічна майстерня | Martians | ADAPTED | 7313, 7314, 7316 | WorkshopArmLeft, WorkshopArmLeftElbow, WorkshopArmRight, WorkshopArmRightElbow, WorkshopCrane | Complete visual candidate |
| Генератор тиску | Martians | ADAPTED | 7317 | PumpCrank, Piston, Valve | Complete visual candidate |
| Лабораторія маршрутів | Martians | ADAPTED | 7317 | RouteDrum | Complete visual candidate |
| Видобувний завод | Martians | ADAPTED | 7316 | CraneYaw, CraneBoom, CraneHook, HopperGate, OutputSled | Complete visual candidate |
| Відхиляльна рука | Martians | ORIGINAL | 7313, 7316 | DeflectorShoulder, DeflectorShoulderElbow, DeflectorPaddle | Complete visual candidate |
| Вежа Aero Guard | Martians | ORIGINAL | 7314, 7317 | AeroTrackerYaw, AeroTrackerPitch, SensorDish | Complete visual candidate |
| Лінія Aero Tube | Martians | ADAPTED | 7317, 3750 | CouplerStart, CouplerEnd, SledGuide | Complete visual candidate |

## Shared production conventions and limits

Source Z-up/+Y-forward converts to Godot Y-up/-Z-forward; root origin is the authoritative
footprint centre, root scale 1, LEGO stud 0.32 world units, gameplay cell 2 world units.
Existing footprint masks and integer-centred production-exit rectangles are copied exactly.
Named tool/muzzle/charge/transfer sockets sit at authored ports; moving sockets follow their
actual rigid mechanism parent. Weapons, glass, signals and lamps are separate material roles;
only actual Lamp materials receive the light-preview emission toggle.

31 Ground GLBs plus 2 Air variants (Sentinel/ETX Defense) = 33, still 31 canonical objects.
Three authored runtime meshes per object: Close/Combat/Strategic, decreasing measured triangles.
Fixed surfaces merge by mechanism/role/colour; editable source moulds remain separate.
Reduction has bounded bidirectional geometric error; hero pieces/mechanisms and ports survive.
Export triangulates reduced polygons before normals; zero-area triangles and repeated oriented
triangles are rejected. HQ opposed indexed internal contacts are culled deterministically.
Godot auto LOD and root rescale are disabled by dedicated import settings.

Motion belongs only to this isolated review: cranes/arms use bounded eased action/dwell/return,
spinners rotate continuously, scanners have subtle idle movement, state changes blend over 0.7s.
No animation drives gameplay. Solar remains six flat sections; ETX apertures do not invent shot
counts. Resonance visual slots do not invent capacity; Hangar/Station connection slots do not
invent route directions. Laboratory/Plant/Workshop/Guard do not become TubeStation endpoints.
Aero Tube Link is a straight 28.8-stud route fixture; its 1×1 definition mask does not define
route length. Transparent 6059 corner panels are an original permissible tube construction,
not a falsely exact historic flexible 3750 shell.

The rendered batch was inspected from 4 angles for all 31, plus 24/44/72, work/lamp states and
both Air heads: 250 real GPU captures in `Artifacts/T086-Infrastructure-2026-10-12/Renders`.
`visual-qa.json` records exact versions, capture hashes, individual findings and limitations.
Internal geometry/visual candidacy is not director approval. Small towers at 72 cells need
later in-game overlays and mixed-battle evaluation. Physical clutch tolerances and every swept
mechanism contact are not certified by a render or by this prototype batch.

## Incomplete Dock — ARCHITECTURE REVIEW REQUIRED

`BLOCKING_NOW` only for accepting `building.ali.reconfiguration_dock`:
strict export audit reports `Exported winding/normals disagree` on
`building.ali.reconfiguration_dock_fixed_Black_Combat.001`, triangle 18691.
The Close model imports and renders; a thin Combat triangle violates the unchanged normal gate.
It can shade incorrectly at the combat distance. No normal gameplay has received the candidate.

Attempt 1: explicit runtime triangulation, validation and default flat-normal recomputation.
It fixed count/degenerate issues but retained a winding disagreement on a skinny Combat face.
Attempt 2: stable double-cross custom split normals on the affected mesh. Another skinny face
still failed the gate (18691); `StableNormalsCheck/generator-attempt.py` and failed evidence are
retained. This is a float/export precision issue, not T084 part reconciliation or new canon.
The AGENTS.md two-attempt stop applies: no third targeted repair was attempted and no criterion
was relaxed. Recommendation: separately authorize a bounded investigation of this one export
precision defect, retain the current threshold and repeat geometry/render QA after a real fix.
Other 30 candidates do not depend on it and remain reviewable.

## Executed verification

| Gate | Classification | Command / evidence | Result |
|---|---|---|---|
| Canonical roster, T082/T085 contracts, masks, exits, sockets, independent sources, import locks | BLOCKING_NOW per candidate | `python3 tools/t086_infrastructure/validate.py --report-incomplete` | 31 checked; strict geometry 30 PASS / Dock FAIL; exit 1 honestly retained |
| Independent deterministic rebuilding | BLOCKING_NOW per candidate | `deterministic-validation.json`, independent full33 rebuild, HQ contact fix rebuilt twice | PASS 33/33 byte-identical GLBs |
| Godot import/root/LOD/pivots/sockets/exact versions | BLOCKING_NOW per candidate | primary launcher `--audit`; `godot-audit.json` | PASS 31/31, temporary journal roundtrip, human journal unchanged |
| Functional review regression | BLOCKING_NOW review | Godot `--headless --path GodotClient/InfrastructureReview --script tools/t086_infrastructure/review_smoke.gd` with absolute paths/log-file | PASS 31/31 motion, settled stop, LOD buttons, rotation/zoom, lamps, Air toggle, references, prev/next, comments; incomplete/stale/corrupt writes rejected |
| Actual appearance inspection | BLOCKING_NOW before enabling ACCEPT | Metal Forward+ 250 captures; `visual-qa.json`, 8 angle/8 distance/4 work contact sheets | 30 complete internal candidates / 1 incomplete; 0 director ACCEPT |
| Protected byte state | BLOCKING_NOW | `python3 tools/t086_infrastructure/validate.py --protected` | See final protected-validation.json: 84,763 prior files +41 external LXF +126 restored hashes protected |
| T084 acceptance integrity | BLOCKING_NOW | `python3 tools/t084_acceptance_integrity.py` | PASS 14 accepted models |
| Existing T084 package regression | BLOCKING_NOW | `python3 tools/Validation/test_t084_production_batch.py` | 9 PASS |
| Existing T085 durable design-review regression | BLOCKING_NOW | `python3 tools/Validation/test_t085_design_batch.py` with localhost permission | 14 PASS; first sandbox run could not bind local HTTP, retained honestly |
| Repository workflow | BLOCKING_NOW bounded package | `./tools/verify.sh --targeted design-package` | PASS; `Artifacts/Verification/20261012T194859Z-targeted-design-package-summary.txt` |
| Large-battle performance, in-game physical/exit fit, full bindings, animated contact, destruction | BLOCKING_LATER integration | Not performed / not authorized | Open; no global T086/T087/M8.5 closure |

Headless macOS sandbox emits a system-CA diagnostic; it does not access external services and
passes package/motion checks. The corrupt-journal negative test intentionally produces a JSON
parse diagnostic and proves the file is retained. Real Metal capture completes with exit 0.
An earlier launcher Bash empty-array issue and sandbox GUI-launch failure were corrected;
final launcher uses Bash3-compatible branching and task-local absolute logs. Actual GPU
capture requires the normal macOS renderer permission. No failures are masked as PASS.

## Files and protected state

New scope only: `tools/t086_infrastructure/`, standalone
`GodotClient/InfrastructureReview/`, new 31 infrastructure sources under `ArtSource/M85/`,
new 33 infrastructure GLBs under `GodotClient/Assets/M85/`, 31 presentation sidecars,
one launcher, this handoff and batch artifacts. The only pre-existing file edited by this batch
is the permitted `PROJECT_STATE.md` next-action paragraph. Old uncommitted work remains intact.

Protected: all 14 accepted T084 GLBs/hashes, all 14 T087 accepted presentations including
`7302-walk-v6`, T082/T083/canon/SimCore, source LXF, reconciliation/blocked manifests,
57 answers, 18 comments, 126 restored hashes and all old visual/design review records.
No commit, merge, stash, reset, clean, global export, new dependency or normal-game asset
binding was performed. The current source tree is the user-requested existing working tree.

Before gameplay production integration: director review of the actual models; resolve Dock
under separate bounded technical authorization; verify clutch/contact/pose clearance and heavy
vehicle exit fit against unchanged masks; implement legal presentation-boundary event readouts
without changing SimCore rules; prove performance, contact/LOD and destruction in game. Approval
of one appearance does not approve the other models or close these integration gates.
