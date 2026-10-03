# T084 — completed human review and bounded automated evidence pass

Unmerged diagnostic work, 2026-10-01. Production authorization remains false.
No production model, game asset, gameplay rule, canon, T083 target or scale was
changed. The existing dirty checkout on `codex/m85-t084-hover-scout` is preserved;
no commit, merge, reset, stash, clean or worktree operation was performed.

## Director input

All **57 questions** have compatible saved answers: 52 individual assembly
records and five reusable part questions, stored as eight individual case
records. Four assembly answers for 7699 are `UNSURE`; these are valid saved
answers, not missing input. All three former left-button/right-ID errors have
been explicitly corrected by the director. No conflicting grouped answer or
invalid owner/set scope was found. The override file, including **18 comments**,
is byte-identical to the snapshot taken at this task's start.

Definite human choices always win. Independent official evidence complements
four `UNSURE` ownership records without modifying them. Secondary-unit roles
stay distinct in candidate data; this does not introduce runtime units or
gameplay transformations. Free-text source/geometry/configuration observations
are retained for investigation and are not interpreted as implemented gameplay.
No new human questions were prepared.

## What the automatic pass closes

**43 of the original 493 deferred cases** are closed for this reconciliation
stage: 37 source/catalog correspondences, two exact reusable comparisons and
four detached 7648 assembly-ownership questions. This is not a physical
mold/print/pose certificate or permission to export a model.

The correspondence rule requires the selected converter mapping, an official
LDraw root's explicit Rebrickable catalog label or literal identity-frame Alias,
one pinned inventory identity/color, and exact total source quantity across
all placements selecting that identity. Already identified source placements
participate in the total so inventory slots cannot be spent twice. Decorations,
multiple candidates, missing/blocked mappings and quantity differences fail
closed. Historical mapping variants outside this set/color inventory are not
arbitrarily chosen. Alternate or modern-mold relationships alone are insufficient.

Two additional `85861` comparisons inherit the director's `6141` decision only
because their source ID, selected file and entire candidate set match exactly;
no set-scoped exclusion, composite or decoration decision is propagated.

Of the **original 90 technical evidence blockers, 13** are closed by those
rules. After the director's inclusion choices and the newly evidenced 7699
ownership, previously contingent cases become relevant: the current unresolved
technical correspondence queue contains **159 cases**, plus **11** physical
substitute/proxy research cases. This increase is newly exposed relevance,
not lost or rejected human input.

Official 7699 book 1 pp8/14/29 and book 2 cover/pp35/42–43 distinguish the
437-Part drilling chassis, 102-Part docked rear spacecraft, 32-Part nested
mini-bike and separate 52-Part alien craft. The accepted T083 manifest, its
hashed rasters and exact source component markers constrain these decisions.
The craft is explicitly excluded from MT-101; its Parts are retained.

Official 7648 p28 shows the detached rear-wheel members and paired round signs
on the vehicle the director selected. Four existing one-Part assemblies inherit
that owner with their exact inventory identities; neither source transforms
nor the adapted target's final construction is approved by this ownership fix.
These per-source decisions are documented evidence additions, not size/palette
heuristics or arbitrary set-specific geometry exceptions.

## Known geometry blockers

