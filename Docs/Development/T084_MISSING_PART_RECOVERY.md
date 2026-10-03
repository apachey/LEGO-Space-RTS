# T084 — missing-part recovery and diagnostic batch (2026-09-30)

Unmerged technical work on `codex/m85-t084-hover-scout`. No source LXF, Studio
installation, game model, T083, canon, SimCore or approved scale changed. The
direct GLB path transports chosen diagnostic geometry; it does **not** approve
source mold, print, flexible pose, assembly design or production export.

## Result and gates

| Gate | Evidence |
| --- | --- |
| 41 LXF sources | 12,853 source placements; all 41 existing Lxf2ldr conversions hit cache |
| Missing selected names | 12/14 official names staged for diagnostic use; 645/707 source placements no longer fail the file-existence gate |
| Overlay | 6 previously verified repairs unchanged; 31 diagnostic official files: 12 roots, absent dependencies and the root-specific `4185as01` subpart; 0 missing effective dependencies |
| Cache impact | 22/41 models depend on a changed overlay file; the other 19 do not. Warm audit: 0 new parses, 41 conversion hits, 7.5 s |
| Flexible source Parts | 56 use `ls01.dat` control points. Official section rules dry-run for 21 (`57539`: 18, `60169`: 3); 35 remain unsupported/blocked. Four supported Parts occur in 4970/7646. |
| 4970 | 333/333 source Parts, 23 official chain sections, 421 packed library files, 240,638 GLB/Godot triangles, 0 missing resources; diagnostic visual ready |
| 7646 | 350/350 source Parts, 171 official hose sections, 467 packed library files, 350,949 GLB/Godot triangles, 0 missing resources; diagnostic visual ready |

`tools/t084-ldraw-library-lock.json` pins the official 2026-08 complete archive
and each newly selected root hash. `tools/t084_ldraw_library_qa.py` stages only
absent files and root-specific variant subparts from that release. Shared
Studio primitives stay untouched; 94 official-versus-installed dependency
revision differences across the 12 official root closures are retained as
review evidence. Therefore a complete *effective* dependency graph means no
missing files, not a byte-identical official closure or a certified mold.
`4185a.dat` is the official **not reinforced** wheel (2020-02), distinct from
reinforced `4185b.dat` (its direct X extent is ±7.926081 versus ±9.176 LDU).
The current official `4185a` and its `4185as01` subpart are in the diagnostic
overlay; its shared `axlehol5.dat` primitive still differs from the official
revision and remains `REVIEW_REQUIRED`. `63965a.dat` is the current official
thick-stop bar (2025-09), while Studio carries an older `63965.dat`; source
mold identity is still `REVIEW_REQUIRED`. No suffix was silently substituted.

The other ten official names have the same pinned diagnostic-only policy and
full effective dependency closure. The two unresolved names are separate:

- `ls01.dat` affects 56 source Parts. Lxf2ldr emits it inside `0 SYNTH`
  blocks as an LSynth **constraint**, not visible LEGO geometry. Adding an
  empty or guessed `ls01.dat` would conceal missing segments. The reusable
  `tools/t084_materialize_lsynth.py` instead bends official `57539k01/k02`
  sections along 58 source Bones or places the official 21-link `60169k02`
  chain between its two existing end sections. Both rules verify counts,
  converter provenance and section identities; flexible shape, connector roll
  and source mold stay under review. The remaining 35 Parts use 8.5L hoses,
  Flex-System hoses or a flexible axle and remain blocked for this LDraw path.
- `2573b.dat` affects six 7699 placements. It exists in neither Studio nor
  pinned official LDraw. Lxf2ldr's mapping file lists `2573` and `2573b`
  under the same LDD designID, whereas current official LDraw contains only
  `2573.dat` (2024-02). This suggests an obsolete converter alias but does not
  establish physical equivalence; no automatic rename was applied.

The per-name source count, mapping candidates, official description/revision,
closure size, SHA-256, BFC and installed revision differences are in
`Artifacts/T084-Library-QA/summary.json` under `missing_name_recovery`. The
same information and separate installed/effective mapping and library-geometry
statuses are in `catalog.json`. All statuses remain separate from production
approval. The 582 recursive geometry differences are grouped by evidence and
source impact in `triage.json`; neither a file hash nor a triangulation delta
alone is treated as a proven defect.

## Self-diagnosis journal

1. **Missing official names.** Pinned complete.zip SHA and `Library.closure`
   showed 12 same-name roots with no missing official descendants. Hypothesis:
   a missing-only overlay would unblock those placements without forcing a
   global library update. Full 41-source rerun confirmed 645 placements and
   22 dependent models changed; 19 models' fingerprints stayed unchanged.
   Importing the entire official closure experimentally invalidated all 41
   models through shared primitives, so that wider change was discarded.
