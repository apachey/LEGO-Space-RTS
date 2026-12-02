> Current bounded batch: **14/14 available production models T087 PRESENTATION ACCEPTED**. See [final handoff](T087_FINAL_BATCH_HANDOFF.md) and [exact acceptance register](../../Content/Presentation/t087-available-production-acceptance.json). The v2 implementation report below is preserved historical evidence, including its then-current7302 blocker; it is not current status.

# T087 — 13-model mechanism rework, 2026-10-11

**12/13 presentation-ready;7302 BLOCKING_NOW / SOURCE_HINGE_AXIS_CONFLICT.**
All13 current presentation decisions remain PENDING. The shared build is diagnostic;
human batch acceptance is disabled until7302 has a compatible approved mechanism.
The director rejected v1 systemically. Its exact catalog/source/bindings and notes
are retained in `Artifacts/T087-Rework/rejected-v1/`; older runtime/review evidence
and append-only human receipts remain preserved. The current catalog records that
REJECTED version separately from the new `mechanism-batch-v2` candidates.
[Root-cause audit](T087_REWORK_AUDIT.md) was written before individual animation edits.

4910 remains **T087 PRESENTATION ACCEPTED**, with its exact receipt, production
view and T065 driver unchanged. Its geometry acceptance is separate. This review
excludes4910 and never asks for static geometry acceptance again.

## Visible behavior and source-supported lighting

|Model|Locomotion / idle|Start, stop and turning|Mechanics / emission|
|---|---|---|---|
|1195 Aero Skiff|Propeller free craft; gentle flight equilibrium and continuously turning actual propeller|Pitch impulse/recovery; restrained air turn attitude|Actual4617b propeller turns around its source-installed +Y axle; black tube fixed. Three green lamps, local light.|
|1277 Drill Craft|Tool hover; small irregular hover at low datum|Pitch/height impulse, stop settle, small turn inertia; no banking|Two saw bars have restrained feed pitch and tooth-edge chain treatment during operation, never whole-bar spin. Two green installed work lenses, local light.|
|4920 Rapid Rider|Twin-hull transport hover; slower weighted instability|Small pitch/height response, settling and restrained yaw response|Hulls/operator/propulsion shells together. Two green front lenses, local light.|
|4940 Granite Grinder|Parallel-link sliding-foot walker; minute linkage weight shift at rest|Short opposed support/slide strokes; start/stop linkage response; legal turning retains sliding mechanism|Three actual crank links per side stay connected to ski/lower modules. Operation suppresses gait and feeds/spins drill. Green cab/foot lamps and orange rear foot lenses; foot lights follow feet.|
|5617 Alien Jet|Free-air interceptor; small engine attitude variation|More agile bounded pitch/turn/bank and recovery|Green lateral tips pulse on existing fire sequence; two dim red marker lenses. Arches/operator unchanged.|
|7300 Double Hover|Twin-runner hover; independent cadence and low equilibrium|Pitch impulse/recovery, small turn response without aircraft bank|Only existing coloured console-display ink emits faintly. Runners/disk static.|
|7301 Rover|Four-wheel ground vehicle; minute chassis vibration|Grounded rocking start/stop, restrained turn attitude; wheels counter chassis rocking|Four real wheel/hub groups roll by observed travel/radius. No physical lamps found: no invented glow or boom/radar motion.|
|7302 Worker Robot|Source-locked articulated biped; locomotion BLOCKED|Unsupported fore/aft cycle quarantined; accepted static geometry retained|Existing coloured console ink retained. Actual locking hinges need a compatible approved stepping mechanism; no invented work arm/joint.|
|7303 Jet Scooter|Pulse hover sled; brisk but small hover instability|Distinct restrained pitch/height impulse, stop settle and turn response|Two orange nose emitters: very dim source-described pressure flicker at rest, bounded existing shot pulse. Other transparent tubes stay nonemissive.|
|7311 Red Planet Cruiser|Single articulated support/hop-glide; minute leg compression|Actual proximal-leg response and contact-compensated support/glide during travel; settles back to ground on stopping|Actual leg/foot assembly bound at hip. Four upper orange markers emit dimly. Arm-tip function remains unresolved and nonemissive.|
|7691 Alien Mothership|Complete carrier free craft; slow heavy equilibrium|Small heavy start/stop response and turn/bank envelope|Mapped front green and cannon-tip red emitters pulse from existing shot state; two green control indicators. No launch, separation or docking mechanics.|
|7694 T3 Trike|Three-wheel Survey vehicle; restrained engine rocking|Travel-linked wheel roll, grounded start/stop/turn attitude; corrected canonical forward|Two low blue lamps with local light, two upper blue lenses and a green indicator. Canopy/tube unchanged.|
|7695 Mission Fighter|Fixed-wing free craft; restrained engine attitude|Sharper bounded start/stop pitch and legal turn response|Blue rear engine tip has dim idle/brighter movement emission and short-range local light; green indicator. Wings/canopy/operator integrated.|