The [LDraw author's wheel discussion](https://forums.ldraw.org/printthread.php?tid=28179)
identifies `2573b` as an orientation replacement. The actual authored file was
retrieved as data. Its primitive transforms match the official old-frame wheel
under +90° Y rotation; edge-only differences are the author's 3-decimal rounding
(at most 0.0005 LDU). BFC flags, primitives and dependency closure are checked.
The converter mistakenly assigns both old and new files the same transform.

For **all six source wheels**, the pinned official old-frame `2573.dat` with
the existing old-frame converter transform aligns its axle with source local Z;
the uncorrected new-frame file is perpendicular. A negative control rejects a
bare alias. A separate corrected raw diagnostic MPD and proof report are saved.
This resolves one orientation/treatment issue, not a complete model: the
original catalog/library-pass snapshot is preserved and no shared library or
production export is promoted.

Two current-target geometry problems stay explicit:

- **7313 `64230`**: two source 8.5L hoses have 170.5-LDU Bone paths, while the
  pinned set inventory requires two `758c03` 12L hoses with tabbed black ends.
  The converter's `73590a` mapping even notes a length problem. Rescaling that
  geometry or presenting the shorter source sweep as the official hose would
  be unsupported. Official instruction pose and the correct hose/end family
  need further work. The separate four 4990 occurrences are nonblocking for
  current source-derived targets.
- **7699 `32199`**: the source supplies a 220-LDU path and the
  [official axle file](https://library.ldraw.org/parts/5632) supplies real segment
  and cap geometry, but curved cross-section roll, cap transitions and flexible
  tips have not been verified together. No approximate or empty replacement
  was emitted.

Neither 7313 nor 7699 has a newly claimed complete packed MPD/GLB. Existing
38-model diagnostic captures and game assets remain untouched.

## Exact remainder and integrity

The remaining **450 original deferred cases** consist of:

| Gate | Cases | Meaning |
|---|---:|---|
| BLOCKING_NOW | 252 | 159 missing technical identities, 11 substitute/proxy research cases, 82 detached-element ownership cases |
| BLOCKING_LATER, before production acceptance | 141 | 84 quantity/color/scope questions, 45 print questions, 12 remaining same-logical-mold questions |
| DIAGNOSTIC / contingent | 57 | No current owned target placement; reconsider only if scope changes |

Thus **393 reconciliation cases remain blocking before production**. The named
geometry problems are separately tracked and overlap this queue (7313 identity)
or can exist on an already inventory-identified Part (7699 axle); do not add
their counts blindly. The 18 human comments are additional source/appearance
follow-ups, not 18 automatically resolved defects or 18 new human questions.
Component proximity and a renderable file alone do not settle the remainder.

All **34 candidate manifests** rebuild with 56 definite individual human
decisions, three prior evidence candidates and 47 new research additions.
Every source Part has exactly one assembly owner. Per-target included/excluded
sets are disjoint and equal the entire source set; all exclusions/pending
entries have an explicit reason. All **41 source files / 12,853 Parts** retain
their original source hashes and records, including sources without a current
manifest. All authorization flags remain false.

## Reproduction and verification

```sh
python3 tools/t084_resolve_review.py \
  --mapping Artifacts/T084-Reconciliation/workbench/automated-resolution/ldd-ldraw-mapping.xml \
  --official /private/tmp/t084-ldraw-official-2026-08/ldraw
python3 tools/t084_reduce_review_queue.py
python3 tools/t084_review_workbench.py --rebuild
python3 tools/Validation/test_t084_automated_resolution.py
python3 tools/Validation/test_t084_review_workbench_ux.py
node tools/Validation/test_t084_review_session.mjs
./tools/verify.sh --targeted assets
```

PASS: six new research/integrity tests; twelve existing persistence/input/coverage
tests; the unchanged frozen 19/57-question session contract; exact wheel-frame
research with six axle alignments and a negative control. The socket tests
require the ordinary local environment; the sandbox run was denied before any
test executed, then the ordinary-environment run passed. PASS: targeted assets
profile, zero blocking/diagnostic failures, including headless fixture round trip
at 24/44/72. Evidence is
`Artifacts/Verification/20261001T075730Z-targeted-assets-summary.txt`.
No macOS app or production model export was produced; no new manual playtest
is requested. The unrelated workflow-profile failure is not changed by this task.

Private diagnostic evidence is in
`Artifacts/T084-Reconciliation/workbench/automated-resolution/`: frozen input
snapshots, `human-audit.json`, `decisions.json`, `integrity-audit.json`,
`remaining-diagnostics.json`, downloaded official PDFs, wheel proof/corrected raw
MPD and catalog/mapping fingerprints. Every source case remains available in
machine data; technical questions are not reintroduced into the normal review
session. Stale inputs/references stop a rebuild rather than overwriting input.

Files changed: bounded research tool and rebuild/reduction hooks; research tests
and frozen-session test fixtures; this record, issue status, project state and
technical decision log. Existing pipeline conversion/enrichment logic is preserved.
Git upstream was inspected read-only: main `a6187e8` is 115 commits behind this
checkout, not a newer T083 integration; `4858c32` remains the accepted base.
Canon impact: NONE. Next work is targeted technical research and faithful
source/geometry correction, with production export still paused.
