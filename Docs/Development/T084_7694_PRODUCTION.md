# T084 — 7694 complete production candidate

2026-10-06, unmerged. Director authorizes **only**
`7694:unit.astronauts.t3_trike` for production geometry. Reconciliation authority
is the immutable additive [technical/flex overlay](T084_TECHNICAL_FLEX_PASS.md).
No reconciliation inputs, source ownership, gameplay or canon change.

**COMPLETE PRODUCTION CANDIDATE — DIRECTOR REVIEW REQUIRED.**
This is the assembled MT-31/T3 Trike, including its installed operator,
canonical factory replacements and required decorations. No automatic acceptance.
The separate accepted4910 and twelve accepted batch GLBs remain byte-identical.
7648/57702, the other blocked manifests and sixteen unresolved technical/flex
cases remain outside authorization.

## Scope and exact candidate

- Scoped authority: `Artifacts/T084-Production-7694/authorization.json`, bound to
  the current fifteen-ready-manifest overlay hash; global authorization is false.
- Runtime: `GodotClient/Assets/M85/unit.astronauts.t3_trike/unit.astronauts.t3_trike.glb`.
- SHA256: `4854e258484bdfd83a5d75517036e5f4bb552d3c66c6e8d63a3f72a4a012fd51`.
- Editable source: `ArtSource/M85/unit.astronauts.t3_trike/unit.astronauts.t3_trike.blend`.
- One hundred physical geometry roots account for all102 source references
  exactly once:91 vehicle contributors,11 installed crew references. Two pairs
  of source half-hoses become two complete canonical71952 sleeves. Crew installation
  is explicit production-only allocation; frozen excluded-source accounting stays.
- Pinned official LDraw2026-08 and293 SHA-verified dependencies, plus the separately
  locked installed Studio58947 shell. That file identifies LEGO Digital Designer,
  2013-08-14, CCAL2.0. No generic replacement shapes or missing-component surfaces.

## Three independent rotor registrations

All datums below are in each physical **wheel's own canonical frame**.
The full unit then receives one rigid180-degree presentation yaw to Godot−Z.

| Source | Official replacement | Physical station | Datum and shell frame |
|---|---|---|---|
|39|One Black2723|3706/6L axle32, wheel40, central rear drive|Wheel-local(0,0,20), wheelR×Rx(−90°); canonical boreY0..10 maps to wheelZ10..20. Printabley3 face faces outward wheel+Z.|
|61|One White3736|3705 axle54, wheel64, front strut|Wheel-local(0,0,10), wheelR; canonical boreZ±10 maps to wheelZ0..20.|
|62|One White3736|3705 axle46, wheel63, mirrored front strut|Independently computed wheel-local(0,0,10), its own wheelR; separate handed station, same symmetric physical pulley interface.|

2723 is intrinsically Y-axis;3736 is Z-axis. The axle/wheel chain is proved
independently at each station; no central transform is reused for a front pulley.
Radial registration residual is below.002LDU. The2515b wheel hub/collar ends
at localZ−2; the inward face of each replacement is atZ10, inside its open bowl.
No source87751 rotor proxies remain.

Technical clarification: the earlier prose described the two front axles as3L;
the unchanged native source and official inventory identify3705, whose exact
canonical geometry is **4L**. The6L central3706 and the two3705 stations remain
distinct. This production record does not alter the frozen identity proof.
Official installation review: front wheels p15/sub5, central decorated2723
p19/sub5. Canonical root/subfile hashes are recorded in `surfaces.json`.

## Complete assembly and appearance

The source vehicle structure is retained. One rigid yaw maps the actual front
cockpit/paired strut wheels to−Z, with+Y up,.32 world units per stud and a
ground/bounds-centred root. Existing gameplay footprint identity is unchanged;
presentation bounds do not become new simulation authority.

Operator fig-006982/inventory59832 uses full canonical torso, hips, two legs,
two arms/hands, decorated balaclava head3626bpr0443, white2446 helmet and
ChromeOrange2447 visor. Native2419 seat-to-leg datum(0,−9,18) and hip pivot
(0,12,0) determine the seated frame. The upper body pivots about that fixed
joint; both full hand sockets reach the actual4593 control ball within.004LDU.
4592/4593 are one298c02 allocation. No source accessory pose is exported.

Required flat ink is applied to the actual canonical surfaces, with no coincident
decal shell. Both head/torso prints and all six59620/4506052 stickers are present:

| Source part | Physical parent | Official instruction placement |
|---|---|---|
|2|58947 tube badge|p8/sub5|
|16/17|41748/41747 upper/outer flanks, paired markings|p10/main12|
|18|6636 black strip|p10/sub3|
|39|2723 outward white-circle disc marking|p19/sub5|
|76|50747 canopy arrow|p13/main14|

