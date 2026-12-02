> **Director decision2026-10-07: T087 PRESENTATION ACCEPTED.** Current hover,
> idle/moving bob, mechanical settling and green front/orange rear lamps are
> accepted. [Exact source-version receipt](../../Content/Presentation/t087-presentation-acceptance.json).
> The implementation below is retained as the accepted pipeline baseline.
> T084 geometry acceptance is unchanged. Historical pending-review wording and
> smoke output below describe the original pilot handoff, not current acceptance.

# T087 — 4910 hover/lamp implementation pilot

Scope authorized by the director on 2026-10-07. Current working tree on
`codex/m85-t084-hover-scout`; no commit or merge. Authority:
[presentation handoff](T087_PRESENTATION_HANDOFF.md), accepted
[4910 design](M85UnitDesign/Batch01RockRaiders/hover_scout.md), and current
hash-scoped T084 acceptance. No full-roster T087 or T088/T089/T091 work.

## Visible candidate — presentation acceptance PENDING

- The complete accepted vehicle and seated operator translate vertically as one
  assembly in every LOD. Low hover stays at the existing 0.112 world-unit base.
  Idle bob is 0.009 world units at 2.1 radians/second. Existing T065 locomotion
  blend reduces that bob by up to 35%, adds up to 0.010 lift and uses 22% of
  T065 suspension displacement during travel. A delayed locomotion response
  (5/second, gain 0.025) gives small vertical rise/settling at start/stop.
  These are review candidate parameters, not newly accepted canon.
- No banking, pitch, yaw or independent nose motion. The actual chassis and
  operator move, including all limb meshes; reserved scanner/tool pivots stay
  empty and at rest. Contact relationships, mesh scale and local bounds stay fixed.
- Only the physical green front/orange rear bulbs emit. Green goggles share
  the source material batch: a local position mask excludes them. Both colour
  surfaces exist and are bound in all three LODs. Source colour, transparency,
  roughness and metallic values remain the lamp shader inputs.
- Four local lights follow the assembly; front lights use `Socket_Lamp` and
  rear lights match the accepted rear bulb centres. Range 0.65 world units,
  energy 0.35, no light shadows. Emission energy 0.65. No glow geometry or
  transparent-material-wide automatic emission is added.
- Ordinary gameplay follows the already-existing brief signal (0.18 seconds),
  in accordance with T083. Forced on/off is a review-only comparison. No new
  scan command, speed change, collision, target or authoritative state.

## One focused review

Build: `Builds/macOS/LEGO Space RTS.app`.
Launcher: `Builds/macOS/Review T087 Hover Scout.command`.
Regenerate the launcher with `./tools/write-t087-launcher.sh Builds/macOS`
after `./tools/build-mac.sh` if rebuilding later.

The opening shows only the accepted 4910, with accepted M7 final lighting,
outline, 58-degree gameplay camera pitch and exact 24/44/72 bands. Ground seams
make legal travel visible while the camera follows. The fixture uses compiled
content, real SimCore snapshots and ordinary Move/Stop commands. A 2-second
idle interval precedes each 6-cell travel leg; simulation sets its speed/turns.

Controls and clickable buttons are Ukrainian:

| Control | Review action |
|---|---|
| I / M | Idle/stop or repeated legal travel with settling pauses |
| Q / E | Rotate the camera in 45-degree increments |
| Z / X / C | Exact 24 / 44 / 72 distance and Close / Combat / Strategic LOD |
| L | Existing signal state → forced off → forced on comparison |
| Space | Preview the existing brief presentation signal |
| P / R | Pause/resume or restart from the same opening |
| Esc | Close the review |

Judge hover naturalness, bob amplitude, start/stop settling, restrained lamp
readability and clipping/floating contacts. Geometry is already accepted and
is not submitted again. Buttons **T087: ПРИЙНЯТИ / T087: ПРОБЛЕМА** append an
explicit human decision plus optional comment to
`user://t087-4910-presentation-review.jsonl`. Each receipt records the T087
scope, exact assembly build ID and locked GLB hash. No decision is generated on
launch or by tests. T084 receipts/authorization are never changed.

## Verification and limits

Selected profile: targeted core plus focused imported-geometry/runtime checks,
existing T084/LEGO suites, macOS export and protected-state checks. This bounded
client change does not require networking, Stress60, Blender regeneration or
full-roster presentation acceptance.

- `BLOCKING_NOW`: build/import, 317 NUnit tests, existing 345 T084 / 37 LEGO
  tests, actual imported mesh binding/contact/bounds checks, lamp mask/LOD
  checks, 30/60/144 Hz bounded presentation variation and repeatable fixed-delta
  samples; exported 24/44/72 review runtime; frozen state/hash checks.
