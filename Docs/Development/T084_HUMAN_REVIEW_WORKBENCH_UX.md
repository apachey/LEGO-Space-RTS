# T084 Workbench UX revision — 2026-10-01

Unmerged, implemented on `codex/m85-t084-hover-scout` in the existing checkout.
Director UX acceptance remains open. This is a diagnostic review tool, not a
production model or authorization. No commit, merge, stash, reset, checkout,
worktree creation, dependency addition, or source/game-asset edit was performed.

## Scope and baseline

The continuation handoff was read first and its branch/status/one saved UNSURE
override matched the checkout. Accepted integration remains `4858c32` (T083).
Initial sandbox upstream verification failed DNS. A later read-only remote
check and fetch of `main` succeeded: `a6187e8` is an ancestor, 115 commits behind
the task branch. Working files and branch were not moved.

Allowed changes: `tools/t084_review_ui/`, UI installation in
`tools/t084_review_workbench.py`, dedicated UX validation, these development
notes/status, and private Workbench presentation/candidate diagnostic artifacts.
The reconciliation/enrichment/reduction algorithms, existing overrides, original
LXF, packed geometry, T083, canon, SimCore, scale, game assets, and earlier
uncommitted implementation remain preserved.

## Visible behavior

- Ukrainian primary interface, one question at a time. Seven assembly roles
  are described with human labels and retain their existing JSON enum values.
- One large exact assembly view, framed automatically; cyan boundary only with context,
  target alone by default. Whole-set toggle adds only complementary source
  parts as transparent/desaturated context, without duplicating the target.
- MX-81 is the opening regression fixture. Its 642 source Parts remain exact;
  target and complementary context are disjoint and cover the complete source.
- One click saves and advances. Back/Next, saved-choice indication, and question
  progress are available. Navigation returns to the question at the top.
- Short session retains the old five-set focus: 14 individual assembly
  questions plus five reusable comparisons, **19 screens**. This is not a claim
  that the older 20 set/group decisions can be resolved by 20 identical clicks.
  All 52 substantial assemblies remain individually accessible in expanded
  mode, including four unavailable 7699 previews.
- User comment is optional and collapsed. Empty text produces a machine-readable
  button explanation in the existing note field; additive `user_comment` and
  `provenance` fields preserve compatibility with the old rebuild validator.
- Part comparison uses two equally scaled views, four plain answers, and the
  existing grouped propagation. IDs, paths, inventory and reasons are collapsed.
  Identical/missing views disable definite answers. Deferred composite cases
  cannot be decided from a single library-part view: real source-cluster
  visual evidence is still required.
- Read-only HTTP resource routing now resolves primitives and nested
  `parts/parts/s/` requests to their original overlay files. The installed
  LDrawLoader tries several library locations; recovered attempts were falsely
  counted as incomplete geometry. No library bytes or geometry were changed.
  An initial CRLF hypothesis was disproved by byte inspection and regression;
  the unnecessary decoding was removed. The final test asserts exact bytes,
  primitive/subpart recovery, and 404 for a genuinely missing file.
- All data remain diagnostic. Missing 7313/7699 complete geometry and deferred
  technical/cluster evidence are not manufactured by this UI revision.

## Independent Claude UX review — DIAGNOSTIC

The initial installed Claude Code 2.1.283 was unauthenticated; the failed
print-mode request/response remain preserved as historical evidence. After the
director signed in, authentication succeeded and the installed CLI reported
2.1.286. The independent review completed successfully (exit 0, no permission
denials) with only `Read` available/allowed, `--restricted --safe-mode`, strict
empty MCP configuration, plan permissions, no interactive permission prompts,
no Chrome, no slash commands, and no session persistence. No write or command
execution tool was exposed to Claude. Codex saved its output by shell redirection.

Claude inspected all six before/after screenshots plus the five listed UI source
files. Its report explicitly distinguishes static inspection from interaction
and cannot certify newcomer acceptance or data integrity. The original eight
complaints and the redesign were included. Exact request, full JSON response,
readable response, stderr and before/after evidence are under private
`Artifacts/T084-Reconciliation/workbench/ux-review/`:
`claude-request-post-login.md`, `claude-ux-review.json`, `claude-ux-review.md`.
The existing technical audit is separate and unchanged.

### Critical synthesis and bounded corrections

- Accepted A1: narrow-screen answers were below the fold. Reduce the assembly
  canvas to 220px and place the two view controls together. At 390×844, initial
  answer labels are visible without scrolling; the remaining answers still
  require vertical scrolling. Keep the large desktop view.
- Accepted A2: navigation without an answer silently skipped it. The next
  button now says **«Далі — пропустити»** for unanswered questions and explains
  that they remain open. Back/Next do not write answers. Completion also names
  skipped questions explicitly.
- Accepted A3: add an image placeholder, a status announcement and an adjacent
  explanation for unavailable geometry. Definite answers remain disabled and
  receive `aria-disabled`. UNSURE records uncertainty; it does not authorize a
  model. A reviewed-question counter is not certification of a resolved case.
