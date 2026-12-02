# T084 context map

Path index only. Start with [PROJECT_STATE](PROJECT_STATE.md) for current status.
This map carries no counters, approval or next-action authority. Open only needed
records; update moved paths. Paths below are relative to the repository root
unless explicitly absolute. A filename does not establish acceptance.

## Committed anchors

| Need | Path |
|---|---|
| Consolidated current T084 handoff / accepted hashes / parked remainder | `Docs/Development/T084_FINAL_HANDOFF.md` |
| Prepared next-milestone presentation scope; no implementation | `Docs/Development/T087_PRESENTATION_HANDOFF.md` |
| Exact pre-finalization status history | `Docs/Development/Archive/PROJECT_STATE_2026-10-07_pre_T084_status_finalization.md` |
| Canon and precedence | `Docs/Canon/INDEX.md` |
| Verification, playtest, Godot automation, handoff | `Docs/Development/AGENT_WORKFLOW.md` |
| Accepted targets / package routes | `Docs/Development/M85UnitDesign/registry.json`; `Docs/Development/M85UnitDesign/README.md` |
| Source foundation / packet routes | `Docs/Development/M85_SUPER_SCOUT_REFERENCE_INTELLIGENCE.md`; `Docs/Development/M85SuperScout/PACKET_INDEX.md` |
| Asset format / import contract | `Docs/Development/M85_ASSET_PIPELINE.md`; `GodotClient/Scripts/Presentation/M85AssetPipelineContract.cs` |
| Independent technical evidence / issue status | `Docs/Development/T084_CLAUDE_AUDIT.md`; `Docs/Development/T084_ISSUES.md` |
| Current4910 rendering root cause / limb isolation | `Docs/Development/T084_HOVER_SCOUT_RENDER_ROOT_CAUSE.md`; `tools/t084_production_pilot/bake_surface.mjs`; `tools/blender/diagnose_t084_minifigure.py`; `GodotClient/Scripts/Client/T084LimbDiagnostic.cs`; `tools/Validation/test_t084_surface_bake.mjs` |
| Current4910 geometry pilot / strict evidence audit | `Docs/Development/T084_HOVER_SCOUT_GEOMETRY_PILOT.md`; `tools/t084_production_pilot/prepare_4910.py`; `tools/t084_production_pilot/geometry.mjs`; `tools/t084_production_pilot/finalize_4910.py`; `tools/blender/generate_t084_hover_scout_pilot.py`; `tools/Validation/validate_t084_production_pilot.py`; `tools/Validation/test_t084_production_pilot.py` |
| Hover Scout earlier production / review | `Docs/Development/T084_HOVER_SCOUT_PRODUCTION.md`; `tools/review-t084-hover-scout.sh` |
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
| Exact library restoration / installation allocation | `Docs/Development/T084_PINNED_EVIDENCE_RESTORATION.md`; `tools/t084_installation_identity_evidence.py`; `tools/Validation/test_t084_installation_identity_evidence.py` |
| Partial hose / installed subset allocations | `Docs/Development/T084_PARTIAL_ALLOCATION_PASS.md`; `tools/t084_partial_hose_evidence.py`; `tools/t084_partial_installation_evidence.py`; `tools/Validation/audit_t084_partial_allocations.py`; `tools/Validation/test_t084_partial_allocation_evidence.py` |
| Joiner slots / Commander limbs /7699 sockets | `Docs/Development/T084_JOINER_ALLOCATION_PASS.md`; `tools/t084_joiner_slot_evidence.py`; `tools/t084_commander_arm_evidence.py`; `tools/t084_socket_family_evidence.py`; `tools/Validation/audit_t084_joiner_allocations.py`; `tools/Validation/test_t084_joiner_slot_evidence.py`; `tools/Validation/test_t084_joiner_continuation_evidence.py` |
| Exact7692 pin stations / allocation backlog | `Docs/Development/T084_PIN_STATION_ALLOCATION_PASS.md`; `tools/t084_pin_station_evidence.py`; `tools/Validation/audit_t084_pin_stations.py`; `tools/Validation/test_t084_pin_station_evidence.py` |
| Full remaining case audit / factory boundaries | `Docs/Development/T084_FULL_REMAINING_RECONCILIATION_PASS.md`; `Docs/Development/T084_REMAINING_CASE_MAP.md`; `tools/t084_grabber_pair_evidence.py`; `tools/t084_remaining_identity_evidence.py`; `tools/t084_installed_alternate_evidence.py`; `tools/t084_grabber_band_evidence.py`; `tools/t084_surplus_template_evidence.py`; `tools/Validation/audit_t084_remaining_pass.py`; `tools/Validation/test_t084_remaining_closure_evidence.py` |
| Visor correspondence / separate production gates | `Docs/Development/T084_57702_CORRESPONDENCE.md`; `tools/t084_visor_correspondence_evidence.py`; `tools/Validation/audit_t084_correspondence_gates.py`; `tools/Validation/test_t084_visor_correspondence_evidence.py` |
| Scoped7694 decoration correction / saved director PROBLEM | `Docs/Development/T084_7694_DECORATION_CORRECTIONS.md`; `Artifacts/T084-7694-Decoration-Correction/`; `tools/t084_production_7694/decoration_frames.py`; `tools/Validation/audit_t084_7694_decorations.py`; `tools/Validation/test_t084_7694_decorations.py` |
| Current7694 acceptance / focused61680 connector recovery | `Docs/Development/T084_61680_FOCUSED_INVESTIGATION.md`; `Artifacts/T084-61680-Focused-Pass-2026-10-06/`; `tools/t084_acceptance_integrity.py`; `tools/t084_61680_recovery.py`; `tools/t084_61680_evidence.py` |
| Current additive 7693 physical hinge registration / two-case cascade | `Docs/Development/T084_7693_HINGE_REGISTRATION.md`; `Artifacts/T084-7693-Hinge-Registration-2026-10-06/`; `tools/t084_7693_hinge_evidence.py`; `tools/Validation/audit_t084_7693_hinge.py`; `tools/Validation/test_t084_7693_hinge.py` |
| Final thirteen-case technical/flex physical witnesses / current additive cascade | `Docs/Development/T084_FINAL_TECHNICAL_FLEX_PASS.md`; `Artifacts/T084-Final-Technical-Flex-2026-10-06/`; `tools/t084_final_technical_flex.py`; `tools/Validation/audit_t084_final_technical_flex.py`; `tools/Validation/test_t084_final_technical_flex.py` |
| Narrow7648 canonical57702 recovery / quarantined CAD candidates | `Docs/Development/T084_7648_57702_RECOVERY.md`; `Artifacts/T084-57702-Recovery-2026-10-06/result.json`; `Artifacts/T084-57702-Recovery-2026-10-06/protected-final.json` |

