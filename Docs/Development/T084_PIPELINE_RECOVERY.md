# T084 pipeline recovery journal

This journal records bounded technical experiments. MPDs, installed libraries, and
full browser traces stay outside public Git. Machine records are in
`Artifacts/T084-Pipeline-Recovery/experiments.jsonl`.

## 2026-09-29 — 41-source LDraw library QA and pinned overlay

Problem/stage: the verified 30324 wheel gap showed that an installed part
revision can be incomplete despite a valid MPD and successful packer exit.
Hypothesis: recursive library comparison and source-ref provenance can detect
the same class of missing dependency before model export. Environment:
Python 3.9.6, Node 26.10.0, Three.js/LDrawLoader 0.186.1, installed Studio
Official+UnOfficial, official LDraw complete release 2026-08 (archive SHA-256
`d2a69586…`). Commands and persistent paths are in the
[library QA report](T084_LDRAW_LIBRARY_QA.md). Full local logs and machine
catalog: `Artifacts/T084-Library-QA/`; the archive/catalog/cache are also in
the permanent private `Preparation/T084-controls/Library-QA-20260929/` folder.

1. **Full dependency audit.** First parser run misclassified legal bare `0`
   comments as malformed and the flex converter's many placement rows as
   duplicate source Parts. Minimal fixture and provenance inspection showed
   both assumptions false. After correction, all 41 conversions cover their
   source Parts, 639 selected root files expand to 1,566 transitive files.
   Warm rerun: 41 conversion cache hits, 2,948 parsed-file cache hits, zero
   new parses, 6.31 s. Static installed statuses: 844 PASS, 719 REVIEW_REQUIRED,
   3 BLOCKED; no mold approval is inferred. The SHA-pinned official comparison
   found 1,155 file byte differences and 582 recursive geometry differences.
2. **Missing 2654a chain.** `parts/2654a.dat` in Studio UnOfficial references
   absent `s/2654as01.dat`; the official parent has identical direct geometry.
   Isolated LDrawLoader reproduced `Subobject ... could not be loaded` for
   Studio and loaded the official candidate. Initial packer trial added the
   subpart but silently omitted its required `1-8ring35.dat`. The six-file
   lock now includes that primitive; overlay dependency closure is complete,
   LDrawLoader loads it, and 7300 packed MPD contains both `0 FILE` sections.
   Eight models using 2654a have their recursive fingerprints invalidated.
   This fixes the library dependency, not the physical mold choice.
3. **Visual triage.** A small wrapper around the existing LDrawLoader ranked
   387 differing root files and automatically captured three one-sided views
   of the top eight with separate panels. One expected Studio load error was
   2654a; the official side loaded. The 30324 tread holes reproduce on the
   old side and the pinned revision closes them in the relevant oblique view.
   Other differing shapes, including 30303, remain REVIEW_REQUIRED pending
   per-set mold evidence. Reports are in `viewer/reports/` and images in
   `viewer/captures/`. No culling was disabled to obtain PASS.
4. **Control and next-set gate.** Repacked trusted 4910 and corrected 7310
   byte-identically (logs and hashes in `control-pack-regression.json`); the
   7310 pack embeds all three wheel files. 4970 (333/333 Parts) and 7646
   (350/350) both expose missing selected `63965a.dat` and `ls01.dat`. Their
   packer exits zero but output is explicitly BLOCKED from rendering. Exact
   source refs: `diagnostic-models.json`. The official archive contains
   `63965a.dat` but its set-specific mold mapping is not verified;
   `ls01.dat` is absent in both libraries. No substitution was made.

**Status: diagnostic library audit operational; production geometry
REVIEW_REQUIRED.** Next action: verify selected missing names and the ranked
shape/mold differences, then rerun only invalidated models. The machine journal
has four corresponding entries; cached repair evidence prevents blind repeat.

## 2026-09-29 — 7310 wheel `30324.dat` visible holes

Problem/stage: the 7310 monowheel has triangular gaps in the Three.js preview.
Hypothesis: the installed Studio wheel/subpart revisions, rather than the GLB
exporter or Godot, have incomplete surfaces or unsuitable BFC winding. The
isolated old wheel reproduced the holes with one-sided display; two-sided
display hid only some. The installed `30324.dat`/`s/30324s01.dat` date to
2002/2001 and lack BFC certification. The current official revisions explicitly
record BFC and closed-gap fixes. Replacing only the parent was insufficient;
replacing the official parent, subpart and newly required primitive in an
isolated packed-MPD overlay made the wheel continuous. Full evidence and
comparative images: [wheel investigation](T084_30324_WHEEL_GEOMETRY.md).

