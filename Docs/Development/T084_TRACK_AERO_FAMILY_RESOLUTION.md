# T084 — Track and Aero Tube family evidence (unmerged)

2026-10-01. Correspondence research only; no source rewrite, geometry export,
new human session or production authorization. Branch `codex/m85-t084-hover-scout`.
The frozen starting ledger has 337 production blockers. Three reusable rules
close 12 of them, covering 208 source Parts: one tread case (94 Parts), one
Aero Tube case (52 Parts), ten joiner cases (62 Parts). 325 remain: 255 part
cases and 70 ownership cases; 51 additional contingent cases remain.
117/493 original deferred cases are now resolved. All 34 manifests are rebuilt;
1/34 (1195) has complete reconciliation evidence, with its appearance correction
still pending. 0/34 is production-ready. `production_authorized=false` throughout.

## Family/signature table

| Source representation | Official set / installation evidence | Logical element | Production representation / remaining gate |
| --- | --- | --- | --- |
| 7697: two 47-link orange `3873` loops | Pinned inventory: two orange `53992`; official p52 step12 fits wheels, p53 step13 installs two continuous belts; BrickLink `x1681` aliases 53992/13972, 36 ridges | Two continuous large treads, not 94 logical links | Reversible two-slot allocation, one belt per loop. Official `53992-f1` is the two-wheel form: centres −120/+120 LDU, matching native wheel pitch 240 LDU. Replace discrete links with the actual continuous profile; geometry remains unapproved. |
| 7697: loose `53992` Parts479/480 | Same inventory has only two belts; loose source geometry is an undeformed alternate representation | Possible alternate templates for the same two slots | Remain explicit unassigned alternatives and ownership blockers. Do not count two extra belts, pair them by origin, drop them, or infer SOURCE_ARTIFACT. |
| 7317: six spatial ring groups (316 `4185` Parts) | Official pp68–69 steps1/3 show pump/hangar plus five branching runs; six tubes in pinned inventory; two rigid contacts per run | Six `23221` / BrickLink `x153` tubes | Diagnostic identity/path table retained. Source LEGO material27 maps to solid Dark Gray; inventory40 is Trans-Brown. Colour/appearance and inventory revision gates remain explicit; no blanket production allocation. |
| 7317: nine short 27-Part cuffs plus four long 31-Part cuffs | BrickLink inventory revision note: nine `30585a` and four `30585b` after redesign; official network has 13 joiners (12 connected ends, one remaining port) | Two genuine joiner variants, 2-stud and 3-stud depth | Exact position, relative rotation, material and design signatures match 9+4. Pinned inventory collapses all13 to `30585b`: retain discrepancy; do not treat the physically different depths as interchangeable molds. |
| 7690: five old spatial ring groups (217 Parts) | Book1 p48 end-band preparation; p49 pump→three-port router→three outgoing runs; book2 pp28–29 terminals attach to gantry; four tubes/eight clear joiners in inventory | Four `23221` tubes, Trans-Orange | Groups starting Part265 and Part793 are one run (51 rings), with a single 0.8 LDD axial seam and no joiner at the seam. Four routes use eight distinct ports. Two fan endpoints are not seated correctly: correction remains explicit. |
| 7690: eight clear digital cuffs | Seven exact 31-Part rigid signatures; the eighth matches 30 positions with exactly one omitted internal `32064` brick; official eight clear joiners | Eight `30585b` joiners | Record the exceptional internal omission, never approve source approximation. Canonical clear joiner geometry is available. No new T083 target or scope is invented. |
| 7691: one 52-ring run and two clear 31-Part cuffs | Official p25 step3 fits tube to pump; p26 opposite end attaches to white secondary craft, correct seating illustrated; inventory one orange tube/two clear joiners | One `23221`, two `30585b` | Whole-case reversible allocations. Existing human ownership is inherited. Ten complete clear-Part cases and one whole tube case close; full official corrugation profile, physical length and correct joiner geometry remain required. |

Modern tread mold age alone is not a blocker. The 3873→53992 correspondence is
instead a genuine composite substitution. No accepted 7699 wheel orientation,
closed research record or human choice was reinterpreted. The two separate flex
cases 7313/64230 and 7699/32199 remain unchanged and unresolved.

## Evidence, rules and scope

`Artifacts/T084-Reconciliation/workbench/track-aero-pass/` freezes the baseline
queue, candidates, overrides and prior research. `family-evidence.json` caches
all eleven physical tube runs (twelve old spatial candidates), their complete
native positions/local-Z axes/bone counts, two endpoint registrations, the
7690 seam, both rigid cuff signatures, canonical inventory allocations, and
reference SHA256 values. All 585 source pulley rings remain in research data.
Native Parts have rigid single-bone transforms; no authoritative flexible path
is fabricated from them. Source rings approximate the route; ring spacing or
path length is not canonical identity evidence on its own.

