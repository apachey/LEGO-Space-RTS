# T084 part identity and digital substitute closure — 2026-10-03

Unmerged work on `codex/m85-t084-hover-scout`, HEAD `5032b28`.
No production authorization or export. Canon impact: NONE.

## Result

The frozen 149-case baseline loses 11 part cases and no ownership cases.
138 remain: 94 part cases + 44 ownership cases; 81 researchable,
57 technical-evidence-blocked, zero confirmed human-only. The 49 contingent
cases remain separate. 306/493 original deferred cases are now resolved.

All 34 candidates retain exact source coverage. Eight have complete
reconciliation evidence: 1195, 1277, 4910, 4920, 7301, 7303, 7691, 7695.
None is production-ready; `production_authorized=false` everywhere.
All 57 human answers and their 18 comments are byte-identical to the baseline.
41 source models / 12,853 Parts and 242 protected files pass conservation.

## Evidence waves

| Family | Bounded rules with new contributors | New contributors | Cases closed |
|---|---:|---:|---:|
| Unique official printed figure heads | 5 | 7 | 5 |
| Unique printed 3298 slope / 3960 dish | 2 | 4 | 2 |
| Historical/modern round pin joiner | 2 | 8 | 1 |
| Fixed engine long friction pins | 1 | 4 | 1 |
| Instruction-separated 4150 panels | 2 | 3 | 2 |
| Total | 12 | 26 | 11 |

Heads use one complete source head and one verified expanded figure-inventory
head per set. The five print identities are 3626bpr0104 (4910), 3626bpr0312
(4920), 3626bpr9956 (4940/4950/4970), 3626bpr0345 (1277), and
3626bpr0322 (7310). Official figure-construction insets independently establish
the head/torso/helmet role. This does not approve exact stud mold or final print.

7313 foot panels are 3298pr0050, Sand Blue 379: p20 step4 and p21 repeated
foot module. 7300 p1 step5 and 7314 p27 tank step6 establish the unique
3960pr9974 Light Gray dish. Catalog print-of relationships and complete
physical-family quantities support identity; digital blanks are not accepted
final decoration.

7691 p48 main23 and p56 secondary-core step12 install four Black 75535
round pin joiners on long pins/curved horns. Source 62462 is an acceptable
logical representation: pinned alternate relationship, 40LDU round body,
radius10LDU, pin-hole connection and matching installation. Slot/groove
surface and fitting remain later gates. 7644 book2 p41 main61 similarly
proves four of six White joiners. Source 409/417 stay explicitly unproved;
the six-slot budget never closes those placements merely through quantity.

The same 7644 engine step proves four Blue 6558 friction pins represented
by non-friction 32556. Together with previous main59/7649 proofs this closes
identity:0103. Functional replacement is recorded separately from mold
equivalence; 7692 contributors to identity:0195 remain open.

7313 identical transparent-green 4150 source discs are split by construction:
107/121 cap paired lower hinge modules (p19 inset5, 2x) and become Light Gray
4150pr0023; 173 caps cockpit cover30536 (p8 main18) and becomes Brown
4150pr0042. Complete 2+1 inventory and preserved attachment context disambiguate
the prints. The raw enrichment's guessed candidate is not authority.

No new composite substitute was approved. Existing composite allocations,
accepted owners and previous contributor proofs remain unchanged. All new
rules preserve source geometry/provenance and explicitly defer actual colour,
decoration orientation, exact surface, pose and fitting to production gates.

## Stop and remainder

All 105 initial part cases have a ten-category research map and impact ranking
in `part-identity-pass/classification-and-ranking.json`. Labels are research
types, not identity approval. Existing 57 technical cases remain on their
separate track; no missing flex/endpoint evidence is guessed.

Two subsequent mixed-installation families provide zero safe complete-case
closure. 3039 has mixed plain/printed allocation, notably 4980's 16 digital
green slopes versus 12 plain + 4 printed Brown slopes. 3069 mixes prints,
colours and true construction substitutes: 7310 has six digital tiles versus
four official tiles, and 7316 has rectangle representations of other elements.
Original contributor records are retained. An additional 7300 unique-tile
check found an already proved contributor and added no new assignment.
Negative findings and full source/inventory tables are cached in
`low-yield-family-diagnostics.json`; they are not human questions or aliases.

Largest residual class is technical geometry/pose/allocation evidence (57),
then unresolved ownership (44). Within the remaining 37 researchable part
cases, the useful next stage is installation-bound allocation of mixed panels
and whole construction substitutes, rather than a global source-ID mapping.
Known 7313/64230, 7699/32199, 7690 seating, 7317 variants and 7316/78c13
conflict remain explicit open. No user action is required now.

## Verification

BLOCKING_NOW commands executed:

```sh
python3 tools/t084_resolve_review.py --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml --official /private/tmp/t084-ldraw-official-2026-08/ldraw
python3 tools/t084_review_workbench.py --rebuild
python3 tools/t084_reduce_review_queue.py
python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder part-identity-pass --expected-baseline 149
python3 -m unittest discover -s tools/Validation -p 'test_t084_*evidence.py'
python3 tools/Validation/test_t084_automated_resolution.py
./tools/verify.sh --targeted assets
```

PASS: conservation/ownership/exclusion audit; 62 evidence tests;
13 resolver tests; six targeted assets stages, run
`20261003T111541Z-targeted-assets`. No visible Godot launch or new game build.
Initial evidence run exposed an obsolete test demanding identity:0103 remain
permanently partial. Corrected with p41 evidence: removing only the new proof
still leaves the original gap; including it closes 0103; 0195 remains partial.
No acceptance criterion or partial-budget protection was weakened.

Regression coverage adds rejection of mixed prints/surplus source copies,
unique heads, bounded joiner contributors, friction distinction, instruction
split of identical discs, immutable human answers and prior proofs.
Instruction diagnostics are DIAGNOSTIC; final appearance/fit/promotion gates
are BLOCKING_LATER. Manual playtest requested: none. Build: not produced.
No commit or merge.

Files: bounded evidence tool and resolver cache imports; identity regression
tests and corrected historical partial-proof test; private family caches,
rankings, instruction renders, queue/candidates/audit; Development state,
issues and decision log. No T083/source/canon/SimCore/gameplay/scale edits.
