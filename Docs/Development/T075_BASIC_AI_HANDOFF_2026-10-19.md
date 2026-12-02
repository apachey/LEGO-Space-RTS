# T075 — first functional RR opponent —2026-10-19

**Current navigation-repair addendum:** the director authorized a bounded shared
movement repair, now verified on the original frozen jam and unchanged playable
opening. [Current gameplay-review handoff](T075_CREW_NAVIGATION_REPAIR_2026-10-19.md):
NUnit334/334, Worker7 delivery/resumption and repeated match hash`444E2F86CAAAA590`.
The implementation/acceptance history below retains the **pre-repair checkpoint**;
its failed quality results and old hashes are not the current playable result.

**Observable legal match implemented; T075 quality acceptance BLOCKED by Crew
navigation.** This is a playable prototype, not T075/M9, T086 or M8.5 completion.
[Precise blocker and two-attempt stop](T075_CREW_NAVIGATION_BLOCKER_2026-10-19.md).

## Exact 4990 acceptance and independent artwork backlog

The director's “затвердив” is registered in
`Content/Presentation/t086-4990-appearance-acceptance-2026-10-19.json`, backed by
three actual unchanged Godot ACCEPT_APPEARANCE_ONLY receipts in the4990 journal.
AssetVersion`d23e3c78cf0cb2466d49de2235b460a90401627f5df45d193e4fb6effd216846`;
GLB`c447d022ef36d1bfbfd58a6ab7a86cfe997bcb5975cfab7ebbd00c588d5107ba`;
review runtime`ddcf9baaf49105c56c639c0ae973f89ab7062eca9344ce3103d8609f226bb5f2`.
Receipts at2026-10-18T23:43:02/43/46 are retained exactly as recorded. No Godot
receipt was fabricated. The later chat approval has a recorded date and exact
quote, without an invented message timestamp. Appearance and source selection
are frozen; the original reconstruction handoff has an explicit current addendum.

Missing30271pr0004/30271px3 base decoration, three Crew torso and four face prints,
upstream71613/30346/30348 Needs Work details remain disclosed fidelity differences.
Full physical chain threading is unverified. They are not an appearance re-review
or a T075 blocker. Full-fidelity/manufacturing claims remain unqualified/open.
Crane overhang3.616world, source/derivative rights, operational clearance, event/
socket/exit binding remain genuine gates before affected production integration
or shipping. No rights-unresolved donor model entered this match or a game build.

Eagle connection-v2, Vehicle Service Bay, Power Station/Ore Refinery decisions,
14 T084 geometries,14 T087 presentations, sources and every previous journal are
preserved. All other unaccepted infrastructure artwork stays provisional.
Artwork may proceed independently from gameplay under its own approved scope;
no building-geometry production took place here.

## Implementation and boundaries

- `SimCore/Runtime/AI/`: copied player-knowledge boundary; bounded stateless RR
  opening policy; local match adapter and replay/evidence. Decisions at2Hz on20Hz
  ticks, at most8 commands/decision, six fully visible authored placement previews,
 10-second economy/build retries and one-second affordable production checks.
- `SimCore/Runtime/Scenarios/T075MatchScenario.cs`: one64×48-cell playable interior
  in the existing map format, mirrored RR bases and two standard Ore deposits per
  side. Each side starts with canonical500 Ore/120 Energy/0 Crystals, six Crew/HQ.
- Existing server validator checks every bot request; ordinary CommandBuffer and
  CommandExecutionSystem execute Harvest, Build, AssistConstruction,
  QueueProduction, Move, AttackMove and Attack. No direct AI writes to ECS state,
  free resources, instant jobs, ignored prerequisites, hidden enemy coordinates,
  random choices, presentation timing or new dependencies.
- The bot receives own economy/assignments and currently visible resources/enemies.
  It uses the publicly briefed opposing start as a search destination, acquiring
  entity targets only after visibility. No omniscient strategy scoring or hidden
  last-known updates. Current rules re-evaluate affordability, destroyed facilities,
  missing builders/units, depleted deposits and blocked placement; cargo return is
  preserved. The worker traffic failure remains explicit, not hidden by micro.
- `EntityVisibility` and three existing consumers fix self-occluding HQ targeting
  equally for human and AI, after explicit director approval. A visible occupied
  footprint cell makes the structure visible; fog cells/occlusion behind it remain
  unchanged. The exact authorized clarification is recorded in canon and the
  technical decision log; economy/combat balance and formats are unchanged.
- `GodotClient/Scenes/T075Match.tscn` / `T075MatchRoot.cs`: separate playable scene,
  ordinary client controls/HUD, AI intent/resource diagnostics, labels for temporary
  geometry, observation following the army, pause and deterministic restart.
  Observation changes presentation viewer only; it never changes bot knowledge.
  Protected `RtsCompositionRoot.cs` is byte-identical to this task's start.
- `GodotSimBridge` has optional tick/command hooks and presentation-viewer selection;
  absent the new scene, existing behavior is unchanged. AI save state is unnecessary:
  the policy reconstructs decisions from a restored snapshot and authoritative tick.

No faction expansion, personality/difficulty system, general strategy planner,
coordinator, scheduler, traffic solver or new public binary format was introduced.
The required short-match objective is opposing HQ destruction, observed from real
combat/destruction state; damage/outcome is never scripted. Human opposition can
change the result, and the player can destroy the AI HQ.

## Real executed short match

| Event | Tick | Game time |
|---|---:|---:|
|Native Ore extraction|102|5.10s|
|Paid Service Bay complete|814|40.70s|
|First paid Loader Dozer spawned|1540|77.00s|
|Three-unit group available|2980|149.00s|
|Player HQ receives combat damage|3855|192.75s|
|Player HQ destroyed|6555|327.75s|

