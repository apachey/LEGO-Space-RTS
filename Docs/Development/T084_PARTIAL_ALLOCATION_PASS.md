# T084 partial allocation pass — 2026-10-04

Unmerged reconciliation evidence on `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`.
No production approval, export, source edits, human review, commit or merge.
The earlier 57702 closure and its later geometry gate are retained unchanged.

## Results and protected state

Frozen baseline: 133 blockers, 78 researchable / 55 technical / 0 human-only,
8/34 reconciliation-complete. Result: **128 blockers** (84 part + 44 ownership),
**77 researchable / 51 technical / 0 human-only**, 49 contingent;
316/493 deferred cases resolved. **9/34** reconciliation-complete, **0/34**
production-ready, `production_authorized=false`. Newly complete: 7695 Mission Fighter,
through the shared case closure; 7316, 7645 and 7697 still have other blockers.

Closed: `identity:0046`, `identity:0108`, `identity:0251`, plus dependent
`identity:0349` (32000 launcher base) and `identity:0548` (3021 launcher base).
No blanket aliases. Previous proof records remain present verbatim.

57 logical answers (52 assembly + five grouped part questions represented by eight
records), 18 comments: byte-identical. Overrides SHA256:
`c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110`.
All 126 restored dependency hashes, 618 preserved private-source files and 237
library-QA JSON hashes match. All 41 native LXF models, 12,853 source Parts,
242 protected files and all 34 included/excluded source partitions are preserved.

## 7316 / identity:0046

Two physical hoses, not four hoses or one hose:

| Run | Source endpoint Parts | Official connection elements | Explicit LXF joints | Diagnostic body Parts |
|---|---|---|---|---|
| 0 | 464 + 511 | 463/6562→3749 axle pin; 510/6558 long pin | 90 + 95; bay mounts 77 + 85 | 520–536, including core524 |
| 1 | 512 + 513 | 465/6558 long pin; 466/6562→3749 axle pin | 91 + 92; bay mounts 78 + 79 | 537–553, including core541 |

All four unresolved contributors are allocated to two exact inventory slots:
2×78c13 Pearl Light Gray135. Official 7316 printed p50/main16 shows both runs,
from lower front axle pins to upper rear long pins. Source joints identify the
connections; pin axes/polarities and local offsets are recorded and checked.
The inventory has no competing hose variant, and no slot or contributor was
already consumed. Loose 71923 Parts514/515 remain unassigned templates.

Pinned71945 explicitly identifies 78c13, 13L/104mm. Both connector chords are
11.137326L (~89.099mm), leaving 1.862674L above the straight chord.
This proves nominal length allocation and endpoint context, **not** the final
curved arc length or final fit. The retained source core has only an 8L bone path;
it is not a certified complete13L mesh. Joint513/466 retains a ~0.095mm residual.
No curve was fabricated or source transform corrected.

Split result **B: each physical hose spans source groups**. Human assembly1 is
SECONDARY_UNIT on the existing target; its four endpoints remain included.
Human SOURCE_ARTIFACT assemblies9/14 and their inherited bush exclusions remain
excluded. Each `SHARED_INTEGRAL_ALLOCATION` records two included endpoints plus
17 excluded diagnostic contributors, with one canonical quantity. This is an
integral future replacement allocation, not permission to export the proxy
body or to change human ownership. The guard permits only these two enumerated
runs and rejects changed partitions, duplicate runs or body identity promotion.

`PRODUCTION_FLEX_POSE_OPEN_7316_78c13` is OPEN/BLOCKING_LATER: continuous fitted
13L paths, exact seating/connection fit and Pearl Light Gray appearance.
The existence of nominal71945 geometry does not certify an installed replacement.

## Other partial cases

**0108: 7/10 prior contributors + 3/3 newly allocated.** 7697 Parts156–158 form
three 2×2 round-brick courses in the unique digital disc-launcher construction.
Eight Parts156–160/162–164 represent one Black53990. Joints85/86 attach two2780
pins, with parallel axes and one-stud pitch; joints87/88 connect to the bracket.
The proxy height4.48 native units equals the catalog4⅔-brick height. Official
printed p56/main15 substeps3–4 installs this mounting interface; p57 installs it
on the tank. Source161 is a separate loaded lime disc, excluded from launcher
allocation. p61/main18 shows ammunition loaded separately. The slight native
joint85 seating residual remains diagnostic. `PRODUCTION_GEOMETRY_MISSING_53990`
is OPEN/BLOCKING_LATER; no canonical mesh authority or exact fit is claimed.

