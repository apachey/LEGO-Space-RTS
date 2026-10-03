# T084 — Ribbed hose family resolution (unmerged)

2026-10-01; branch `codex/m85-t084-hover-scout`, HEAD `5032b28`.
Whole-run correspondence only; physical appearance/fitting remains unapproved.
**28/32 target 72504 placements applied**, representing **14 complete hoses**.
**4/315 blockers closed; 311 remain (241 part + 70 ownership)**, plus 51
contingent cases. **131/493** original deferred cases resolved. Five applied
context-constrained rules; a sixth researched 7316 context remains unapplied.
34 manifests rebuilt; **1/34 reconciliation-complete (1195), 0 production-ready**.
`production_authorized=false`. All 57 answers and 18 comments byte-identical.

## Complete runs and evidence

| Set | Official hose / regular quantity / colour | Source run and connection context | Result |
| --- | --- | --- | --- |
| 4970 | 78c14 / 2 / Black | Ends 315+319 and 326+327; lower cab 2458 pin holders to upper rear holders; official pp25–26 step22 | Two complete endpoint-only length proxies; middle path absent from source, not fabricated |
| 4980 | 78c14 / 2 / Black | Ends 322+324 and 323+325; 6232 holders at front/rear roof; official p29 step25 shows both routed hoses | Two endpoint-only length proxies; final assembly context, no separate installation arrow claimed |
| 7316 | 78c13 / 2 / Pearl Light Gray | Ends 464+511 and 512+513, native 55668 cores 524/541 and 16 bushes per core; lower axle pins to upper 3L pins; official p50 step16 | Identity researched; mixed target ownership prevents either full-run allocation |
| 7692 | 78c10 / 2 / Lime | Ends 426+432 and 434+435; cores 456/455 plus four Lime 4274 end segments; upper Black2780 pins 425/431 and lower bracket context 384/396; official pp12–13 steps9–11 | Two complete curved length proxies; local connection registration retained, final fit not approved |
| 7694 | 78c04 / 2 / Black | Ends 57+58 on axle50 and 59+60 on axle44; coaxial contiguous 2L sections form one 4L sleeve; official pp14–15 step15 substeps2–5 | Two complete logical composite sleeves |
| 7699 | 78c04 / 6 / Pearl Light Gray | Ends 424+425, 428+430, 486+559, 573+575, 578+580, 614+615 on six 7L axles; official book2 pp18–23 steps25–26, p19 substep7 | Six complete logical composite sleeves; accepted wheel orientation unchanged |

The five applied rules independently constrain set, source hash, complete
endpoint/body membership, official identity, colour and installation context.
They do **not** alias all 72504 Parts to any 78cXX. Whole native 17-Bone core
paths are cached where present; origin chords and body-path lengths are
checks, never the authority for official hose identity. Official LDraw roots
71952/71949/71945/71923 explicitly identify 78c04/10/13/14 (32/80/104/112mm).
72504 itself is 2L/16mm. Canonical quantity is one per full run, not per segment.
Actual complete official geometry and endpoint seating await the later gate.

Source Black26 and Lime119 have exact official colour bridges. Silver179 has
no exact bridge to inventory Pearl Light Gray135. Identity is independently
established by wheel/dock construction and inventory; candidate allocations
require the inventory colour and explicitly retain a metallic-material
correction gate. No Silver179-to-Pearl-Light-Gray alias is asserted.

7316 is a scope conflict rather than an unknown length: the instruction hoses
belong to the separate docking bay excluded by the existing T083 target,
while the accepted project decisions include four ends but exclude curved
bodies/bushes. Preserve all those choices. Do not restore bodies, remove ends,
reassign the bay or certify a split run. Case `identity:0046` remains blocking:
its 12 verified 7699 contributors receive 78c04 correspondence, and its four
7316 ends remain unresolved. This partial progress cannot mark the whole case
closed. No new human question/session was created.

Loose source 71923 floor templates (7316 Parts514/515, 7692 Parts458/459)
remain in the original source/coverage records, unassigned; their 14L length
does not establish 13L/10L routing. Existing 7692 Part430/85861 human-derived
6141 research is unchanged and outside hose allocations. True Black2780
pins and axle hardware are connection context, not absorbed proxy contributors.

## Reproducible evidence

Private cache: `Artifacts/T084-Reconciliation/workbench/ribbed-hose-pass/`.
It contains the frozen 315-case baseline, immutable overrides/research,
`family-evidence.json`, inspected page renders, PDFs and `closure-audit.json`.
All native models, pinned inventory CSVs, official LDraw files and instruction
PDFs are fingerprinted. 7692's PDF also matches the read-only T083 manifest.

Official instruction sources: [7316](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4130811.pdf),
[7692](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4524070.pdf),
[7694](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4517775.pdf).
4970/4980 PDFs reuse their T083-pinned official cache; 7699 books reuse the
previous official research cache. All seven books' contact sheets and selected
installation pages were inspected. Supplemental catalog evidence:
[7699 inventory](https://www.bricklink.com/catalogItemInv.asp?S=7699-1)
confirms six regular Pearl Light Gray 78c04 hoses plus a spare (not allocated),
[7692 inventory](https://www.bricklink.com/catalogItemInv.asp?S=7692-1&viewCodes=Y)
confirms two Lime 78c10; [78c14 identity](https://www.bricklink.com/v2/catalog/catalogitem.page?P=78c14&idColor=5)
relates the 14L/112mm hose to 71923. Inventories are constraints on whole runs,
not evidence that each nearby segment is a hose.

## Verification and limits

Executed **BLOCKING_NOW** gates, all PASS:

- `python3 -m unittest discover -s tools/Validation -p 'test_t084_*evidence.py'`: 23 tests (7 hose, 7 cab, 9 track/Aero).
- `python3 -m unittest discover -s tools/Validation -p 'test_t084_automated_resolution.py'`: 13 tests.
- `python3 tools/t084_reduce_review_queue.py` and `python3 tools/t084_review_workbench.py --rebuild`: 34 unauthorized manifests; no new human queue.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder ribbed-hose-pass --expected-baseline 315`: 4 closed, 311 remain, no new blockers; 12,853 source Parts, 41 models, 242 protected files conserved; ownership and exclusion reasons PASS.
- `./tools/verify.sh --targeted assets`: PASS, `Artifacts/Verification/20261001T140512Z-targeted-assets-summary.txt`; headless checks, no production export.

Regressions reject non-coaxial/gapped sleeves, missing per-set length mappings,
human override conflicts and incomplete partial-case membership. They assert
14 whole allocations, retention of all earlier research, split 7316 scope,
Silver179 correction gates and byte-identical human decisions.

Next **DIAGNOSTIC** family: 50746/54200, two mixed cases, 40 target placements.
Frozen split in `next-family-diagnostic.json`: 37 White contributors in
7645/7649/7695 are normal inventory-match candidates; two White 7691 and
one Dark Gray 4970 contributor are separate genuine substitution candidates.
No blanket rule or closure is applied. Match per-set full colour/quantity
budgets and instructions before accepting either subfamily.

Files changed: bounded hose tool/test, backward-compatible resolver support
for explicit per-set identities and partial correspondence, private evidence
and development status notes. No dependency, canon, T083, SimCore, gameplay,
scale, source LXF or game asset change. No exported build/manual playtest
requested; no commit/merge. Read-only upstream check sees main `a6187e8`;
existing branch/checkout and prior dirty work preserved. Flex 7313/64230,
7699/32199 and Aero 7690 seating/7317 variants remain separate unresolved gates.
