# T084 Rock Raiders instruction reconciliation — 2026-10-03 (unmerged)

## Result and boundary

69 of the frozen 252 production-blocking cases close; 59 have current-target
contributors in 4970/4980. Shared cases are counted once, not once per set.
183 remain: 113 part + 70 ownership; 51 contingent cases remain separately.
Prior routing preserved by case ID: 123 researchable, 60 technical-evidence
blocked, zero confirmed human-only. All 57 director answers and 18 comments
are byte-identical. No new human session, production export or geometry approval.

34 candidates rebuilt: exact source coverage PASS, 12,853 source Parts conserved,
41 original source files unchanged, 242 protected files unchanged. Two candidates
(1195, 7695) have complete reconciliation evidence; zero are production-ready.
`production_authorized=false` remains mandatory everywhere.

## Reusable constructions and constrained inventory subfamilies

Four construction rules, nine explicitly evidenced instances:

| Source whole construction | Official element | Instances / installation evidence |
|---|---|---|
| Green floor, rim, raised mounting arms and cage contacts | Dark Gray 30299 cockpit | 4940: p16 steps10–11; 4950: p16 step15; 4970: pp5–7 cockpit substeps/main4; 4980: p5 cockpit substeps/main4. Cage attachment checked separately. |
| Plate halves, end facets, raised rails and four sockets | Dark Gray 30295 chassis | 4970 p2 step1/pp3–4; 4950 p3 step1/p4 step2. |
| Complete battery housing, emitter and switch assembly | Dark Gray 30346c01 laser | 4970 pp27–29, battery/switch and main23. Official LDraw shortcut moved to 71613. |
| Coaxial three-cone/two-ring digital drill | Chrome Silver 72040 | 4970 p33 main25; 4940 p22 main21. |

Every instance pins the actual source hash, complete native member/pose signature,
quantity-one inventory slot, official PDF hash and already accepted target owner.
These are known construction variants, not aliases for individual source designs.
Source remains immutable; actual official geometry, connections and fit must be
validated later. Source top laser cones and external accessories remain outside
laser correspondence, with later pose/scope gates; nothing is dropped.

Six additional printed-part correspondence subfamilies (11 set/colour budgets):
3039pr9956, 3039pr9957, 3068bpr0352, 3069bpr0021, 3069bpr0090,
3298pr0041. Each removes all complete proxy contributors before counting the
remaining physical colour family. One unique catalog alternative and exact full
quantity are required. No budget can consume a composite contributor or reuse
an already spent element. Print appearance/orientation is not approved.
Thus **10 distinct reusable correspondence rules** are represented; nine whole
allocations and 97 contributor-proof records are not 97 separate rules.

Rules extend evidence to 4940/4950 alongside 4970/4980. Normal/source representations
in unrelated sets retain earlier proofs. The already proven Brown 30298 cab-frame
records remain unchanged and are not re-reviewed.

Three waves: 30 closures (222 remaining), 27 additional (195), 12 additional (183).
After each wave candidates/queue and conservation audit were recalculated.

## Additive corrections and history

Two contributor extensions append 4970 chassis corner wedges49/100 and 4980
cockpit skirt303 to their existing inventory slots. They add no second chassis
or cockpit and preserve the original allocation record.
Two explicit locator errata correct earlier contact-sheet page transcription:
4940 cockpit p16 steps10–11, 4950 cockpit p16 step15. Original research context
is retained; candidate metadata uses the full-resolution verified locator.
Identity, contributors and director ownership do not change.

A case may contain contributors for several different official elements. The
new instruction proof assigns canonical identity/colour per source member,
complementing earlier full/partial/whole proofs without replacing any. Closure
requires coverage of every current-target member; off-target research survives.

## Remaining research and stopping point

Nine shared cases still affect 4970/4980: identity:0115,0162,0171,0256,0305,
0309,0370,0394,0493. They include mixed printed slopes, steering/turntable factory
allocation, chain length, head decoration, clip/brick ownership, printed cross
plate and a remaining plain slope colour correction. Neither model is claimed
fully reconciled. Existing flex, Aero Tube seating/variant and 7316/78c13 conflict
remain explicit, separate from this pass.

Two subsequent mixed families were diagnosed without adopting speculative rules:
- 3069 tiles: 7316 four native tiles versus three official panels, 7310 excess
  native Green tiles, 7315/7699 multiple physical prints. Colour alone cannot
  select installation or prove a whole substitute. Six blocking cases remain.
- 32556 pins: pinned 32556→32556a is a without-friction mold/catalog move;
  6558 is with friction. Blue 7644/7649 quantities and Light Bluish Gray
  7692/7697 quantities suggest two distinct subfamilies, not one alias.
  Two cases need installation/connection mapping before a shared rule is accepted.

These two follow-up passes yielded zero closures; stop this bounded pass under
the director's low-yield rule. Researchable means further source work is possible,
not a confirmed automatic solution. Next efficient step: the two pin subfamilies
using official installation pages, then deduplicated ownership/whole-construction
mapping for the remaining 70 ownership cases. No director decision is needed now.

## Files and verification

Implementation: bounded `tools/t084_rock_raiders*_evidence.py` caches; additive
instruction proof replay/validation in `tools/t084_resolve_review.py`;
`tools/Validation/test_t084_rock_raiders_evidence.py` and conservation audit.
No renderer, Workbench UI, new dependency, gameplay, canon, T083, source or game
asset changes. Branch `codex/m85-t084-hover-scout`; no commit or merge.

BLOCKING_NOW executed checks:
- `python3 tools/t084_resolve_review.py --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml --official /private/tmp/t084-ldraw-official-2026-08/ldraw` — cached replay PASS.
- `python3 tools/t084_review_workbench.py --rebuild` — 34 candidates PASS.
- `python3 tools/t084_reduce_review_queue.py` — all research/source cases preserved PASS.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder rock-raiders-pass --expected-baseline 252` — PASS.
- `python3 -m unittest discover -s tools/Validation -p 'test_t084_*evidence.py'` — 43 tests PASS, including seven new instruction/conservation regressions.
- `python3 tools/Validation/test_t084_automated_resolution.py` — 13 tests PASS.
- `./tools/verify.sh --targeted assets` — PASS outside sandbox, run
  `20261003T074826Z-targeted-assets`: static checks, pinned restore, .NET builds,
  fixture contract and headless Godot import at all three LODs. Initial sandbox
  run failed NuGet restore/system-certificate access; successful rerun used
  the same checks without changing their criteria.

Private diagnostic artifacts: `Artifacts/T084-Reconciliation/workbench/rock-raiders-pass/`:
frozen before snapshots, instruction images, family/expanded/finishing evidence,
closure audit, remaining classification and follow-up-family research.
Physical fit/print/appearance and promotion remain BLOCKING_LATER. Diagnostic
comparisons do not replace those gates. .NET builds passed; exported app and
production assets not produced; no manual
playtest requested; canon impact NONE.
