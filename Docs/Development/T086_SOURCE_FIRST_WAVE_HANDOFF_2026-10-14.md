# T086 source-first wave — 2026-10-14

**2 new whole infrastructure candidates completed from6 selected;0 new director
acceptances.** Eagle connection-v2 is the sole approved infrastructure model and
is preserved exactly. The first-wave request replaces the inefficient roster-first
execution strategy, not gameplay, canon or acceptance criteria.

## Visible result and exact versions

| Complete candidate | Native parts | Asset version | GLB SHA-256 |
|---|---:|---|---|
|Rock Raiders HQ|259|`c19ed6f1dd931ff30eea172e038258e8cdfc88dabc32f22ef84d65eaa8ad4081`|`11ee5e234790d11b2f2802baef9b3b9f1772dcfdd6c7ef6fd894a65ac53fa9a8`|
|Rock Raiders Vehicle Service Bay|129|`c0d2e152c821f32a5951ff69946abd62a7fabf160d3df05e02c9b42405e3b1ca`|`7666fdbbcdc99075e44839fa4a49a3cc8073eeacef615a2688cc403093374652`|

HQ combines the complete command lookout, crane and service-gantry constructions
from4990 on a shared native3811 flat foundation. Source modules are compacted
rigidly, with their native sizes unchanged. The exact3404 upper turntable geometry
is bound to its genuine pivot at all three LODs. The Service Bay preserves the
whole four-column gantry, twin rails, sliding operator carriage and supported
30072 foundation; optional ore buckets/long strings and unrelated CAD terrain
are omitted for the service role. Figures and loose scenery are omitted.

Both are complete static facilities and independently reviewable. They do not
claim exact reproduction of the entire4990 playset or every detail of the T082
composite concept. The supplied digital scene is a secondary placement witness,
not an official LEGO-authored CAD file. T082 target pictures retain their actual
historical/generated classification; they are not relabelled official photographs.
These are pending geometry candidates, not accepted gameplay assets.

## Actual construction and pipeline improvements

Source for both candidates: officialLEGO4990 [PDF](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4129017.pdf).
HQ: p8-19 crane/lookout constructions, p19-34 gantry/carriage, p35-39 shared
foundation method. Bay: p19-34 complete gantry/carriage, with optional load omitted.
Exact source part IDs and full parent-resolved placement rows are in every
`assembly.json` entry. The native3811 flat alternative is explicitly disclosed;
no brick-built substitute relief terrain is imported.

The original local `Rock_Raiders/4990 - Rock Raiders HQ/4990.lxf`, frozen
`Artifacts/T084-Library-QA/converted/4990.mpd` and its provenance supply placement.
The input preparer verifies all949 source identities against the actual LXF and
resolves the complete MPD parent hierarchy using the existing T084 `world_rows`.
It also checked full7317/7315/7690 coverage1591/267/1435 for selection. Original
LXF, conversion, ownership and reconciliation records are never edited.

New contained tools reuse the existing real-part exporter and offline LDraw
loader, not a second renderer:

- `prepare_digital_sources.py`: full source coverage/hashes, deterministic tagged
  world rows,295-file licensed canonical snapshot and offline catalogue input.
- `digital_assemblies.py`: explicit whole-module recipes, native unscaled parts,
  source colours, complete relative transforms, recorded rigid adaptations,
  source-native ground datums and actual mechanical pivot retention.
- Existing `export.py` gains optional `--digital`; ordinary7317 mode remains.
  Winding, inverse-transpose/flat normals, mould LODs and GLB code are unchanged.
- Certified identity aliases are verified from the actual pinned alias row:
  `30499 ->3684a` is valid, not a proxy. Unsupported `ls01` filler is rejected.
  The old converter's `43802 ->4201` fallback is repaired locally to the actual
  native43802 reinforced underside, without a global T084 alias/allocation change.
- Unrelated source terrain and optional low-ground load parts are isolated before
  assembly. Actual foundations determine grounding; no global lift hides errors.
  HQ facilities are seated on the native baseplate body top. Only three expected
  .2-stud clutch interfaces connect it to the actual facility foundations.

