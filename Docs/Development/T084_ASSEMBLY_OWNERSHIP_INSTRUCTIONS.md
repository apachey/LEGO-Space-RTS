# T084 — Assembly ownership instruction pass

Unmerged, 2026-10-03. Same checkout/branch `codex/m85-t084-hover-scout`,
HEAD `5032b28`; no commit, merge, branch/worktree change or source editing.
The existing human answers and all prior research remain authoritative.

## Result

19 of the original 63 ownership questions close; 44 remain explicit open.
168 baseline production blockers become 149: 105 part cases and 44 ownership.
Routing remains conservative: 92 researchable, 57 technical evidence blocked,
zero confirmed human-only. Forty-nine contingent cases stay separate.
No new human session or production export. All 34 manifests rebuilt;
1195, 7301, 7303 and 7695 remain reconciliation-complete, zero production-ready.
`production_authorized=false` throughout.

Five constrained ownership rules:

| Source group | Official construction chain | Closed questions |
|---|---|---:|
| 7313 part199, 30407 | p8 main18 hood on cockpit hinge mounts after main17; existing T083 main mech scope | 1 |
| 7315 parts0–1; 7316 parts516–519 | 7315 p12 detachable rover substep7, p13 main9 rover loaded into carrier, p14 main11 carrier joins shuttle; 7316 p20 substeps11–12 rock/plug ammunition, p21 main13 launcher module joins torso | 3 |
| 7316 parts520/521/522/536 and537/538/539/553 | p50 main16 dock hoses; exact previously proved full-core membership links these eight remnants to human-excluded cores9/14 | 8 |
| 7693 pairs84/85 and86/87 | p50 main35 substeps1–3 paired tail/horn hinge module; p51 main36 final saucer | 2 |
| 7693 part83; 7692 parts3/4/295/296 | 7693 p4 capture payload, p16 main16 mounted on accepted secondary rover; 7692 p4 payload and pp64–67 main20/21 mirrored tube carriers on accepted dropship | 5 |

The eight excluded core pieces do **not** change the included docking bay or
four hose endpoints. The original 7316/78c13 split-scope conflict stays open.
Part ownership is not canonical geometry approval. Round plugs inside digital
capture carriers are not automatically equated to official round bricks.

Ownership exposed two previously contingent identity cases (`identity:0091`,
`identity:0484`). One additional constrained correspondence rule proves only
three vehicle-carried source sleds: 7692 parts4/296, 7693 part83 → White58843.
Official inventories contain respectively two and one; the source carrier
context and installation sequence identify their allocation. Older Life-on-Mars
30593 is explicitly a digital substitute, not a modern-mold alias. Its other
copies and staged surplus7692 part0 stay unresolved. Missing official58843
geometry, integral-pin fitting and carried-figure pose remain later gates.

Thus **zero additional pre-existing part blockers disappear solely by ownership
scope**. Two newly exposed dependent questions close by instruction evidence.
The net decrease against the original168 is19, not21. Across the original493
deferred list, 295 are now resolved and198 retained, including49 contingent.

## Remaining ownership and stop evidence

`ownership-instruction-pass/full-ownership-audit.json` retains all63 original
questions, exact member lists, complete proved chains or an explicit missing
link. No distance-based or nearest-component assignment is applied.
The largest unresolved ownership family is staged crystals/cargo, followed by
loose flex references and capture-payload copies. Detachable accessories do not
inherit a vehicle simply because they are nearby. Existing UNSURE decisions
remain unchanged.

Two subsequent family passes produce zero safe additional closure:

- Ten loose hose/flex-reference questions: official installed runs exist,
  but straight source templates lack an established fitted path/allocation.
  Different nominal lengths and already represented fitted runs prevent
  blanket aliases or spending the physical inventory twice.
- Seven rubber-band questions: 7312 p8 main14 and p15 arm8 use three yellow
  square bands, versus four black round source samples; 7644 book1 p54 main21
  uses one band versus two source samples. 7314 p9 main12 identifies the
  gripper band but not its source-template fitting. No copy is guessed away.

Inventory/native diagnostics and instruction locators are cached in
`low-yield-family-research.json`. This meets the requested two-low-yield-family
stop condition. Researchable does not mean a present automatic closure proof;
these cases need further native connection/copy allocation evidence.

## Safety and verification

**BLOCKING_NOW:** human byte preservation, exact source conservation, immutable
previous proofs, exact target membership and false authorization.
**BLOCKING_LATER:** actual official geometry, fit, colour/decor, flex pose,
production promotion. **DIAGNOSTIC:** instruction contact sheets and selected
full-page renders; no renderer/Workbench changes or human visual gate.

Executed:

```sh
python3 tools/t084_ownership_instruction_evidence.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --payload-followup /private/tmp/t084-ldraw-official-2026-08/ldraw
python3 tools/t084_resolve_review.py --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml --official /private/tmp/t084-ldraw-official-2026-08/ldraw
python3 tools/t084_review_workbench.py --rebuild
python3 tools/t084_reduce_review_queue.py
python3 tools/Validation/audit_t084_blocker_resolution.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder ownership-instruction-pass --expected-baseline 168
python3 tools/t084_ownership_instruction_evidence.py --source-root /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --audit
python3 -m unittest discover -s tools/Validation -p 'test_t084_*evidence.py'
python3 -m unittest discover -s tools/Validation -p 'test_t084_ownership_instruction_evidence.py'
python3 tools/Validation/test_t084_automated_resolution.py
./tools/verify.sh --targeted assets
git diff --check
```

Evidence suites: 56 tests PASS; after diagnostic wording correction, six new
instruction-ownership tests and13 automated-resolution tests PASS.
Coverage audit PASS: 41 immutable sources,12,853 unique Parts,34 exact manifests,
242 protected canon/T083/SimCore/game-asset fingerprints, byte-identical57
answers and18 comments. No new blocking IDs and no original research loss.
Targeted assets PASS: all six stages, run
`20261003T100433Z-targeted-assets`, zero blocking/diagnostic failures.
The initial sandbox run stalled before restore output and was explicitly
terminated; it is not counted as PASS. Repeating the same command with access
to existing pinned dependencies completed restore, builds and headless asset
checks successfully. No dependency was added and no visible window opened.

Changed files: bounded ownership evidence tool, two optional cache imports in
existing resolver, regression tests; this report, PROJECT_STATE, issue status
and technical log; private generated evidence/queue/manifests only.
No build/export produced or manual playtest requested. Canon impact **NONE**.
All previous uncommitted changes preserved. Upstream main identity was checked
read-only (`a6187e88632407a882f114e9ebb1e62f4cc83a19`); no branch/ref relocation.
Known flex/endpoint/variant tracks remain unresolved; no new production model.
