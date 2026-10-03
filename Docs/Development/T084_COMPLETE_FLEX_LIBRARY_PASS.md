# T084 — flex recovery and full diagnostic library pass (2026-09-30)

**Unmerged, DIAGNOSTIC_ONLY.** Work stayed on `codex/m85-t084-hover-scout`.
The 41 original LXF files, installed Studio library, game assets, scale, T083,
SimCore and canon were not modified. A diagnostic GLB is transport evidence,
not a certified LEGO mold, print, flexible pose or production asset.

## Current result

| Gate | Measured result |
| --- | ---: |
| Digital sources / source Parts | 41 / 12,853 |
| Flexible source Parts with materialized geometry | 49 / 56 |
| Remaining flex blockers | 7: six `64230`, one `32199` |
| `2573b.dat` | 6 placements in 7699 still BLOCKED |
| Complete packed MPD + three views + GLB + isolated Godot | 38 / 41 models, 11,021 source Parts |
| Technically BLOCKED models | 4990, 7313, 7699 |
| Source-visible materials unresolved in the final 38 | 0 |
| Unique used-root geometry review cases | 394: 387 differing closures + 7 static-only; 69 high-risk cases automatically captured |

The complete [machine summary](../../Artifacts/T084-Library-QA/diagnostic-library-summary.json)
records each model's source-Part count, component sizes, part parents, browser
and Godot checks, timing and **separate** mold, print, flex and mapping
uncertainties. [Library pass](../../Artifacts/T084-Library-QA/library-pass.json),
[Godot audit](../../Artifacts/T084-Library-QA/godot-library-audit.json),
[flex audit](../../Artifacts/T084-Library-QA/flex-family-audit.json) and
[geometry queue](../../Artifacts/T084-Library-QA/geometry-review-queue.json)
hold detailed evidence. The generated MPDs, GLBs and 114 standardized images
are in the ignored `Artifacts/T084-Library-QA/converted/` and
`Artifacts/T084-Library-QA/library-viewer/output/` directories.

## Self-diagnosis journal

1. **35 unsupported LSynth source Parts.** The converter's `ls01.dat` is a
   control point. Its `TECHNIC_FLEX-SYSTEM_HOSE` family covers 28 Parts with
   designID `55668` or `76270`. The LXF supplies 17 or 35 Bones; their
   measured arclength is 160 or 340 LDU. Official `76260.dat`/`76270.dat`
   profiles use `77.dat` hollow section and `u9053.dat` end, and the existing
   source-Bone `sweep()` validates the radius, length, ring count and frame.
   **Hypothesis:** serializing continuous type-4 quads between those rings
   avoids the wedge gaps left by rotated straight cylinder references.
   `tools/t084_materialize_lsynth.py` now applies that one family rule to all
   28 Parts. It checks converter row provenance, constraint/Bone agreement,
   vertex and quad counts, degeneracy, section path length and end span. The
   28-Part dry run and full 41-source audit passed. All 28 remain
   `REVIEW_REQUIRED` for final physical pose and roll.
2. **The other seven flex Parts.** Lxf2ldr's own 8.5L `64230` mapping comments
   that the official `73590a` shortcut is too long for this source family;
   its end/body spacing cannot be inferred safely from the 170.5-LDU Bones.
   The single `32199` axle has 220-LDU Bones, but the official `faxle` section
   alignment and tip roll are not proven. No local set/Part workaround or
   invisible `ls01` placeholder was added. 4990, 7313 and 7699 remain
   `BLOCKED` with precise source Part IDs in the manifest.
