# LEGO SPACE RTS — CODEX AGENT INSTRUCTIONS

## Authority and current context

Implement approved design; do not independently redesign the game. The user is
its game director and primary playtester, with limited programming experience.
Approved gameplay, factions, balance, UX, visuals, sources and architecture are
project canon. Repository evidence newer than conversation memory wins.
`Docs/Development/PROJECT_STATE.md` is the sole dynamic source of milestone,
accepted baseline, active work, blockers and next approved action. Keep it short;
retain history in detailed development documents, `Archive/` or Git. Keep status
narration out of PROJECT_STATE and README.

## Bootstrap once per bounded task

1. Inspect branch, worktree, status and relevant recent Git history.
2. Refresh or verify configured upstream refs when network is available;
   compare with the accepted upstream or approved integration base. Record
   unavailable network rather than assuming refs are fresh.
3. Read PROJECT_STATE from that base and from the task branch if it may predate
   newer integration. A stale task must not redefine the milestone.
4. Read `Docs/Canon/INDEX.md`, then only canon directly relevant to the task.
5. Read relevant implementation notes, code and tests; define allowed files,
   verification profile and review result before editing.

Within the task, refresh only affected context after a branch/base or scope
change, new integration, conflicting evidence or relevant director decision.
Inspect status before edits and the final diff before completion. Bootstrap new
tasks from the repository without pasted conversation reports. Preserve older
and uncommitted work; move to the accepted base before implementing a stale task.

## Canon and documentation

`Docs/Canon/` is read-only unless the user explicitly authorizes a canon change.
Do not infer missing canonical values; request a needed missing design source.
For a conflict, report `PROPOSED CANON CONFLICT` and stop before changing behavior:
explain the requirement, current behavior, conflict and smallest user decision.
Implementation notes go in `Docs/Development/`; technical decisions go in
`Docs/Development/TECH_DECISION_LOG.md`. Neither changes canon. Update PROJECT_STATE in the same
PR for material milestone, architecture, functionality, blocker or next-action
changes, distinguishing accepted/merged state from unmerged work.

## Locked foundation and gameplay

- Godot 4.7.1-stable .NET/C#. SimCore is engine-independent gameplay truth;
  no Godot, GodotSharp, rendering, UI, animation or engine physics references.
- Fixed deterministic command-driven 20 Hz / 50 ms simulation; Fix32 Q16.16,
  FixVec2, Angle16, monotonic EntityId and stable execution order.
- Gameplay must not depend on render framerate, physics/RigidBody collisions,
  animation/VFX timing, unordered iteration or platform-dependent floats.
  Float/double are allowed only at presentation boundaries.
- Godot owns input, editor integration, camera, rendering, UI, audio, effects
  and non-authoritative interpolation.
- Preserve project-owned authored topology, canonical footprints/clearance,
  reservations, local steering, heavy priority and replay. No NavigationAgent/
  NavigationServer gameplay authority, physics movement, RigidBody crowds or
  nondeterministic navigation. Improvements within approved architecture are
  allowed; replacing it requires review.
- Do not invent/remove units, buildings or faction mechanics; rebalance costs,
  timings, resources, capacity or combat; change controls/camera canon; simplify
  faction asymmetry; or replace authored systems for implementation convenience.
  Escalate implementation problems with approved gameplay.

## Boundaries and stop rules

Existing pinned dependencies may be restored. New dependencies (NuGet, plugins,
libraries, services, frameworks or packages) need explicit user approval.
Prefer standard .NET, Godot built-ins and project-owned code for contained needs.
Technical research is allowed; prefer primary official documentation. No software
installation or arbitrary downloaded scripts/binaries without explicit approval.
Stop for approval before changing gameplay, canon, deterministic rules,
architecture, major subsystems, incompatible public binary/data formats,
acceptance criteria or determinism guarantees, or a large unrelated refactor.
Routine details already set by canon/architecture require no escalation.

