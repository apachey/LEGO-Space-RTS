# T075 point movement and trackpad review — 2026-11-04

Director rejects the previous movement feel. No movement/T075 acceptance.
**Outcome: movement candidate REJECTED; ARCHITECTURE REVIEW REQUIRED.**
Authoritative movement and original tests are restored to the task-start bytes.
Trackpad/HUD improvements and the isolated movement playground remain unmerged.
[Focused review and the two failed local attempts](T075_MOVEMENT_ARCHITECTURE_REVIEW_2026-11-04.md).
Work uses the existing dirty `codex/m85-t084-hover-scout` tree at `7bfc8fb`.
Git transport DNS failed; GitHub connector independently verified accepted
upstream `codex/m85-t082` remains `4858c324011d6018a2d0eb537a50bb1552b43f11`.
Current branch/state and accepted-base state were read. No Git mutation.

## Scope and review before editing

Allowed: ordinary Move endpoint selection in existing command/formation code;
trace-supported bounded local locomotion/interaction fixes; client camera,
selection, action modes/HUD; existing T075 root/launcher; isolated TEST ONLY
scenario; diagnostics, regression fixtures and development docs/state.
Preserve specialized combat formation paths, deterministic routing, fixed
numerics/ticks, collision/speed/acceleration, command authority, replay formats,
normal opening/map/AI/economy, all art/source/reconciliation/human receipts.
The director's explicit ordinary Move/zoom instructions authorize those behavior
changes; no canon document is edited. No new library, persistent movement
coordinator or navigation replacement. Existing one-time assignment may be reused.

Review result: unsuitable row staging and roomier legacy slot spacing are
separate from global routing and local collision avoidance. Compare identical
initial snapshots/commands before modifying them. Endpoint choice must account
for individual radii, physical occupancy and reachable terrain; preserve close
legal positions and freeze assignments until another command.

`BLOCKING_NOW`: A–I movement/delivery/attack regressions, physical separation,
NUnit/integration, snapshot continuation/replay, actual Godot input/UI and
protection. Native physical trackpad feel is a separate unexecuted human gate,
never inferred from injected events. `BLOCKING_LATER`: Stress60/M9, full art
integration/production. `DIAGNOSTIC`: measured travel/reversals/stops are evidence,
not an automatic acceptance score. Verification profile: integration plus
focused movement/input/replay comparisons and 100-repeat golden determinism.

Evidence: `Artifacts/T075-Point-Movement-2026-11-04/`; immutable task-start source
hashes and BeforeSource preserve all older changes. No commit/merge/stash/reset/clean.

## Source inspection and suitability

Source was read, not just project descriptions. No GPL implementation copied.

