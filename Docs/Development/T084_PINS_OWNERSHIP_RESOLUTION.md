# T084 — Pins + Ownership closure (unmerged, 2026-10-03)

## Result and limits

15/183 production blockers closed: zero complete pin cases, seven ownership
cases and eight additional factory/print cases. Eight pin placements were
proved without forcing the remaining seven placements. Remaining: 168 = 105
part + 63 ownership; 111 researchable, 57 technical-evidence-blocked, zero
confirmed human-only; 51 contingent cases remain separately. Original deferred
closure is 274/493. All 34 candidates retain exact source coverage. Four have
complete reconciliation evidence: 1195 Aero Skiff, 7301 Rover, 7303 Jet Scooter,
7695 Mission Fighter. Zero production-ready; production_authorized=false.

Thirteen constrained reusable rules/subfamilies: two functional pin rules,
three ownership rules, two factory assembly families, one held dynamite print,
four unique round-tile prints and one additional rectangular-tile print.
Correspondence does not certify final geometry, fit, colour, print or pose.

## Functional pin correspondence

| Source / sets | Official identity | Actual instruction context | Outcome |
|---|---|---|---|
| Blue 32556: 7644 Parts 419/421/422/426 | Blue 6558 with friction | Book 2 p38, main59, substeps2–5; beam and angled arms | Four explicit substitutes; later functional geometry correction |
| Blue 32556: 7649 Parts 484/490 | Blue 6558 with friction | Book 2 p32, main13, substep3; bracket and launcher | Two explicit substitutes |
| Gray 32556: 7697 Parts 1/74 | Gray 32556a without friction | pp6/8 substep6, p9 step8; mirrored wing pivots | Two logical mold correspondences |

Pinned LDraw distinguishes 32556b without friction from 6558 with friction.
7644 cylinder-internal pins 380/384/393/397 are not identified by the visible
cylinder assembly instructions (book1 pp73–74 main36/37). 7692 Parts
141/196/217 have mixed attachment contexts; inventory count alone cannot
identify them. Cases identity:0103 and identity:0195 remain open. No blanket
32556-to-6558 mapping and no approval of incorrect source functional geometry.

## Ownership cascade

All 70 baseline ownership cases were audited; seven closed:

- 7644 crystal Parts 0/808 belong inside the cargo receptacle: book1 p65
  main32 substeps1–4 and p66 main33. Inherit accepted assembly4 / MX-81 target.
- 7691 crystal Parts 406/407 belong inside the pinned dome capsules: PDFp5
  main4 substeps1–2, twice. Inherit accepted assembly3 / Alien Mothership.
- 4950 helmet13 and held tile14 inherit the existing included operator scope,
  not a new choice about crew: p2 figure assembly and p23 final held dynamite.
- 7697 floating Orange53992 reference Parts479/480 duplicate the already proved
  two fitted 47-link runs. p52 step12 installs four wheels; p53 step13 installs
  two belts. Exact inventory is already fully allocated. Exclude only these
  two unattached reference copies with explicit reasons; keep all source Parts.

The other 63 remain open. Native local transforms and nearest-part lists are
cached diagnostics, never standalone ownership authority. No accepted human
assembly was reassigned, and no generic nearest-owner rule was introduced.

## Additional reusable constructions and prints

Pinned official factory compositions and exact inventory identify:

- 3829c01 steering stands: 4970 pairs(0,1)/(70,69), p6 cockpit substep4;
  7301 pair(5,4), official leaflet PDFp1 main5; 7644 pair(108,109), book1 pp8–9
  main4–7. Four assemblies; case identity:0162 closes.
- 3403c01 turntables: 4970 pair(144,143), p26 main22 laser turret;
  7316 pair(83,82), p54 torso sub-build main5. Cases identity:0256/0557 close.

Each two-Part representation consumes one factory inventory slot. Source
transforms, provenance and both contributors remain intact; final fit is later.

