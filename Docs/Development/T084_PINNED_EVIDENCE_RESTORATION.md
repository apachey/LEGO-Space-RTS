# T084 pinned recovery and installation reconciliation — 2026-10-04

Uncommitted work on `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`;
`b3c4a25` checkpoint and documentation integration remain intact. Accepted
integration base remains `4858c32`. Read-only `git ls-remote` confirms main
`a6187e88632407a882f114e9ebb1e62f4cc83a19`; sandbox DNS failed first,
the permitted read succeeded. No refs, branch, commits or merges changed.
This is evidence reconciliation, not T084 completion or model acceptance.

## Exact input recovery

Found the existing archive at
`/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip`.
SHA-256 is exactly the locked
`d2a695868ed2b3957c45b022a6451908edab22cc043179dd61d18dd382b35e11`.
Extracted its original contents to `/private/tmp/t084-ldraw-official-2026-08/ldraw`;
no different existing file was overwritten. All 126 formerly missing paths
from the preservation inventory match the hashes already recorded in evidence
JSON. Lock and expected hashes are unchanged. No download, new library/software,
dependency installation or source-model modification.

Before research replay, `validate_integrated_preservation.py` passed all original
private/source/archive fingerprints, 66 context-map paths and frozen candidates.
Private `mixed-panel-pass/library-restoration.json` retains the 126 checks;
`restored-before-*` copies additionally freeze the restored starting state.
The original preservation archives and previous proof records are retained.

## Bounded rules and cascade

Baseline exactly reproduced: 138 blockers, 94 part + 44 ownership;
81 researchable / 57 technical / 0 confirmed human-only. All 34 candidates
retain exact source coverage; eight reconciliation-complete, zero production-ready.

| Rule group | Instruction and independent context | Result |
|---|---|---|
| 7314 mixed round panels | p7 main9 and p12 main9 install flame discs on red2450 arm wedges; p22 foot substep6 explicitly repeats two vent panels. Full inventory is two plain Sand Red4150, two Light Gray4150pr0023, two Light Gray4150pr0041. Native support offsets/stud normals distinguish arms from foot shells. | `identity:0232` closes: 69/182 → flame4150pr0041; 123/153 → vent4150pr0023. Plain128/158 remain separate. |
| 7697 rigid ball socket substitute | p44 main3 adds ball brick57909; p45 main6 mounts White32174, main7 cross axle, main8 paired41669 shields. Native ball149 centre coincides with socket131, axle135 is coaxial. Pinned converter aligns60176 and32174 equally; exact one-slot White32174 inventory. | `identity:0544` closes for source131 only. Round/angled socket surfaces differ: functional substitution, not a mold alias. |

Each group was followed by resolver replay, 34-candidate rebuild, queue rebuild
and conservation/ownership/provenance audit. Final: **two closures, 136 blockers**
(92 part + 44 ownership), **79 researchable / 57 technical / 0 human-only**,
49 contingent. 308/493 deferred cases resolved. Still **8/34 reconciliation-complete**
and **0/34 production-ready**. `production_authorized=false` throughout.
All 57 director answers and 18 comments remain byte-identical (override SHA-256
`c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110`).
41 original LXF hashes, 12,853 Parts and 242 protected files remain unchanged.
Earlier contributor proofs and all 44 open ownership records are preserved.

## Subsequent passes and stop

Two further passes yielded zero safe complete-case closure:

1. Whole substitutes: 7645 p69 main15 installs six57702 masks in two three-mask
   rotary heads. The native model has six identical three-member layouts
   (4697 +41677 +92208), checked in local position/rotation. This is a strong
   lead across three cases; canonical57702 shell/axle geometry is absent from
   pinned official and both installed Studio roots. No inventory slot is
   consumed on resemblance alone. 7699 book2 p20 main25/p23 main26 installs
   six wheel ball sockets; native72504 bone/axle-chain attachment frames are
   unverified. The rigid7697 rule cannot propagate to those contributors.
