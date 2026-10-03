# T084 context map

Path index only. Start with [PROJECT_STATE](PROJECT_STATE.md) for current status;
this map holds no milestone, counters, approval or next-action authority.
Open only needed records; update moved paths. Prefer newer local revisions
of committed anchors when repository evidence establishes their precedence.

## Committed anchors (paths relative to the repository root)

| Need | Path |
|---|---|
| Canon and precedence | `Docs/Canon/INDEX.md` → task-relevant canon only |
| Verification, playtest, Godot automation, handoff | `Docs/Development/AGENT_WORKFLOW.md` |
| Accepted targets / per-unit authorization | `Docs/Development/M85UnitDesign/registry.json` → package Design Spec / decision |
| Unit design-package structure | `Docs/Development/M85UnitDesign/README.md` |
| T082 source foundation / packet routes | `Docs/Development/M85_SUPER_SCOUT_REFERENCE_INTELLIGENCE.md`; `Docs/Development/M85SuperScout/PACKET_INDEX.md` |
| Asset format / import contract | `Docs/Development/M85_ASSET_PIPELINE.md`; `GodotClient/Scripts/Presentation/M85AssetPipelineContract.cs` |
| Independent technical evidence / issue status | `Docs/Development/T084_CLAUDE_AUDIT.md`; `Docs/Development/T084_ISSUES.md` |
| Hover Scout production / review | `Docs/Development/T084_HOVER_SCOUT_PRODUCTION.md`; `tools/review-t084-hover-scout.sh` |
| Hover Scout generator / regression checks | `tools/blender/generate_t084_hover_scout.py`; `tools/Validation/validate_t084_hover_scout.py`; `tools/Validation/test_t084_hover_scout.py` |
| Review / prepared game presentation | `GodotClient/Scripts/Client/T084HoverScoutReview.cs`; `T084HoverScoutGame.cs`; `T084GameSmoke.cs` (same directory) |
| Prior local recovery paths / preserved findings | `Docs/Development/Archive/PROJECT_STATE_2026-10-03_pre_context_cleanup.md` |

## Local recovery records (not committed at cleanup start)

Resolve these in the preserved `codex/m85-t084-hover-scout` checkout. Do not assume
this documentation branch contains them or their private `Artifacts/` inputs.
If unavailable, retrieve the named record; never infer approval from its filename.

| Need | Path relative to source checkout |
|---|---|
| Source preparation / diagnostic GLB transport | `Docs/Development/T084_DIGITAL_MODEL_PREPARATION.md`; `T084_DIRECT_GLB_RECOVERY.md` (same directory) |
| Source geometry / variants / library QA | `Docs/Development/T084_SOURCE_GEOMETRY_AUDIT.md`; `T084_LDRAW_LIBRARY_QA.md` (same directory) |
| Identity / assemblies / authoritative human answers | `Docs/Development/T084_CANONICAL_RECONCILIATION.md`; `T084_APPLIED_HUMAN_REVIEW.md` (same directory) |
| Latest identity-closure evidence | `Docs/Development/T084_PART_IDENTITY_CLOSURE.md` |
| Saved human-review UI / decisions | `Docs/Development/T084_HUMAN_REVIEW_WORKBENCH.md`; `tools/t084_review_workbench.py` |

Historical snapshots resolve their original relative links from
`Docs/Development/`, not the archive directory. Source files, JSON overrides and
ignored artifacts remain in their original checkout; this map does not copy,
replace or promote them. Check Git status and actual files before using a route.