- Accepted A5: remove the 3D bounding box in the default isolated view; it adds
  no selection information there. Show it only with whole-set context. Preserve
  exact target framing and source coverage.
- Partially accepted A4: complementary context opacity changes from .12 to .20,
  still desaturated and subordinate. Shorten its toolbar label. Browser toggle
  succeeds; context remains intentionally faint and the camera frames the target,
  so this is not a claim that every other object is visible in the initial crop.
- Accepted small accessibility/trust fixes: mark a saved choice with a check
  as well as colour, and explain that Back allows correction after saving.
  The optional reference opens its image, not a developer-facing T083 page.
- Investigated B5: the old part screenshot was cropped. At 1280×900 the actual
  document width is 1280px and the answer column ends at x=1252, inside the
  viewport. At 390px, unanswered navigation also has no horizontal overflow.
  A new complete part screenshot preserves this evidence; no speculative grid
  rewrite was needed.
- Retain the director's seven explicit role mappings and one-click behavior.
  Do not infer likely answers from geometry, add a confirmation step, or change
  data meanings based on UX advice. Native keyboard navigation is available,
  but keyboard-only orbit controls and richer visual alternatives remain
  limitations. Additional explanatory lines/shortcut controls are enhancements,
  not automatically added information.

Post-review screenshots: `post-claude-mx81.jpg`, `post-claude-context.jpg`,
`post-claude-parts.jpg`, `post-claude-mobile.jpg`, `post-claude-missing.jpg`.
These corrections are Codex's synthesis, not a second Claude endorsement or
human acceptance. Seven dedicated persistence/coverage regressions and the
session tests were rerun successfully after the functional changes.

## Verification and review — initial redesign

TARGETED profile for the isolated review tool; no game export is applicable.

- `BLOCKING_NOW — PASS`: `python3 tools/Validation/test_t084_review_workbench_ux.py`
  (7 tests). Disposable JSON/server only: empty comments, legacy overrides,
  restart persistence, reusable group save, candidate rebuild with all 34
  manifests and exact source-set membership, false authorization, MX-81
  isolation/context coverage, missing geometry, original validation guards,
  cross-origin rejection, untouched data on UI installation and resource bytes.
- `BLOCKING_NOW — PASS`: `node tools/Validation/test_t084_review_session.mjs`.
  Real baseline short/all/deferred queues, MX-81 opening, preserved old UNSURE,
  reusable mixed answers and Ukrainian button labels.
- `BLOCKING_NOW — PASS`: `node --check` on `server.mjs`, `review.js`, `viewer.js`.
- `BLOCKING_NOW — PASS`: `python3 tools/t084_review_workbench.py --install-ui`
  and `python3 tools/t084_review_workbench.py --rebuild`. Actual candidate
  rebuild: 34 manifests, 3 evidence candidates applied, authorization false.
  The real override file remains byte-identical to the starting copy.
- `BLOCKING_NOW — browser PASS`: all 19 short-session screens loaded, all 24
  viewports ready, no jargon in primary visible text. Tests on a separate
  localhost:8785 data copy verified empty-text assembly and reusable part
  clicks, automatic advance, Back, refresh persistence and session completion.
  MX-81 context toggle, target framing, desktop and 390px layouts were inspected.
  Narrow screens require vertical scrolling; no horizontal overflow occurred.
- `BLOCKING_NOW — human review PENDING`: a newcomer understanding the screen
  in approximately five seconds cannot be certified by code or screenshots.
  Director should open localhost:8784 and judge focus/question/buttons.
- Existing repository workflow gate remains **FAIL**:
  `./tools/verify.sh --targeted workflow` reproduces the already documented two
  `test_verify_profiles.py` expectations missing `m85-t083-target-gate`.
  Static/source validation and shell syntax passed. No harness/test/acceptance
  criterion was changed. Evidence:
  `Artifacts/Verification/20260930T231346Z-targeted-workflow-summary.txt`.
  This does not represent a Workbench UX regression; the existing workflow
  blocker remains recorded in PROJECT_STATE/T084 issues.

## Input-integrity follow-up

The director subsequently reported lost comments and failed comparison images.
The bounded [input fixes and audit](T084_HUMAN_REVIEW_INPUT_FIXES.md) add independent
comment autosave, stale-write protection, exact reference-image routing and a
three-question clarification path for the old left/right save defect. The current
12-test regression result supersedes the initial seven-test count above. Nine
stored geometry comments and human visual acceptance remain open.

## Handoff

Run the existing local server at `http://127.0.0.1:8784/`. The user only rotates
the current part if needed, chooses one Ukrainian answer, and continues.
Comments require no text. The installed UI and screenshots are private artifact
outputs; reproducible presentation/server sources now live in
`tools/t084_review_ui/`. `--install-ui` refreshes those files without rebuilding
queues or overwriting decisions. Existing build/rebuild commands still work.

Build: updated local web tool; no macOS game app produced. Canon impact: NONE.
All work remains uncommitted/unmerged. Production modeling remains paused for
this task; no additional production model was started or changed.