Environment: macOS, Three.js/LDrawLoader/GLTFExporter 0.186.1, official LDraw
2024-02 wheel and 2022-01 subpart/primitive, isolated Godot 4.7.1 .NET.
One reproducible regression command from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/Validation/t084_30324_revision_regression.py \
  --old-glb Artifacts/T084-Source-Geometry/7310-corrected-diagnostic.glb \
  --new-glb Artifacts/T084-Wheel-30324/7310-wheel-revision-diagnostic.glb \
  --official Artifacts/T084-Wheel-30324/official-2024-02 \
  --studio '/Applications/Studio 2.0/ldraw' \
  --prior-4910 Artifacts/T084-Source-Geometry/4910-corrected.png \
  --replay-4910 Artifacts/T084-Wheel-30324/captures/4910-control.png \
  --godot-import Artifacts/T084-Wheel-30324/godot-import-audit.log \
  --godot-visual Artifacts/T084-Wheel-30324/godot-visual.log \
  --output Artifacts/T084-Wheel-30324/revision-regression.json
```

Full logs: `Artifacts/T084-Wheel-30324/godot-import-audit.log`,
`godot-visual.log`, `7310-preview-metrics.json`, `4910-preview-metrics.json`,
`glb-report.json` and `revision-regression.json`; machine experiment row:
`Artifacts/T084-Pipeline-Recovery/experiments.jsonl`. The revised 7310 GLB
has 39 named parts; only wheel geometry changed and all 38 other parts are
byte-identical. Old GLB wheel: 1,300 degenerate origin triangles; revised:
zero. Independent Godot import and before/after render agree with the
LDrawLoader result. 4910 control screenshot is byte-identical.

**Status: DIAGNOSTIC_FIX_VERIFIED; 7310 production REVIEW_REQUIRED.** Next
action: preserve the isolated official wheel overlay while reviewing remaining
7310 source mold/print identities; do not promote this whole set to production.

Verification: the wheel-specific regression command above, Python syntax and
`git diff --check` passed. `./tools/verify.sh --targeted workflow` passed its
static/source and shell-syntax stages, then failed the two previously recorded
`m85-t083-target-gate` profile-routing expectations. This unrelated harness
failure was not changed; log:
`Artifacts/Verification/20260929T175145Z-targeted-workflow-profile-routing.log`.

## 2026-09-29 — Source geometry audit and corrected diagnostic copies

Problem/stage: Lxf2ldr MPDs rendered, but 4910 physical forms/placements and
7310 part variants/prints did not meet the production geometry gate. The
working hypothesis was that a small number of source-ref-specific corrections
could be evidenced without modifying the trusted MPD or weakening the remaining
review requirements. See [full evidence and unresolved list](T084_SOURCE_GEOMETRY_AUDIT.md).

Environment: macOS; Python 3; local LXF files and preserved Lxf2ldr provenance;
Studio installed LDraw Official+UnOfficial library; existing official Three.js
0.186.1 Loader and packer; isolated Godot 4.7.1-stable .NET audit. Exact audit
and correction commands (private source paths abbreviated in this public log):

```text
PYTHONDONTWRITEBYTECODE=1 python3 tools/Validation/t084_source_geometry_audit.py --lxf4910 '<private 4910.lxf>' --lxf7310 '<private 7310.lxf>' --ref4910 '<private trusted 4910.mpd>' --recovery '<private Pipeline-Recovery-20260929>' --mapping '/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json' --ldraw '/Applications/Studio 2.0/ldraw' --output Artifacts/T084-Pipeline-Recovery/source-geometry-audit.json
PYTHONDONTWRITEBYTECODE=1 python3 tools/Validation/t084_apply_control_corrections.py --source4910 '<private 4910.lxf>' --source7310 '<private 7310.lxf>' --ref4910 '<private trusted 4910.mpd>' --recovery '<private Pipeline-Recovery-20260929>' --output Artifacts/T084-Source-Geometry
```

The audit records all 48+39 original source placements. Prior Three.js surface
metrics establish physical differences for 2447/2447b and 3815/3815b, and a
180° print orientation discrepancy on 3069bpc1. The installed LDraw candidate
forms, enlarged views and sealed-set inventory support a 7310 rounded antenna
and open-stud cone; LXF itself does not reveal mold suffixes. Changed only four
4910 transforms and two 7310 file choices in diagnostic MPD copies. Repeated
audit and correction commands pass; 44+37 untouched world placements, 48+39
part coverage, colors, split and trusted-reference hash are preserved. Existing
Loader rendered both corrected copies without missing resources; isolated
Godot imported the corrected 7310 GLB with 39 named parts, 25,669 triangles and
no audit errors. Full machine logs/reports and preview images are in ignored
`Artifacts/T084-Source-Geometry/` and `Artifacts/T084-Pipeline-Recovery/`.

**Status: DIAGNOSTIC_CORRECTIONS_PASS; production REVIEW_REQUIRED.** Next action:
obtain stronger physical/print evidence for residual 4910 differences and
7310 variants, then gate any wider mapping rule on separate controls.

## 2026-09-29 — Three.js 0.186.1 LDrawLoader

Environment: macOS, Node.js 26.10.0, Codex in-app WebGL 2 browser, Three.js
0.186.1, Studio's local Official and UnOfficial LDraw library. Commands were run
in `/private/tmp/t084-lxf2ldr-20260929/`; no Studio or Blender process was used.

1. **Single part / Loader baseline.** Fetched `parts/3001.dat` over local HTTP,
   then called official `LDrawLoader.loadAsync`. The 675-byte source loaded in
   13 ms; 1 mesh with 2100 vertices was built in 53 ms, and the first WebGL draw
   completed. Several failed candidate paths were normal fallback attempts.
   Full observation: `threejs-viewer/part-test.html` and browser AX output.
   **Status: PASS.**
2. **Trusted 4910 / prior apparent stall.** Instrumented a temporary copy of
   `LDrawLoader.js` at parser, cache, and mesh boundaries and loaded the official
   packer's output. The first pack had an embedded UTF-8 BOM at source line 327;
   stripping the BOM from the temporary input allowed parsing. The trace then
   showed an explicit rejection for `3816c.dat`, with `3817c.dat`, `30038.dat`,
   and `3049d.dat` also absent from the configured Official-only search path.
   All four files exist in Studio's `UnOfficial/parts`. The previous viewer
   overwrote the rejection message with its later LoadingManager `50/50` text,
   producing a false impression of a hang. Full trace:
   `private `Pipeline-Recovery-20260929/4910/loader-trace.json``.
   **Hypothesis confirmed:** incomplete library path, not infinite recursion or
   slow mesh construction.
3. **4910 / isolated library overlay.** Created symlinks to Official files with
   UnOfficial fallback in a temporary directory; exact filenames and contents
   were preserved. Re-ran unmodified official `packLDrawModel.mjs` with the
   overlay (`cd pack4910-overlay && node packLDrawModel.mjs models/4910.mpd`).
   The packed file now includes all four missing parts. Pointing LDrawLoader
   to the same overlay resolved the model in 173 ms: 48 root nodes, 50 meshes,
   77,307 vertices, with no LoadingManager errors. The control WebGL preview
   rendered in the intended LDraw up orientation. **Status: PASS for reference
   loading and diagnostic rendering; source-to-source geometric equivalence
   remains a separate gate.**
4. **7310 / diagnostic preview.** The same unmodified official packer embedded
   the existing Lxf2ldr MPD. With the overlay, browser load completed with 39
   source placements and no loading errors. Two control views were saved. The
   3942 → 3942b mapping and 29 mapping-table ambiguities remain unverified;
   the preview is diagnostic only. **Status: PASS for technical rendering,
   REVIEW_REQUIRED for geometry.**

5. **4910 / actual geometry, transforms, ownership.** Used the official Loader
   twice on packed reference and converted MPDs, pairing all 48 source refs by
   provenance, colour and world position. The LXF connected components are
   exactly 29+19 and all 48 refs retain that assignment. Colours pair 48/48.
   Surface sampling shows `973.dat → 973p8g.dat` has the same physical surface
   within 0.009 LDU but changes the print. `3815.dat → 3815b.dat` differs by
   up to 0.375 LDU after centre alignment; `2447.dat → 2447b.dat` by 1.351
   LDU. The identical `3069bpc1.dat` has coincident physical surface but a
   reversed print orientation. Several further world bounding boxes differ by
   over 0.5 LDU. **Hypothesis confirmed:** literal file/matrix comparison was
   too strict in places, but the converter is not production-equivalent.
   Command:

   ```text
   PYTHONDONTWRITEBYTECODE=1 python3 tools/Validation/t084_4910_equivalence.py '<4910.lxf>' --metadata '<4910/geometry-metrics.json>' --provenance '<4910/provenance.json>' --surface '<4910/surface-metrics.json>' --output Artifacts/T084-Pipeline-Recovery/4910-equivalence.json
   ```

   Full per-part result: `Artifacts/T084-Pipeline-Recovery/4910-equivalence.json`;
   source browser observations are preserved in the private control library.
   **Status: PASS for part coverage/assembly assignment; REVIEW_REQUIRED for
   physical variants, print orientation and world transforms.**
6. **7310 / mapping uncertainty.** Replayed Lxf2ldr with a provenance wrapper;
   39 unique source refs each yielded one type-1 placement and the MPD SHA-256
   matched the previous conversion exactly. The Studio table has 29 ambiguous
   source Part and no row for `part:27`/designID 3942. Lxf2ldr chooses
   `3942b.dat`; installed LDraw names distinguish solid-stud `3942a`, hollow
   stud with axlehole teeth `3942b`, and hollow open `3942c`. The source does
   not identify which physical form is present. Prior control evidence supports
   the identity of three `3069bpc1` prints, but not their orientation.
   `part:37` has LXF print 55072 while the chosen `3626c.dat` is an unprinted
   head. Command:

   ```text
   PYTHONDONTWRITEBYTECODE=1 python3 tools/Validation/t084_7310_variants.py --diagnostic Artifacts/T084-Digital-Batch/7310/geometry-diagnostic.json --provenance '<7310/provenance.json>' --output Artifacts/T084-Pipeline-Recovery/7310-variants.json
   ```

   **Status: PASS for source coverage and diagnostic 3D; REVIEW_REQUIRED for
   3942, print loss and remaining variant geometry.** No substitutions applied.
7. **Blender / version hypothesis.** Earlier installed 4.4.0 crash reports
   show `supports_barycentric_whitelist → MTLBackend::metal_is_supported`
   before Python/import. Downloaded official Apple Silicon 4.5.14 LTS into a
   temporary directory, checked SHA-256 against the official published sum
   (`65134d9b07b20e2fa8d3c9e44f6f44ffb5c9774dd521b95f50387310241ca170`),
   mounted read-only and ran:

   ```text
   Blender --background --factory-startup --python-expr "import bpy; print('T084_READY', bpy.app.version_string)"
   ```

   It also exited with SIGSEGV before Python, in the same Metal stack after
   8.816 s. Full `startup.json` and `blender-4.5.14-crash.txt` are in the
   private control library. **Hypothesis refuted:** upgrading from 4.4 to the
   current 4.5 LTS alone does not fix this host. **Status: Blender production
   export blocked on this Mac; do not repeat startup without a new diagnosis.**
8. **Repeatability / cache.** `tools/t084_prepare_controls.py` now stages only
   these two controls: the existing Lxf2ldr JS runs under Node with source-ref
   provenance, the Studio Official+UnOfficial files are linked read-only, the
   official packer embeds dependencies, and the official LDrawLoader drives a
   small local browser page. A cold replay from the permanent private vendor
   copies took 3.872 s, including 3.047 s to build the LDraw overlay
   (0.301/0.220 s conversion; 0.113/0.082/0.095 s packing). A warm repeat
   took 0.004 s and recorded a cache hit. The staged browser loaded reference
   4910 in 187 ms and 7310 in
   158 ms, with zero resource errors, and saved a fresh 7310 PNG. These are
   machine times; agent investigation time is not included. Full commands and
   logs: private `Pipeline-Recovery-20260929/replay/`; machine result:
   `pipeline.json`. **Status: diagnostic preparation reproducible.** Cache
   assumes the installed LDraw library has not changed outside this run.
   Final audit reruns using only the preserved private metrics/provenance files
   regenerated both 4910 and 7310 JSON reports byte-for-byte (SHA-256
   `87ffa64a…` and `db042f58…`). Node syntax, Python syntax, the 24 existing
   `test_lego_prepare` cases and `git diff --check` passed.

The control image for 4910 and two diagnostic 7310 views are retained privately.
The 7310 silhouette shows the transverse wheel, cased side nozzle, open pilot
platform and signal dish described by T083. This is visual shape comparison,
not a physical-variant certification or a new game-model approval. No library
batch, production GLB, canon, scale or gameplay files were changed in this
recovery experiment.

## Local replay

The private `Pipeline-Recovery-20260929/vendor/` folder contains the verified
Lxf2ldr distribution, official `packLDrawModel.mjs`, and the Three.js 0.186.1
modules used above. From the repository root:

```sh
LIB="$HOME/Documents/LEGO-Space-RTS-Source-Models"
REC="$LIB/Preparation/T084-controls/Pipeline-Recovery-20260929"
PYTHONDONTWRITEBYTECODE=1 python3 tools/t084_prepare_controls.py \
  --lxf4910 "$LIB/Rock_Raiders/4910 - Hover Scout/4910.lxf" \
  --lxf7310 "$LIB/Life_on_Mars/7310 - Mono Jet/7310.lxf" \
  --reference "$LIB/Preparation/T084-controls/4910/blender-preparation/4910.mpd" \
  --converter "$REC/vendor/lxf2ldr.html-master" \
  --packer "$REC/vendor/packLDrawModel.mjs" \
  --ldraw "/Applications/Studio 2.0/ldraw" --three "$REC/vendor/three" \
  --output /private/tmp/t084-control-replay
cd /private/tmp/t084-control-replay && PORT=8766 node server.mjs
```

Open `http://127.0.0.1:8766/` locally to inspect/capture the two models.
A successful staging run reports `DIAGNOSTIC_READY` and
`production_geometry_approved: false`. Do not use a diagnostic MPD as
production geometry until the recorded variant and transform differences are
resolved against source evidence.