Lighting maps list exact accepted source-part IDs, colour, permitted state,
material exclusions and installation points in `t087-bindings.json` Profile.Lights
and `tools/t087_batch/rework_profiles.py`. Emission is never inferred from
transparency. All lights switch off for destroyed state. Explicit off/on controls
are review comparisons; normal state remains alive/drive/existing fire sequence.
Local lights follow the actual current-LOD binding rather than disappearing with
LOD0; only one light per installed lens is created. Console ink emission leaves
black tile backing and operator pieces unchanged.

## Architecture and geometry boundaries

The unchanged T065 driver supplies observed travel/tool/recoil. A finite reusable
response primitive derives start/stop envelope and restrained turn inertia from
legal snapshots. Source-derived profiles select hover, air attitude, grounded
wheels, parallel sliding support, articulated link/foot or single-leg contact/glide.
Each class has its own pose treatment and each unit its own mechanical parameters;
there is no universal bob or thirteen independent animation scripts. This is a
client presentation extension, not a planner, physics system or simulation change.

4940 uses the actual parallel-link radius: longitudinal foot displacement derives
link angle and body height from the same crank arc. One support stroke cancels
straight authoritative travel while the opposite ski explicitly slides; roles
alternate. Ground contact and every parallel attachment are checked at all LODs.
The attempted7302 fixed-link/flat-foot cycle conserved endpoint distances, but
final physical-axis audit disproved its validity: installed30554a locking hinges
rotate about longitudinal axes, whereas the fore/aft cycle needs an unsupported
out-of-plane degree of freedom. Exact endpoints alone are insufficient. The
cycle is quarantined; no replacement gait is invented.
7311 independently rotates its installed single-leg assembly and compensates body
height from actual foot vertices before the approved short hop/glide.
Straight support conservation and all-pose link/ground integrity are automated;
turning naturalness and visible sliding remain explicit human presentation checks.

Accepted GLBs are never rewritten. Existing triangles are partitioned at runtime
by finite source-part/LOD ownership; all positions, normals, UVs, tangents, indices,
winding and material references are conserved exactly, once per triangle. Actual
moving meshes exist at all three LODs; operators stay in the static assembly.
Static rest bounds, health/selection anchors and canonical footprints stay fixed.
No source LXF, T083, SimCore, canon, reconciliation, blocked manifest or7648 edit.
No T088/T089/T091 scope, new speed, command, damage rule or simulation state.

All13 accepted asset coordinate contracts are independently checked: **-Z forward,
+Y up**.7694's erroneous additional +Z exception was removed; its accepted T084
staging already applies source orientation. No GLB rotation/regeneration occurs.
Regression covers all four cardinal legal headings and feedback direction.

7694 remains accepted Survey appearance only. Local authoritative MissionRefit
Survey selects it; Escort/remote-unconfirmed configuration keeps existing fallback.
No replication/data-format or refit gameplay change was made. Fixtures exercise
both existing configurations and restore the exact serialized simulation hash.

## One shared director review

Launcher: `Builds/macOS/Review T087 Accepted Batch.command`, using the actual
exported `Builds/macOS/LEGO Space RTS.app`. Ukrainian UI, gameplay scale and accepted
M7 lighting. Camera framing keeps models clear of review controls without changing
24/44/72 magnification. Initial state is idle, not an automatic hiding loop.

- Left/Right or previous/next: select unit; Q/E or rotate: orbit.
- Z/X/C or distance buttons:24/44/72.
- I: idle; M: start/move; S: stop/settle; T: turn using existing legal Move.
- A: optional idle → start → turn → stop sequence. Manual state buttons interrupt it.
- Space: supported tool pose or existing emitter impulse; L: state/off/on lighting.
- P: pause; R: repeat from start.
- ACCEPT / PROBLEM: human presentation decision only, optional comment.

Receipts append to `user://t087-batch-presentation-review.jsonl`, scoped to exact
assembly module ID, binding SHA-256, unit and unchanged accepted geometry hash.
Old decisions never silently accept a new version. Exact current source/export
hashes and all13 PENDING decisions are in `Content/Presentation/t087-batch-review.json`.

Automatic runtime tests are headless. GPU captures use `open -g`, an unfocusable
minimized main window and always-updating offscreen viewport, never the human
launcher. No automatic review acceptance is written.

