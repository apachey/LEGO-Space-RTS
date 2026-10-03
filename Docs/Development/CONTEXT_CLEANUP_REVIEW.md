# Context cleanup — 2026-10-03 review

## Result and scope

Prepared in `codex/context-cleanup`, isolated at `/private/tmp/lego-rts-context-cleanup`,
from T084 candidate `5032b28`; accepted integration base remains `4858c32`.
The source checkout and its uncommitted implementation are preserved. GitHub
freshness could not be verified: the terminal could not resolve `github.com`.
No merge, remote publication, model/config/plugin/dependency change or game build.

| Frequently read file | Before (source checkout) | After |
|---|---|---|
| AGENTS.md | 226 lines / 12,598 bytes | 140 lines / shorter permanent guidance |
| PROJECT_STATE.md | 345 lines / 23,430 bytes | 94 lines / current summary |

T084_CONTEXT_MAP is a short path index. It separates committed anchors from
uncommitted local recovery records and carries no status or approval authority.
Model/effort tuning and third-party tools remain a separate measured experiment.
Reduced document size is not a measured subscription-usage saving.

## Preservation review

| Original instruction area | Retained destination |
|---|---|
| Director authority / repository precedence / single current-status source | AGENTS: Authority and current context |
| All five bootstrap steps / freshness / stale and dirty work protection | AGENTS: Bootstrap once per bounded task |
| Canon read-only / missing sources / conflict stop / documentation ownership | AGENTS: Canon and documentation |
| Godot/C# / SimCore separation / numerics / deterministic execution | AGENTS: Locked foundation and gameplay |
| Authored navigation / faction asymmetry / no unapproved gameplay changes | AGENTS: Locked foundation and gameplay |
| Dependencies / software installation / research boundaries | AGENTS: Boundaries and stop rules |
| Two-attempt stop / new-subsystem stop / architecture review | AGENTS: Boundaries and stop rules |
| Dedicated branch / user merge / preservation / routine authorized work | AGENTS: Git and authorized work |
| Risk profiles / regression coverage / honest checks / root-cause fixes / gates | AGENTS: Verification and routing; existing workflow profile matrix |
| Prepared playtest, export and placeholder requirements | Verbatim in AGENT_WORKFLOW: Human playtest and build handoff; mandatory AGENTS route |
| Headless and crash-safe automation / justified renderer capture | Verbatim in AGENT_WORKFLOW: Non-intrusive Godot automation; mandatory AGENTS route |
| Ukrainian / coherent batches / acceptance boundaries / completion fields | AGENTS: Communication; full original section verbatim in AGENT_WORKFLOW |
| Independent T084 audit / issue tracking after each model | Mandatory AGENTS route; context map; audit remains evidence, not canon |

Exact source PROJECT_STATE snapshot SHA-256:
`7b8d503e1dfdea83d60ed6be5a98fb98a37e4d292b42ffc0d01eeaf9dbd65e18`.
The [historical copy](Archive/PROJECT_STATE_2026-10-03_pre_context_cleanup.md)
retains every original acceptance, proposal, exception, evidence reference and
open finding. Its original relative links resolve from `Docs/Development/`;
the snapshot is not another current-status source. Use the current state and
registry for authorization, not an archived positive diagnostic result.

## Automated verification and regression

Profile: TARGETED workflow. Gates below are BLOCKING_NOW for this change.

- Baseline `./tools/verify.sh --targeted workflow`: FAIL, two stale expectations
  omit existing `m85-t083-target-gate` in design-package/full plans. Evidence:
  `Artifacts/Verification/20261003T164217Z-targeted-workflow-summary.txt`.
- After correction `./tools/verify.sh --targeted workflow`: PASS, static/source
  validation (69 C# files), shell syntax and all five profile-routing tests;
  zero blocking/diagnostic failures. Evidence:
  `Artifacts/Verification/20261003T164908Z-targeted-workflow-summary.txt`.
- Regression coverage retains exact stage sets for every profile, matching
  milestone/M9 dispatch, malformed arguments and deferred Stress60 classification.
  It adds the already scheduled T083 gate to two expectations and asserts its
  BLOCKING_NOW label. `tools/verify.sh` and all acceptance criteria are unchanged.
- `python3 /private/tmp/validate-lego-context-cleanup.py`: PASS, checks exact archive,
  unchanged source diff/status, three verbatim procedure moves, document links,
  committed/local map routes and absence of runtime/canon changes.
- `git diff --check`: PASS, whitespace/diff review.

No runtime, integration, full, export or human playtest is required for this
bounded documentation/harness correction; none is claimed executed.

## Integration limitation

Only this documentation/harness patch is prepared. The source T084 checkout
contains newer uncommitted PROJECT_STATE, issue-log and technical-log revisions,
and private recovery evidence. Integrate the patch while preserving those newer
records; do not replace them with the older branch copies. The compact state
already reflects the saved local 2026-10-03 checkpoint, without copying recovery
code. Do not use this branch to resume recovery when its named local inputs are
absent. The user's final merge remains pending; canon impact NONE.
