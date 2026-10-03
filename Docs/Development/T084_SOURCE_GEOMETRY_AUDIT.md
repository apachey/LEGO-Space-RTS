# T084 source geometry audit — 4910 and 7310

Status: **diagnostic corrections pass; production source geometry still requires review**. This is unmerged technical evidence, not a canon or game-model change. The trusted 4910 Stud.io MPD and both original Lxf2ldr MPDs remain untouched. Per-source-Part records, including LXF design/material/decoration and bone transform, chosen LDraw file/color/world transform, candidate class and confidence status, are in ignored `Artifacts/T084-Pipeline-Recovery/source-geometry-audit.json`. The source files and installed part library remain private.

| Control | Source coverage | Result | Remaining production concern |
| --- | ---: | --- | --- |
| 4910 Hover Scout | 48/48, exactly 29+19 independent assemblies | Four source-ref-scoped placement/print transforms corrected in a **diagnostic copy**; 44 other placements and all colors unchanged | Two revised physical library forms, five other transform outliers, printed torso identity, and source-versus-reference geometry not approved |
| 7310 Mono Jet | 39/39, one candidate assembly | Two **inventory-supported diagnostic** part choices corrected; 37 other placements and all colors unchanged. GLB imports into isolated Godot with 39 named parts | Printed head/torso and tile multiplicity, 19 mapping families with physical variants, original LXF mold identity and print orientation remain unconfirmed |

The later [30324 wheel investigation](T084_30324_WHEEL_GEOMETRY.md) found a
separate installed-library geometry defect at source `part:35`: old wheel and
subpart revisions create visible triangular holes before GLB export. An
isolated official-revision overlay removes the holes in Three.js and Godot,
while leaving the original files untouched. The per-part audit now marks this
placement `REVIEW_REQUIRED`; the revised 7310 GLB remains `DIAGNOSTIC_ONLY`.

## Evidence and decisions

### 4910

World placements were compared after flattening the converter's technical submodels. The 48 original source refs, colors and 29+19 ownership are conserved. Prior surface comparison found the `973p8g.dat` converter torso and blank `973.dat` reference have virtually the same physical surface (<0.009 LDU sampled distance), but different decoration. The source supplies print ID 56753; this print's exact LDraw identity is still **REVIEW_REQUIRED**.

