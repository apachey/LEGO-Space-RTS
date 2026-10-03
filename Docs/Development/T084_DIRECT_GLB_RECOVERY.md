# T084 — direct 4910 GLB recovery journal (2026-09-29)

Scope: trusted Stud.io `4910.mpd` only. No Lxf2ldr geometry, game integration,
canon edit or production approval. Gate: `BLOCKING_LATER` for broader T084
production use; this is a 4910 technical export control.

## Result

Official Three.js 0.186.1 `LDrawLoader` + `GLTFExporter` exported two separate
GLBs. An isolated Godot 4.7.1 project imported both with 29/19 named part
nodes, 14,052/11,717 triangles, identity assembly roots, ground origins and
the source material colors, including translucent neon materials. Source and
GLB re-import have exact per-part bounds and triangle counts in Three.js.
The side-by-side image is visually aligned. The station's two printed parts
gain eight mesh nodes on GLB re-import (1→4 and 1→6), while both remain one
named part each with matching triangles, bounds and colors. The comparator
keeps `REVIEW` for that structural difference; no acceptance check was waived.

| Assembly | Parts | Size, Godot units | GLB bytes | Clean load | Clean export |
| --- | ---: | --- | ---: | ---: | ---: |
| Hover Scout | 29 | 1.920 × 1.953 × 2.336 | 728,952 | 156.4 ms for both | 23.1 ms |
| Station | 19 | 1.600 × 1.930 × 1.766 | 807,752 | same shared load | 15.4 ms |

Clean staged replay reproduced both GLBs byte-for-byte (SHA-256 Scout
`7a35fd00580ae31eba51203fa94e2af115a4ae640f1009b9e1dfe48f1c84093d`,
station `1715c0c5ad7f9f736b3e31e3f33293b660e83d05bdca7d9c7d0836872d683d24`).
Browser timings exclude browser startup, staging, Godot import and human/AI
work; they are not an end-to-end throughput estimate.

## Experiments and diagnosis

1. **Direct export, browser.** Environment: macOS, Node 26.10.0 server,
   Chromium WebGL in Codex browser, Three.js 0.186.1. Command:
   `T084_PORT=8767 node server.mjs`; page `/` in the local browser.
   Input was the trusted Stud.io MPD and its previously packed equivalent.
   Loader returned 48/48 placement groups. The exporter returned two valid
   binary glTF 2.0 files with 29/19 named part groups. Initial logs:
   `browser-report-export.json` in the private evidence directory. Status:
   **exported**.
2. **Independent Godot import.** Command: `/Applications/Godot_mono.app/Contents/MacOS/Godot
   --headless --disable-crash-handler --path /private/tmp/t084-godot-glb-audit
   --import`, then the same command with `--script audit.gd`. Sandbox prevented
   creation of Godot's macOS user-data directory; the allowed local run
   proceeded. First audit ran from `SceneTree._initialize()` before nodes had
   entered the tree, causing `!is_inside_tree` and invalid bounds. Hypothesis:
   audit lifecycle, not imported geometry. Moving the audit to `call_deferred`
   removed all errors. `audit-fixed-log.json` reports `PASS`, exact part and
   triangle counts, material colors/alpha and root identity. Status: **pass**.
3. **Three.js source/GLB comparison.** Command: open `/compare.html` on the
   same local server. First comparator counted only `Group` instances; glTF
   imported part nodes as `Object3D`, so it falsely reported zero GLB parts.
   A predicate fix yielded 29/19. Per-part names, bounds (max delta 0),
   triangles (delta 0), and material names/colors/alpha match. The only
   remaining comparator difference is extra mesh nodes inside printed
   `Part_32_3069bpc1` (1→4) and `Part_37_3039pc6` (1→6). Each printed part
   retains its name and exact triangles/bounds/colors. The comparator retains
   `REVIEW`. The saved image differs in 667/460,800 Scout pixels and
   616/481,500 station pixels between corresponding panels; the small edge
   differences are consistent with mesh segmentation/rasterization, but this
   pixel check alone is not geometry proof. Status: **geometry and materials
   pass; internal mesh partition needs explicit structural acceptance**.
4. **Clean replay.** Command: stage files in
   `/private/tmp/t084-direct-glb-clean-20260929`, then
   `T084_PORT=8768 node server.mjs` and click the export button. Loader 156.4
   ms; exports 23.1 and 15.4 ms. The two SHA-256 hashes matched the first run.
   Status: **byte-reproducible**.