## Executed verification and limitations

`BLOCKING_NOW`: build/import/runtime, geometry/LOD/contact/orientation/transition/
lighting regressions and protected seals. `BLOCKING_LATER`: director acceptance of
this complete new batch; full-roster T087 and mixed-battle acceptance remain separate.

- Debug .NET build and Godot4.7.1 headless import: PASS,0 compile warnings/errors.
- `./tools/verify.sh --targeted core`: PASS,317 NUnit,0 failed/skipped, content,
  HeadlessSim and ordinary Godot. Explicit asset/presentation suites extend this
  client-only profile; no geometry-regenerating full profile was invoked.
- Earlier structural `./tools/test-t087-batch.sh`:13/13 ×24/44/72 source/export PASS,
  subsequently invalidated for7302 by the stricter physical-axis audit. Final
  diagnostic matrix:12/13 ready at each band; explicit7302 BLOCKING_NOW, exit2.
  The normal batch gate correctly FAILS while that blocker remains.
  Actual3-LOD mesh bindings, conserved triangles/rest bounds, independent forward/
  up, repeatable30/60/144Hz travel/settle, idle/start/stop/turn, lamp maps/off/on/
  emission recovery/local-light visibility, physical linkage/ground contacts,
  straight support samples and unchanged manager/simulation hash are covered.
- `./tools/test-t087-pilot.sh` unchanged, source/export:4910 PASS at24/44/72.
- Bundled Python `-B -m unittest discover -s tools/Validation -p 'test_t084*.py'`:
  345 PASS. `-p 'test_lego*.py'`:37 PASS.
- `./tools/build-mac.sh`: PASS, signed debug app plus ordinary/M7/T081 export smokes.
- GPU render:12 unaffected ready models verified at all3 bands; attempted7302
  renders do not establish valid mechanics. Evidence under `Artifacts/T087-Rework/`; captures
  include idle/start/turn/travel/settle/mechanics at every gameplay band.
- `python3 -B tools/Validation/validate_t087_batch.py`: protected-state PASS;
  14 GLBs,41 LXF,4,627 historical sealed files,4910 view/driver/receipt, SimCore,
  T083/canon/reconciliation/7648/19 blocked manifests unchanged; no geometry rebuild.

Initial T084 failure was missing disposable pinned LDraw caches, followed by a
sandbox restriction on the existing local HTTP test. The already archived exact
2026-08 ZIP was SHA-verified and restored only to the two temporary cache roots;
no downloads, installs or reconciliation changes. Full authorized test then PASS.
1195 propeller pivot/axis is verified independently from its exact source row,
including hub stability at every LOD. The sole newly generated Python bytecode was preserved under test artifacts, not
added to the source scope. The initial7302 tiny-joint contact failure was fixed in
the real transform path; no contact tolerance/criteria were weakened. Logs retained.

Naturalness, amplitude and gameplay readability remain director judgements, not
automatic acceptance. One isolated mechanical blocker remains:7302. Full batch completion is NOT claimed. Files changed:
finite presentation primitive/view/bindings, shared review/checks/composition,
finite helper/test/protection/catalog, audit/handoff/current state. Existing dirty
T084 work preserved. Branch `codex/m85-t084-hover-scout`, current working tree,
unmerged; no commit/merge/stash/reset/clean. Canon impact: NONE.


## ARCHITECTURE REVIEW REQUIRED — isolated7302

No third locomotion attempt. v1 moved the whole leg around a generic axis. v2
separated links/feet and conserved support/endpoint geometry, but did not constrain
rotation to the actual source locking-hinge axes. The final independent source
inspection exposes that shared failure, rather than accepting a misleading PASS.

Evidence: actual source rows for7302:part:20/25 in the unchanged accepted production
surface ledger; pinned30554a /clh3 locking-finger geometry. Local hinge X maps to
accepted longitudinal Z. The fixed-length fore/aft cycle turns that axle out of
its installed hinge plane. Source-locked T083 explicitly approves the unchanged
short-legged model and no visible adaptations; the older T082 long/multi-joint
stepping draft does not authorize new sagittal joints or a manipulator.

Required decision: an approved7302 locomotion presentation compatible with its
actual short planar locking hinges, accepted forward direction and protected GLB.
Do not invent another gait, source geometry, new joints, sideways forward mapping,
simulation changes or silently permit skating. Other twelve profiles remain
isolated and verified. No human presentation review is requested before this
blocker is resolved. The one launcher exists for the diagnostic shared build;
ACCEPT is disabled across the incomplete batch, and no receipt was auto-written.