Endpoint registration uses the observed cuff frame and tube axis. It also
records imperfect fan seating rather than silently declaring it correct.
Registration, full rigid design/position/rotation/material signatures,
independent inventory count and official connection topology are jointly
required. Nearby origins or equal spatial patterns alone cannot close a case.

The three rules are `OFFICIAL_TWO_WHEEL_CONTINUOUS_TREAD_PROXY`,
`OFFICIAL_AERO_TUBE_PORT_TO_PORT_RUN`, and `OFFICIAL_AERO_JOINER_RIGID_COMPOSITE`.
Each rule was applied followed by candidate/queue rebuild. Cases close only
when every original member is covered by proven allocations of one logical
identity. Previous research and human answers are preserved. All source records
remain individually included or excluded with a reason; aggregate canonical
quantity is separately recorded per reversible composite. A split target scope
is explicit and cannot become an owned allocation.

Official instruction PDFs and viewed page PNGs are cached in `references/`.
The four downloaded PDFs match the previously pinned official instruction
hashes. 7691 uses the unchanged existing T083 instruction PDF. Official LDraw
23221, its flex sections/end profile, 30585a/b and 53992-f1/sections are pinned;
no fake geometry, placeholder, new renderer or mass GLB export was created.

Primary catalog cross-checks:

- [BrickLink tread x1681](https://www.bricklink.com/v2/catalog/catalogitem.page?P=x1681): logical belt aliases and 36 ridges.
- [BrickLink clear joiner quantities](https://www.bricklink.com/catalogItemIn.asp?P=30585b&in=S): eight in7690, two in7691.
- [BrickLink 7317 redesign note](https://www.bricklink.com/catalogItemInv.asp?S=7317-1&bt=5&sortAsc=A&sortBy=0&viewChk=Y&viewItemType=M&viewType=P): only four of thirteen original short joiners are replaced by longer ones.

## Verification and next family

BLOCKING_NOW, executed PASS:

```sh
python3 tools/Validation/test_t084_family_evidence.py
python3 tools/Validation/test_t084_automated_resolution.py
python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder track-aero-pass --expected-baseline 337
```

Nine family regressions plus thirteen existing research tests pass. The ledger
checks all 41 unchanged LXF files, all 12,853 Parts, exact coverage and ownership
for all 34 candidates, 242 protected source/canon/game files, byte-identical
human overrides/comments, preserved previous research, no new blockers or human
queue, and false authorization. The original 393-case audit is not overwritten.

Files changed: bounded family tool/test, optional research/manifests support,
parameterized ledger baseline, these Development records and private diagnostic
artifacts. Build/export: not produced. Manual playtest: not requested. Canon
impact: NONE. No commit or merge; all prior working-tree changes remain.

Next high-impact family: Rock Raiders `30298` cockpit roll cage, represented
by sixteen `48729` clips plus bars in each of 4940/4950/4970/4980. Diagnostic
`next-family.json` identifies 64 unresolved clip placements and the shared
single-cage inventory. Poses differ and two 4980 clips belong to a separate
source group; do not close them from count alone. The next pass should match
the complete articulated bar/cage structure to official installation steps,
then close its dependent cases together. No director decision is required.

Additional executed checks: `./tools/verify.sh --targeted assets` PASS, run
`20261001T113527Z-targeted-assets`; .NET restore/build, Godot C# host build,
Blender/GLB contract and headless Godot import round trip all pass. The first
sandboxed run failed at restore/system-certificate access; the same existing
checks passed with host access, without changing tests or game code. A macOS
application or production export was not produced.

`python3 tools/Validation/test_t084_review_workbench_ux.py` PASS (12 disposable
fixture regressions, including optional comments, stale-write protection,
reference images and legacy answers). Real answers/comments remain byte-identical.
`PYTHONPYCACHEPREFIX=/private/tmp/t084-family-pycache python3 -m py_compile tools/t084_family_evidence.py tools/t084_resolve_review.py tools/t084_review_workbench.py tools/Validation/audit_t084_blocker_resolution.py`
PASS; cache redirected to the permitted temporary folder. `git diff --check`
PASS. Family evidence regenerates byte-identically; extension/rebuild is
idempotent. Physical appearance/promotion gates are BLOCKING_LATER, retained
separately from the BLOCKING_NOW correspondence/conservation checks.
