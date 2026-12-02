# T084 —4910 verified-part production-geometry pilot

**Superseded after another director rejection.** Current exact rendering cause and
correction: [T084_HOVER_SCOUT_RENDER_ROOT_CAUSE](T084_HOVER_SCOUT_RENDER_ROOT_CAUSE.md).
The wrist-post trimming and former technical claims below are historical; current
pipeline preserves full wrists and correct reflected triangle winding.

**The first pilot below was rejected by the director.** The current bounded
correction, neutral pose, exact geometry counts and review are in
[T084_HOVER_SCOUT_PILOT_CORRECTIONS](T084_HOVER_SCOUT_PILOT_CORRECTIONS.md).
The earlier scanner pose/team tile and verification counts below are historical
evidence, superseded for current4910 presentation. Visual acceptance is pending.

2026-10-05, unmerged `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`.
Director authorizes geometry work for complete+ready manifests; only4910 executes
before its visual acceptance. Other13 eligible manifests wait. Blocked manifests,
all reconciliation JSON conclusions and global production_authorized=false remain
unchanged. No production acceptance, global export, commit or integration.
Upstream refresh was attempted; GitHub DNS unavailable, refs not assumed fresh.

## Candidate and evidence

The earlier project-authored approximate model is replaced by29 verified physical
component representations.19 station components are excluded exactly as the frozen
4910 reconciliation manifest specifies. SourceLXF, source/ref ledger, human57
answers/18 comments and restored126 library hashes are unchanged. No new research
or human session. Source assembly roles remain chassis, pilot and held scanner.

Pinned official LDraw2026-08 archive/hash and every loaded dependency are checked
before mesh use. The existing preserved Three.js0.186.1 CPU LDrawLoader (MIT) has
four locked code hashes; no software or new dependency is installed. Blender4.4.0
exports the runtime GLB and editable `.blend`; Godot4.7.1 .NET imports them.
132 part/primitive/config dependencies have exact hash/provenance records and
[full attribution](../../ArtSource/M85/unit.rock_raiders.hover_scout/LDRAW_ATTRIBUTION.md).

Physical/appearance choices:

- Jet torso973paj replaces the old incorrect973p8g safety-stripe print.
- Logical inventory3048c uses official LDraw3048b with explicit catalog keyword;
  rear3049c uses hollow-bottom geometry, rather than diagnostic3049d centre-stud.
- Physical hips/legs3815b/3816c/3817c and blocked-stud head3626b are explicit.
- New visor2447b uses its verified native frame, rather than old2447 origin.
- Helmet30038 has no official pinned root: the exact protected Studio/LDD shape
  is retained. Its header says NeedsWork/CCAL2.0; no official certification claim.