Exact downloaded references and hashes:

- Head element4281385: `d183c0c008b8ee9028f29299f30e7d477b4009893cfadec0f007a7b4cb0e657f`;
  [inventory-linked catalog image](https://cdn.rebrickable.com/media/parts/elements/4281385.jpg).
- Sheet7694stk01/59620: `5ab1c29bd7877f61163e4c42e668120c7b588f841b4f1b2bb1f7a65d6185b7d9`;
  [catalog image](https://img.bricklink.com/ItemImage/PN/0/7694stk01.png).

Downloaded2026-10-06. `head-reference.json` and `sticker-reference.json` retain
URLs/provenance. Project-authored rectification uses finite ink colours; runtime
contains no lit catalog photograph. Outside the canopy's die-cut marking, the
surface retains the exact canonical translucent glass colour and alpha.

## Bounded verification and review

Execution results, current hashes and log hashes are recorded in
`Artifacts/T084-Production-7694/verification.json`; the detailed geometry
assertions remain in `geometry-qa.json`. Independent Loader/Blender processes
must produce byte-identical GLBs before staging. The established validator's
acceptance assertions are retained, using only this task's authorization and
immutable successor manifest. Ten fault-injection tests reject wrong rotor IDs,
shared transforms, incorrect axes/seats, retained proxies and detached hands.

Final executed results: geometry/rotor/LOD QA **PASS**, independent GLB rebuild
**PASS**, Godot two direct parses plus oriented editor-import equivalence **PASS**,
exported macOS smoke/real-renderer capture **PASS**, winding/normals **PASS**,
T084 **305/305 PASS**, LEGO **37/37 PASS**, all4297 sealed files **PASS**.
`tools/verify.sh --targeted assets` passes all six required stages, including
the existing T081 asset contract and import round trip. Commands/logs:

```text
python tools/Validation/validate_t084_7694.py
python -m unittest discover -s tools/Validation -p 'test_t084*.py'
python -m unittest discover -s tools/Validation -p 'test_lego*.py'
node tools/Validation/test_t084_surface_bake.mjs
python tools/Validation/audit_t084_7694.py
```

Python is the existing bundled runtime; Blender4.4 and Godot4.7.1.NET are
already installed. No new software dependency. Exact GLB/import fingerprints
and log hashes are in the final audit, with director acceptance explicitly false.

Authored Close/Combat/Strategic LODs:113571/111147/104528 triangles.
Maximum surface deviation:0/.001986/.008 world units. Geometry conservation,
distinct LODs, oriented normals/winding, exact coverage, no duplicate source and
replacement shell, seating, scale and bounds are mandatory. Gameplay/VFX/lights
are unchanged. Internal front/rear/left/right/top/cockpit and three-quarter
renders are diagnostic evidence only.

`protected-start.json` seals4297 pre-existing files, including13 accepted GLBs,
historical receipts,57 answers/18 comments,126 restored library files,41 LXF,
frozen reconciliation, canon, T083, SimCore and previous production artifacts.
No accepted asset is regenerated. The old review ledger and accepted batch app
are unchanged. No commit/merge/stash/reset/clean.

One launcher: **`Builds/macOS/Review T084 7694.command`**.
It selects only `review-7694.json`: clean asset, rotation, gameplay direction,
24/44/72 distances and Ukrainian ACCEPT/PROBLEM UI. Decisions remain exact
GLB-hash scoped in the existing Godot review store. The accepted13 models,
7648 and all reconciliation-blocked units are outside this carousel.

`BLOCKING_NOW`: director acceptance of this new7694 hash.
`BLOCKING_LATER`: later game integration/presentation acceptance, outside scope.
`DIAGNOSTIC`: offline multi-angle captures and mechanical trace data.

## Subsequent director decoration rejection and correction

The above original candidate hash/build evidence remains historical. Director
rejected its prints at that exact hash. [Decoration-only correction](T084_7694_DECORATION_CORRECTIONS.md)
records the exact comment, all eight decorated elements, corrected hash, unchanged
physical assembly and current bounded verification. Only the corrected7694 hash
is a repeat review candidate; no previous decision is inferred across hashes.

## Subsequent director acceptance — 2026-10-06

Corrected7694 now has an ACCEPT receipt for the exact current `58029d332038…`
GLB. This supersedes only the pending-review status above. No geometry regenerated;
original and corrected PROBLEM/build records remain preserved.
[Current acceptance authority](T084_61680_FOCUSED_INVESTIGATION.md).
