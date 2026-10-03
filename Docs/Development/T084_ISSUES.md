# T084 independent audit — living issue status

Technical follow-up to [the full independent Claude report](T084_CLAUDE_AUDIT.md).
The report is preserved unchanged as evidence; its recommendations are not canon
or automatic authorization. Consult both files for every subsequent T084 model;
update this table after each completed model. No additional unit is authorized
by this first-model implementation.

Last model: Hover Scout candidate, 2026-09-27; **not director-accepted**.

The unmerged [proxy/assembly evidence pass](T084_PROXY_ASSEMBLY_ENRICHMENT.md)
keeps all 41 source models diagnostic: 105 factory lever/hinge assemblies are
inventory-supported, while 12 tube chains and 21 mixed-design spatial leads
remain unapproved. Only 4910 and 4920 of the 21 multi-build boundaries have
full instruction/T083-supported resolution; the two major craft in 7646 and
7647 are separated with smaller elements pending. No new production model is
completed.

| Finding | Status | Gate / evidence / next owner |
|---|---|---|
| 7647/7317 digital source geometry | **BLOCKING_NOW — corrected catalogues await director review** | Director accepted matched 7317 camera, control-module structure and five Bone hose trajectories for grouping; this is not full geometry approval. [Corrected catalogues](T084_CORRECTED_CATALOGS.md) use paired Studio MPD where available and explicitly flag source-to-LDraw uncertainties. `part:903` is an identity-geometry 305→2335 alias with unresolved local pose; 4150→14769p06 is a real underside shape change; nine control Part have no Studio mapping row. Ten further 7317 Part outside the paired module have provisional local placements. 7647 has 23 flagged Part across full MPD/LXF audit. Five tube modules are one connected structure candidate; separate transport, rider, figures and sleds are shown. Neither set's semantic group map is director-accepted or production-ready. |
| LXF batch to diagnostic 3D preview | **DIAGNOSTIC_PATH_RESOLVED — production geometry still blocked** | The existing Lxf2ldr JS runs under Node with exact source-ref provenance; official Three.js LDrawLoader works when Studio Official and UnOfficial files are exposed under a read-only overlay. 4910 trusted MPD loads 48/48 parts and splits 29+19; 7310 loads 39/39 and has two annotated views. Replayed MPD hashes match the prior conversion. 4910 has real `3815/3815b` and `2447/2447b` surface differences, a `3069bpc1` print orientation mismatch and world-transform outliers. 7310 `3942→3942b` is not source-verified; source print 55072 is absent from selected `3626c.dat`; 29 Studio-table ambiguities remain. Blender 4.4 and isolated official 4.5.14 both crash in Metal before Python on this host. Production still requires verified variants/transforms and approved group mapping. [Recovery journal](T084_PIPELINE_RECOVERY.md), `Artifacts/T084-Pipeline-Recovery/` and the private control library hold evidence. |
| Direct 4910 Stud.io MPD → GLB | **TECHNICAL_CONTROL_PASS — structural REVIEW CLOSED** | Three.js 0.186.1 exported 29/19 part GLBs; isolated Godot 4.7.1 imported and rendered both. Clean replay is byte-identical. `3069bpc1` and `3039pc6` split their internal meshes, but all oriented world triangles keyed by material/color/alpha, named parent ownership and Godot parent-driven movement match. Injected vertex, print-color, opacity and orphan-mesh defects were rejected by the new strict audit. This does not approve Lxf2ldr geometry, pivots/LOD or game integration. [Direct GLB journal](T084_DIRECT_GLB_RECOVERY.md). |
| Direct 7310 diagnostic MPD → GLB | **DIAGNOSTIC_ONLY — Godot import PASS, production BLOCKING_LATER** | The existing Lxf2ldr MPD exported one 39-part GLB with diagnostic extras; isolated Godot imported and rendered it with matching 25,493 triangles, palette and dimensions. Library subparts were excluded from placement count only after ordered source type/color verification. DesignID `3942→3942b`, source head print 55072 absent from `3626c.dat`, 29 mapping ambiguities and print orientation remain unverified. No game model was changed. [Direct GLB journal](T084_DIRECT_GLB_RECOVERY.md). |
| 4910/7310 LXF source geometry audit | **DIAGNOSTIC_CORRECTIONS_PASS — production BLOCKING_LATER** | Per-part audit covers 48+39 unique source refs. A separate diagnostic copy corrects four 4910 placement/print transforms to the trusted reference, and 7310 cone `3942c` and rounded antenna `3957a` using sealed-set inventory plus actual LDraw shape evidence. Corrected 7310 imports into isolated Godot as 39 named parts/39 meshes/25,669 triangles; original files and game models are untouched. Five other 4910 placement outliers, two physical library revisions and the torso print remain for review. Of 29 ambiguous 7310 Studio mapping rows, 6 have decoration options, 4 alias/single-base options and 19 physical variants; missing/conflicting head, torso and tile prints remain. LXF does not certify the mold suffix of the inventory-supported corrections. [Source geometry audit](T084_SOURCE_GEOMETRY_AUDIT.md). |
| 7310 `30324.dat` wheel surface holes | **DIAGNOSTIC_FIX_VERIFIED — production REVIEW_REQUIRED** | Source `part:35` uses Studio's old 2002 wheel and 2001 subpart, which visibly lose triangular surfaces with backface culling. Current official LDraw parent/subpart plus required primitive, packed in an isolated overlay, close the gaps in LDrawLoader and Godot. Old GLB wheel has 1,300 degenerate origin triangles; revised has none. Only this wheel's GLB geometry changes; 38 other part geometries and all transforms/materials match, 39/39 named parts import, 4910 image is byte-identical. Installed library, source LXF and game model remain untouched. Keep entire 7310 `DIAGNOSTIC_ONLY` for unresolved prints/molds/group approval. [Wheel evidence](T084_30324_WHEEL_GEOMETRY.md). |
| 41-source LDraw library QA | **DIAGNOSTIC PASS 38/41 — production REVIEW_REQUIRED** | The pinned 2026-08 audit still covers 41 LXF sources, 12,853 placements, 639 roots and 1,566 transitive files; 41 converter cache hits. The shared overlay restores 12/14 absent names and adds only official colour 189 to diagnostic LDConfig. Family rules materialize 49/56 flex Parts; seven remain blocked (six 8.5L hose, one axle). A later separate [orientation proof](T084_APPLIED_HUMAN_REVIEW.md) resolves the treatment of six 7699 wheels using the authored frame change and source axle alignment; the original library snapshot is preserved. 7313 hose length/end-family mismatch and 7699 axle flex remain unresolved. 38 models now have complete packed MPD, GLB, three captures and independent Godot PASS with 11,021 named source Parts; 4990, 7313 and 7699 remain BLOCKED. 394 unique used-root geometry review cases remain (387 differing closures, seven static-only); 69 ranked cases have automatic multi-view comparisons. None certify mold, print, flex pose or production use. [Full pass](T084_COMPLETE_FLEX_LIBRARY_PASS.md). |
| 41-source canonical identity and semantic scope | **STATIC DIAGNOSTIC PASS — production REVIEW_REQUIRED** | A pinned set/minifigure inventory pass assigns an identity class to 10,531/12,853 source Parts, identifies 114 reversible proxy clusters, and separates 91 character groups within 314 semantic assembly candidates. It reduces 4,536 placement-level identity reviews to 589 deduplicated cases: 123 routed to human variant/proxy review, 466 to further evidence research. The 585 `4185` tube segments form 12 spatial candidates for 11 official Aero Tube entries; 7690 has five chains versus four inventory tubes. T083 source scope remains ambiguous for 21 multi-group sets, including 7646; no proxy or source group is promoted to production geometry. [Reconciliation](T084_CANONICAL_RECONCILIATION.md). |
| T084 human review workbench | **57 ANSWERS SAVED — input compatible** | The director completed 52 assembly and five reusable questions (eight stored part records). Four UNSURE responses are retained; three previous left/right IDs are corrected by the director. All choices and 18 comments are byte-identical to the application-task baseline. No new human session is requested. Geometry/configuration comments are retained separately from implementation. [Applied review](T084_APPLIED_HUMAN_REVIEW.md). |
| T084 human review queue reduction | **306/493 DEFERRED CASES RESOLVED — candidates remain unauthorized** | Part Identity pass closes 11 part cases with 12 bounded rules: printed heads/panels, logical round joiners, fixed-engine friction-pin substitutes and instruction-separated discs. 138 blockers remain: 94 part + 44 ownership, plus 49 contingent; 81 researchable / 57 technical / 0 human-only. All 57 answers and 18 comments unchanged, all 34 exact coverage; eight reconciliation-complete, zero production-ready, authorization=false. Two mixed slope/tile families give zero safe closure; unresolved contributors remain open. [Evidence and verification](T084_PART_IDENTITY_CLOSURE.md). |
| 4970/7646 LDraw → diagnostic GLB | **VISUAL_DIAGNOSTIC_READY — production REVIEW_REQUIRED** | Derived MPDs contain all 333/350 source Parts, including 23 chain and 171 hose section nodes; browser Loader reports zero missing resources and produces marked PNGs and GLBs. Isolated Godot 4.7.1 imports 333/350 named parent Parts with exactly 240,638/350,949 triangles, matching dimensions and colors. The 7646 false magenta hose was traced to invalid joined color tokens and corrected before the final import. Flexible section poses, printed variants, source mold identity and semantic assemblies remain unapproved. [Batch evidence](T084_MISSING_PART_RECOVERY.md). |
| Exported Finder review launcher opens ordinary game | **вирішено — запуск** | BLOCKING_NOW: Godot `--` user-argument boundary; launchers regenerated by export; actual Finder double-click + all controls + Esc verified. See production notes and T084Launch evidence. |
| Workflow profile regression expectations omit T083 target gate | **вирішено — інтеграція harness** | Existing T083 gate expectations integrated from 1e4827b; historical pre-cleanup FAIL retained in production/checkpoint records. No verification acceptance criterion weakened. Final integration results: [checkpoint review](T084_CHECKPOINT_INTEGRATION.md). |
| Pivots do not move actual geometry | **вирішено — пілот** | BLOCKING_NOW: both logical pivots parent actual scanner geometry in all 3 LODs; imported transformed-vertex check. Historical T081 fixture unchanged. |
| LEGO colours erased by team / hover recolour | **вирішено — пілот** | BLOCKING_NOW: authored nine colour slots, M7 shader instances; only flat tile slots change. Runtime isolation assertion across both owners. |
| GLB has no ordinary game binding | **вирішено — пілот** | BLOCKING_NOW: stable ContentId binding in UnitViewManager; viewProfile/content bytes/SimCore untouched; normal-game selected + health smoke. |
| Pivot/socket names disagree | **вирішено — Hover Scout** | BLOCKING_NOW: sidecar maps logical pivot to each LOD node; exact sockets bind health and survey origin; scanner sockets follow the active LOD pivot. Wheel/drill roster migration deferred. |
| Fixture-only validation / unchecked dimensions | **вирішено — Hover Scout** | BLOCKING_NOW: independent sidecar-driven validator checks hierarchy, conservative transformed bounds, import, budgets and hashes; original fixture stays green. General roster migration deferred. |
| Source-faithful modelling method | **перевіряється** | BLOCKING_NOW director visual judgement: compare native geometry with official step 7. No authenticated part-library reconstruction is claimed. |
| Scale against Crew | **перевіряється** | BLOCKING_NOW director judgement: .32 world units/stud; pilot roughly 1.52 high, compared with existing 1.45 Crew proxy. No universal roster scale rule is inferred. |
| Mesh/draw overhead and LOD switching | **вирішено — пілот; перевіряється — бойове приймання** | 12 meshes/surfaces per active LOD, zoom hysteresis, reducing 9768/3306/1646 triangles. DIAGNOSTIC 45-model rendering measured; full canonical 45-unit battle is BLOCKING_LATER. |
| Blender export version not locked | **вирішено — пілот** | BLOCKING_NOW: generator requires Blender 4.4.0, build 05377985c527 recorded; independent regeneration byte-identical. Upgrade requires explicit asset revalidation. |
| Dangerous Godot suffix conversion | **вирішено — пілот** | BLOCKING_NOW: importer disables node-type suffix conversion; validator rejects reserved suffixes. |
| M7 review versus ordinary-game look/camera | **відкладено — загальна міграція** | Review uses shared M7 Earth 14h lighting/material/post/outline and exact 24/44/72 camera geometry. Ordinary game retains existing presentation. No whole-game visual rewrite in this task. |
| UV atlases / emission masks / reusable texture families | **відкладено** | BLOCKING_LATER: T083 explicitly defers new textures to separate review. Pilot face/torso print is project-authored geometric interpretation. No new atlas dependency. |
| Roster authorization gaps / team-marker conflicts | **відкладено** | BLOCKING_LATER before affected unit; registry/design spec and director decision prevail over audit suggestions. No global marker rule added. |
| Expedition Crew evidence, Razor Skimmer LDraw prerequisite | **відкладено** | BLOCKING_LATER before affected unit. No library or software installed. |
| Adapted/generated targets, hidden-source evidence | **відкладено** | BLOCKING_LATER per affected unit; pilot underside remains openly unverified. |
| Variants / refit snapshot format | **відкладено** | BLOCKING_LATER: needs separately approved scope/format decision. |
| External target mirrors and hashes | **відкладено** | BLOCKING_LATER per affected unit. Existing local Hover Scout source manifest is retained. |
| Shared LEGO/minifigure library | **відкладено** | Pilot generator is contained; do not turn it into a new asset-management subsystem. |
| Production-specific damage/wreck animation, portraits/audio | **відкладено — T087/T089/T091** | Existing event/destruction paths remain; first model is not full M8.5 closure. No new animation-driven gameplay. |

