# T084 intermediate checkpoint and context integration — 2026-10-04

## Scope and review

This is preservation of unfinished T084 work, not T084 completion, model
acceptance, production promotion, or authorization to resume modeling/export.
Working checkout: `/Users/pavlosidash/Developer/Lego-Space-RTS`, branch
`codex/m85-t084-hover-scout`, initial HEAD `5032b28cef9dd65fa8e19526b899e10c84807cd2`.
Accepted integration base remains `4858c32` (ancestor, branch initially ahead one).
Read-only upstream verification succeeded: origin main was
`a6187e88632407a882f114e9ebb1e62f4cc83a19`; no remote context-cleanup branch was
advertised. Local cleanup commit is `1e4827bb549e1f4ddb37409352d4044e0f48cbf6`.
No upstream update or merge is inferred from that observation.

Checkpoint inventory: 146 explicitly selected existing files, plus this record:
T084 recovery/reconciliation/review tools, Blender diagnostic scripts, schema,
geometry/variant/library pins, viewer sources, regression checks, 28 development
records, and the eight modified tracked files. The two client changes add launch
and input diagnostics; build-mac recreates correct Godot argument launchers.
No simulation, canon, T083 package, game asset, scale or gameplay change.
Staged diff review found and removed one trailing space in import_4910_split.py;
the original byte content remains in the recovery archive.
Three untracked Python cache files were excluded and left in place. No blind
add, reset, stash, clean, file deletion, dependency installation or production
export. No fresh research or modeling in this task. Mixed-panel research was
interrupted before any new rule/closure; its private diagnostic inputs remain.

## Recovery and private inputs

Backup directory (ignored, not committed):
`Artifacts/T084-Checkpoint/2026-10-04-preservation/`.
`repository-before.tar.gz` contains the complete tracked documentation/instructions
and selected tracked/untracked work (591 files), with original path/hash inventory.
Binary working/index patches, initial status/HEAD/worktrees and explicit inclusion/
exclusion lists are saved separately. `reconciliation-before.tar.gz` preserves the
entire reconciliation tree, including overrides, cached instruction evidence and
unfinished diagnostics. `available-evidence-before.tar.gz` preserves all 852
currently available referenced evidence files. Recovery archives do not overwrite
or replace live sources; restore only deliberately selected paths if needed.

Hash inventories cover 186 reconciliation JSON files, 237 library-QA JSON files,
852 available evidence files and 618 private source-library files. Private sources
remain at `/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models`; diagnostic
Artifacts and builds remain in place and are not automatically added to Git.
The pinned official library formerly under
`/private/tmp/t084-ldraw-official-2026-08/ldraw` is absent: 126 referenced files
cannot currently be reverified. Their recorded hashes remain in decisions.json.
No replacement evidence, inferred geometry or weakened test is supplied.

The saved state is 138 blockers (94 part / 44 ownership), 81 researchable / 57
technical / zero confirmed human-only; eight of 34 reconciliation-complete,
zero production-ready. These are preserved results, not new research conclusions.
All 57 director answers and 18 comments are retained byte-for-byte; eight stored
part records represent five grouped questions. production_authorized remains false.

## Checkpoint verification

BLOCKING_NOW for preservation: recovery archive hashes, live input hashes,
frozen manifest exact coverage/authorization and diff whitespace.
Evidence-dependent research tests are DIAGNOSTIC for this preservation task;
their failures prevent claiming the research environment fully reproducible.
Final geometry/appearance/production promotion remains BLOCKING_LATER.

- PASS: `python3 -m unittest discover -s tools/Validation -p 'test_lego_*.py'`
  (37 tests).
- FAIL: `python3 -m unittest discover -s tools/Validation -p 'test_t084_*.py'`
  (77 tests run, 29 errors: 28 missing pinned-library errors and one sandbox
  local-socket setup error). No assertion failure hidden or test disabled.
- PASS after permitted local-server execution:
  `python3 tools/Validation/test_t084_review_workbench_ux.py` (12 tests).
  Covers comment persistence/conflicts, optional notes, MX-81 isolation, reference
  access and candidate rebuild in disposable test data; live JSON unchanged.
- PASS: `node tools/Validation/test_t084_review_session.mjs`.
- PASS: `./tools/verify.sh --targeted assets`, all six stages, including solution
  and Godot builds plus headless T081 round trip. Summary:
  `Artifacts/Verification/20261003T214032Z-targeted-assets-summary.txt`.
  The earlier sandbox attempt stalled in restore and was terminated; only the
  completed permitted run is claimed PASS. No new exported build produced.
- FAIL before cleanup: `./tools/verify.sh --targeted workflow`, two stale
  profile expectations omit the existing T083 gate. Summary:
  `Artifacts/Verification/20261003T213841Z-targeted-workflow-summary.txt`.
- PASS: selected Python AST/JSON parsing, recovery archive matching all 591
  original file hashes, all 34 frozen manifests with exact source coverage and
  authorization=false, all 186 live reconciliation JSON unchanged, `git diff --check`.

Full/integration, Blender regeneration, visible playtest and production export
were not run or requested for preservation. Existing historical checks remain
historical; missing evidence prevents a fully green T084 evidence suite.

## Documentation integration

Intermediate checkpoint: `b3c4a25df682b929f01fc5059eb100237fe199f0`.
Cleanup source: `1e4827bb549e1f4ddb37409352d4044e0f48cbf6`.
Its nine-file patch is integrated by content into the working branch, separately
from the checkpoint: shorter AGENTS and current state, mandatory workflow routes,
exact historical archive, cleanup review, path map, issue/log additions and the
existing-gate harness correction. Newer issue rows and all technical-log entries
are retained; only the obsolete workflow issue status is marked resolved.
The map now uses full paths to checkpointed tools/records and distinct private
input locations. No runtime/routing/acceptance criterion changes occur here.

The original state exactly matches the cleanup archive SHA-256
`7b8d503e1dfdea83d60ed6be5a98fb98a37e4d292b42ffc0d01eeaf9dbd65e18`;
no additional duplicate historical snapshot is necessary. Director override
SHA-256 remains
`c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110`.
The three moved procedures remain verbatim and have mandatory AGENTS routes.
The old /private/tmp validator and its prior-checkout hashes are historical
only, not integration verification.

- PASS: `./tools/verify.sh --targeted workflow`, three stages including all
  five exact profile-routing tests, zero failures. Summary:
  `Artifacts/Verification/20261003T214442Z-targeted-workflow-summary.txt`.
- PASS: `python3 Artifacts/T084-Checkpoint/validate_integrated_preservation.py`:
  exact archive; mandatory verbatim procedures; newer issue/log/recovery records;
  private/source/override/evidence fingerprints; 66 map paths and owned-document
  links/anchors; frozen candidate exact coverage/authorization; unchanged runtime,
  canon, T083 and verify.sh; harness exactly matches the authorized cleanup patch.
- PASS: `git diff --check` and staged whitespace review.

The workflow mismatch is fixed; missing pinned-library evidence still prevents
claiming the entire T084 suite green. No exported build or human playtest requested.
Next T084 action in a separate task: restore exact pinned research inputs, then
continue installation-bound mixed panels/whole substitutes; broad ownership
research remains deprioritized. Production modeling and mass export stay paused.

Canon impact: NONE. Main merge, T084 closure and production gates remain pending.
