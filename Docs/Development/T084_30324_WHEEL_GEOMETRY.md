# T084 — 7310 `30324.dat` wheel geometry

**Result:** the visible triangular holes originate in the old LDraw wheel files
bundled with Studio, before GLB export. An isolated overlay of the current
official LDraw revisions closes the holes in Three.js and Godot. This validates
the *diagnostic repair*, not the complete 7310 source mapping. Source `part:35`
and all of 7310 remain `REVIEW_REQUIRED` / `DIAGNOSTIC_ONLY`.

## Reproduction and cause

The installed `parts/30324.dat` is `Part UPDATE 2002-01`; its dependent
`parts/s/30324s01.dat` is `Subpart UPDATE 2001-03`. Both lack BFC certification.
An isolated `LDrawLoader` view of this single wheel shows missing triangular
surfaces with ordinary backface culling. Two-sided display fills some, but not
all, visible gaps, so changing the material is insufficient. The full 7310
viewer shows the same defect. There were no reported missing resources in the
packed full model.

The [official LDraw `30324` revision](https://library.ldraw.org/parts/4314)
is `Part UPDATE 2024-02`, BFC CERTIFY CCW, and records the historical change
“bfc'd, closed gaps.” Its official dependent `30324s01` is `UPDATE 2022-01`,
also BFC certified and gap-closed. The revised wheel additionally needs the
official `p/48/4-4con34.dat` primitive, absent from the installed library.
Replacing the parent file alone left visible gaps; replacing the parent,
subpart and required primitive together removed them. No arbitrary geometry
was generated and no source placement changed.

The old wheel GLB contains 3,076 triangles, of which **1,300 are degenerate
triangles at the local origin**. The revised GLB contains 1,902 triangles and
none are degenerate. On the outer radial surface, oriented triangles change
from 220 outward / 270 inward / 256 tangent to 400 outward / 90 inward / 256
tangent (same 746 nondegenerate outer triangles under the audit's radial
classifier). These measurements and the one-sided/two-sided images establish
surface and winding defects, beyond a mere polygon-count difference.

The first visible defect is already in the Three.js LDrawLoader result using
the old files. GLTFExporter carries it into GLB. Godot 4.7.1 imports both
versions with backface culling (`cull_mode=0`) and shows the same before/after
appearance. Thus neither GLB serialization nor Godot import introduces the
holes. The revision was confined to an ignored local overlay; the installed
Studio library, original LXF, earlier MPDs, and game project were not edited.

## Controls

The revised full 7310 packed MPD loads 39/39 placements with no LDraw resource
errors. Its diagnostic GLB has 39 named parts/39 meshes, unchanged materials,
colors and per-part transforms. Binary GLB accessor comparison identifies
`Part_27_30324` as the **only** changed geometry; all 38 other parts are byte
identical. Source `part:35` maps to this exported node because GLB traversal
order differs from LXF source-ref order. Godot imports the revised GLB with
39 parts, 24,495 triangles and the expected bounds/palette; an isolated Godot
scene renders the revised wheel and the whole 7310 without the triangular
holes. The 4910 control image is byte-identical to its earlier capture.

Machine results: `Artifacts/T084-Wheel-30324/revision-regression.json`,
`7310-preview-metrics.json`, `4910-preview-metrics.json`,
`glb-report.json`, `godot-import-audit.log`, `godot-visual.log`.
Official-file checksums, installed-file checksums, per-part GLB binary checks,
surface statistics and Godot assertions are enforced by
`tools/Validation/t084_30324_revision_regression.py`.

The source audit records the wheel at `controls.7310.parts[source_part=part:35]`
in `Artifacts/T084-Pipeline-Recovery/source-geometry-audit.json`. The overlay is
specific to this diagnosis and must not silently become a global substitution.
The unresolved 7310 mold suffix, prints, mapping ambiguities and designer
approval gates from [the source audit](T084_SOURCE_GEOMETRY_AUDIT.md) remain.

## Images

- [Godot wheel, oblique before/after](../../Artifacts/T084-Wheel-30324/captures/30324-old-vs-new-godot-oblique.png)
- [Godot wheel, front before/after](../../Artifacts/T084-Wheel-30324/captures/30324-old-vs-new-godot-front.png)
- [Godot whole 7310 before/after](../../Artifacts/T084-Wheel-30324/captures/7310-old-vs-new-godot-full.png)
- [Three.js wheel, old one-sided](../../Artifacts/T084-Wheel-30324/captures/old-oblique-single.png) / [old two-sided](../../Artifacts/T084-Wheel-30324/captures/old-oblique-double.png) / [revised one-sided](../../Artifacts/T084-Wheel-30324/captures/new-oblique-single.png)
- [Three.js revised 7310 three-quarter](../../Artifacts/T084-Wheel-30324/captures/7310-three-quarter.png) / [side](../../Artifacts/T084-Wheel-30324/captures/7310-side.png)

All images, official part files, MPD and GLB in `Artifacts/T084-Wheel-30324/`
are ignored local evidence, not production assets. Full experiment commands
and paths are in [the recovery journal](T084_PIPELINE_RECOVERY.md) and its
machine-readable experiment record.
