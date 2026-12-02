# T084 — Hover Scout first production candidate

Historical2026-09-27 project-authored approximation below is retained. The current
2026-10-05 verified-part pilot, scope and review live in
[T084_HOVER_SCOUT_GEOMETRY_PILOT](T084_HOVER_SCOUT_GEOMETRY_PILOT.md). Old geometry
counts, source limits and regeneration command below describe the earlier asset.

**Candidate for director review, not accepted.** Only Hover Scout is modelled.
Accepted base: `4858c32`, PR #16; branch `codex/m85-t084-hover-scout`, ordinary
project checkout. No stash, new branch/worktree, canon, SimCore, content/viewProfile
or T085 HQ changes.

## Result and source limits

Editable Blender source, source-owned reproducible GLB, three authored LODs,
material slots, scanner pivots and all six T083 sockets are present. The target
is completed official LEGO 4910, page 1, step 7. The generator builds separate
plates, source 2×2 slopes, exposed console/levers, blue operator with gray
helmet/lime visor, shoulder scanner and rear equipment. Source raster and
[source manifest](M85UnitDesign/Batch01RockRaiders/References/hover_scout_source_manifest.json)
remain the comparison authority. Geometry is project-authored from the source,
not certified LEGO-part-library geometry. Unknown underside/interior is not
presented as verified; torso/face print is an interpretation, not copied art.

Only the approved low hover, brief scanner signal and small flat identification
tiles adapt appearance. Normal gameplay holds scanner pivots at rest, following
the newer T083 clarification. Review-only pivot motion demonstrates parenting;
it is not a new scan command or approved moving sensor tower.

## Editable assets and regeneration

- `ArtSource/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.blend`
- `GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb`
- `Content/Presentation/Assets/unit.rock_raiders.hover_scout.asset.json`

The `.blend` opens with Close shown. Hidden `EditableParts_*` collections retain
individual source parts; exported geometry is joined by material and assembly.
Unhide those collections for part editing; avoid displaying them over the joined
runtime copies. Regeneration is from the checked-in generator. Manual source
edits must be carried back into it to preserve the reproducible-export contract.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python tools/blender/generate_t084_hover_scout.py -- \
  GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb \
  ArtSource/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.blend
