# T075 — actual human input/client repair — 2026-11-04

The director's report invalidated the earlier gameplay-review readiness claim.
October's legal AI match, replay and screenshots proved simulation/presentation,
not that a human could operate the client. That distinction is now an explicit
gate. No human gameplay acceptance is recorded by this repair.

## Reproduction and supported cause

Launched the **exact** `Builds/macOS/Play T075 AI Match.command`, without a smoke
flag, in the real macOS Godot window. Physical OS clicks and keyboard were used.
The old opening started in observer mode, disabling player controllers. Clicking
Грати did enable the player0 controllers and switch ownership/viewer correctly;
keyboard pan worked. It did not fix the broken selection/targeting path.

`Artifacts/T075-Input-2026-11-04/Before/Probe/input.jsonl` proves that the UI
received the clicked button while `GetViewport().GetMousePosition()` reported
`(2253.6,902.4)`, outside the1920-wide viewport. Worker4's projected point was
approximately `(1213.24,587.76)`. Selection polled the former position and held
button state each render frame. It could miss a short click entirely or select
empty terrain. Camera edge scrolling read that same out-of-bounds coordinate and
continuously panned right. A later trace showed own entities projected at x−4000.
The delivered InputEvent/GUI coordinate and the polled coordinate disagreed.
This is observed runtime evidence, not a claim about an unproven Godot/OS defect.

Additional broken links:

- Move/Attack HUD buttons were explicitly disabled placeholders. Attack cursor,
  cancel/deselect and center-selected bindings were missing. Crew lacked a usable
  build button; production showed four indistinguishable diamonds with hidden costs.
- Human requests went straight into the command buffer, without the bot adapter's
  shared server validation or useful rejection feedback.
- Build preview checked geometry but not the complete fog-aware command validator;
  it could suggest a hidden site that command validation correctly rejected.
- Building picking used large circles extending well beyond the visible footprint.
  Focusable buttons also consumed arrow-key navigation while the camera polled it.
- Actual move input exposed a marker positioned globally before entering the scene
  tree. Native checking also found Esc handled twice, canceling build and then
  clearing selection. Both defects now have actual-input coverage.

