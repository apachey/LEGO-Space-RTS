# T084 — Rock Raiders cab frame evidence (unmerged)

2026-10-01; `codex/m85-t084-hover-scout`. Correspondence research only.
One reusable rule closes **10/325 blockers**, covering **164 source Parts**
across 4940, 4950, 4970 and 4980. **315 remain: 245 part + 70 ownership cases**;
51 additional contingent cases remain. **127/493** original deferred cases
are now resolved. All 34 candidate manifests were rebuilt; **1/34** (1195)
has complete reconciliation evidence, with a print correction still pending.
**0/34** is production-ready. `production_authorized=false` throughout.

## Complete family rule

`OFFICIAL_30298_COMPLETE_CAB_FRAME_PROXY` maps each entire verified 41-Part
Brown digital lattice to **one Brown 30298**, the 10×14×2⅔ roll cage.
It does not map each clip or rod to a historical/modern cage mold.

| Source | Official installation context | Inventory / allocation |
| --- | --- | --- |
| 4940, anchor Part146 | Official p22 step22 fits cage over cockpit | One Brown 30298; 41 retained source members |
| 4950, anchor Part133 | Official pp20–21 steps19–20: open cockpit, then fitted cage with top grille | One Brown 30298; 41 retained source members |
| 4970, anchor Part200 | Official pp23–24 steps19–20: open cockpit, then fitted cage | One Brown 30298; 41 retained source members |
| 4980, anchor Part265 | Official p14 steps22–23 fits cage over pilot/cockpit | One Brown 30298; 41 retained source members |

All four share the complete design multiset: 48729×16, 59443×6, 30374×6,
32126×4, 32062×2, 30553×2, 3673×2, 63965×2, 75535×1, material25.
Official LDConfig's LEGO25 bridges to inventory Brown6. Other Brown Parts
(rock monster, rock elements and propellers) are excluded from the rule.
The rear bridge/hinge signature is checked in the anchor frame; full native
positions and rotations are cached separately for each hash-pinned source.
Outer hinge poses differ, so neither proximity nor a common multiset extends
this rule to unverified models. Exact native QA hashes bound application to
these four snapshots; the official instructions and single-cage inventories
provide independent identity and installation evidence.

4980's clips Part359/378 belong to another source component, but accepted
human ownership includes them in the same target. Existing roles and target
choices are inherited without alteration. All four allocations are wholly
owned by their existing target. No source is removed, moved or rewritten.
Quantity is counted on the aggregate, not on its 41 contributing Parts.

Pinned catalog P/M/A relations provide no evidenced alternate/successor mold
for 30298 in this family. Official LDraw `30298.dat` and `s/30298s01.dat`
provide the actual cage geometry. The `48729b` clip suffix is unrelated to
cage mold identity. There is no established physical mold choice requiring
director review. **Replace the approximate lattice with actual 30298 geometry
and verify fitting/appearance at the later production gate**; correspondence
closure does not certify the source approximation or its hinge pose.

## Evidence and remaining families

Official PDFs match the existing T083 source manifest SHA256; selected pages
were rasterized and inspected, without modifying T083. Native sources, pinned
inventory CSVs, geometry references, page renders and decisions are hashed in
`Artifacts/T084-Reconciliation/workbench/cockpit-frame-pass/family-evidence.json`.
[BrickLink cage inventory relationship](https://www.bricklink.com/catalogItemIn.asp?P=30298&in=S)
is supplemental; local pinned inventory and inspected official pages are the
reproducible core evidence.

7690's two endpoint seating gates remain open: correct physical tube geometry,
length/path and final port registration are not certified. 7317 retains its
six Trans-Brown tubes versus solid Dark Gray source representations, and its
9 short/4 long joiner discrepancy. The [BrickLink inventory](https://www.bricklink.com/catalogItemInv.asp?S=7317-1&bt=0&sortAsc=A&sortBy=0&v=0)
confirms six Trans-Brown x153 tubes; this does not justify keeping solid gray
source geometry or silently equating two different joiner depths. No new
human-only decision is established. 7313/64230 and 7699/32199 remain unchanged.

The next-family diagnostic compares the largest remaining repeat groups.
50746/54200 has 40 target placements in two whole cases, but mixes normal
inventory matches with 4970/7691 substitutes lacking that inventory element.
[Official LDraw alias evidence](https://library.ldraw.org/parts/9867) alone
cannot close the mixed case. Next efficient family: **ribbed hoses represented
by 72504**, 32 target placements across three cases/six sets. Official 72504
geometry is 2L, while inventories require 78c04/10/13/14. Resolve complete
runs, length and attachments as composites; do not apply a blanket alias.
The research diagnostic records these counts without adding decisions.

## Executed verification

All gates below are **BLOCKING_NOW** for this bounded correspondence change:

- `python3 -m unittest discover -s tools/Validation -p 'test_t084_cockpit_evidence.py'`: PASS, 7 tests. Rejects missing/wrong-colour/printed members and moved connections; protects immutable records, aggregate quantity, ownership and appearance gates; refreshing either family cache preserves both families.
- `python3 -m unittest discover -s tools/Validation -p 'test_t084_family_evidence.py'`: PASS, 9 tests.
- `python3 -m unittest discover -s tools/Validation -p 'test_t084_automated_resolution.py'`: PASS, 13 tests.
- `python3 tools/t084_review_workbench.py --rebuild`: PASS, 34 unauthorized candidates.
- `python3 tools/t084_reduce_review_queue.py`: PASS, all original source cases preserved.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder cockpit-frame-pass --expected-baseline 325`: PASS, 10 closed, 315 remaining, no new blocker; 41 sources and 12,853 Parts preserved; 242 protected files unchanged; human overrides byte-identical.
- `./tools/verify.sh --targeted assets`: PASS; run `20261001T131534Z-targeted-assets`, zero blocking/diagnostic failures. Existing contract/import fixtures only, no production export or visible window.

Files: bounded `t084_cockpit_evidence.py`, its regression tests, small family
cache merge hooks in existing resolver/family tool, private evidence/ledger,
and current development status notes. No game build produced or manual
playtest requested. Canon impact NONE. No commit/merge; previous uncommitted
work is preserved. Remaining risk is explicitly unapproved physical cage
replacement/fitting, plus the unchanged reconciliation/appearance blockers.