Unique physical round-tile inventory/print-of relationships prove 4150pr0040
(7316, three Gray tiles), 4150pr0043 (7312 and 7315, one White tile each),
4150pr0031 (7311, one Gray tile), and 4150pr0042 (7303, one Dark Gray tile).
Four deduplicated cases close. The unique 7315 Dark Gray rectangular tile
maps to 3069bpr0090 (one additional case). These are identity-only rules:
**no exact print installation step or orientation is certified**. Source blank,
wrong print or colour is not approved appearance; official patterns/colours
are recorded as required later corrections. Mixed 7313/7314 round-tile prints,
7310/7315/7699 rectangular prints and surplus 7316 tiles remain open.

4950 held tile14 maps to Light Gray 3069bpr0021 Dynamite from p23 and pinned
inventory; its source computer pattern requires correction. This preserves
old 4970 proof and closes the additional current-target contributor.

Final two follow-up diagnoses yielded one rectangular-tile case and zero
7316 stacked-32123 closures. Stop this bounded pass at the requested low-yield
condition. No human question was established. Known flex/Aero Tube/hose conflict
tracks remain open; no guessed geometry, pose or inventory alias was applied.

## Evidence and provenance

Diagnostic folder: `Artifacts/T084-Reconciliation/workbench/pins-ownership-pass/`.
It contains frozen before snapshots, hashed official PDFs/page renders,
`family-evidence.json`, `followup-evidence.json`, `round-print-evidence.json`,
`remaining-tile-evidence.json`, full 70-case ownership audit, final routing,
low-yield diagnostics and `closure-audit.json` (PASS).

All 57 answers and 18 comments remain byte-identical. All older research proof
fields remain preserved. All 41 native models and 12,853 source Parts remain
unchanged; 242 protected files match the baseline. No new human queue.
The resolver reads additive evidence caches and merges ownership resolutions
by assembly ID; underlying reconciliation and production promotion remain gated.

## Executed verification

BLOCKING_NOW, all PASS:

```sh
python3 tools/t084_resolve_review.py --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml --official /private/tmp/t084-ldraw-official-2026-08/ldraw
python3 tools/t084_review_workbench.py --rebuild
python3 tools/t084_reduce_review_queue.py
python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder pins-ownership-pass --expected-baseline 183
python3 -m unittest discover -s tools/Validation -p 'test_t084_*evidence.py'
python3 tools/Validation/test_t084_automated_resolution.py
./tools/verify.sh --targeted assets
```

Evidence suite: 50 tests, including seven new regressions. Automated resolution:
13 tests. New regressions cover friction distinction, partial pin case retention,
accepted owner inheritance, one-slot factory allocations, explicit duplicate
exclusion, mixed/surplus print protection and prohibition on replacing human
answers. One new test initially assumed a partial coverage key always exists;
corrected to treat absent coverage as empty, then all 50 passed.

Asset profile run `20261003T090259Z-targeted-assets`: all six blocking stages
PASS (static validation, restore, solution build, Godot C# Debug host build,
existing T081 Blender contract, headless Godot imported-asset round trip).
No T084 production export or macOS playable build produced. No manual playtest
requested. Final geometry/appearance checks remain BLOCKING_LATER; page renders
and remaining-source diagnostic comparisons are DIAGNOSTIC.

## Files, scope and next step

Tools: two bounded evidence builders, resolver cache integration, seven-test
regression file. Documentation: this report, PROJECT_STATE, issue status and
technical decision log. Generated diagnostic/reconciliation artifacts remain
under the existing T084 artifact folders. All preceding uncommitted work is
preserved. Canon impact NONE. Branch `codex/m85-t084-hover-scout`, existing
worktree `/Users/pavlosidash/Developer/Lego-Space-RTS`; no commit, merge, reset,
stash, clean, branch switch or new worktree.

Next most effective track: whole instruction/sub-build mapping of the 63
remaining ownership cases, then mixed digital representations with constrained
inventory budgets. The 57 missing-evidence cases stay technical research;
production export remains paused. Nothing is required from the director now.
