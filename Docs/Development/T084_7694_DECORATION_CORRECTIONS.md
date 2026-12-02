# T084 — 7694 decoration-only correction, 2026-10-06

Only `7694:unit.astronauts.t3_trike` is a corrected visual-review candidate.
Director acceptance of its new hash is **required**, never inherited.

Saved authority, consumed verbatim: **`PROBLEM: різни проблеми з усіма принтами`**.
The reviewed GLB was
`4854e258484bdfd83a5d75517036e5f4bb552d3c66c6e8d63a3f72a4a012fd51`.
The entire Godot review JSON and that GLB are preserved under
`Artifacts/T084-7694-Decoration-Correction/`. `director-authority.json` binds
source path, receipt key, exact comment and receipt SHA256. No receipt is edited.

Corrected candidate SHA256:
`58029d3320384b79bb0fd9f6c69a59d4d1877fe920e8345d0a08454a883264a4`.
No ACCEPT exists for this hash at handoff.

## All eight decorated elements

| Source part / physical parent | Reference / installation | Correction |
|---|---|---|
| 16 / 41748 left wedge | 59620/4506052 sheet; instructions p10/main12 | Correct sheet-half handedness, continuous unfolded roof/ramp UV. Full roof included; studs/underside/opposite ramp excluded. |
| 17 / 41747 right wedge | Same sheet/step | Its own mirrored parent-local frame; actual variable roof profile, no constant45-degree projection across the whole piece. |
| 18 / 6636 control bar | Same sheet; p10/sub3 | Actual top plane and canonical120×20LDU face; bounded crop and canonical opaque ink, no adjacent-face projection. |
| 39 / 2723 central disc | Same sheet; p19/sub5 | Tight circle crop removes unequal paper margins;60LDU disc diameter, native circular mask, no elliptic stretch. Physical rotor datum untouched. |
| 2 / 58947 rear tube | Same sheet; p8/sub5 | Outer elliptic shell frame, developed arc width and square badge aspect; inner wall excluded. Outside badge retains exact glass RGB/alpha. |
| 76 / 50747 canopy | Same sheet; p13/main14 | Longitude/latitude surface coordinates replace flat projection; outward shell only. Paper margin removed; glass stays transparent outside actual marking. |
| 90 / 973 torso | 973c27h27pr1317 / element4506513 | Complete high-resolution frontal973pb0435c01 image, both lower devices and intact planet/emblem; planar38×32LDU UV datum. Replaces the occluded/oblique catalogue photo and approximate authored motif. Canonical flat inks; no photographic body shading. |
| 96 / 3626b head | 3626bpr0443 / element4281385 | Complete frontal3626pb0246 artwork, front cylindrical frame, grey unprinted shell. Correct black/yellow ink, two white pupils and entire seam border; no skewed oblique-photo projection or photographic body shading. |

Shared root causes within the7694 decoration authoring adapter: wrong handed
UV on the two wedges; flat projections on curved surfaces; generic photographed
face selection; palette quantization turning photographed antialiasing/paper into
false grey/red/yellow outlines. These are corrected in common physical-frame and
ink-classification helpers, rather than world-position nudges. Texture samplers
clamp to the edge; decorations subdivide existing physical triangles, with **zero
coincident decal shells**. Accepted shared exporter, mirror/winding/normal helper,
operator pose, physical preparation and Blender generator are unchanged.

## Provenance and bounded artwork recovery

Geometry remains the existing pinned geometry. Appearance is project-authored
ink rectification from attributable exact catalog/instruction references; it is
not a newly obtained official LEGO UV texture or replacement mesh.

Current appearance sources recovered online after the director explicitly
requested normal clear prints, retrieved2026-10-06:

- Full scan of original sheet59620/4506052:
  https://lego.brickinstructions.com/instructions/07000/7694/024.jpg ;629×750;
  SHA256 `3d4c08b85ecda9ab6ab5667b8475ec33c320318f9c9d68e52c61ca871bd1acaa`.
- Complete frontal head3626pb0246:
  https://img.bricklink.com/ItemImage/PL/3626pb0246.png ;387×480;
  SHA256 `b8013c1c11456f05dc872d864de046a4e95c4908096c4e03d4ebf253bb47d67d`.