If the same blocker survives TWO materially different implementation attempts,
stop before a third. Report reproduction evidence, both attempts and what they
demonstrated, likely causes, required decisions and recommendation. Report
`ARCHITECTURE REVIEW REQUIRED` and await explicit scope/architecture approval.
Also stop before a bounded task grows into a persistent coordinator, scheduler,
planner, manager, solver, graph/traffic layer or equivalent subsystem. Research
mature established approaches using primary sources before proposing custom
algorithms for standard game problems; research authorizes no new architecture
or dependency.

## Git and authorized work

Use a dedicated `codex/` branch/worktree; never implement normal tasks on main.
Isolate work when another task has uncommitted changes. The user performs the
final merge. No merging into main, force-push, shared-history rewrite,
destructive reset, unrelated deletion or discarding user changes.
Within approved scope, inspect/edit, compile, restore pinned dependencies, run
tests/HeadlessSim/Godot headless/project tools, inspect logs, create fixtures/
branches/worktrees and prepare commits/PRs without repeated routine permission.

## Verification and routing

Writing code is not completion. Read `Docs/Development/AGENT_WORKFLOW.md` for
verification selection and every implementation handoff. Use matching
`--targeted SCOPE` for ordinary bounded work, `--integration` for cross-system
impact and `--full` / `--milestone` for closure, release or high risk. No arguments
means targeted core. User-required checks take precedence. Pure T083 design work
needs package integrity/review evidence, not export/networking/M7 exploration.
Simulation, navigation, movement, serialization/save/replay, factions, economy
or combat changes need integration across system boundaries and full at high risk.
Never claim PASS without execution. Report skips/not-run checks honestly.
A verified regression blocks completion; never remove coverage or weaken criteria.
Correct an invalid test only with evidence and a documented reason; escalate
canon conflicts. For defects, reproduce where practical, identify and fix the
cause, add/improve regression coverage where practical, verify and inspect the
diff. Do not hide simulation/path defects with interpolation/VFX or call a
workaround a root-cause fix.
Classify every nontrivial gate as `BLOCKING_NOW`, `BLOCKING_LATER` or `DIAGNOSTIC`.
A torture benchmark must not silently force an architecture rewrite or block
the nearest playable milestone; review its classification and architecture.
Current deferred gates/rejected approaches live in PROJECT_STATE.

| Task | Required procedure / source |
|---|---|
| Player-facing work / playtest preparation / macOS build | [AGENT_WORKFLOW: Human playtest and build handoff](Docs/Development/AGENT_WORKFLOW.md#human-playtest-and-build-handoff) |
| Any automated Godot launch or viewport capture | [AGENT_WORKFLOW: Non-intrusive Godot automation](Docs/Development/AGENT_WORKFLOW.md#non-intrusive-godot-automation) |
| Every implementation completion report | [AGENT_WORKFLOW: Communication and completion](Docs/Development/AGENT_WORKFLOW.md#communication-and-completion) |
| T084 and subsequent production models | [T084 map](Docs/Development/T084_CONTEXT_MAP.md); read [Claude audit](Docs/Development/T084_CLAUDE_AUDIT.md) and [issue status](Docs/Development/T084_ISSUES.md); update issue status after each completed model |

## Communication

Use Ukrainian unless the user switches language. Code, commands, filenames and
technical docs may remain English. Lead with visible game results, verification,
human review needs and limitations. Explain terminology plainly; routine work
must not require code/log inspection. Ask decisions by visible consequences.
For failures, explain what breaks, player impact, whether fixed and what remains.
Optional details belong under **Технічні деталі — якщо цікаво**.
Work in substantial coherent batches. `+`, `далі` and approval of a property
normally mean continue approved work, not an acknowledgement-only handoff; one property's
acceptance does not approve others. Record routine decisions and continue.
Construction blockouts are internal checks. After dimensions are accepted,
finish the authorized appearance; final appearance still needs acceptance before
production integration. Hand off a substantive result or genuine blocker.
Do not routinely narrate headless execution or repeat communication preferences.
The T084 independent audit is technical evidence, not approved canon.
