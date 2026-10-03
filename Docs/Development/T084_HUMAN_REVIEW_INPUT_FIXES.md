# T084 Workbench input integrity fixes — 2026-10-01

Unmerged follow-up within the director-authorized Workbench UX task on
`codex/m85-t084-hover-scout`, existing checkout. Production modeling stays paused.
No source, game asset, T083, canon, SimCore, scale, dependency or Git integration
change. The previous dirty work is preserved.

## Reproduction and cause

- On a separate localhost:8785 copy, type a comment without clicking an answer,
  click Next, then Back: the former UI returns an empty field. Only an answer
  POST saved text; navigation rebuilt and discarded the textarea.
- Mobile Mining Platform's accepted review page references an existing image in
  `ArtSource/M85/Preproduction/`, which the server's broad T083-only prefix rule
  rejected with 403. Embedded images and external image references were also
  silently omitted by the client; load failures had no useful state.
- The Ukrainian SOURCE_OFFICIAL button said “keep the left part”, but its POST
  carried the right-hand candidate. Rebuild obeyed that supplied identity. The
  current real file has **3 affected comparison groups / 5 case records**:
  48183→4859 (three records), 32123/32123a→32123b, and 60219→30283.
  Do not silently reinterpret or rewrite the director's existing answers.
- Group display previously compared only choice/identity, and group save could
  overwrite different case comments. A stale tab could overwrite newer answers
  or comments because writes had no preconditions.

## Correction and limits

Comments autosave independently of answers, with a visible state. Back/Next,
session changes, jumps and answer buttons await the comment flush. Immediate
browser-local backup supports reload and interrupted requests. Failed saves
hold navigation and keep the text; a conflicting comment needs an explicit
“save my comment” action against the refreshed state. This backup is best-effort
when browser storage is unavailable; it is not a forensic recovery facility.
Text that the former UI discarded without sending is absent from the stored
answer file and cannot be reconstructed from that file.

Preserve the existing v1 override file/schema, choices and production flag.
Add `review_comments` keyed by review kind/id, including comment snapshots for
reusable groups. An unanswered item's comment does not invent an answer. An
existing item's comment edit preserves choice, target, identity, scope and the
answer's recorded_at; note/user_comment are updated compatibly with rebuild.
Untouched group fields preserve each case's different comments. Explicit common
comment edits state their scope in the UI. Group answer consistency also includes
target and set scope. Automatically generated notes never appear as human text.

The local write API now requires expected decision/comment snapshots. It rejects
stale writes with 409 and old loaded clients without preconditions with 428;
the browser must refresh after installation. It also rejects identities outside
the comparison's candidate list. Existing JSON and rebuild consumers remain
compatible; the reconciliation/enrichment/reduction/rebuild code is unchanged.

A new SOURCE_OFFICIAL click records the **original source design identity**,
not the right render's candidate. This does not alter physical geometry or prove
mold/print correctness. Other substitution choices retain their meanings.
New provenance includes the displayed Ukrainian choice and presentation version 2.
The previous ambiguous records remain byte-identical and have a visible warning.
“Перевірити ці відповіді” goes directly to those three comparisons, preserving
the ordinary one-question flow. They remain BLOCKING_NOW for accepting those
old answers until the director reconfirms or changes them.

Serve only additional image paths explicitly named by the existing approved
review HTMLs, including the platform's Preproduction reference. Do not expose a
whole new directory or change image bytes. The client handles existing local,
embedded and external images, with a Ukrainian failure state and retry. T3's
PDF-only reference has an official-instruction link instead of an invented
image. External services can still fail; no media download/cache was added.

## Actual input audit — DIAGNOSTIC

The real starting file has 52 assembly answers, 8 individual part answers and
9 nonempty human comments. All nine and all answers are preserved byte-for-byte
through installation, browser inspection and candidate rebuilding. No unknown
case, invalid unit/scope, exclusion-target contradiction or mismatched recorded
choice/provenance was found. The three SOURCE_OFFICIAL ambiguities above are
real presentation-to-data defects, not director mistakes.

The nine comments describe missing/excess geometry and one source decomposition.
They are evidence, not automatic edits or visual approval. In particular the
excess orange/green tubes, extra minifigure accessories and removed character
arms require finer source membership/appearance review than a whole-group role
button can express. Role answers plus geometry notes are not inherently
contradictory, but those notes remain open before production use. No arbitrary
free-text intent parser or per-Part repair was introduced.

Detailed snapshot/audit: private
`Artifacts/T084-Reconciliation/workbench/ux-review/input-fixes/`:
`before-overrides.json`, `input-audit.json`, `server-tests.txt`, browser screenshots.
Actual rebuild: 34 candidate manifests, 59 applied human/evidence decisions;
full included/excluded source membership without omissions/duplicates, every
`production_authorized=false`. This is not production or appearance acceptance.

## Verification — TARGETED

- BLOCKING_NOW PASS: `python3 tools/Validation/test_t084_review_workbench_ux.py`
  — 12 tests on disposable data. Independent comments with no answer, restart,
  role/time preservation, stale write rejection, group comments, correct left
  identity, old-client/candidate guards, reference bytes, existing validation,
  source coverage, missing geometry and UI installation preservation.
- BLOCKING_NOW PASS: `node tools/Validation/test_t084_review_session.mjs`.
  The previous test assumed the real opening answer would always remain UNSURE;
  director review changed it legitimately. The assertion now compares the real
  saved answer with the actual file and uses an explicit legacy UNSURE fixture.
  Mixed-comment preservation and the left-identity warning are also checked.
- BLOCKING_NOW PASS: `node --check tools/t084_review_ui/review.js`,
  `node --check tools/t084_review_ui/server.mjs`, `git diff --check`.
- BLOCKING_NOW PASS: actual `python3 tools/t084_review_workbench.py --install-ui`
  and `python3 tools/t084_review_workbench.py --rebuild`, plus exact real-file and
  per-source membership assertions in the diagnostic audit.
- BLOCKING_NOW browser PASS on the test copy: original loss reproduced; new text
  survives Next/Back/reload; two tabs trigger a conflict without silently writing;
  explicit retry saves the intended comment; server outage holds navigation,
  reload recovers the draft after restart; left re-confirmation writes 48183 and
  advances with the ambiguity count reduced. Local Preproduction, embedded PNG
  and external MT-201 reference images load. Real answers were never clicked.
- Human visual/wording acceptance remains open. The original unrelated workflow
  gate failure is unchanged; broader game checks were not rerun for this UI task.

Files changed: Workbench presentation/server/session templates, dedicated Python
and Node regressions, these development/status records and private diagnostics.
Build: updated web tool at localhost:8784; no new macOS game export.
Manual review: refresh Workbench, use “Перевірити ці відповіді” for the three old
ambiguous comparisons; optionally verify a comment after Back/Next.
Canon impact NONE. Uncommitted/unmerged; no commit, merge or worktree operation.
