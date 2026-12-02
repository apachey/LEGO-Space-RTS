# ARCHITECTURE REVIEW REQUIRED — point arrival and dense workers

2026-11-04. Director movement rejection is current. No movement acceptance.
No third local-avoidance attempt is authorized. Existing-tree movement code and
existing movement tests are restored byte-for-byte to this task's start.
Trackpad controls and a clearly isolated playground remain separate WIP changes.

## Visible problem and evidence

Ordinary Move currently assigns fixed row endpoints and uses rear-row staging.
Dense workers can alternate forward/backward instead of passing an occupied
interaction point. Stable hashes and eventual deliveries did not establish good
RTS feel. The existing launcher previously required paid production to test three
Loaders; the new TEST ONLY playground removes that preparation burden.

Evidence root: `Artifacts/T075-Point-Movement-2026-11-04/`.
`Before-Final-Metrics/` uses an isolated compile of the actual task-start
`SimulationSystems.cs`, with the same scenario/commands/measurement code as the
candidate. No Git checkout, reset, stash or branch switch was used.

| Same scenario | Task-start baseline | Rejected point candidate |
| --- | --- | --- |
| Single free point, final distance | .349 cells | .008 cells |
| Six Crew, maximum distance from click | 1.792 | 1.063 |
| Six Crew, total travel | 34.726 | 34.884 |
| Nearby repeated retargeting, total travel | 57.505 | 44.497 |
| Nearby repeated retargeting, reversals | 18 | 6 |
| Crossing groups, total travel | 52.604 | 69.255 |
| Crossing groups, reversals | 0 | 10 |
| Three Loaders around obstacles, total travel | 58.783 | 57.550 |

These are prototype samples, not acceptance thresholds or a quality score.
The rejected-candidate measurements are in the historical `Final/` folder;
that name does not mean shipped/final accepted code. Later allocation tie/rounding
corrections were also rejected with the candidate and are not assigned these
measurements. All failed/aborted receipts remain. `candidate-disposition.json`
records the final disposition. GPL code was never copied.

Per-entity positions, travel, straight-line lower bounds, arrival movement,
stop/restart, reversals, separation, deliveries, shots and matching replays are in
the JSON/JSONL files. Crossing uses each group's own requested point. Euclidean
distance is a lower bound, not a proven unobstructed shortest route around obstacles.
Mining reversals include legitimate resource/receiver transitions; they are not
all spinning. Its after-arrival travel is work-cycle travel and must not be called
unnecessary movement.

## What was tried and rejected

1. **Command-time compact arrival allocation.** Candidate probes used actual
   radii, terrain passability, existing pathfinder reachability and stationary
   known occupancy; retained legally close positions; reused the existing
   minimum-cost assignment within compatible footprints/layers. Assignments were
   stable; ordinary Move had no row staging. Specialized combat formations stayed.
   Single/six-unit isolated tests passed, but the existing representative24 gate
   failed: Large entity14 still approaching at tick5001, stuck2713 ticks, position
   `(46.203,106.356)`, target`(42,107)`, valid corridor, settled neighbor15 nearby.
   An early settled ring can make a late central endpoint physically inaccessible.
   Static terrain reachability and nonoverlapping final targets do not prove
   physical arrival through other agents. This is `BLOCKING_NOW`, not Stress60.
2. **Local attempt 1 — finish decompression and prioritize stationary same-size
   agents.** Heavy priority retained. On the unchanged frozen six-worker snapshot,
   peak no-progress grew353→1433 ticks, reversals401→636, total travel149.169→196.671.
   `StationaryCandidate/`. It reduced some shuffling but harmed actual progress.
   Rejected; exact original priority/constraints restored.
3. **Local attempt 2 — restrict the reverse candidate to its documented expired
   compression use.** Actual source allows it before expiry. The trace proves
   worker4 reverses on2048 at CompressionTicks5 and takes the direct reverse-back
   on2049; worker3 reverses at2044 with CompressionTicks24. All other candidates
   can be invalidated by immediate pair constraints, including stop. Restricting
   reverse did not solve that infeasibility: peak no-progress1749 ticks, reversals532,
   restarts124 vs79, one worker delivered0 vs24 Ore. `CompressionCandidate/`.
   Rejected; original reverse-candidate behavior restored.

The two local attempts used the same frozen world and 1800-tick window. Geometry,
canonical speeds/radii, collisions and mining/delivery rules were not changed.
`Before-Trace/G-harvest.jsonl` retains authoritative candidates and positions,
not inferred animation behavior. Neither arbitrary timeouts nor order resets were used.

## Decision needed before another movement implementation

The AGENTS.md boundary applies: “If the same blocker survives TWO materially
different implementation attempts, stop before a third.” A broader traffic
manager, solver or reservation scheduler is not authorized by this investigation.

Recommended next scope: an **isolated deterministic comparison of shared-point
arrival and local avoidance**, before another change to normal gameplay:

- Preserve HPA/local A*, authored topology, persistent corridors, 20Hz, fixed-point
  math, canonical kinematics/radii/Heavy priority, commands and replay guarantees.
- Treat the clicked point as common intent, then evaluate physical near-point
  stopping/goal regions as agents arrive, retaining legal settled positions.
  Do not reserve an inaccessible central position until every other unit settles.
  First specify completion, occupancy/visibility, retargeting and interaction
  behavior. Persistent state or format changes require explicit review.
- Compare the existing bounded candidate steering with an isolated fixed-point
  feasibility experiment informed by Apache-2.0 RVO2/ORCA. No native float authority,
  install, library adoption, GPL transplant or production replacement is implied.
  ORCA alone does not provide destination allocation or RTS order completion.
  Acceleration, Heavy yielding and constrained/infeasible velocities must be tested;
  ORCA's unconstrained-velocity collision claims cannot simply be inherited.
- Use exactly A–I, frozen worker/contact/Worker7 fixtures, representative24,
  command validation, conservation, snapshot continuation and repeated replay.
  A native ARM64 run does not prove another architecture/platform by itself.
- Require an implementation review of the winning measured approach before
  production integration. If a new subsystem/dependency/serialized contract is
  needed, obtain the corresponding explicit authorization first.

This requests permission to reopen a bounded architecture investigation, not a
decision to replace the entire navigation stack. The director decides whether the
visible movement consequences and scope are acceptable; no library choice is
presented as an already proven movement-quality result.

## Current playable scope and remaining gates

One existing launcher: `Builds/macOS/Play T075 AI Match.command`. Mode buttons:
`Звичайний матч проти AI` / `Полігон руху — ТЕСТ`. Playground supplies six Crew,
three canonical Loader Dozers, real Ore/receiver/HQ, obstacles/passages, direct
unit/camera shortcuts and restart. It uses the restored authoritative movement.
It is a convenient reproduction environment, not a repaired-movement claim.

New director requirement tests remain active in NUnit. Their RED results are
`BLOCKING_NOW`; no original regression, deadline or criterion was weakened or
removed. Core tests/protection passing do not overrule these unmet requirements.
Physical trackpad gestures and feel remain a real hardware/director gate.
After movement and trackpad review, development returns to substantially
incomplete T086 infrastructure and the remaining graphics pipeline. No AI,
balance, asset production, T075/M8.5/M9 closure is part of this work.