## Scoped accepted pilot and incomplete ready-manifest batch

See [batch production record](T084_READY_BATCH_PRODUCTION.md) and the scoped
authorization receipt in `Content/Presentation/t084-production-geometry-authorization.json`.
`tools/t084_production_batch/` stages/builds only the remaining13 keys;
`Artifacts/T084-Production-Batch/` contains isolated failures and provenance.
No diagnostic component GLB is a completed production unit.

## Private local inputs (outside Git)

| Need | Location |
|---|---|
| Director decisions / comments | `Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json` |
| Review snapshot / reduced queue | `Artifacts/T084-Reconciliation/workbench/review-data.json`; `Artifacts/T084-Reconciliation/workbench/queue-reduction.json` |
| Candidate manifests / bounded evidence | `Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json`; `Artifacts/T084-Reconciliation/workbench/automated-resolution/decisions.json` |
| Reconciliation / enrichment / inventories | `Artifacts/T084-Reconciliation/reconciliation.json`; `Artifacts/T084-Reconciliation/enrichment/enrichment.json`; `Artifacts/T084-Reconciliation/source-data/` |
| Source geometry / library audit | `Artifacts/T084-Library-QA/catalog.json`; `Artifacts/T084-Library-QA/converted/`; `Artifacts/T084-Library-QA/library-viewer/output/` |
| Preservation archives / fingerprints | `Artifacts/T084-Checkpoint/2026-10-04-preservation/` |
| Full122-case baseline / station map / public asset provenance | `Artifacts/T084-Reconciliation/workbench/remaining-closure-pass/`; `full-case-map.json`; `4980-station-map.json`; `remaining-pass-audit.json`; `external-evidence.json` |
| Final100-case dependency graph / concrete terminal routing / staged readiness | `Docs/Development/T084_FINAL_DEPENDENCY_CLUSTERS.md`; `tools/t084_dependency_cluster_pass.py`; `tools/t084_dependency_cluster_evidence.py`; `tools/Validation/audit_t084_dependency_clusters.py`; `Artifacts/T084-Reconciliation/workbench/dependency-cluster-pass/` |
| Private source library | `/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/` |