33 actual bot commands,0 validation rejections. Service Bay costs160 Ore/20 Energy
and800 builder ticks; each Loader Dozer costs125 Ore/15 Energy and720 production
ticks. Six Crew+three Dozer use15 operations; existing HQ/Bay provide20 capacity.
HQ generation and actual gathered/delivered Ore fund the opening. All values come
from existing M8 content; no new economy or combat tuning.

Headless and actual Godot/Metal Forward+ runs agree on final hash
`DA9034DFE7CB9CD5`. Ordinary command-tape playback matches the final hash. Streaming
recorded inputs at original tick boundaries independently checks every200-tick
live state hash without running AI. A restored mid-match snapshot and a fresh bot
also produce identical commands and state through paid replacement of a lost unit.
The no-idle-deadlock assertion remains failing after those replay checks.

The existing hasher includes pending future commands; a preloaded complete replay
has a different intermediate buffer from live one-tick input. Live boundary proofs
are therefore separate from replay final-hash validation; no existing replay
format/checkpoint test was altered. This corrects an initial harness assumption.

## Verification and honest gate status

- `dotnet build LEGO.SpaceRTS.Phase10.sln --no-restore --disable-build-servers -m:1`
  — PASS,0 warnings/errors.
- `./tools/verify.sh --integration` — **FAIL, one blocking NUnit stage**; other18
  stages PASS, including content, ordinary Godot, T081/T082, all five ENet/authority/
  privacy/reconnect/replay smokes, HUD and accepted M7. Exact summary:
  `Artifacts/Verification/20261019T000818Z-integration-core-summary.txt`.
  This invocation caught a too-short replacement-unit test wait; the fixture now
  waits the actual serial canonical production durations and retains its assertion.
- Final full NUnit (`dotnet test SimCore.Tests/SimCore.Tests.csproj -c Release
  --no-build --no-restore --disable-build-servers`) — **327 PASS /1 FAIL out of328**.
  `Artifacts/T075-Basic-AI-2026-10-19/final-nunit.log` confirms32 live-boundary
  hashes, final replay hash and0 rejected commands before the retained Crew
  navigation assertion fails. Snapshot/unit-replacement and every existing
  regression PASS. The earlier Debug full run was interrupted and is not counted
  as PASS (`nunit-debug-interrupted.log`).
- `dotnet test ... --filter 'FullyQualifiedName~T075'` — last bounded run10 PASS /
  1 FAIL (Crew navigation); ownership/fog/privacy, blocked construction, resources,
  builder loss, snapshot continuation and unit replacement otherwise PASS.
- `dotnet HeadlessSim/bin/Debug/net8.0/HeadlessSim.dll --t075-match ...` and exact
  launcher `--smoke` — legal full match/replay succeeds, **exit1** explicitly marks
  `BLOCKING_NOW_WORKER_NAVIGATION`. Earlier sequence-only PASS evidence does not
  waive this subsequently added required quality gate.
- Exact launcher `--capture` — actual Metal Forward+ match and seven images:
  opening, human controls, harvesting, Service Bay, army, attack, destroyed objective.
  Visually inspected. Current renderer evidence is reusable for identical scene/
  policy bytes apart from the subsequently added final blocker wording.
- `python3 -B tools/Validation/validate_t075_protection.py` — independent current
  accepted receipts, original source/pin and52,689-file start snapshot verification.
  Results: `Artifacts/T075-Basic-AI-2026-10-19/protected-result.json`.
- `git diff --check` and launcher shell syntax — PASS.
- Full/milestone profile, the full-profile100×3000-tick CLI golden run, macOS
  export and26000-tick Stress60 benchmark — NOT RUN. The existing NUnit
  100×600-tick determinism gate and ordinary Stress60 fixture tests did execute
  and PASS within the full NUnit run. Existing Stress60 remains BLOCKING_LATER for M9; this small worker
  case is BLOCKING_NOW for T075. No criteria or coverage were removed/weakened.

## One director launcher and review

**`Builds/macOS/Play T075 AI Match.command`** — double-click in Finder. Requires the
existing installed Godot4.7.1 .NET and .NET SDK; builds the saved source first.
No new `.app` was exported and the accepted old exported assembly is untouched.

Starts in **Огляд AI**, with labelled temporary HQ/Bay/Crew/Dozer, AI intent and
resources. The camera follows the offensive group after assembly. **Грати** returns
to your faction's normal fog, HUD and commands, with your six Crew selected.
LMB/drag select, RMB acts, B opens construction; existing HUD handles production.
**Пауза** pauses; **Спочатку** restores the same deterministic initial state.
Allow about5m28s with a passive player; interference changes the battle normally.
Worker path-delay and final blocker messages distinguish the simulation defect
from the intended bot strategy. No final T086 art is required.

Human review can assess intent readability, controls and actual opposition; this
is not a request to accept the unresolved navigation defect. Next implementation
requires explicit bounded scope approval as described in the blocker report.

## Protection and Git

Existing tree `/Users/pavlosidash/Developer/Lego-Space-RTS`, existing branch
`codex/m85-t084-hover-scout`, HEAD`7bfc8fb`. Explicit user request overrides normal
new-worktree isolation; all pre-existing dirty work is retained. Upstream fetch
succeeded; origin/main`a6187e88632407a882f114e9ebb1e62f4cc83a19`; accepted integration
base remains`4858c32`. This task's implementation remains unmerged/uncommitted.
No commit, merge, stash, reset or clean. No source selection reopened, asset
regenerated, donor model distributed or gameplay balance changed.
