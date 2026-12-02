# T075 — movement quality investigation — 2026-11-04

## Director feedback and authority

Director personally played the human-versus-AI prototype and said:

> та наче все ок було
> рух юнітів всеодно проблемний

Provenance: explicit director feedback in the current Codex chat, 2026-11-04.
This is positive **preliminary gameplay feedback** on human input and the basic
RTS loop, with a significant unresolved movement-quality concern. It is not
unconditional T075 acceptance. The original Worker7 regression repair remains
valid evidence for that specific contact, not general movement acceptance.

## Bounded investigation

Existing tree/branch `codex/m85-t084-hover-scout`, HEAD `7bfc8fb` retained. Upstream
freshness cannot be verified: `git ls-remote origin refs/heads/main` failed DNS.
Local origin/main remains `a6187e88`; accepted integration base `4858c32` read.
All prior dirty work is preserved. No commit, merge, stash, reset or clean.

Read Phase09B movement architecture, T075 AI/navigation/client handoffs, command
formation, arrival, routing, local separation, kinematics, harvest/delivery,
contact approach and presentation interpolation. The ten-scenario evidence
recorder is an opt-in mode of the SAME T075 scene and launcher, using real GUI
InputEvent routing, normal opening, ordinary AI and paid production. No world
mutation or fixture resource grants. Tick stepping is accelerated only for
recording; frame sequences compare spatial behavior, not real-time smoothness.
Native normal-clock interaction is checked separately.

Allowed runtime scope: existing SimCore movement/formation/local separation and
only supported interaction defects; existing client review hook/launcher;
read-only diagnostics and deterministic regressions. No art, canonical content,
AI policy, map, source library, speed/radii/clearance or public replay format
changes. Verification: confirmed regressions and original Worker7 BLOCKING_NOW;
full NUnit and cross-system integration BLOCKING_NOW; actual-input playable
review and replay/protected-state BLOCKING_NOW. Stress60/M9 stays BLOCKING_LATER.