```

Blender 4.4.0 is checked explicitly. Regeneration to `/private/tmp/t084-roundtrip`
was compared with `cmp`: byte-identical GLB. Source `.blend` byte identity is not
claimed. Sidecar bounds are conservative transformed accessor bounding boxes,
not collision geometry. Source pitch: .32 world units per stud. Root scale 1;
no footprint stretching. Existing actor centre y=.5 is offset by a presentation
translation, keeping the actual lower plate at approximately .112 above ground.

| LOD | Triangles | Mesh nodes / surfaces | Assigned ceiling triangles / surfaces |
|---|---:|---:|---:|
| Close | 9768 | 12 / 12 | 11000 / 16 |
| Combat | 3306 | 12 / 12 | 4000 / 16 |
| Strategic | 1646 | 12 / 12 | 2000 / 16 |

Surface counts estimate base-pass draws; total renderer calls also include
shadows, transparency, UI and ground. Zoom hysteresis uses Close below 30,
Combat in the middle and Strategic above 62, with return thresholds 34/58.
These LODs preserve the same silhouette, so no large silhouette transition is
introduced. M7 source-colour material instances retain LEGO colours; team
changes only `Accent_LEGO_TeamTile`. Transparent parts are non-emissive. Signal
uses the existing fire event at `Socket_SurveyPulse`, lasting .18 presentation
seconds; the review can preview it without adding gameplay commands.

## Director review

From project root: `./tools/review-t084-hover-scout.sh review`.
The exported app accepts `--t084-review`; the local exported review launcher is
`Builds/macOS/Review Hover Scout.command`. Double-click it in Finder.
`tools/build-mac.sh` recreates both launchers after export. Godot needs
`open --args --log-file <path> -- --t084-review`: only arguments after `--`
reach `OS.GetCmdlineUserArgs()`. The original launcher omitted that boundary;
the client already used the correct API, so routing behavior was preserved.
`Builds/macOS/T084-review.log` records received T084 flags, the mode actually
initialized, each review key and the Esc scene-change result.

Launch fix verification (2026-09-27): fresh export and its compiled-content,
M7 and T081 smokes passed. Both exported arm64/x86_64 DLL hashes match the
current ExportDebug outputs (`assembly-match.txt`); the new startup markers
also prove the running app includes this code. Actual Finder double-click opened review; native
Z/X/C, Q/E, D, P (on/off), Space and Esc inputs were received; Esc initialized
the prepared ordinary game with selected Hover Scout and health UI. These
are technical launch checks, not director acceptance. Evidence is under
`Artifacts/Verification/T084Launch/`. Launcher regression:
`python3 tools/Validation/test_t084_launchers.py` (PASS, both modes, spaces
in path and unrelated working directory). `./tools/verify.sh --targeted workflow`
remains FAIL: two unchanged profile-routing assertions omit the existing
`m85-t083-target-gate`. Reproduced using HEAD versions of verify/common/test
in `/tmp/t084-baseline`; no launcher/client files participate in that failure.
This pre-existing harness blocker is recorded, not silently waived or fixed
outside this task.

- `Z / X / C`: exact 24 / 44 / 72 cell camera bands.
- `Q / E`: alternate camera angles.
- `D`: close detail view (6 cells; explicitly not a gameplay acceptance band).
- `P`: diagnostic movement of both real scanner pivots across all three LODs.
- `Space`: brief scanner signal.
- `Esc`: prepared ordinary game with Hover Scout selected next to existing Crew;
  health and selection visible, resources/scenario already supplied.

`./tools/review-t084-hover-scout.sh game` opens that ordinary game directly.
The scene uses existing authored FirstControllable content and the normal
composition, input, UI, simulation and UnitViewManager. Default canonical
opening is unchanged. Crew is the existing capsule placeholder, **not another
production model**. Judge pilot scale against its 1.45-world-unit height; final
Crew appearance and whole-roster scale remain future work.

Capture regeneration: `./tools/capture-t084-hover-scout.sh` (visible renderer).
Actual images and per-run logs are in `Artifacts/Screenshots/T084/` and
`Artifacts/Verification/T084/`. Both are intentionally ignored local evidence.
Review shows the same runtime GLB/material binding as normal gameplay. Its
shared M7 lighting/outline sits on a neutral inspection floor; it does not claim
to migrate the ordinary map to M7 Final.

## Verification and gate classification

BLOCKING_NOW: source/export contract, pivot geometry, materials/team isolation,
LOD switching/budgets, normal-game selected + health coexistence, regression
checks, exported loading and director visual judgement. Director judgement is
still **pending**. Seven negative/positive static tests reject empty pivots,
scale changes, bounds drift, missing sockets, mesh overruns and self-acceptance.
Runtime review checks actual transformed mesh points under each pivot separately
in all LODs, scanner sockets following the active pivot, team colour isolation
and 24/44/72 switching.

DIAGNOSTIC: isolated 45-model Combat rendering (no battle simulation), 300
measured frames after warm-up: direct review scene mean 8.50 ms, p95 9.09 ms,
120 FPS reported. The final exported application caps at 60: mean 16.69 ms,
p95 16.67 ms, 60 FPS reported; 1719 total renderer draw calls. This is not the canonical mixed 45-unit battle
acceptance. BLOCKING_LATER: that battle gate, roster migration, atlases, final
animation/damage/wreck, portraits and audio. See [issue status](T084_ISSUES.md).

The independent [Claude audit](T084_CLAUDE_AUDIT.md) is retained in full and must
be read for future T084 models; none of its conclusions became canon here.


## Executed checks (2026-09-27)

| Exact entry point | Result |
|---|---|
| `./tools/doctor.sh` | PASS 46, WARN 1 (net8 runtime roll-forward), FAIL 0 |
| `python3 tools/Validation/validate_t084_hover_scout.py` | PASS source hashes, GLB hash, import, bounds, sockets, geometry/budgets |
| `python3 tools/Validation/test_t084_hover_scout.py` | PASS 7/7 |
| `python3 tools/Validation/validate_m85_asset_pipeline.py` | PASS unchanged T081 fixture |
| `./tools/verify.sh --targeted assets` | PASS authorized rerun; original T081 import round trip remains green |
| `./tools/verify.sh --targeted core` | PASS, 317/317 NUnit, binary-content comparison, HeadlessSim and PrototypeRTS |
| `./tools/build-mac.sh` | PASS app export, codesign, compiled-content smoke, M7 accepted fixture and T081 |
| `./tools/capture-t084-hover-scout.sh` | PASS 9 fresh-launch rendered captures; repeated using exported executable via `T084_EXPORTED_BIN` |
| `cmp GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb /private/tmp/t084-roundtrip/hover_scout.glb` | PASS byte-identical independent Blender regeneration |

Targeted assets/core were selected for bounded asset and presentation integration;
no simulation, networking, content or format changes justify full milestone
verification. Integration/full and mixed battle acceptance were not run.
Initial sandbox executions failed before usable Blender/Godot startup and at
NuGet network access; authorized local reruns passed. No product regression was
hidden or acceptance threshold reduced. Exact logs remain in local verification
artifacts; content hash is `7741DB056689BCEF`.

Audit preservation: the entire original text (including its progress preamble)
was retained verbatim from the full attachment read. The Downloads path was no
longer present when saving the documentation, so original-file byte identity
could not be rechecked. No audit conclusions were edited or promoted to canon.