`3815b.dat` versus the reference's `3815.dat` changes the centered physical surface by up to 0.375 LDU; `2447b.dat` versus `2447.dat` changes it by up to 1.351 LDU. LDraw's published [hips/legs rework](https://forums.ldraw.org/post-37647.html) and [2447 revision discussion](https://forums.ldraw.org/showthread.php?mode=threaded&pid=54584&tid=26653) describe old geometry as problematic. The newer converter variants therefore cannot be replaced with the older reference variants merely to obtain filename parity. The 2447 origin differs by 7.35 LDU because the local definitions differ; rendered world centers differ about 0.52 LDU. Both are **physical-form review**, not a proved placement error. No type substitution was made.

The same `3069bpc1.dat` at source ref 32 had the printed color regions turned 180° relative to the Stud.io reference. The diagnostic MPD rotates only this placement to the control orientation. Repeated 3818/3820 local-pose evidence from 4910 and 7647 supports matching source refs 1, 3 and 4 to their trusted 4910 world transforms. Other transform outliers remain at refs 6, 7, 28, 44 and 47 (origin differences about 0.56, 0.56, 0.75, 1.25 and 0.25 LDU respectively); evidence is insufficient for correction. The trusted MPD was not modified.

### 7310

All 29 Studio mapping-table ambiguities were classified from mapping entries and installed LDraw descriptions: 6 print/decorated-option families, 4 alias-or-single-base families and 19 families containing physically different candidate files. These classes describe the **candidate table**, not proof that the chosen candidate matches the hidden physical mold of the LXF source. The LXF archive supplies design IDs and transformations, but no per-part mesh with which to certify each physical choice. Source ref 27 (`3942`) has no Studio mapping row and is additional to those 29.

The [7310 sealed-set inventory](https://www.bricklink.com/catalogItemInv.asp?S=7310-1&bt=2&sortAsc=A&sortBy=0&viewCodes=Y) lists black `3942c` open-stud cone and `3957` rounded-top antenna. The installed LDraw files and enlarged [3942 top](../../Artifacts/T084-Source-Geometry/3942-candidates-top.png), [3942 underside](../../Artifacts/T084-Source-Geometry/3942-candidates-underside.png) and [3957](../../Artifacts/T084-Source-Geometry/3957-candidates.png) views show the actual shape differences: converter `3942b` has axlehole teeth while `3942c` is open, and converter `3957b` is flat while `3957a` is rounded. Only 7310 refs 27 and 15 were changed in the diagnostic copy. Inventory evidence supports these choices for a physical set; the LXF design IDs alone do not identify the exact molds, so these choices are **not production-approved**.

The source's head ref 37 declares decoration 55072, which the selected blank `3626c.dat` loses. The source's torso ref 0 has no decoration although the sealed-set inventory lists a printed torso. Three source tile placements (refs 29, 31, 32) all declare the same print 60382 and convert to `3069bpc1.dat`, while the inventory lists two `3069pa2` and one `3069pc1`; neither the print assignment nor orientation can be inferred securely from the source. Those prints were **not guessed or substituted**. Source refs 19 and 21 use `32064a`, a form supported by inventory, but their actual source mold remains unverified. The diagnostic silhouette retains the monowheel, side nozzle, open pilot deck and dish specified for 7310 in T083; that visual fit does not establish part-by-part correctness or alter the approved ground-vehicle role.

## Repeatable audit and regression

`tools/Validation/t084_source_geometry_audit.py` produces a machine-readable record for every one of the 87 source Part. `tools/Validation/t084_apply_control_corrections.py` requires exact source and trusted-reference hashes, validates the original row of each edit, and emits only diagnostic copies plus `corrections.json`. Its six source-ref-scoped edits are four 4910 transforms and two 7310 part choices. Its structural regression checks 48/39 unique placements, identical color multisets, exact world transforms for 44/37 untouched placements, exact reference world transforms for the four corrected 4910 placements, and unchanged trusted MPD hash. No general mapping rule was inferred from these two sets.

The corrected MPDs were packed with the existing official packer and the installed Official+UnOfficial LDraw overlay. Official Three.js LDrawLoader rendered [4910](../../Artifacts/T084-Source-Geometry/4910-corrected.png) (48 leaves, 179 ms load, 41.1 ms first render) and [7310 three-quarter](../../Artifacts/T084-Source-Geometry/7310-corrected-three-quarter.png) / [side](../../Artifacts/T084-Source-Geometry/7310-corrected-side.png) (39 leaves, 151.7 ms load, 3.9 ms first render) with no missing resource errors. The existing direct GLB path exported only the corrected **diagnostic** 7310: 39 named parts, 39 meshes, 25,669 triangles. Isolated Godot 4.7.1 imported it with 39 parts/meshes, the same triangle count, expected bounds/palette (including Trans_Red alpha), and no audit errors. The earlier trusted 4910 production-control GLBs and game project were not touched.

Evidence: `Artifacts/T084-Source-Geometry/` (corrected MPDs, packed MPDs, previews, GLB, correction machine report, Godot log), `Artifacts/T084-Pipeline-Recovery/source-geometry-audit.json` (per-part report), and the experiment records in `Artifacts/T084-Pipeline-Recovery/experiments.jsonl`. These ignored artifacts are local diagnostic outputs; neither a created GLB nor successful Godot import grants production geometry approval.

`./tools/verify.sh --targeted workflow` passed static/source validation and shell syntax, but its profile-routing stage failed in two pre-existing expectations for `m85-t083-target-gate` (log: `Artifacts/Verification/20260929T125009Z-targeted-workflow-profile-routing.log`). This workflow harness regression predates and is outside the source-geometry edits; it was not hidden or changed.

**Next gate:** retain REVIEW_REQUIRED for the five residual 4910 placements and physical variants, plus the 7310 print/mold conflicts; obtain stronger physical-source or inventory/geometry evidence before propagating any correction to the rest of the library. Diagnostic processing of additional sets is technically possible, but unattended production conversion is not yet safe.