The runtime moulds come solely from the already pinned licensed LDraw archive.
Per-file authors/licences and hashes remain in `Sources/LDraw` and
`Sources/construction-inputs.json`. Original CAD authorship/reuse rights are not
invented; the original private CAD is not redistributed. Official instructions
are internal references; no general publication or commercial licence is inferred.
No dependency or software is installed.

Reproduction in this working tree:

```sh
python3 -B tools/t086_production/prepare_digital_sources.py
python3 -B tools/t086_production/digital_assemblies.py
node tools/t086_examples/catalog.mjs Artifacts/T086-Source-First-Wave-2026-10-14/catalog-input.json Artifacts/T086-Source-First-Wave-2026-10-14/mould-catalog-v3.json Artifacts/T084-Production-Pilot/4910/node_modules/three
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/t086_production/export.py -- /private/tmp/t086-wave-rebuild building.rock_raiders.vehicle_service_bay,building.rock_raiders.hq --digital
```

Canonical library/alias checks use the existing restored official tree at
`/private/tmp/t084-ldraw-official-2026-08/ldraw/parts`; the295-file offline snapshot
and `offline-catalog-input.json` reproduce the identical mould catalogue without
network. The existing pinned archive restores that tree if the temporary directory
is later removed. Native IO/Stud.io ingestion was not added or claimed; this wave
uses verified LXF-derived MPD, not manually reconstructed instruction pages.
Per-version editable BLEND/GLB/LDR/part maps and exact builder/export source are
archived under `Versions/<assetVersion>/`.

## Six selected cases and source-first pruning

Selection reasons and exact wave gates: `wave-candidates.json`.

| Selected object | Why considered | Result / exact limitation |
|---|---|---|
|RR Vehicle Service Bay|Whole4990 compatible freestanding gantry; moderate fit and service adaptation|Complete new candidate|
|RR HQ|4990 whole command/crane/gantry constructions; strongest complex architecture source|Complete new candidate|
|Martian Aero Tube Hangar|Exact set7317 LXF and instructions; close faction/architectural identity|Skipped: source receiver shapes use brick-built substitutions and pulley/LS tubing; compatible complete native receiver/coupler assembly not verified|
|Martian Mechanical Workshop|7317 structure and7316 articulated claw could supply a different facility|Skipped: complete two-tower body, heavy passage and documented body/arm interfaces are unverified; isolated claw is not a building|
|Astronaut Solar Energy Array|Native7315 panel/hinge data; contrasting static energy facility|Skipped: spacecraft wings do not establish a stationary solar array and its supports. OMR's visible search returned no7471/60227 source|
|Martian Pressure Generator|Complete30587c01 shortcut might avoid manual factory assembly|Skipped promptly: its internal rows are the same zero-offset factory components already used. It supplies no independent witness resolving the145 bellows/inlet contacts; no new completed pump is falsely claimed|

These are this-wave gates, not a claim that all alternatives are exhausted.
The body/arm and stationary-panel cases require instructed adaptation work or a
closer whole source. Do not let them stop other source-ready production. Ore Plant
and Resonance Core remain explicitly unapproved with their existing construction
source gaps; no search for missing approvals was repeated.

## Actual visual and mechanical review

Actual Metal Forward+ captures:40 views for five actual staged models, including
16 views of the two whole new candidates. Agent inspection compared four angles,
24/44/72 (all three LODs), source instructions and T082 target direction. Contact
sheets `final-angles.jpg` / `final-distances.jpg` are actual renderer images.

The Bay reads as a planted four-support service gantry, rather than a generic
block shell. HQ reads as a connected worksite with a distinct high lookout and
long crane. At44 their silhouettes remain different; at72 the fine apparatus and
floor studs lose useful readability. Bright source specular highlights remain
visible at315 degrees. No unsupported/buried/duplicated whole parts were found in
the new final placements.190/369 source surface-contact pairs remain diagnostic;
source clutch/hinge interfaces and the three shared-foundation contacts were
inspected, not globally declared a physical manufacturing certificate.

No animation is invented. The crane turntable is real and retained; crane/carriage
are parked because the existing building presentation snapshot lacks authoritative
job/carriage payload. Work/idle/disabled poses are static and checked through
multiple clocks. Animation is NOT APPLICABLE to this static candidate presentation;
future event binding remains separate work. Transparent cones are Glass; no
unverified lamp or weapon emission is added.