3. **`2573b.dat`.** The converter mapping lists `2573` and `2573b` under one
   LDD designID and uses the same mapping transform. Current pinned official
   LDraw 2026-08 has only `2573.dat`; neither installed Studio nor the local
   official archive has `2573b.dat`. The [LDraw authors' discussion](https://forums.ldraw.org/printthread.php?tid=28179)
   identifies `2573b` as a proposed **orientation correction** of 2573 and
   says a MOVED-TO file needs a compensating matrix. The exact certified file
   and matrix are unavailable in this pinned library. A bare alias would
   rotate the wheel incorrectly; all six 7699 placements stay `BLOCKED`.
4. **Palette failure found by the full pass.** Four initial GLBs (5616, 5619,
   7649, 7693) contained magenta `__DEFAULT`. Browser logs said “Material
   properties for code 189 not available.” The raw MPDs have five `1 189`
   placements on `2447b.dat`; Studio's LDConfig omits 189, while the pinned
   official config defines `Reddish_Gold` as `#AC8247`. A locked diagnostic
   overlay now appends **only** that official line, with source config and line
   SHA-256. All other Studio colors retain their old definitions. The MPD
   cache key includes this palette line only for the four dependent models:
   exactly four misses, 34 hits. Four GLBs were regenerated and the isolated
   Godot audit again passed 38/38; all 38 browser reports now have no fallback
   material. The browser exporter rejects any future `__DEFAULT` surface.
5. **Full transport gate.** For every unblocked model, the staging tool checks
   100% source-Part coverage, unchanged non-flex submodels, no remaining
   `ls01`, and complete packed dependency closure. The Three.js viewer checks
   resources and one named parent per source Part, then emits GLB and front,
   three-quarter and side images. The disposable Godot 4.7.1 project compares
   38 imported part-parent counts, triangles, bounds and material RGB/opacity
   with browser reports: **38 PASS, zero failures**. Browser totals were
   10,442,037 triangles, 52.71 s summed model loads, 3.25 s captures and
   0.85 s GLB export; median load 552 ms. These are machine times, not AI
   investigation time. The trusted 4910 packed SHA remains `7ac4ec07…` and
   corrected 7310 remains `9fb1a7bd…`; locked 30324 and 2654a dependency
   hashes match the previous control. The 4970 and 7646 source counts and
   triangle totals remain 333/240,638 and 350/350,949.
6. **Deduplicated geometry review.** `tools/t084_geometry_review_queue.py`
   keys candidates by installed and official SHA-256 recursive geometry
   closures, once per unique used root rather than once per model placement.
   It ranks BFC, winding, degenerate/duplicate triangles, nonmanifold edges,
   bounds and triangle deltas plus source impact. This yielded 387 distinct
   differing used-root closures and seven additional static-only cases whose
   geometry matches the official file or has no official counterpart. The 69
   signal-bearing differing cases received paired installed /
   official images from front, oblique and back using the existing official
   LDrawLoader; one known broken installed part (`2654a`) failed to load,
   while its current official side loaded. Images and reports are cached by
   closure pair and file SHA; a dependency/revision or image change queues a
   recapture. These are review candidates, not proven defects. The old 30324
   wheel remains the verified geometry defect and pinned regression control.

## Repeatable commands

After the existing [full QA command](T084_LDRAW_LIBRARY_QA.md), run the
family audit, then `python3 tools/t084_prepare_library_pass.py --help` with
the pinned source, converter, packer, official and Three.js paths. Launch
`node Artifacts/T084-Library-QA/library-viewer/server_library.mjs`, and visit
`http://127.0.0.1:8775/` once to export only the unblocked models. Then:

```sh
python3 tools/t084_import_library_godot.py --manifest Artifacts/T084-Library-QA/library-pass.json \
  --browser-output Artifacts/T084-Library-QA/library-viewer/output \
  --project /private/tmp/t084-library-godot-20260930 \
  --godot /Applications/Godot_mono.app/Contents/MacOS/Godot \
  --output Artifacts/T084-Library-QA/godot-library-audit.json
python3 tools/t084_geometry_review_queue.py --catalog Artifacts/T084-Library-QA/catalog.json \
  --viewer Artifacts/T084-Library-QA/viewer \
  --output Artifacts/T084-Library-QA/geometry-review-queue.json --finalize
python3 tools/t084_summarize_library_pass.py --qa Artifacts/T084-Library-QA
python3 -m unittest tools/Validation/test_t084_ldraw_library_qa.py \
  tools/Validation/test_t084_materialize_lsynth.py \
  tools/Validation/test_t084_geometry_review_queue.py -v
```

The viewer's `queue.html` automatically captures pending high-risk parts.
Regression unit checks passed 15/15; the full QA had 41 converter cache hits
and zero new parsed files. `./tools/verify.sh --targeted assets` passed in
the ordinary macOS environment with zero blocking or diagnostic failures
([summary](../../Artifacts/Verification/20260930T090433Z-targeted-assets-summary.txt)).
The sandboxed verification attempt stalled in `.NET restore` and was stopped
before the ordinary-environment run; it is not counted as a PASS.
**No production geometry or assembly map was
approved.** Systematic *visual* review can begin for the 38 diagnostic
models; production promotion remains separately gated by mold, print,
flex pose, mapping and assembly evidence.
