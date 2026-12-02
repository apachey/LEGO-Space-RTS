# T075 — shared Crew navigation repair —2026-10-19

**2026-11-04 correction:** this report's gameplay-review readiness claim was
withdrawn after the director found human controls unusable. Its simulation,
navigation and AI receipts remain valid; they did not prove interactive input.
[Actual client-input repair and new human-vs-AI evidence](T075_PLAYABLE_CLIENT_HANDOFF_2026-11-04.md)
now govern the bounded gameplay handoff. No human acceptance is fabricated.

Director explicitly authorized a bounded investigation and root-cause repair in
the existing working tree, after the recorded two resource/assignment variants
failed to repair navigation. AI policy, prepared map, content, canon and balance
are unchanged. No new coordinator, scheduler, pathfinder or dependency.

## Original movement evidence

Preserved source tape: `Artifacts/T075-Crew-Repair-2026-10-19/Before/match.replay`.
Original systems are copied to `Before/SimulationSystems.cs`. Replaying with the
read-only observer still gives the original final hash `DA9034DFE7CB9CD5` at6555.
`Before/movement.jsonl` traces all six nearby Crew after routing, intent, candidate
selection, final collision safety, movement and harvesting. Worker7's exact
end-of-tick1425 snapshot is frozen under `Tests/Fixtures/T075/`.

| Question | Authoritative evidence |
| --- | --- |
| Intended destination | Worker7 exact delivery target(100.25,74.61322), outside HQ west edge x101. This is the destination, not its actual stalled position. |
| Actual path | At6555: position(98.997513,74.698212), corridor cells(197,149)→(200,149), next coarse waypoint(100.25,74.75), PathIndex1. HasTarget=true; target passable. |
| Reachability / receiver | Target lies0.75 from HQ edge, within legal1.25 receiving range. Actual stalled edge gap≈2.0025 is outside that range. Routing succeeds; delivery correctly refuses remote banking. |
| Local cancellation | Intent raw(88397,3654) gives step(4418,182). Candidate0 is selected, then `safety-cancel entity=7 other=9` resolves it to zero. This repeats through1500/1800/3600/6555. |
| Other agents | At1425 worker9 is at(99.436829,74.440247), target(99.057678,74.063614). Its one-cell corridor(198,148) has PathIndex1/count1. Exact-target distance0.53442 exceeds0.4 arrival; Ore15 distance2.03440 exceeds mining range2. Worker10 is a nearby stationary miner. |
| Lost terminal leg | MovementIntent returned zero when PathIndex reached Count, although only a coarse grid center had been consumed. TransformMovement requires actual target distance≤0.4 to finish. The worker thus retained an unfinished order with zero intent. |
| Priority mismatch | ScoreCandidate skipped **all** collision checks for lower-priority neighbors. Worker7 consequently chose a step final safety had to reject. Worker9 could likewise select a step canceled against stationary worker10. Right of way assumed that the other worker could move. |
| Oscillation / recovery | Restoring exact terminal steering alone kept the contact deadlock. Applying immediate safety but still ignoring stationary neighbors in lookahead let Worker7 deliver, then oscillate outside mining range. Consistent immediate safety plus stationary lookahead clears both phases. |
| Reservations / hauling | No reservation rejection occurs in this locomotion path. Terrain/corridor checks accept the desired step. Harvest/StartDelivery state and range checks are correct; no cargo transition or receiver accounting fault was found. |
| Why replan failed |20/40/60/100-tick recovery repeatedly routed the same valid endpoints. A one-cell path could again be consumed outside exact arrival, while candidate selection again chose a subsequently canceled step. Global routing cannot correct these local execution inconsistencies. |