- Complete frontal torso973pb0435c01 / same4506513 assembly:
  https://img.brickscout.com/e1/1a/25/7f/27/03/4d/ee/8c/a6/be/e8/53/fb/68/bd/750x750.png ;750×750;
  SHA256 `62c66e7ab2e0c5aaf0b95f130dc60993eebd7103709bd0e224d9c013b74f2ba1`.
- Separate clear real-part photographs (Steinpalast torso, eBay head) confirm
  the full design and exact side-device/eye details. Only the above three
  references produce runtime textures. No hidden/occluded artwork is invented.

The original165×228 sheet,192×192 head/torso inventory references and hashes
remain immutable identity evidence. Current source bytes/hashes, URL, date,
role and matching identity are in `appearance-sources.json` and
`references/quality-source-recovery.json`. Input hashes lock all three new images.
`productionPrintTrace` distinguishes the original inventory identity reference
from the new appearance source. Same original LEGO artwork attribution; no
LDraw licence claim for photographs/artwork and no new geometry authority.

Existing official instructions p8/10/13/19 establish the six installation faces.
The local instruction PDF's page24 is a box-advertisement page, **not** the new
archival sticker scan, and is not misrepresented as its source. Both sheet
scans carry59620/4506052 and identical six markings. Crop/frame/texture hashes
are in `decoration-audit.json` and `surfaces.json`.

Earlier failed targeted URL variants are preserved in the recovery JSONs;
the subsequent explicit internet pass successfully recovered the three complete
sources. No new software or dependency. No unrelated print/geometry work.

## Preservation and verification

`protected-start.json` seals4301 files. All13 accepted GLBs, all historical
review decisions,57 answers/18 comments,126 library hashes,41 LXF, canon,
T083, SimCore and frozen reconciliation remain byte-identical. 7648 and every
other blocked production model are untouched. The current7694 old-hash PROBLEM
is preserved; the corrected hash remains unaccepted.

The read-only decoration audit compares every physical input part and assembly
against the before snapshot, and checks all100 canonical shapes by surface area,
bounds and oriented area. PASS: no physical row/allocation/pose change, no new
shell, all eight correct parent bindings. Close/Combat/Strategic triangle counts
are113237/110756/104058. Changes in counts arise from decoration partitions and
UV boundaries; distinct LOD surface-deviation gates remain unchanged.

Bounded checks: production geometry QA; independent Loader plus Blender rebuild
(byte-identical GLB); Godot editor import and two direct imports; packaged smoke;
mirrored-winding/normal regression; all316 T084 and37 LEGO tests; assets/workflow
verification; accepted-asset and protected-state audit. Results and log hashes
are in the task's final `verification.json` and `decoration-audit.json`.

One stale historical audit compared the whole mutable review store to its
pre-review hash and rejected the director's legitimate new7694 decision. The
regression now verifies the historical41c173232650 snapshot hash, **every** old
key/value, exactly the one authorized new PROBLEM key/value and the full current
store byte hash. `--verify-only` keeps historical reports untouched. No acceptance
criterion is removed and no expected historical hash is changed.

`BLOCKING_NOW`: director visual acceptance of this corrected7694 hash.
`BLOCKING_LATER`: later integration/presentation outside this task.
`DIAGNOSTIC`: internal multiview/isolated print captures; no beauty auto-acceptance.

## Rebuild and review

Use existing runtime/Blender versions and the existing independent Loader pass.
`refresh_decoration_input.py` only refreshes decoration implementation hashes,
asserting the physical allocation and assembly remain identical first. Reapply
`paint.py` and `decals.py` to fresh unpainted Loader surfaces; run the unchanged
scoped generator, geometry QA, independent rebuild and `stage.py`. Never run
physical preparation to change a pose as part of this correction.

Launch **`Builds/macOS/Review T084 7694.command`**. Only corrected7694 appears:
Ukrainian UI, rotate, gameplay orientation,24/44/72 distances, ACCEPT/PROBLEM,
exact current GLB-hash decisions. No accepted model,7648 or blocked unit is added.

No commit, merge, stash, reset or clean. No geometry/reconciliation pass.

## Subsequent director acceptance — 2026-10-06

The unchanged corrected `58029d3320384b79bb0fd9f6c69a59d4d1877fe920e8345d0a08454a883264a4`
now has its own verified ACCEPT receipt. The earlier PROBLEM and this correction
handoff remain historical evidence. Acceptance is recorded in the current
production authority; no regeneration, polishing or further review is required.
[Current14-model acceptance and focused dependency record](T084_61680_FOCUSED_INVESTIGATION.md).