| System | Actual separation of responsibilities | Integration judgement |
| --- | --- | --- |
| [RVO2 Agent.cc](https://github.com/snape/RVO2/blob/main/src/Agent.cc), [Circle.cc](https://github.com/snape/RVO2/blob/main/examples/Circle.cc) — Apache-2.0 | Agent builds ORCA half-plane constraints and solves closest feasible velocity to supplied preferred velocity; simulator integrates. Example supplies its own goals and completion check. No global path, group endpoint allocation, harvesting or attack stopping policy. | Strong velocity-avoidance reference. Native C++ float/epsilon/sqrt and optional OpenMP do not establish cross-platform deterministic fixed-point replay. ARM64 compilation/interop possible, but port, acceleration/Heavy priorities, terrain corridor and serialized state require substantial validation/review. Not installed. |
| [DetourCrowd.cpp](https://github.com/recastnavigation/recastnavigation/blob/main/DetourCrowd/Source/DetourCrowd.cpp), [DetourObstacleAvoidance.cpp](https://github.com/recastnavigation/recastnavigation/blob/main/DetourCrowd/Source/DetourObstacleAvoidance.cpp) — zlib | Navmesh corridor/path queue/straightened corners; goal slowdown; separation; sampled velocity penalties; integration and overlap correction. Per-agent target requests; no compact RTS group-destination allocator or mining/attack completion. | Closest to existing corridor + candidate separation decomposition. Full adoption adds native float/navmesh authority and crowd state, changes terrain/physics/replay contracts. Study principles; no replacement warranted by row-staging evidence. |
| [OpenRA Move.cs](https://github.com/OpenRA/OpenRA/blob/bleed/OpenRA.Mods.Common/Activities/Move/Move.cs), [UnitOrderGenerator.cs](https://github.com/OpenRA/OpenRA/blob/bleed/OpenRA.Mods.Common/Orders/UnitOrderGenerator.cs) — GPL-3.0-or-later | C# cell/subcell movement activities, actor-aware path search, near-enough stopping when blocked, blocker notification/unblocking, waiting/repath and order lifecycle. Group orders and actor movement are distinct. | Useful RTS stopping/interactions evidence and integer coordinate architecture. Its cell occupancy/activity/trait ecosystem is not our continuous-radius SimCore. Source behavior study only; no transplant or GPL dependency authorization. |
| [Godot navigation docs](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_using_navigationagents.html), [4.7.1 thirdparty](https://github.com/godotengine/godot/blob/4.7.1-stable/thirdparty/README.md) — engine MIT, embedded RVO Apache-2.0 | Agent wraps nav path following and RVO avoidance; user moves body and decides completion. Avoidance is independent from pathfinding and does not allocate group destinations. | Already available on macOS ARM64, but engine-owned floating callbacks/physics cadence cannot become authoritative under current canon. Presentation dependency must not enter SimCore. |
| [0 A.D. UnitMotion](https://github.com/0ad/0ad/blob/master/source/simulation2/components/CCmpUnitMotion.h), [UnitMotionManager](https://github.com/0ad/0ad/blob/master/source/simulation2/components/CCmpUnitMotionManager.h) — GPL-2.0-or-later | Fixed-point point/target-range requests; long/short paths, direct final approach and obstruction state; separate formation requests; manager gathers motions and applies bounded pushing with pressure and minimum force. | Demonstrates that deterministic RTS motion is feasible, but its manager, pathfinder, component state and push policy are a major subsystem, not a safe patch. Do not copy GPL code. GitHub mirror archived 2024-09-09; migrated to Wildfire Gitea, which was robots-blocked here. Current Gitea code/maintenance not independently verified. |

Maintenance checked via repository commit APIs: RVO2 `6b4eb00` 2026-10-24
(build dependency), Recast `9f4ce64` 2026-02-27 (navmesh crash fix), OpenRA
`9636b63` 2026-10-28. These show activity, not recent changes to every algorithm.
Godot source pinned to installed `4.7.1.stable.mono.official.a13da4feb`.

Selected bounded direction: retain deterministic HPA/local A*, persistent
corridors and existing local separation. Repair destination/arrival policy
first; inspect worker traces before changing avoidance. This is a feasibility
selection, not a measured claim that our movement beats ORCA/Detour. No foreign
library benchmark was executed or claimed.

## Native input source contract

[Exact 4.7.1 macOS source](https://github.com/godotengine/godot/blob/4.7.1-stable/platform/macos/godot_content_view.mm)
read through GitHub connector: `scrollWheel` scales precise deltas by .03;
phase/momentum events call `processPanEvent` (`Delta = (-dx,-dy)`), otherwise
wheel press/release carry fractional `Factor = abs(delta * .3)`.
`magnifyWithEvent` emits `InputEventMagnifyGesture.Factor = magnification + 1`.
The web cache's version omitted the magnify method; the pinned repository source
was used to resolve this discrepancy. Native gestures still require real hardware.

## Executed result and limitations

- Command-time compact allocation improved isolated Crew proximity/retargeting,
  but made crossing travel worse and failed existing representative24 physical
  arrival. It was not promoted. Both local avoidance experiments were rejected;
  no third attempt or navigation replacement was made. Full evidence and the
  next proposed scope are in the focused review above.
- Original341 NUnit regressions, including Worker7, frozen six-worker mining,
  contact attack, transport, representative24, snapshot/replay and authority pass
  on restored movement. Five new director-requirement tests are active: three
  remain RED (single-point precision, compact/non-staged group arrival, retaining
  an already close unit), two pass (occupied point/isolated canonical playground).
  `./tools/verify.sh --integration`:18/19 stages pass; overall **FAIL**, because
  NUnit reports343/346. No old test/criterion is removed or weakened.
- The new group test was reviewed after rejecting the candidate: its initial
  Columns/count and immutable-target assertions described the rejected data
  representation. The final gate instead observes an actual substituted wait
  route, compact final positions, physical separation and no post-arrival shuffle.
  This leaves room for a correct goal-region implementation; the requirement stays RED.
- Real macOS Godot renderer through the **exact existing launcher**:
  `--playground-input-test` passes in `Playground-Verified/PlaygroundInput/` with
  zero ERROR/SCRIPT ERROR lines. Actual delivered primary M/G/A events, six real
  deliveries, three-Loader obstacle movement/return/HQ strikes, GUI gesture
  isolation, restart, mode switch and replay are exercised. Opening/harvest/attack/
  restarted PNGs were captured; opening layout was visually inspected.
- Earlier playground checks found test-preparation problems: a camera target
  was obscured/offscreen and the test wrongly assumed an already completed Move
  meant a newly issued order succeeded. Unit shortcuts no longer reopen help;
  authored camera shortcuts now frame obstacles/HQ, and every test Move must
  actually add a legal command. Async waits after scene deletion produced errors
  in an earlier test even though its final marker said PASS; those receipts are
  retained. Final reload input yields only in the new scene and has zero errors.
- Existing normal-match input suite:
  `python3 tools/Validation/test_t075_client_input.py --artifacts Artifacts/T075-Point-Movement-2026-11-04/Normal-Input`:
  PASS, zero runtime errors,11 human/12 AI commands,2868 ticks, replay
  `4B0A794FEF2FA758`. Includes actual paid Bay/Loader production, combat, invalid
  placement, selection/marquee, pause/resume and exact restart. No test units
  enter this match.
-100×3200-tick restored Release golden runs match`3E3CA2871FB56168`; one rebuilt
  Debug run and an isolated task-start compile match the same hash. An earlier
  Debug100-repeat launch used stale compiled movement after copying back source
  with its old mtime; it was stopped, retained and **not counted**. Source was
  touched without changing bytes, Debug rebuilt, and the final checks used
  verified fresh binaries. Historical hash was not rewritten or forced.
- `python3 tools/Validation/validate_t075_point_review_protection.py`: PASS;
  task-start source hashes,49,874 frozen art/review files,14 T084 GLBs/14 T087
  presentations,41 LXF/126 mould pins, exact HQ/Eagle/Bay/Power/Ore provenance,
  original receipts and accepted export preserved. Normal map/AI, canonical
  content, protocol19/snapshot21/replay16 stay unchanged. New map is TEST ONLY.

All input tests inject Godot events. Native physical MacBook two-finger scrolling,
pinch, macOS focus transitions and director movement feel were **not** tested by
hardware and are not inferred from injection or a screenshot. The new camera
handles native event classes verified in the pinned source; final hardware review
is still required. No new `.app` was exported over the protected accepted export.
The one launcher rebuilds and runs the checked source client.

## Controls audit for the bounded playable client

| Action | Trackpad/keyboard path | Visible control / evidence |
| --- | --- | --- |
| Select/group/marquee | Primary click/drag, Shift; existing number groups | Selection HUD; normal-input test |
| Move/rally | M then primary ground/resource click | РУХ / ТОЧКА ЗБОРУ; secondary optional |
| Gather | G then primary deposit click | ЗБІР; all six physical deliveries |
| Attack/attack-move | A then primary enemy/ground click | АТАКА; actual three-Loader HQ damage |
| Repair/assist/load/context | E then primary object click; existing L/U keyboard paths | ВЗАЄМОДІЯ; actual command/eligibility functions reused; transport backend remains covered by original NUnit, no physical transport playtest claimed |
| Build/rotate/cancel/production | B → primary placement, R, Esc; primary production UI | Existing costs/availability; paid normal-match test |
| Stop/hold/state | S/H/Q | Existing HUD; authoritative command paths unchanged |
| Camera | Two-finger pan, arrows, C; existing middle drag optional | До вибраних, База, playground unit/area shortcuts |
| Zoom | Pinch, fractional wheel, −/= keys | ± buttons, sensitivity slider; exponential smoothing~.12s; default wheel2% at Factor1 vs8% previously |
| Pause/restart/mode | Primary buttons | Ukrainian labels; exact opening/mode isolation verified |

The UI receives gestures first; world camera also checks hovered controls.
Camera gestures cancel an in-progress marquee and do not submit commands.
Focus loss clears camera drag/pointer edge state and selection drag. Physical
focus/gesture behavior remains the disclosed hardware gate above.