- `BLOCKING_LATER`: director T087 ACCEPT/PROBLEM, subsequent full-roster T087,
  T086 mixed battle/performance, T088 destruction, T089 portraits, T091 audio.
- `DIAGNOSTIC`: rendered review captures. They demonstrate the exact review
  opening but do not establish human acceptance of motion/lighting.

Execution evidence and final results: `Artifacts/T087-4910-Pilot/`.
`./tools/test-t087-pilot.sh` checks the source host; its optional executable
argument checks an exported app without editor-only path overrides.
`python3 tools/Validation/validate_t087_hover_scout.py` compares the initial
working tree and existing 4,627-file protected seal without rerunning
reconciliation. All 14 accepted GLB hashes, 41 source LXF, T083, SimCore,
asset bounds/selection metadata and blocked manifests must remain identical.
The pilot changes three existing client files, this report/PROJECT_STATE and
new review/check/launcher tools only. No geometry rebuild, dependency, canon
amendment or new rig subsystem.

Presentation determinism is for repeatable review, not simulation authority:
identical input/delta sequences repeat exactly; 30/60/144 Hz presentation is
bounded within 0.004 world units at the checked endpoint. Headless review uses
fixed 60 Hz samples while simulation remains 20 Hz. Normal rendering uses
elapsed time and the existing T065 blend/tier behavior.

## Executed result — 2026-10-07

| Check / exact entry point | Result |
|---|---|
| `./tools/verify.sh --targeted core` | PASS, 8 stages; 317 NUnit tests, zero skipped |
| `PYTHONDONTWRITEBYTECODE=1 /Users/pavlosidash/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest discover -s tools/Validation -p 'test_t084*.py'` | PASS, 345 tests |
| Same interpreter, `-m unittest discover -s tools/Validation -p 'test_lego*.py'` | PASS, 37 tests |
| `/Applications/Godot_mono.app/Contents/MacOS/Godot --headless --disable-crash-handler --log-file /private/tmp/t087-import.log --path GodotClient --editor --import` | PASS, no visible editor |
| `./tools/build-mac.sh` | PASS, Debug build zero warnings/errors; export, signing, compiled-content/M7/T081 exported smokes PASS |
| `./tools/test-t087-pilot.sh` | PASS, source host 24/44/72, actual idle/movement, lamp state/on, all imported-mesh regression checks |
| `./tools/test-t087-pilot.sh 'Builds/macOS/LEGO Space RTS.app/Contents/MacOS/LEGO Space RTS - M7 Visual Style Exploration'` | PASS, exported headless matrix; subsequently reverified the final exported build by renderer captures below |
| `/Applications/Godot_mono.app/Contents/MacOS/Godot --headless --disable-crash-handler --log-file /private/tmp/t087-game-heading.log --path GodotClient --quit-after 1000 -- --automated-smoke-immediate-exit --t084-game --t084-smoke --t084-heading-smoke` | PASS, ordinary UnitViewManager, both movement axes, simultaneous selection/health |
| `python3 tools/Validation/validate_t087_hover_scout.py` | PASS, 14 GLBs / 41 LXF / 4,627 sealed files; SimCore/T083/bounds/selection/reconciliation unchanged; only allowed existing/new source files |
| `python3 tools/Validation/validate_phase10.py`; `git diff --check`; `bash -n tools/test-t087-pilot.sh tools/write-t087-launcher.sh` | PASS |

Final exported renderer opening and imported-geometry checks PASS for
`idle24.png`, `lamps24.png`, `moving44.png`, `idle72.png`, with matching
`capture-*.log` under the artifact directory. The exact app executable above
was invoked with `--disable-crash-handler --resolution 1440x900 --quit-after
1000 -- --automated-smoke-immediate-exit --t087-review --t087-smoke
--capture-path ABSOLUTE_PNG`, plus `--t087-zoom 24/44/72`,
`--t087-lamps-on` for the lamp comparisons and `--t087-moving` for moving44.
Each run required both T087 PASS markers and absence of runtime/shader errors.
The final captures use the updated review floor, with no model/motion changes.

Initial sandbox runs could not write Godot user/editor files, restore through
the network or bind the pre-existing workbench UX test's local HTTP socket.
Those checks were rerun with the required access and passed; no coverage or
criterion was weakened. A lamp shader identifier error was caught by the first
runtime and corrected before the successful source/export/renderer checks.
Intermediate logs remain available; they are not counted as PASS.

Not run: integration networking, full/milestone/Stress60, Blender regeneration,
unrelated art labs and full-roster acceptance. Canon impact NONE. Source changes
are grouped into the 4910 production view/T065 frame handoff, standalone review
and checks, launcher/test/protection scripts, and development status/report.
No dependency, commit, merge, stash, reset or clean. Human T087 review remains
PENDING; T084 geometry acceptance is unchanged.