2. Mixed panels: 7315 p4 main10 establishes the forward joystick console;
   p20 main10 installs two printed panels on the paired gear housings. Its
   native tiles47/206 have different roof/control contexts; tile59 is at the
   forward console. Three source tiles and three inventory prints do not
   establish the individual rear-panel allocation. Existing3039 mixed-family
   negative evidence still supplies no new print/donor proof.

Private `continued-negative-diagnostics.json` pins instructions, inventory,
source files, six exact composite signatures and missing geometry paths.
This stop follows the requested two zero-yield passes; it is not a failed
architecture implementation. No new human-only decision is established.
Next efficient step: acquire source-grounded57702 axle/shell geometry, or
verified connector frames for7699 wheel installations, before another cascade.
No newer-library substitution or production export is authorized.

## Executed verification

**BLOCKING_NOW**, final results:

- `python3 -m unittest discover -s tools/Validation -p 'test_t084_*.py'` —
  **PASS, 118 tests**, permitted local-server run; log
  `Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/final-t084-tests-corrected.log`.
- `python3 -m unittest discover -s tools/Validation -p 'test_lego_*.py'` —
  **PASS, 37 tests**.
- `node tools/Validation/test_t084_review_session.mjs` — **PASS**.
- `python3 tools/t084_installation_identity_evidence.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --official /private/tmp/t084-ldraw-official-2026-08/ldraw`
  and same command with `--socket` — **PASS**, four + one bounded assignments.
- `python3 tools/t084_resolve_review.py --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml --official /private/tmp/t084-ldraw-official-2026-08/ldraw`;
  `python3 tools/t084_review_workbench.py --rebuild`;
  `python3 tools/t084_reduce_review_queue.py` — **PASS after each group**.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder mixed-panel-pass --expected-baseline 138`
  — **PASS**, two closed, zero new blockers, exact coverage and immutable inputs.
- `./tools/verify.sh --targeted assets` — **PASS, six stages**, summary
  `Artifacts/Verification/20261003T221311Z-targeted-assets-summary.txt`.
  Selected for bounded research-tool changes; no simulation, runtime, game
  asset, public-format or architecture change calls for integration/full.
- `./tools/verify.sh --targeted workflow` — **PASS, three stages**, summary
  `Artifacts/Verification/20261003T221735Z-targeted-workflow-summary.txt`.
- Exact archive/126 evidence hashes and pre-research preservation audit — **PASS**.
- `git diff --check` — **PASS**.

Final private `mixed-panel-pass/final-integrity.json` checks all126 restored
hashes again, all original private-source/control, library-QA and available
evidence fingerprints, exact57 answers/18 saved comments, old proof inclusion,
34-source coverage, 136-case routing and unchanged branch/HEAD/protected scope.

Earlier failures retained: sandbox suite had one local-socket setup error
(98 tests run); separate permitted UX run passed12. New regression initially
accessed an optional old-record `id` directly and raised KeyError; corrected
to optional lookup without changing assertions. Final118-test suite is green.
PDF rendering initially had fontconfig cache warnings; a temporary writable
fontconfig produced readable inspected pages. No software installed.

Eight new regressions reject moved panels, wrong normals/supports, incomplete
family counts, changed print budgets, displaced ball centres, wrong axle axes,
human-answer collisions and double-spending the one socket inventory slot.
They check preservation of earlier proofs and the plain panel pair.

**DIAGNOSTIC:** instruction rasters and negative family leads.
**BLOCKING_LATER:** print orientation, exact surface, replacement pose/fit,
physical model/LOD/game acceptance. No visible launch or manual playtest;
no exported application/production GLB. Integration/full and Blender model
regeneration not run. Canon/T083/SimCore/gameplay/scale impact: **NONE**.

Changed files: bounded installation tool, resolver's optional evidence import,
eight regression tests, this development record, current state/issue/context
map; private research caches/manifests/queue and restored temporary library.
No new review session, Git commit/merge/reset/clean/stash, or production model.