5. **Persistent minimal vendor replay.** `stage.py` staged a third empty
   directory using only the private saved Three.js 0.186.1 modules (no
   temporary full `node_modules`); `T084_PORT=8769 node server.mjs` and the
   export/compare pages loaded correctly. Loader 179.5 ms; exports 20.9 and
   11.4 ms. Both SHA-256 hashes again matched; the same two print mesh splits
   were reported. `logs/packaged-comparison.json` preserves the report.
   Status: **repeatable from the saved minimal dependency set**.

Full browser reports, Godot logs, control image and GLBs are private under
`~/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Pipeline-Recovery-20260929/Direct-GLB-4910/`.
Machine-readable reports are `logs/browser-report-export.json`,
`logs/browser-report.json`, `logs/audit-fixed-log.json` and
`logs/clean-browser-report.json` there. The reusable narrow tool is
[`tools/t084_direct_glb/`](../../tools/t084_direct_glb/).

At the first run, this proved direct GLB export/import for the 4910 reference,
not the accuracy of Lxf2ldr variants, approved animation pivots/LOD, or
production integration. The two print-part mesh splits should be either
accepted with a structural rule or removed with a verified preservation method
before declaring the full structural gate passed. The follow-up below resolves
that specific structural gate with a stronger check.

## Follow-up: structural closure and 7310 control (2026-09-29)

The old `compare.html` mesh-node count remains a historical `REVIEW` signal.
The replacement strict criterion is **not** a count-only exception: every
source placement must keep one unique named parent immediately below
`SourceFrame_LDraw_to_Godot`; no mesh may be orphaned; within each parent the
multiset of **oriented world-space triangles** must match at 0.00001 Godot-unit
coordinate precision, keyed by material name, sRGB color, alpha, transparency
and sidedness. Extra inner mesh nodes are allowed only if those invariants
hold. `structural.html` passed on all 48 parts. For `3069bpc1` (556 triangles)
and `3039pc6` (1548), triangle, orientation, print-color and material-count
deltas are zero. The audit's injected vertex displacement, print recolor,
opacity change and orphan-mesh mutation were each rejected; baseline was
restored and passed. Isolated Godot `godot_structure_audit.gd` passed: all 48
named parents move every descendant mesh, and the printed parts have exactly
the same per-material triangle counts (Godot re-imports them as one mesh node
each). **4910 strict structural REVIEW is closed for this trusted MPD.**

A separate Godot 4.7.1 OpenGL Compatibility scene imported both 4910 GLBs and
saved a wide and station-print close-up PNG. The images show the same silhouette,
print placement, translucent neon pieces, orientation and relative scale as
the Three.js control; different engine lighting prevents a pixel-equality
claim. The first capture logged `look_at` before the camera entered the scene
tree; moving `add_child(camera)` before `look_at` removed the error on repeat.
The scene is private and never touched the game project.

The existing **7310 Lxf2ldr diagnostic MPD** was exported once to a single
`DIAGNOSTIC_ONLY` GLB. Its root glTF extras record
`productionGeometryApproved=false` and the unresolved variant list. The MPD
contains 39 leaf placements under 33 root nodes. An initial loader traversal
found 43 `.dat` groups because four are library subparts inside placed parts;
excluding `.dat` groups with `.dat` parents yielded exactly 39, in the same
ordered type/color sequence as the source MPD. The GLB has 39 named part
parents, 25,493 triangles, dimensions 3.5200 × 2.0599 × 4.0955 at the existing
0.016 unit/LDU normalization, and SHA-256
`278b667165d7e9cb0d1c57a079c29dbbfc4c8d6f002ffaa6b1794f5be61acfd4`.
Independent isolated Godot import/audit passed 39 parts, 25,493 triangles,
matching dimensions, ground origin and source palette; a Godot diagnostic PNG
shows the transverse wheel, cased nozzle, open pilot platform and dish. This
verifies transport of the **chosen** MPD geometry, not the physical correctness
of its part choices.

Still blocking 7310 production: designID `3942` mapped to unverified
`3942b.dat`, LXF head print 55072 missing from selected `3626c.dat`, 29
Studio-table mapping ambiguities and unverified `3069bpc1` print orientation.
No game model, T083 package, SimCore, canon or scale was changed.

Follow-up machine reports, full Godot logs, isolated scene source and PNGs:
`Direct-GLB-4910/followup-structure/` and `Direct-GLB-7310-Diagnostic/` under
the same private `Pipeline-Recovery-20260929` directory. The bounded scripts
are in [`tools/t084_direct_glb/`](../../tools/t084_direct_glb/).