## ONE review and controls

`Builds/macOS/Review T086 Instruction Infrastructure.command`.
Fresh launch opens the preserved approved Eagle. Select HQ or Vehicle Service Bay
in the dropdown. Left-drag or Q/E orbits, wheel zooms;24/44/72 select the matching
LOD. Target/source references and4990 link accompany the actual3D models.
Separate GEOMETRY/ANIMATION and version-scoped comments remain durable.
Only Eagle and the two whole candidates have geometry review enabled. New
candidates are labelled pending, not director-approved. Older7317 pump/platform
are clearly incomplete experimental entries with ACCEPT disabled. Unbuilt objects
have no ACCEPT. No human journal was written by automation.

## Verification and protection

`BLOCKING_NOW`: source truth/shape mapping, complete facility geometry, placement,
footprint/exit, normals/LODs, deterministic rebuild, real renderer, review guards
and protected assets. `BLOCKING_LATER`: job readout/animation integration, mixed
battle performance, normal-game integration and full-roster acceptance.
`DIAGNOSTIC`: contact counts, triangle budgets and source-preview imagery.

Executed commands/results:

- `./tools/verify.sh --targeted assets`: PASS six blocking stages0 failures,
  summary `Artifacts/Verification/20261014T100108Z-targeted-assets-summary.txt`.
- `python3 -B -m unittest discover -s tools/Validation -p 'test_t086_source_first_import.py' -v`: PASS7 hazard regressions.
- `PYTHONPATH=tools/Validation python3 -B -m unittest tools.Validation.test_t086_examples_launcher tools.Validation.test_t085_design_batch tools.Validation.test_t084_production_batch`: PASS27 existing regressions.
- Actual Blender4.4 final export and independent repeats: GLB/LDR/assembly/ink
  byte-identical for both candidates. Offline catalogue rebuild is byte-identical.
- `python3 -B tools/Validation/validate_t086_source_first_wave.py`: checks exact
  source/alias/closure/reference hashes, canonical31 identities, ready guard,
  every placed part/ground/uniqueness/mask/exit, three native foundation interfaces,
  GLB normals and all LODs, exact render versions and deterministic source outputs.
- Shared launcher `--audit`: PASS31 identities,5 actual models,26 unavailable,
  static poses, aspect/version comments, stale-hash refusal and unchanged real
  human journal. `--capture-batch`: actual Metal Forward+40 screenshots.
- Existing current protection verifier:14 accepted T084 GLBs,14 accepted T087
  presentations/source/DLL/journal,41 original LXF,126 frozen mould hashes,
  2783 historical files and57 answers/18 comments PASS unchanged.
-46,981 prior protected files checked. The sole permitted hash difference is the
  AGENTS-required appended T086 issue section; its entire earlier history is an
  identical prefix. Before that authorized append, all46,981 matched exactly.

Initial sandbox Blender139, NuGet restore/certificate errors and localhost-bind
failure are retained. The same pinned tools/tests passed with required local
cache/network access. No criterion was relaxed. A new exit-socket regression
initially expected full depth instead of the centred footprint's forward boundary;
canonical6-cell depth gives18.75 studs, so its invalid expected value was corrected.

LOD triangles: HQ246079/182754/131513; Bay103806/70766/54341. Large-battle budgets
are not benchmarked; these are pending candidate meshes, not a frame-rate claim.
Full/milestone verification, new moving cycles, networking, mixed battles and
normal-game T086 integration are NOT RUN. No new macOS app export; delivery is the
actual Godot review launcher. No canon/SimCore/gameplay change or new dependency.

## Remaining infrastructure

28 remain unfinished:2 exact-instruction sources,15 adaptable-module sources,
11 partial sources. These source-availability classes are not ready whole digital
assemblies. Full identities: `remaining-source-readiness.json`. Two new candidates
and the accepted Base bring whole candidate geometry to3/31, with only1 approved.

Allowed changed files: contained T086 tools/tests/shared review/launcher/source
assessment; PROJECT_STATE, appended T084 issue status and this handoff. Existing
branch `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`; current working tree retained.
Read-only upstream check verified `main a6187e8` matching the local configured ref.
No commit, merge, stash, reset, clean, push or gameplay integration.