2. **`ls01` provenance.** Lxf2ldr source `part2ldr` emits LSynth markers and
   controls. The [Lxf2ldr documentation](https://wiki.ldraw.org/wiki/Lxf2ldr)
   and [custom syntax reference](https://wiki.ldraw.org/wiki/Custom_LDraw_File_Syntax_Additions)
   confirm this syntax. The official straight shortcuts supply 21 chain body
   links or 55 hose body sections plus two ends; the original LXF Bones supply
   the curved path. A 56-Part dry run found 21 applicable Parts and 35 without
   an evidenced rule. The original converter MPDs remain unchanged.
3. **Browser module loading.** The first local viewer bundle lacked
   `GLTFExporter.js` and `OrbitControls.js`, so the ES module never started.
   HTTP request logs identified the absent modules. Switching to the already
   installed full Three.js 0.186.1 tree resolved module startup; no dependency
   was installed.
4. **7646 magenta hose and null line material.** The initial materializer
   concatenated colors into invalid `016`/`2516`; the Loader then used its
   magenta fallback and produced null edge-line materials. Inspecting the
   derived rows established the cause. Replacing the type-1 color token with
   a separated token restored codes `0` and `25`; no line suppression or
   double-sided workaround is needed. Re-export and isolated Godot import show
   black/orange hoses, no `__DEFAULT` material and unchanged triangle count.
5. **Regressions.** The current overlay repacks trusted 4910 and corrected
   7310 byte-identically (SHA-256 `7ac4ec07…`, `9fb1a7bd…`). The 30324 wheel
   parent/subpart/primitive and 2654a parent/subpart/primitive retain their
   locked hashes; their effective graphs have zero missing dependencies.
   Both new diagnostic MPDs also repack byte-identically. Browser Loader and
   isolated Godot agree on source-part parents, triangle totals, dimensions,
   palette and ground origin. Godot transport `PASS` is not geometry approval.

## Repeatable commands and outputs

The existing QA command is in [the library QA guide](T084_LDRAW_LIBRARY_QA.md).
After its `catalog.json` is current, run:

```sh
python3 tools/t084_flex_family_audit.py --catalog Artifacts/T084-Library-QA/catalog.json \
  --sources "$HOME/Documents/LEGO-Space-RTS-Source-Models" \
  --official /private/tmp/t084-ldraw-official-2026-08/ldraw \
  --output Artifacts/T084-Library-QA/flex-family-audit.json
python3 tools/t084_prepare_diagnostic_batch.py --catalog Artifacts/T084-Library-QA/catalog.json \
  --sources "$HOME/Documents/LEGO-Space-RTS-Source-Models" \
  --official /private/tmp/t084-ldraw-official-2026-08/ldraw \
  --packer /private/tmp/t084-lxf2ldr-20260929/packLDrawModel.mjs
python3 tools/t084_verify_diagnostic_batch.py --catalog Artifacts/T084-Library-QA/catalog.json \
  --overlay Artifacts/T084-Library-QA/overlay \
  --outputs Artifacts/T084-Library-QA/batch-viewer/output \
  --report Artifacts/T084-Library-QA/batch-verification.json
python3 -m unittest tools/Validation/test_t084_ldraw_library_qa.py \
  tools/Validation/test_t084_materialize_lsynth.py -v
```

The staged `batch-viewer` uses existing Three.js `LDrawLoader` and
`GLTFExporter` through `server_batch.mjs`. Loading `?set=4970` or `?set=7646`
creates one marked PNG, one GLB and one JSON report for each. Machine browser
times were about 1.1/1.9 s to load and 47/55 ms to export respectively;
preparation was 0.16/0.17 s, excluding process startup. Agent investigation
time is separate and was not measured as machine throughput. The isolated
Godot 4.7.1 project and its full logs are saved privately.

Persistent private results: `~/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/Recovery-20260930/`.
The diagnostic images are [4970](../../Artifacts/T084-Library-QA/batch-viewer/output/4970-diagnostic.png)
and [7646](../../Artifacts/T084-Library-QA/batch-viewer/output/7646-diagnostic.png).
Both sets are ready for **visual diagnosis**, not production integration.

Verification on 2026-09-30: `python3 -m unittest
tools/Validation/test_t084_ldraw_library_qa.py
tools/Validation/test_t084_materialize_lsynth.py -v` passed 10/10;
`t084_verify_diagnostic_batch.py` passed both sets; and
`./tools/verify.sh --targeted assets` passed every stage in the ordinary
macOS environment (`Artifacts/Verification/20260930T072556Z-targeted-assets-summary.txt`).
An earlier sandboxed run reported a macOS certificate-access error during the
Godot round trip; the same check passed outside that sandbox.