Official engine references: [viewport event coordinates](https://docs.godotengine.org/en/stable/tutorials/inputs/mouse_and_input_coordinates.html)
and [Viewport.push_input](https://docs.godotengine.org/en/4.5/classes/class_viewport.html).
No external code, package or alternative controller framework was imported.

## Small repair within the existing client

Selection now handles delivered mouse down/motion/up events, including clicks
whose press/release both occur between render frames. Camera pointer tracking,
middle-drag, ground targeting and build preview use those viewport coordinates.
Edge scrolling requires a valid pointer, window focus and no hovered UI. World
clicks remain unhandled-input actions, so HUD clicks do not issue world commands.
Building picking follows its projected footprint. Existing FOV, movement, camera
speed/limits, fixed simulation and canonical controls are unchanged; T075 uses
the existing72-cell prepared framing to expose all six starting Crew above HUD.

Existing Move/Attack/Stop/Hold and Build controls are wired to their existing
commands. M/A activate targeting; enemy or terrain selects Attack/AttackMove.
B opens the existing four-building list with cost and valid/invalid ghost; Esc
cancels without losing the selected builder. Empty click/Esc deselect, marquee
and Shift selection work, C centers, arrow/middle pan and wheel zoom remain.
Unavailable placeholder Patrol/Spread buttons are no longer offered as controls.
This bounded UI is not the complete35-family M8 frontend.

Production displays names, distinct glyphs, costs, queues and prerequisite/reason
tooltips. Its enabled state uses the same server validator as submission. T075
enables `GodotSimBridge.ValidatePlayerCommands`; accepted human and bot requests
enter the ordinary authoritative command buffer. Rejected requests produce a
Ukrainian reason; movement has a visible destination marker. No direct UI writes
to SimCore, free resources, debug grants, instant construction or new rules.
Hidden build previews do not disclose concealed obstacle reasons. Enemy worker
cargo/task details are not exposed in human mode.

Normal launch starts in the human Rock Raiders mode, with six friendly Crew
selected and compact Ukrainian help. Грати activates human input; Огляд AI
explicitly disables it and changes only presentation viewing. Керування toggles
help; База returns the camera; Пауза/Продовжити and Спочатку remain real controls.
Friendly/enemy labels identify Ви/AI in addition to existing faction colours.

## Executed actual-input test

Run `python3 tools/Validation/test_t075_client_input.py --artifacts <output>`.
It invokes the exact director launcher with `--input-test`, opens the real Metal
renderer, and verifies its exit code, test receipt and absence of runtime errors.

Mouse actions use `Viewport.PushInput(..., true)` through normal scene-tree
Input/GUI/unhandled routing; keyboard actions use `Input.ParseInputEvent` and the
real InputMap. The test never invokes selection/controller actions, emits button
Pressed signals, or submits commands directly. It only reads resulting state
and advances the ordinary fixed clock during bounded waits. AI BeforeTick and
ordinary SimCore systems continue running on every advanced tick.

The test-only window is unfocusable to prevent live OS pointer events racing
synthesized gestures. Normal macOS window focus and physical input were checked
separately with the ordinary launcher. This test flag does not affect normal play.

Final checked receipt: `Artifacts/T075-Input-2026-11-04/Final-Direct/checked-result.json`
— **PASS, exit0, zero Godot runtime errors**. Actual-input trace and nine PNGs are
under its `InputTest/`; `human-vs-ai.replay` preserves the human and AI commands.

| Actual input/UI action | Observed authoritative result |
| --- | --- |
| Грати, observer switch, Грати | Player0 owns the selected Crew; input enabled in play and disabled in observer mode. |
| Arrow keys, middle drag, wheel, C, minimap | Camera pans/zooms/centers through the existing controller/UI. |
| Quick Crew click, box, empty click, Esc | Exact Crew4 selected; Crew5/6 grouped; selection cleared correctly. |
| Move HUD button then terrain; physical-style RMB move | Normal Move command, actual movement and arrival. |
| RMB Ore | Full8 cargo, physical return and bank increase; other ordinary human workers also gather. |
| B, Esc | Build mode cancels while Crew4 remains selected. |
| B, actual Service Bay button, invalid and legal placement | Invalid site rejected, no queued Build; valid site charges160 Ore exactly once. |
| Wait ordinary builder work | Completed Bay at tick1306 in the final deterministic input sequence. |
| Select Bay, actual Loader button | Paid125 Ore/15 Energy production queue; Loader22 spawned at2026. |
| Select Loader, RMB northern public-map route, A + visible enemy HQ | DirectOrder is confirmed in SimCore at2789; HQ health falls at2853. |
| Pause/resume buttons | Time stops/resumes as requested. |
| Спочатку | New initial snapshot byte-identical; six Crew, canonical resources and human controls restored. |

Final human-input tape: tick2860, **hash`C855F1EA6B15E114`**,11 human commands and
12 AI commands. Its ordinary replay reaches the same final hash. Two fresh actual-input runs also produced byte-identical replay tapes. Wall-clock
pause/resume input can land on a different tick in a separate run, so different
human tapes need not share a hash; each recorded tape must reproduce exactly.

Earlier failed interaction receipts remain. They exposed a placement hidden under
the HUD (the test now uses the actual minimap to expose the site), then missing
fog-aware preview validation, marker/probe lifecycle errors, and OS pointer
interleaving during synthetic button gestures. No assertion, cost, prerequisite,
fixture resource or original navigation regression was weakened to obtain PASS.

## Native macOS and regression results

Ordinary launch was physically operated through desktop automation: short Crew
click, RMB movement, RMB Ore, arrow pan, B/Esc, pause/resume and restart. Visible
Ore rose **500→540** from the ordered worker. Window focus/keyboard routing and
the real HUD/selection highlight were observed. Native screenshots are retained
in this conversation; `Native/input.jsonl` preserves events and queued commands.
The Esc double-handling found there was repaired and rechecked in the final test.

- Full NUnit **334/334 PASS**, including original Worker7, economy/construction,
  navigation, combat, command legality and replay coverage. Human selection/UI
  coverage comes from the actual Godot interaction test, not NUnit simulation tests.
- `./tools/verify.sh --integration` **19/19 PASS**:
  `Artifacts/Verification/20261104T125450Z-integration-core-summary.txt`.
  Includes live ENet command/snapshot/reconnect/replay and HUD/minimap regressions.
- Exact launcher AI-only regression also PASS at6372 with unchanged hash
  **`444E2F86CAAAA590`**. It is a separate AI preservation gate, not human-input proof.
- Full/milestone export profile and large Stress60 benchmark were not rerun for
  this client-only change. No `.app` export or accepted-assembly replacement.

## Protection, scope and review

Client/controller/HUD files, the existing launcher, new input test/probe, and
development handoffs are the bounded changes. SimCore, AI, prepared map, navigation,
balance, canon, accepted GLBs/presentations and LEGO sources are unchanged.
`tools/Validation/validate_t075_client_protection.py` checks the current source
baseline plus the original frozen T084–T087 artifact corpus and independent
accepted-asset/source/journal pins. Current receipt: task `protected-result.json`.
The first protection run found the126 pinned files under `/private/tmp` absent.
They were restored from the existing local official archive after verifying its
locked SHA-256 and every individual file hash. No differing file was overwritten,
no source original changed and no download occurred; `pinned-cache-recovery.json`
records this recovery. The initial failed receipt remains preserved.

One director launcher remains **`Builds/macOS/Play T075 AI Match.command`**.
The bounded human-vs-AI prototype has real input evidence; director judgement
of feel, readability and strategy remains pending. Temporary geometry/portraits
and the broader M8 command frontend remain outside this repair. T086/M8.5/M9 are
not closed by it. No unrelated art production, package changes or Git operations.

Existing working tree/branch `codex/m85-t084-hover-scout`, HEAD`7bfc8fb` retained,
with all prior dirty work. Read-only upstream still matches origin/main`a6187e88…`;
accepted integration base remains`4858c32`. No commit, merge, stash, reset or clean.
