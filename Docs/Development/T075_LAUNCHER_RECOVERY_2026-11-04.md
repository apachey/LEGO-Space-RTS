# T075 launcher cache recovery — 2026-11-04

The director's existing launcher failed with NETSDK1004 after the generated
`GodotClient/.godot/mono/temp/obj/project.assets.json` was absent. Reproduced the
same failure with the original launcher (`Artifacts/T075-Launcher-2026-11-04/before.log`).

## Bounded repair

`Builds/macOS/Play T075 AI Match.command` now lets `dotnet build` perform its
standard implicit restore instead of passing `--no-restore`. Only existing pinned
dependencies are restored; project files, SDK pins and package versions are unchanged.

The subsequent runtime check exposed missing imported HUD textures as well.
The launcher therefore runs the existing Godot4.7.1 headless `--import` preflight
before starting the scene. This recreates generated resource caches, retaining
source assets and their bindings. A failed restore/build/import stops launch via
the existing `set -euo pipefail` behavior.

Optional `T075_REVIEW_DIR` isolates automated logs/replays/captures; its default
retains the existing output location. New verification evidence uses
`Artifacts/T075-Launcher-2026-11-04/`, preserving the October review artifacts.
Normal launch, `--smoke`, `--capture`, game controls and restart are retained.

## Verification scope

`BLOCKING_NOW`: reproduce the missing-assets failure, then execute the actual
launcher with that generated assets file absent; verify restore, resource import
and the complete deterministic match. `--targeted workflow` covers source/static
validation, shell syntax and verification routing. No gameplay/simulation changes
require another full NUnit/integration sweep for this launcher-only fix.

The real dependency restore requires normal NuGet access. The sandbox blocked
NuGet vulnerability-data access (NU1900); the same unchanged command succeeded
with normal host network access. No audit warning was disabled or ignored.

For the cold recovery check, the generated assets file from that restore was
moved intact to the task artifacts, then the launcher recreated it. Original
source files and all prior human review evidence were retained.

Cold recovery and warm-cache Metal rendering both PASS: victory6372 / replay
hash`444E2F86CAAAA590`, exit0, no resource/runtime errors. Eight fresh renderer
captures include the restored human HUD, hauling and complete combat sequence;
the human-controls frame was visually inspected. Workflow profile3/3 PASS:
`Artifacts/Verification/20261104T121800Z-targeted-workflow-summary.txt`.

Godot's first import normalized33 existing generated infrastructure `.glb.import`
files by expanding defaults. The original settings were recovered from their
existing project-owned staging template and verified against every pre-task
SHA-256 before writing. All33 originals are restored byte-for-byte; normalized
copies remain in the task artifacts. No source asset, geometry or acceptance
record was regenerated. The final source-baseline comparison is
`Artifacts/T075-Launcher-2026-11-04/preservation.json`.
Godot also generated the ordinary `T075MatchRoot.cs.uid` sidecar. Of2,837 existing
source files checked, only the launcher and PROJECT_STATE differ; all2,835 others
are byte-identical. The new handoff and UID are additions.

Historical full NUnit334/334 and integration19/19 remain the October repair's
results, not newly claimed runs. No new `.app` export, gameplay acceptance,
milestone completion or Git commit/merge is part of this bounded fix.

## Handoff

Double-click the same `Builds/macOS/Play T075 AI Match.command`. It prepares its
own generated caches before opening the prepared match; no manual restore or
editor opening is required. The first cache rebuild can take longer than later
launches. Director gameplay/readability acceptance remains pending.

Existing branch/tree: `codex/m85-t084-hover-scout`, HEAD`7bfc8fb`; existing dirty
work preserved. Read-only remote comparison confirms origin/main`a6187e88…`;
accepted integration base remains`4858c32`. Canon, AI, navigation, gameplay,
accepted art/source/receipt state and package definitions are unchanged.