**0251: 2/4 prior contributors + 2/2 newly allocated.** 7645 White30499 Parts124/131
are the opposed tall slopes introduced at book1 printed p61/main7 around the
Technic tower, with the upper bridge at p62/main8 and liftarms at p65/main11.
Pinned conversion gives3684a; the inventory uniquely has2×White3684b. Four distinct
top studs coincide with the standard underside grid of White3709 bridge119;
its bottom plane is8LDU below its upper face. This verifies installation,
footprint and allocation. Smooth3684b versus source3684a mold, lower seating,
final fit and appearance remain BLOCKING_LATER in the contributor corrections.

## Continuation and remaining technical layers

The entire frozen55-case technical ledger is audited against exact contributor
proof coverage: four identity cases close;51 retain unallocated contributors.
No additional case is held open solely for a final production mesh. Geometry,
fit/pose and appearance are separately BLOCKING_LATER and never authorize export.

Two subsequent ranked partial investigations produced no safe closure:

- 7644/0177: four engine joiners remain proven. Parts409/417 explicitly connect
  the two47973 hinge pins to opposite2780 pins. Missing: the specific official
  instruction-slot correspondence for those two White62462 installations.
- 7692/0195: two7697 pins remain proven. Native7692 pins141/196/217 are explicit
  joints37/39/41 on a Black32018 recipient rigid. Initial official p4/main1 shows
  Gray32556a in a White1×14 Technic brick. Missing: the exact station/allocation
  map that distinguishes these source hinges from the official non-friction
  pin uses. Quantity, gray colour or proximity does not establish that map.

Stop follows the requested two consecutive investigations without safe closure.
Next strongest partial item: the two7644/62462 instruction slots. No user decision
is needed; further instruction/connection evidence is needed.

## Provenance and reproduction

Existing exact hashed official PDFs were reused; no new software or dependency.
7316 PDF source:
https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4130811.pdf
Other official instruction entry points:
https://www.lego.com/en-us/service/building-instructions/7645
https://www.lego.com/en-us/service/building-instructions/7697
https://www.lego.com/en-us/service/building-instructions/7644
https://www.lego.com/en-us/service/building-instructions/7692
Inventories are the previously pinned expanded Rebrickable CSV snapshots.
Asset paths, exact byte hashes, native local measurements, joints and inventory
budgets are in ignored private `Artifacts/T084-Reconciliation/workbench/partial-hose-pass/`:
`7316-allocation-evidence.json`, `partial-installations-evidence.json`,
`continuation-negative-investigations.json`, `closure-audit.json`, `final-integrity.json`.
Caches invalidate on changed native source, answers, inventories, references or
baseline inputs. Reconstruction reads live hash-checked LXF, not screenshots.

Verification commands/results:

- `python3 -m unittest discover -s tools/Validation -p 'test_t084_*.py'`:141 PASS.
- `python3 -m unittest discover -s tools/Validation -p 'test_lego_*.py'`:37 PASS.
- `node tools/Validation/test_t084_review_session.mjs`:PASS.
- `./tools/verify.sh --targeted assets`:6 stages PASS, zero blocking/diagnostic failures.
- `./tools/verify.sh --targeted workflow`:3 stages PASS.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder partial-hose-pass --expected-baseline 133`:PASS.
- `python3 tools/Validation/audit_t084_partial_allocations.py`:PASS.

The initial141-test run failed three historical assumptions: all allocations
must be wholly owned, only14 manifest hoses exist, and0046 must stay unresolved.
They are superseded by the director's explicit integral allocation instruction.
Tests retain the original14 owned runs and frozen unresolved baseline, then add
strict checks for the two exact shared partitions and the open flex gate.
No expected source/library hash or verification criterion was relaxed.
Twelve new regressions reject lost joints, displaced endpoints, duplicate runs,
changed body partitions, gate promotion, pin changes and slope stud/facing changes.
No playable build, manual review or canon change is part of this pass.