## Digital source preparation — 2026-09-27

Single-file tools and private 4910/7647/7317 control evidence are documented in
[T084 preparation](T084_DIGITAL_MODEL_PREPARATION.md). Part/transform/link
conservation and persisted 4910 ownership pass; the old pilot and Claude report
remain unchanged. Source decomposition is improved by authored rigid/joint
evidence and persistent manual maps. It does not close source-fidelity, scale,
texture or animation gates. Neutral poses, exact axes and 7647/7317 semantic
boundaries remain BLOCKING_LATER before their production use; no new model is
accepted or integrated. .32 units/stud remains a candidate.

## Workflow harness — 2026-10-03 documentation branch

The pre-existing profile-routing mismatch is corrected in `codex/context-cleanup`:
the test now includes the already scheduled T083 target gate for design-package
and full profiles, and asserts its BLOCKING_NOW label. No gate is removed or
rerouted. [Cleanup evidence](CONTEXT_CLEANUP_REVIEW.md) records the baseline
failure and verification. This branch contains no model fix or acceptance;
retain newer local T084 issue records when integrating the documentation patch.

## Checkpoint integration — 2026-10-04

All newer T084 records above are retained. Intermediate checkpoint `b3c4a25df682b929f01fc5059eb100237fe199f0`
commits the recovery tools and evidence notes without accepting any model.
Pinned official-library research inputs formerly in /private/tmp are missing
(126 references); evidence-dependent tests cannot currently be fully reproduced.
Saved answers, comments, candidates and production_authorized=false are unchanged.
[Preservation and verification](T084_CHECKPOINT_INTEGRATION.md).