- Authenticated Jet head pattern is unavailable. The verified physical head has
  project-authored flat vector ink from the official inset and
  [BrickLink Jet photo](https://img.bricklink.com/ItemImage/PN/3/3626pb0106.png),
  whose downloaded bytes/hash are recorded. It is not a photo texture or official
  print-geometry authority. Helmet/face appearance remains visual acceptance.

Official inventory colours remain nine LEGO source colours, plus red face ink
and the approved flat team tile. Team changes affect only that tile. No generic
vehicle redesign, footprint stretching or photorealistic diorama.

## Placement and mesh checks

Native source/ref frames supply construction placement; canonical shape choices
are applied per component, never inferred from proximity. Chassis ground contact
is sourceY=-15.9999LDU. Feet and cockpit seat have the same sourceY=-32 plane;
console2342 base and rear3049c base meet that plane. Front slopes/4081b brackets,
lights, hinges/levers, torso/hips/head and corrected visor keep their verified
connection context. Prints retain local orientation. LEGO mating interiors are
intentional; editable originals are hidden and excluded from runtime copies.

The diagnostic figure held its tool low and rolled in the grip. Production rest
pose articulates right arm/hand around the documented3818 shoulder X axis and
aligns the binocular barrel axis horizontally. It then clocks30304 by90degrees
and seats its+6LDU barrel in the actual3820 grip centre (0,-.8229,-9.8948).
Canonical30304 primitive cylinder radius4LDU and3820's14.5degree grip axis verify
centre error<1e-7LDU and axis dot>.9999. Arm/hand internal frames stay rigid;
only the same tool is regripped. Its authored rest pose remains part of director visual acceptance. Official4910 page1 step7 establishes the held,
shoulder-height horizontal tool role; numeric rest angles are authored mechanical
placement, not falsely attributed to an exact angle in the illustration.

The first raised diagnostic pose exposed remaining tool roll; the complete
connector-seated pose supersedes that diagnostic. SourceLXF stays byte-identical.
No final scanner/hand animation is claimed; ordinary gameplay pivots remain at rest.

Root scale1, +Y up/-Z forward, origin at chassis ground centre. Pitch remains
.32world units/stud (.016/LDU). Runtime low hover is .112+.016sin offset. Existing
Small collision/navigation footprint and canonical identity remain untouched;
selection and health use existing presentation bounds/sockets. No authoritative
Godot physics is introduced. Bounds are measured from actual GLB geometry.

Close preserves all15105 canonical input triangles one-to-one by vertices/material;
maximum Float32 export drift2.9659272e-7world units. Extra triangles are flat Jet
ink/team tile. Every LOD rejects nonfinite/nonunit normals, degenerate triangles,
exact duplicated triangles, bad indices or missing surfaces. Combat removes
coplanar tessellation; Strategic applies bounded20% reduction with maximum vertex
surface error.008world (0.5LDU). No missing surfaces/degenerate/exact duplicates.

| LOD | Triangles | Meshes / surfaces | Pilot budget triangles / surfaces |
|---|---:|---:|---:|
| Close |15932|2 /12|24000 /16|
| Combat |14934|2 /12|22000 /16|
| Strategic |12063|2 /12|19000 /16|

These explicit geometry budgets replace ceilings assigned to the earlier approximate
boxes, which cannot retain genuine LEGO surfaces. Draw/surface ceiling stays16;
Close geometry conservation and bounded reduction are new stricter checks.
Canonical45-unit mixed battle performance remains BLOCKING_LATER T086; old45-model
approximation timings do not certify this asset. No acceptance criterion is waived.

## Build and simple review

Runtime: `GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb`.
Editable source: `ArtSource/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.blend`.
Sidecar: `Content/Presentation/Assets/unit.rock_raiders.hover_scout.asset.json`.
Existing isolated/game scenes and unit binding are reused. Default review shows
one selectable-looking Hover Scout, neutral floor/shared M7 lighting, normal
24/44/72-cell camera and concise controls. Technical panels/three-model comparison
require explicit `--t084-diagnostics`. No review Workbench redesign.

Double-click `Builds/macOS/Review Hover Scout.command`. Q/E rotate, Z/X/C switch
normal distances, D gives detail, Space previews brief signal, Esc opens the
prepared ordinary game with selected Hover Scout. Existing Crew remains a proxy.
Director only needs to say looks right or describe a specific visible problem:
shape/proportions, colours/prints/pilot, side/rear/gaps, ordinary-camera readability.

Private evidence/build logs/PNG captures/input backups:
`Artifacts/T084-Production-Pilot/4910/`. No runtime image derived from reference
photographs. Only4910 is supported by these pilot scripts; a reusable roster
procedure/batch is deliberately deferred until director visual acceptance.

One-pilot rebuild, using existing private inputs and preserved vendor files:

```sh
python3 tools/t084_production_pilot/prepare_4910.py
node tools/t084_production_pilot/geometry.mjs \
  Artifacts/T084-Production-Pilot/4910/input.json \
  Artifacts/T084-Production-Pilot/4910/surfaces.json \
  Artifacts/T084-Production-Pilot/4910/node_modules/three
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
  --python tools/blender/generate_t084_hover_scout_pilot.py -- \
  Artifacts/T084-Production-Pilot/4910/surfaces.json \
  Artifacts/T084-Production-Pilot/4910/input.json \
  Artifacts/T084-Production-Pilot/4910/build/hover_scout.glb \
  Artifacts/T084-Production-Pilot/4910/build/hover_scout.blend
python3 tools/t084_production_pilot/finalize_4910.py
python3 tools/Validation/validate_t084_production_pilot.py
```

The installer rejects stale generator/input/surface hashes. Independent output in
`rebuild/` compares byte-identical with `cmp`; `.blend` byte identity is not claimed.
Sandbox Blender startup crashes in Metal before Python; authorized installed-tool
execution succeeds. Every invocation uses Python failure exit code1, so stale
files after an exception cannot count as successful export.

## Executed verification and gates

BLOCKING_NOW technical gates PASS: pinned bytes/provenance,29+19 coverage, actual
canonical geometry conservation, seated tool centre/axis, transforms/bounds/scale,
stable root/pivots/six sockets, material/team isolation, Godot import, all LODs,
normal-game selected+health coexistence, exported app loading, deterministic GLB.
BLOCKING_NOW director visual acceptance remains PENDING; no auto-acceptance.
BLOCKING_LATER: T086 mixed battle, final animated hand/tool fit, T087 damage/wreck,
roster texture/portrait/audio tasks. No other model is started.

| Executed entry point | Result |
|---|---|
| `python3 tools/Validation/validate_t084_production_pilot.py` |PASS actual canonical/quality/scope/physical grip|
| `python3 -m unittest discover -s tools/Validation -p 'test_t084_*.py'` |PASS229/229|
| `python3 -m unittest discover -s tools/Validation -p 'test_lego_*.py'` |PASS37/37|
| `node tools/Validation/test_t084_review_session.mjs` |PASS preserved review session|
| `python3 tools/Validation/audit_t084_dependency_clusters.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models` |PASS126hashes,57answers/18comments,41sources,12853Parts,provenance,34partitions;93blockers/14complete unchanged|
| `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder dependency-cluster-pass --expected-baseline 100 --authorized-4910-geometry-pilot` |PASS scoped asset and reconciliation protections|
| `./tools/verify.sh --targeted assets` |PASS6/6; unchanged T081 fixture|
| `./tools/verify.sh --targeted core` |PASS8/8 including317/317NUnit; unchanged compiled content7741DB056689BCEF|
| `./tools/verify.sh --targeted workflow` |PASS3/3|
| `./tools/build-mac.sh` |PASS export/codesign/compiled-content/M7/T081|
| Exported4910 review+game smokes and six rendered views |PASS|
| Independent Blender rebuild + `cmp` |PASS byte-identical GLB|

The default reconciliation-only blocker audit initially rejected the authorized
changed4910 GLB, as designed. Its new explicit pilot flag admits exactly that path
only after archived original bytes match the unchanged old hash and the full new
physical/scope validator passes. All other assets/canon/SimCore retain exact old
hashes; default behaviour still rejects the change. Negative tests reject foreign
assets, disabled scope and altered archived originals. This reflects the new
explicit director scope, not changed reconciliation conclusions or lowered checks.
The superseded393-case baseline is not used for current auditing; its early JSON
predates composite allocation fields. The current100-case dependency snapshot
is audited explicitly. The sandbox T084 UI test could not bind its existing localhost server; authorized
rerun passes without changing the test. Integration/full/milestone and mixed45-unit
battle are not claimed; bounded asset/presentation checks apply to this pilot.
