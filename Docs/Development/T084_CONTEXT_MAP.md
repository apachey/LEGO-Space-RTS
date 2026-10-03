# T084 context map

Path index only. Start with [PROJECT_STATE](PROJECT_STATE.md) for current status.
This map carries no counters, approval or next-action authority. Open only needed
records; update moved paths. Paths below are relative to the repository root
unless explicitly absolute. A filename does not establish acceptance.

## Committed anchors

| Need | Path |
|---|---|
| Canon and precedence | `Docs/Canon/INDEX.md` |
| Verification, playtest, Godot automation, handoff | `Docs/Development/AGENT_WORKFLOW.md` |
| Accepted targets / package routes | `Docs/Development/M85UnitDesign/registry.json`; `Docs/Development/M85UnitDesign/README.md` |
| Source foundation / packet routes | `Docs/Development/M85_SUPER_SCOUT_REFERENCE_INTELLIGENCE.md`; `Docs/Development/M85SuperScout/PACKET_INDEX.md` |
| Asset format / import contract | `Docs/Development/M85_ASSET_PIPELINE.md`; `GodotClient/Scripts/Presentation/M85AssetPipelineContract.cs` |
| Independent technical evidence / issue status | `Docs/Development/T084_CLAUDE_AUDIT.md`; `Docs/Development/T084_ISSUES.md` |
| Hover Scout production / review | `Docs/Development/T084_HOVER_SCOUT_PRODUCTION.md`; `tools/review-t084-hover-scout.sh` |
| Hover Scout generator / regression checks | `tools/blender/generate_t084_hover_scout.py`; `tools/Validation/validate_t084_hover_scout.py`; `tools/Validation/test_t084_hover_scout.py` |
| Review / prepared game presentation | `GodotClient/Scripts/Client/T084HoverScoutReview.cs`; `GodotClient/Scripts/Client/T084HoverScoutGame.cs`; `GodotClient/Scripts/Client/T084GameSmoke.cs` |
| Preservation / cleanup review | `Docs/Development/T084_CHECKPOINT_INTEGRATION.md`; `Docs/Development/CONTEXT_CLEANUP_REVIEW.md` |
| Exact earlier state | `Docs/Development/Archive/PROJECT_STATE_2026-10-03_pre_context_cleanup.md` |

## Checkpointed recovery records and tools

| Need | Path |
|---|---|
| Source preparation | `Docs/Development/T084_DIGITAL_MODEL_PREPARATION.md`; `tools/lego_prepare.py`; `tools/lego-preparation.schema.json` |
| Diagnostic transport / recovery | `Docs/Development/T084_PIPELINE_RECOVERY.md`; `Docs/Development/T084_DIRECT_GLB_RECOVERY.md`; `tools/t084_direct_glb/README.md` |
| Source geometry / variants / library QA | `Docs/Development/T084_SOURCE_GEOMETRY_AUDIT.md`; `Docs/Development/T084_LDRAW_LIBRARY_QA.md`; `tools/t084_ldraw_library_qa.py`; `tools/t084-ldraw-library-lock.json` |
| Identity / assemblies / enrichment | `Docs/Development/T084_CANONICAL_RECONCILIATION.md`; `Docs/Development/T084_PROXY_ASSEMBLY_ENRICHMENT.md`; `tools/t084_reconcile_source.py`; `tools/t084_enrich_reconciliation.py` |
| Saved human input / input protections | `Docs/Development/T084_APPLIED_HUMAN_REVIEW.md`; `Docs/Development/T084_HUMAN_REVIEW_INPUT_FIXES.md`; `tools/Validation/test_t084_review_workbench_ux.py` |
| Human-review UI / queue / application | `Docs/Development/T084_HUMAN_REVIEW_WORKBENCH.md`; `tools/t084_review_workbench.py`; `tools/t084_review_ui/index.html`; `tools/t084_reduce_review_queue.py`; `tools/t084_resolve_review.py` |
| Family research / rules | `Docs/Development/T084_TRACK_AERO_FAMILY_RESOLUTION.md`; `Docs/Development/T084_COCKPIT_FRAME_RESOLUTION.md`; `Docs/Development/T084_RIBBED_HOSE_RESOLUTION.md` |
| Whole substitutes / Rock Raiders / pins | `Docs/Development/T084_WHOLE_SUBSTITUTION_MAPPING.md`; `Docs/Development/T084_ROCK_RAIDERS_RECONCILIATION.md`; `Docs/Development/T084_PINS_OWNERSHIP_RESOLUTION.md` |
| Ownership / part identity evidence | `Docs/Development/T084_ASSEMBLY_OWNERSHIP_INSTRUCTIONS.md`; `Docs/Development/T084_PART_IDENTITY_CLOSURE.md`; `tools/t084_part_identity_evidence.py` |

## Private local inputs (outside Git)

| Need | Location |
|---|---|
| Director decisions / comments | `Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json` |
| Review snapshot / reduced queue | `Artifacts/T084-Reconciliation/workbench/review-data.json`; `Artifacts/T084-Reconciliation/workbench/queue-reduction.json` |
| Candidate manifests / bounded evidence | `Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json`; `Artifacts/T084-Reconciliation/workbench/automated-resolution/decisions.json` |
| Reconciliation / enrichment / inventories | `Artifacts/T084-Reconciliation/reconciliation.json`; `Artifacts/T084-Reconciliation/enrichment/enrichment.json`; `Artifacts/T084-Reconciliation/source-data/` |
| Source geometry / library audit | `Artifacts/T084-Library-QA/catalog.json`; `Artifacts/T084-Library-QA/converted/`; `Artifacts/T084-Library-QA/library-viewer/output/` |
| Preservation archives / fingerprints | `Artifacts/T084-Checkpoint/2026-10-04-preservation/` |
| Private source library | `/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/` |

Private inputs must be checked in the actual checkout; this map does not copy or
replace them. Historical snapshots resolve their original relative links from
`Docs/Development/`, not the archive directory. Current state and registry remain
the sources of status and permissions.
