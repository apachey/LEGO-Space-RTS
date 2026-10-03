# T084 — LDraw library QA across the 41 private digital sources

**Follow-up 2026-09-30:** [missing-part recovery and 4970/7646 diagnostic batch](T084_MISSING_PART_RECOVERY.md)
and [the full 41-source diagnostic pass](T084_COMPLETE_FLEX_LIBRARY_PASS.md)
record the current overlay, 49/56 flex expansion and remaining blockers. The measurements below
remain the original 2026-09-29 baseline.

**2026-09-29, unmerged diagnostic work.** This is a technical library and
conversion audit. No LXF, installed Studio file, Godot game model, T083 source,
canon or scale was changed. `PASS` below is a stated technical gate, never an
approval of the physical LEGO mold or of production export.

## Repeatable process

`tools/t084_ldraw_library_qa.py` reads the 41-source private manifest, checks
each LXF source Part exactly once against the existing Node Lxf2ldr bridge,
and audits the selected Studio Official/UnOfficial `.dat` files plus every
reachable subpart, primitive and texture. It records file provenance, direct
triangle/BFC signals, recursive raw and geometry hashes, official-release
differences, separate mapping and geometry statuses, and model invalidation
fingerprints in ignored `Artifacts/T084-Library-QA/catalog.json`, with a compact
`summary.json`. Per-file
parse results are cached by content SHA-256; 41 conversions are cached by LXF
and converter hashes. A changed dependency invalidates its parent hash and all
models using that parent. Missing library files and missing selected converter
names are distinct failures; the official packer may exit zero while omitting
unresolved names, so pack exit alone is not an acceptance gate.