Evidence root: `Artifacts/T075-Movement-2026-11-04/`.
Primary sources consulted for existing architecture's steering/corridor concepts:
[Reynolds, Steering Behaviors](https://www.red3d.com/cwr/steer/gdc99/) and
[DetourCrowd data separation](https://recastnav.com/DetourCrowd_8h_source.html).
No reference code, third-party dependency or replacement system imported.

## Preliminary measured causes — repair pending

- B / D: six-Crew input at tick640 produces138 reversals in own Crew1/3/6
  while arriving (86/14/38). Rear-row staging is a distinct resolved route goal.
  Transform recognizes an intentional arrival hold, but MovementIntent continues
  steering past it. Position alternates across the staging endpoint, while
  StuckTicks is reset to0. This is authoritative motion, not Godot interpolation.
- C / E: six legal Harvest orders on the same visible node produce546 final
  safety cancellations during640 ticks; peak no-progress315. At1996–1998 Crew6
  resolves to zero; Crew2/3 still select steps predicting its original desired
  motion and are canceled, then Crew1 is canceled against Crew2. Replanning the
  same valid route cannot repair inconsistent one-tick predictions. Crew4 also
  alternates lateral avoidance directions while its desired heading is stable.
- Initial open single movement, retargeting and three crossing paths complete;
  zero safety cancellations in these initial scenarios. No global routing or
  presentation defect is inferred from a local crowd failure.

Complete baseline, bounded repair and final verification are pending below.

## Supported repairs and isolation evidence

- Intentional staging hold now produces zero movement at the existing0.4 arrival
  distance, without completing the final slot order. Actual arrival sample2 was
  incorrectly included in the first test's zero-velocity assertion: arriving
  from outside the tolerance on that tick is legitimate. The corrected assertion
  checks continued waiting after entry; original trace still contains repeated invalid moving
  holds beyond entry (the original156-sample RED receipt is preserved). This corrects test timing, not the required behavior/deadline.
- Local resolution performs at most ONE additional14-candidate pass for stopped
  proposals against resolved neighbor steps, then repeats final collision safety.
  An avoidance-only reversal cost uses existing authoritative velocity; direct
  route candidate0 remains exempt. Isolation without that cost restored Crew4's
  failure (0 delivery,47 consecutive reversals), so that simplification was rejected.
- Friendly idle/arrived units participate in bounded local separation when
  temporarily compressed. Lower priority yields physically with the same speed,
  acceleration, terrain, corridor and final-safety checks.24-neighbor cap and stable
  tie breaks remain. No teleport, hostile push or new order is issued.
  Original frozen stopped-crowd test was RED (gap39107 raw vs nominal45874), then GREEN.
- Contact pursuit now stops at an already legal contact range, as ranged pursuit
  already does. Three attackers retain their legal target/weapon cadence; approach
  slots guide approach, rather than forcing a firing unit to walk around another
  attacker. Original frozen corner had Crew/Loader26 firing but HasTarget=true
  for1495 no-progress ticks. Frozen regression now clears the approach and attacks.
- Existing formation endpoint search checks stationary FRIENDLY non-members;
  the cohort's members are excluded. Production rally uses that same search for
  each paid arriving unit. No competing formation or reservation layer, hidden
  enemy query, persistent manager or shared traffic schedule was introduced.
  Three ordinary paid rally arrivals were RED (same occupied endpoint), then GREEN.
- Full NUnit caught passenger entities retaining Navigation/Movement while their
  world Transform is removed during loading. Local/world arrival checks now skip
  those passengers, consistent with existing movement systems. Five original
  transport regressions remain required; no test was removed or weakened.

Diagnostic preparation failures (hidden/occupied placement, premature production
checks, missing rally and GUI update timing) remain preserved in separate folders.
They did not change the live map, setup resources, canonical costs or original
frozen collision fixtures. Heavy production uses a fresh normal match via the
actual restart button, so it can be exercised before normal victory. A blocked
exit without a rally/order is legitimate occupancy, not a reason to disable it.

## Additional actual-input finding: occupied contact endpoint

The first complete repaired-client run deliberately FAILED its real group-attack
assertion. At tick5472 Loader22 circles at(99.567,72.1075), with314 no-progress
ticks and no fired shot. Its assigned HQ slot is(100.116,73.116). Visible enemy
miner9 is stationary at(99.9711,73.2647), only0.207world from that slot, while the
combined collision radius is1.2world. Static routing correctly sees walkable
terrain; the physical interaction endpoint is occupied. Loader24/26 are already
attacking from legal positions. This is separate from the earlier in-range
attacker and friendly-compression defects.

Frozen `before-occupied-contact.snapshot` plus the same legal Move and Attack
reproduce it in NUnit (Loader22 still approaching,714 no-progress ticks after800).
`occupied-contact-red.trx` preserves RED. The existing16-slot contact approach
now invalidates a slot occupied by a known stationary agent and chooses another
free slot. It reuses the existing retained-reservation mask and stable nearest
assignment. Enemy occupancy is consulted only when visible to the attacking
player; the actual ordered target is excluded. Ranged pursuit is unchanged.
`occupied-contact-green-executed.trx`:15 targeted tests PASS, including this
original reproduction, frozen crowd fixtures, exact accounting and legal AI replay.
No general pathfinder/traffic layer or target override was needed.

## Final evidence and practical result

Ten scenarios were exercised in the same client: open Crew, harvesting/hauling,
three crossing paths, six-unit Move, HQ navigation, Loader obstacle maneuver,
three-Loader group, group attack, mid-route retargeting, and occupied production
exit/rally. Frame sequences and traces are retained, including every failed run.
Primary final Crew sequence: `Final/MovementReview/`; final heavy sequence:
`Final-Heavy/MovementReview/`. The former tape replays on the final contact code
at tick2020/hash`911A2D56E68DDC69`. The latter completes at5472/hash
`EB8C6EC870B0A6F3`, with matching replay, all three commanded attackers firing at
HQ, all final approaches complete. Heavy review starts from a fresh normal match
through the same restart; no initial resources/units are granted.

| Observed symptom | Before | Final |
| --- | --- | --- |
| Own six-Crew arrival reversals in equivalent input window |138 |0 |
| Six-Crew harvest/delivery640-tick window |546 final safety cancellations,290 reversals, peak no-progress315 |21 cancellations,16 reversals, peak209; deliveries continue |
| Frozen original six-worker crowd,1800 more ticks |Crew4 delivers0;77 consecutive reversals |All six deliver; exact Ore accounting and repeat hashes PASS |
| Three paid rally arrivals |Repeated occupied coordinate leaves unfinished orders |Three distinct legal arrivals finish without extra clicks |
| Original stopped compressed crowd |Persistent gap39107 raw vs nominal45874 |Restores nominal clearance within30 ticks |
| Actual three-Loader HQ attack after enemy-occupied-slot reproduction |Loader22 still approaching after800 ticks,714 no-progress |All three strike HQ and finish approaches; final UI window peak12,0 safety cancels |

The original350-tick Loader capture is a spatial comparison, not a completion
assertion: canonical speed/path length can require longer. Final review permits
1000 ticks and asserts arrival; the unchanged crowded-rally snapshot regression
also completes without another click. Around-HQ six-Crew capture remains a
transit/retargeting window, not a claim that an infeasible400-tick deadline passed.
Recorder `replans`/`oscillations` fields include the whole world/AI; subject-only
counts above come from `analyze_t075_movement.py`, not those global totals.
Zero velocity with a target includes intentional formation waiting and is not
by itself a failure. No numerical quality score is invented.

[Before/after captured frames](../../Artifacts/T075-Movement-2026-11-04/comparison.md).
These accelerated fixed-tick sequences compare spatial movement. Normal-clock
macOS play independently confirmed continuous interpolation, prompt mouse
response, stable group waits/arrival, retargeting, attack-move and direct attack.
No presentation interpolation/animation or accepted art was changed. The found
oscillation was already in authoritative positions/velocities.

### Actual native human match

The ordinary launcher was physically operated, with the AI playing continuously.
Six canonical starting Crew received ordinary Move/AttackMove/Attack inputs,
scouted the opposing base and attacked the visible HQ. **Human victory at5635**,
final hash`E736CC48C6BE3C11`; the actual recorded command tape replays identically.
Screenshots in this chat show the grouped march, revealed enemy base, accepted
attack, visible shots and HQ health changing to orange. `Native-Final/input.jsonl`
and `Native-Final/Godot/match.replay` retain the native input/authoritative tape.
No special unit/resource grant or outcome script was used. Restart and camera
keyboard focus were physically exercised. Only this owned game process was closed.

This found a legacy diagnostic-label bug: `Finish` demanded an AI victory even
in normal human play, and falsely printed WORKER_NAVIGATION on a legitimate
human win. The original log remains; normal outcomes now print MATCH_COMPLETE,
while the automated passive-player smoke retains its AI-sequence requirements.
This presentation-only correction changes no outcome or command.

### Executed verification

- `./tools/verify.sh --integration`: **19/19 PASS**, no blocking/diagnostic failures,
  `Artifacts/Verification/20261104T163530Z-integration-core-summary.txt`.
  Full NUnit **341/341 PASS**, including seven new regressions, original Worker7,
  representative24, all normal navigation/collision, economy, production, combat,
  transport, snapshot/replay, ENet authority/reconnect and HUD/minimap coverage.
  Earlier5 transport failures and failed UI attack receipts are retained, repaired,
  and superseded by this executed final profile; no coverage was waived.
- `python3 tools/Validation/test_t075_client_input.py --artifacts
  Artifacts/T075-Movement-2026-11-04/Input-Final`: **PASS**, actual GUI/input path,
  zero runtime errors, human+AI commands, replay`4B0A794FEF2FA758` at2868. Includes
  paid Bay160 Ore and Loader125 Ore/15 Energy, actual damage, pause and restart.
- Exact launcher `--movement-review`: final Crew evidence and heavy actual-input
  assertions complete; `Final-Heavy/MovementReview/result.json` records5472 and
  matched replay`EB8C6EC870B0A6F3`. Candidate/body traces and actual PNGs retained.
- Exact launcher `--smoke`: **Godot PASS**, AI victory6464/hash`CC8449733659B25B`.
  Two fresh HeadlessSim T075 matches produce that same hash,30 commands,0 rejected,
  no final stalled Crew. Gather45/Bay814/first Loader1540/army2980 remain; damage3786
  and victory6464 legitimately differ from old3688/6372 due movement/contact changes.
  Old tapes/hashes remain historical; no old hash was forced or overwritten.
-100×3200-tick golden repeats all match`3E3CA2871FB56168` on the final code.
  Public sim protocol19/snapshot21/replay16 and content hash`7741DB056689BCEF`
  are unchanged; recorded final-code replays match. Full/milestone export and
 26000-tick Stress60/M9 acceptance were not run or claimed.
- `python3 tools/Validation/validate_t075_movement_protection.py`: **PASS** against
 2849 existing source/pin files plus49,874 frozen art/review artifacts; accepted
 14/14 GLBs/presentations,41 LXF,126 mould pins, three4990 receipts and accepted
 export unchanged. AI, map, canonical content/rules, T082/T083 and reconciliation
 history are byte-identical. No donor rights-unresolved model entered a build.
- Final whitespace/shell syntax and bounded diff inspection PASS. No new package,
 engine dependency, public serialization format, architecture or balance change.

Source changes: existing movement/formation/local-separation, production rally
and contact approach; existing scene review hook/launcher; opt-in recorder,
seven deterministic fixture regressions and read-only evidence/protection tools.
Only development documentation/state records changed outside those sources.

### Remaining quality limits and review

Dense six-worker gathering at one node/receiver corner still shows temporary
no-meaningful-progress up to209 ticks/10.45s in the observed window. It is not
hidden as an AI wait; workers subsequently physically deliver and resume. This
is a remaining movement-feel limitation, not a claim of perfect ordinary traffic.
Global routing was not replaced; no demonstrated global pathfinding defect or
independent Godot interpolation defect was found. Large-scale Stress60 traffic
remains separately deferred. No final animation/art production was undertaken.

The director's positive preliminary gameplay feedback remains accurately recorded.
The repaired prototype is handed back for movement-feel judgement using the same
**`Builds/macOS/Play T075 AI Match.command`**: six Crew selected; RMB move, A then
click for attack-move/visible target, B building list, Service Bay→Loader, help,
AI overview and restart remain available. No technical workaround selection is
requested. Director movement acceptance and unconditional T075 acceptance remain
open; T086/M8.5/M9 are not closed by these tests.