This is a valid route defeated by two local implementation defects, rather than
an unreachable HQ, incorrect delivery distance, reservation contention or broken
hauling transition. Primary background on graph waypoints versus actual spatial
locations: [Red Blob Games, A* implementation](https://www.redblobgames.com/pathfinding/a-star/implementation.html).
No external algorithm or source code was imported.

## Minimal shared repair

`MovementIntentSystem` retains an exact final steering leg while a nonempty route
exists, even after its coarse waypoints are consumed. Intermediate waypoints stay
unchanged. Formation arrival uses its existing staging endpoint; braking uses
that same resolved endpoint. An empty/invalid route still produces zero intent.

`LocalSeparationSystem.ScoreCandidate` applies immediate collision safety to
every neighbor, including lower-priority movers. Right of way only suppresses
anticipatory yielding between moving agents; a stationary miner remains an
anticipated physical obstacle. Final safety, radii, compression limits, movement
priorities, fixed-point kinematics and route windows are unchanged. The bounded
14 candidates/24 neighbors and stable ordering remain. Humans and AI use the
same systems, with no special privileges, teleports or order-reset timeout.

Optional diagnostic observers record system boundaries and candidate/safety
decisions. They are absent from hashes/snapshots and never feed AI decisions.

## Executed regression and match evidence

Evidence root: `Artifacts/T075-Crew-Repair-2026-10-19/`.

- **Original RED before repair:** both lost-intent and original Worker7 delivery
  tests failed; first delivery=-1 after600 ticks. Independent stationary-neighbor
  selection test also failed before its local-safety repair. Receipts preserved
  in `Before/original-red.trx` and `Before/collision-red.trx`.
- **Original unchanged snapshot GREEN:** Worker7 legally deposits its original8
  Ore once at1442,17 ticks after loading the jam. It resumes mining Ore15 and
  has cargo again within the600-tick test. Every cargo removal equals the exact
  receiver pending increase, at a measured edge gap≤1.25. Ore conservation also
  includes the original pending paid Loader production. Snapshot continuation
  hashes match; end2025 hash`BF0376318A3F3B94`.
- **Two human-ordered Crew, player0:**8/9 deliveries in2400 ticks; peak stalled
  counter12,5 reversal diagnostics, replay hash`384520F788CD8002`.
- **Three human-ordered Crew, player1:**8/9/9 deliveries; peak stalled107 ticks
  (5.35s),24 reversal diagnostics, replay hash`0B082A1BF2E804BC`. Temporary contact
  remains visible, but every worker repeatedly returns to useful gathering.
  Neither scenario bypasses canonical collision/compression limits; Ore stays exact.
- **Blocked destination:** a completely closed authored wall yields an invalid
  empty corridor and no movement. Opening its existing Excavatable route lets
  the original move finish within0.4, without another move order. Replay hash
  `ABC8EEA948E39D6B`. Debug topology opening is test-only, never an AI command.
- **Unchanged actual match, two fresh runs:** legal harvest45, Service Bay814,
  first paid Loader1540, three-unit army2980, player HQ damage3688, victory6372
  (318.6s).34 normal commands,0 rejected, no final stalled Crew. Final replay hash
  **`444E2F86CAAAA590`** in both runs. Full replay and all31 streamed live-boundary
  hashes match in NUnit. Input timing, fog restrictions and normal victory remain.
- **Godot:** exact launcher headless smoke and actual Metal Forward+ rendering
  complete the same match/hash. Eight fresh captures include human controls,
  gathering, hauling, legal Bay, army, combat and destroyed HQ. Inspected hauling,
  player HUD/fog and final objective frames. Worker7 has delivered120 Ore at victory.

Full NUnit334/334 PASS, including all six new repair cases, M2 representative24,
navigation/separation, command legality, economy/construction/production, combat,
snapshot and replay tests. `congestion.trx`, integration stage logs and
`golden100.log` preserve execution evidence.100×3200-tick golden repetitions have
the same`2927CEAE03C9E046` final hash.

`./tools/verify.sh --integration` **19/19 PASS**,0 blocking/diagnostic failures:
`Artifacts/Verification/20261019T092130Z-integration-core-summary.txt`.
Additional CLI replay record/playback agrees at`2927CEAE03C9E046`; direct1600
versus snapshot800+800 agrees at`17B675290C4EBE76`. Final preservation receipt
is `Artifacts/T075-Crew-Repair-2026-10-19/protected-result.json`.
Full/milestone profile, new macOS export and26000-tick Stress60
benchmark are not claimed. Stress60 remains the separately classified
`BLOCKING_LATER — M9 large-battle acceptance`; its NUnit coverage still executes.

## Playable review and protection

One launcher: **`Builds/macOS/Play T075 AI Match.command`**. It builds and starts
the existing installed Godot4.7.1 .NET directly, without an editor or new install.
No `.app` export replaces the protected accepted assembly.

**Огляд AI** follows the army; **Економіка AI** keeps the base visible.
Each Crew shows cargo/capacity, gathering/return state and cumulative physically
delivered Ore. A prolonged no-progress counter is explicitly shown as movement
delay, distinct from intended AI waiting. **Грати**, normal fog/HUD/commands,
**Пауза** and **Спочатку** remain available. Restart reloads the identical prepared
scene. A passive-player match takes about5m19s; human intervention changes its
outcome through the ordinary rules. Temporary geometry remains intentional.

Protected baseline covers52,702 existing files, the exact4990 appearance and
three Godot receipts, Eagle/Bay, Power/Refinery history,14 T084 GLBs,14 T087
presentations,41 original LXF,126 source pins and frozen reconciliation/human
decisions. AI/map and all canon/content bytes stay unchanged. Preservation helper:
`python3 tools/Validation/validate_t075_crew_repair_protection.py`; it retains the
historical verifier/results and reuses its independent accepted-source checks.

Existing branch/tree/HEAD retained. Read-only upstream comparison confirms
origin/main`a6187e88632407a882f114e9ebb1e62f4cc83a19`; accepted integration base
remains`4858c32`. Fetch could not write sandboxed FETCH_HEAD; verified the remote
ref with `git ls-remote` instead. No commit, merge, stash, reset or clean.

The bounded prototype can proceed to **director gameplay acceptance** with
the recorded integration/preservation gates passed. This is not director acceptance
itself, full T075 expansion, T086 completion, M8.5 closure or M9 acceptance.