The reference is the official [LDraw 2026-08 complete library](https://library.ldraw.org/updates),
archive SHA-256 `d2a695868ed2b3957c45b022a6451908edab22cc043179dd61d18dd382b35e11`.
The archive, catalog, cache, captures and reports are preserved outside Git in
`~/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/`.
`tools/t084-ldraw-library-lock.json` is the versioned overlay policy: only
six evidence-pinned official files are copied over read-only Studio symlinks.
Each pin records its official release, SHA-256, reason and evidence. Other
newer files are comparison candidates, not automatic mold substitutions.

Run from the repo root after extracting the pinned archive to a private folder:

```sh
python3 tools/t084_ldraw_library_qa.py \
  --sources "$HOME/Documents/LEGO-Space-RTS-Source-Models" \
  --converter /private/tmp/t084-lxf2ldr-20260929/lxf2ldr.html-master \
  --official /private/tmp/t084-ldraw-official-2026-08/ldraw \
  --official-zip "$HOME/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip" \
  --three /private/tmp/t084-lxf2ldr-20260929/threejs-viewer/vendor/three \
  --output Artifacts/T084-Library-QA
python3 -m unittest tools/Validation/test_t084_ldraw_library_qa.py -v
```

The source converter and Three.js paths above are the existing local copies;
the permanent private T084 controls folder also has their preserved vendor
copies. The audit does not install new software. To inspect ranked suspects,
run `node Artifacts/T084-Library-QA/viewer/server.mjs` and open
`http://127.0.0.1:8791/queue.html`. It uses official Three.js `LDrawLoader`,
single-sided surfaces and separate viewports, and captures front/oblique/back
for the top eight roots. All 387 differing root files remain in the catalog's
ranked visual queue; only the eight highest priority candidates were rendered
in this pass. A fetch fallback is not a terminal Loader error; see each JSON
report's `error` field.

## Measured results

| Gate | Result |
|---|---:|
| LXF sources / source placements | 41 / 12,853 |
| Unique selected root files | 639 |
| Total transitive files | 1,566 (270 subparts, 626 primitives) |
| Installed file static status | 844 PASS; 719 REVIEW_REQUIRED; 3 BLOCKED |
| File byte differences vs official | 1,155 |
| Recursive geometry differences vs official | 582 |
| Selected LDraw names missing from installed Studio | 14 names, 707 source placements |
| Installed missing dependency | `s/2654as01.dat` referenced by `2654a.dat` |
| Pinned overlay | 6 files, 0 missing transitive dependencies |
| Warm full audit | 6.31 s; 41 conversion hits, 2,948 parse hits, 0 new parses |
| Models whose library fingerprint changed from overlay | 11 |

The 3 installed BLOCKED files are the old `30324.dat`, its old subpart and
`2654a.dat`. With the overlay, no resolved file has a BLOCKED transitive
geometry status, but 782 of 1,566 still require review. 582 geometry hash
differences are **candidates**, not 582 proven defects: triangulation,
primitives, BFC and physical mold revisions can all change that hash.
Likewise, a part with intentionally open surfaces is not failed merely for
open edges. Direct shared-edge winding flags 14 files and nonmanifold-edge
signals flag 17; these require inspection rather than automatic condemnation.
Direct degenerate/duplicate and BFC flags also triage suspicious files;
they cannot prove watertightness or mold identity. The three-view captures
are needed before accepting any candidate repair.

## Proven repairs and controls

- `30324.dat` uses the prior verified parent `UPDATE 2024-02`, certified
  subpart `30324s01` and required `p/48/4-4con34.dat` primitive. The earlier
  [isolated wheel regression](T084_30324_WHEEL_GEOMETRY.md) established the
  tread-gap correction through LDrawLoader, GLB and Godot. The new comparison
  [image](../../Artifacts/T084-Library-QA/viewer/captures/30324-oblique.png)
  and [overlay comparison](../../Artifacts/T084-Library-QA/viewer/captures/30324-overlay-oblique.png)
  retain both revisions. The wheel's direct-view appearance varies by face;
  the packed 7310 and Godot regression, not one view, are the acceptance evidence.
- `2654a.dat` in Studio UnOfficial references missing `s/2654as01.dat`.
  Its installed and official parent have identical direct geometry, so this
  repair keeps the same named part and completes its declared dependency
  chain with official `s/2654as01.dat` and `p/1-8ring35.dat`.
  [Before/after image](../../Artifacts/T084-Library-QA/viewer/captures/2654a-oblique.png):
  installed Loader fails with the missing subobject; [pinned overlay result](../../Artifacts/T084-Library-QA/viewer/captures/2654a-overlay-oblique.png)
  loads. The 7300 packed MPD now embeds both descendants; before the primitive
  pin, the packer logged it but silently omitted its `0 FILE` section.
  This is a verified **dependency repair**, not proof that the physical mold
  chosen by Lxf2ldr is correct for every set.
- The trusted Stud.io 4910 MPD still packs byte-identically after the overlay
  (`7ac4ec07…`, 48 placements, known 29+19 independent split). Corrected
  diagnostic 7310 also packs byte-identically (`9fb1a7bd…`, 39 placements)
  with all three wheel files embedded. See
  `Artifacts/T084-Library-QA/control-pack-regression.json` and prior
  `Artifacts/T084-Library-QA/wheel-regression.json` for GLB/Godot evidence.
  Lxf2ldr's 4910 mold/transform differences and 7310 prints remain review items.

## 4970 and 7646 diagnostic gate

`tools/t084_ldraw_diagnostic_models.py` staged only these two additional sets
against the shared overlay/cache. 4970 covers 333/333 source Parts (one flex
expansion); 7646 covers 350/350 (three flex expansions). Both packer calls
returned zero, but the audit found missing selected `63965a.dat` (2/4 source
Parts respectively) and `ls01.dat` (1/3). `63965a.dat` exists in the official
archive but not installed Studio; its use here has **not** passed physical mold
verification. `ls01.dat` is absent in both. Neither packed MPD is safe to
render or export; `Artifacts/T084-Library-QA/diagnostic-models.json` preserves
the exact source Part IDs and logs. No silent substitution was made.

**Status:** the library QA and diagnostic inventory can be run systematically
across 41 sources with reuse of a single part audit. Production geometry is
not approved. Next resolve the missing selected names and review the ranked
geometry/mold/print differences before additional model previews or GLB export.