Private inputs must be checked in the actual checkout; this map does not copy or
replace them. Historical snapshots resolve their original relative links from
`Docs/Development/`, not the archive directory. Current state and registry remain
the sources of status and permissions.

## Final authorized batch acceptance records

The consolidated current record is `Docs/Development/T084_FINAL_HANDOFF.md`;
the entries below retain their original batch/pass scope and history.
Documentation-only finalization checks and unchanged accepted-hash baseline:
`Artifacts/T084-Status-Finalization-2026-10-07/`.

- Historical bounded19-case technical/flex overlay,90 blockers and15 ready candidates:
  `Docs/Development/T084_TECHNICAL_FLEX_PASS.md`;
  `tools/t084_technical_flex_pass.py`; `tools/t084_connection_frames.py`;
  `tools/Validation/audit_t084_technical_flex_pass.py`;
  `Artifacts/T084-Technical-Flex-Pass-2026-10-06/manifest-readiness.json`.
  The original frozen reconciliation/34-manifest snapshot is preserved;
  its current additive successor is that folder's `reconciliation-snapshot/`.
  The subsequent focused7693 hinge task appends its own isolated
  `Artifacts/T084-7693-Hinge-Registration-2026-10-06/reconciliation-snapshot/`;
  The final thirteen-case physical audit appends
  `Artifacts/T084-Final-Technical-Flex-2026-10-06/reconciliation-snapshot/`;
  use this final successor for current reconciliation, preserving both older overlays.
  Its historical no-production-authorization result is superseded only for7694
  by the director's separate2026-10-06 scoped production task.

- Accepted7694 production evidence / historical one-model review procedure:
  `Docs/Development/T084_7694_PRODUCTION.md`;
  `Artifacts/T084-Production-7694/authorization.json`, `production-assembly.json`,
  `geometry-qa.json`, `verification.json`, `protected-start.json`;
  `tools/t084_production_7694/`; `tools/blender/generate_t084_7694.py`;
  `tools/Validation/validate_t084_7694.py`; `tools/Validation/test_t084_7694.py`;
  `tools/Validation/audit_t084_7694.py`;
  `GodotClient/Assets/T084Batch/review-7694.json`;
  `Builds/macOS/Review T084 7694.command`.
  The old accepted batch ledger, receipts, GLBs and general authorization guard
  stay unchanged. Only the new ledger is selected with `--t084-7694-review`.

- Original accepted12/pilot4910 hashes and isolated7648 dependency:
  `Docs/Development/T084_PRODUCTION_BATCH_HANDOFF.md`;
  `Content/Presentation/t084-production-batch-acceptance.json`.
- Read-only final checks/logs:
  `Artifacts/T084-Production-Batch/acceptance-final/`.
- Original12-batch director receipt snapshot:
  `Artifacts/T084-Production-Batch/director-review-final-41c173232650.json`. Earlier snapshots remain historical evidence.
