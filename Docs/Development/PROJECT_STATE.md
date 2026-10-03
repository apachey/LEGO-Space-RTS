# LEGO SPACE RTS — CURRENT PROJECT STATE

The sole dynamic project-status handoff. Canon and newer Git evidence prevail;
this summary distinguishes director acceptance from Git integration.
Historical snapshots linked below are not current instructions.

## Accepted baseline

- Accepted integration base: `4858c32`, merge PR #16 (T083).
- T084 uses the existing checkout on `codex/m85-t084-hover-scout`;
  no old stash or T085 HQ work is applied.
- Core remains Godot 4.7.1-stable .NET/C#, engine-independent deterministic
  SimCore, fixed 20 Hz and project-owned navigation. No architecture change.

## Current milestone

**M8.5 — Full Content & Presentation Production**, between M8 and M9.
Phase 09C requires production designs/models for 35 units and 31 infrastructure
entries, animation/VFX, icons/portraits, frontend/UI, audio and human acceptance.
The complete M8 data roster alone is not M9 Skirmish Alpha presentation.

## Completed and accepted

- M0–M6: simulation foundation, movement/selection/camera/fog, economy,
  construction/production/capacity/energy, combat/repair/transport/transform,
  faction systems and dedicated-server command/snapshot/reconnect/replay stack.
- M7 production visual direction: **M7 Final, outline on**; accepted default
  opens at 84 cells, with continuous 24–108 zoom and exact 24/44/72 review bands.
  Current/Hybrid are comparison modes. Prototype geometry is not final art.
- M7 material, lighting, animation, VFX/destruction, HUD and legal-minimap
  foundations exist. Style/Palette/Look labs remain investigative tools;
  historical exploration does not reopen the accepted production direction.
- M8 T070–T074: 35 unit chassis, 31 infrastructure definitions, 38 research
  definitions and 35 stable command families with canonical bindings and
  content-reference validation. Approved T073 values are recorded separately.
- M8.5 T083: all 35 unit visual design packages are complete and explicitly
  director-accepted. The acceptance-aware generator preserves accepted package
  artifacts and checks proposal-owned outputs. T083 targeted design-package
  verification passed on 2026-09-26; PR #16 is merged at `4858c32`.
  T084 has started for Hover Scout only.
- T081: Blender → GLB → Godot production pipeline is implemented, verified
  and director-accepted; scale, orientation, LODs, pivots/sockets and materials
  have an accepted reference fixture.
- T082: the complete 66-asset source/reference corpus is director-accepted.
  Four faction audits cover 43 source records across 48 official books plus
  one archival scan, with semantic construction/motion/material planning.
- Renewed 24/44/72 diagnostic boards received positive general review.
  There is no per-code 66/66 score; do not manufacture one or repeat that gate.
- T082 accepts research and recognizable reference identity, not 66 final
  production designs/models. T083 now provides the accepted design target for
  each of the 35 units; production models remain a later phase.

## Work in progress

- T084 single-source digital preparation tools are implemented in this unmerged
  checkout; only private 4910/7647/7317 controls were processed. 4910 retains
  the 29+19 split and source pose; 7647/7317 boundaries, neutral poses and exact
  mechanism axes remain pending review. The existing Hover Scout game candidate
  is preserved. See [preparation guide](T084_DIGITAL_MODEL_PREPARATION.md).
  No 41-model GLB batch or other production model is started.
  The first 7647/7317 HTML geometry previews were rejected by the director for
  visible distortion; their group classifications are not accepted. Direct
  LXF rigid rendering is blocked. Studio MPD supplies rigid control geometry;
  source LXF Bone plus verified LDraw profiles now reconstruct all 13 control
  hoses, including 12 bends lost by the MPD export. Four new paired HTMLs cover
  4910 minifig, 7647 astronaut, 7317 large module and 13 hoses. Repeatable
  transforms resolve 4 astronaut discrepancies. The director accepted the
  4910/7647 minifigure controls with the visor variant open. A final 7317
  control corrected the Studio mapping's axis-angle interpretation, leaving
  1/9 large-module transform discrepancy (`part:903`); 21 variant/mapping
  cases remain documented, of which 11 are print-only by shared base geometry.
  Five module hoses pass Bone centerline/end/joint checks. The director accepted
  the matched camera, control-module structure and five hose trajectories for
  continued grouping, without approving all geometry. New corrected autonomous
  catalogues for 7647 and 7317 are ready for review; [catalogue status and
  exceptions](T084_CORRECTED_CATALOGS.md) distinguish supported digital
  boundaries from candidate semantic groups. `part:903`, the 4150/14769
  underside difference, missing local maps and other named variants remain
  open. The new T084 diagnostic recovery uses official Lxf2ldr under Node,
  a read-only Official+UnOfficial LDraw overlay and official Three.js
  LDrawLoader. Trusted 4910 renders with 48/48 source parts and the 29+19
  split; converted 7310 renders with 39/39 and two annotated views. This is
  reproducible with a warm cache, without Studio GUI or Blender. 4910 still
  has two physical variant differences, a print-orientation error and world
  transform outliers. 7310 designID 3942 is not shape-verified, one source
  head print is missing from its LDraw choice, and 29 Studio-table mappings
  remain ambiguous. Isolated Blender 4.5.14 repeats the installed 4.4 Metal
  startup crash before the importer. The diagnostic models are not approved
  as production geometry or gameplay roles; only a static 41-source library
  audit has run, not a mass GLB batch. See
  [recovery journal](T084_PIPELINE_RECOVERY.md) and [issue status](T084_ISSUES.md).
  A separate unmerged 4910 control now exports the trusted Stud.io MPD directly
  through Three.js GLTFExporter into 29- and 19-part GLBs; isolated Godot 4.7.1
  imports both with matching parts, triangles, bounds and colors. Clean replay
  is byte-identical. The two printed station parts split into more internal
  mesh nodes, but oriented per-part triangles, print materials, opacity and
  parent animation all pass a stricter audit with negative controls; the
  structural REVIEW is closed for this trusted MPD. An isolated Godot scene
  rendered both assemblies. The same direct path exported 7310 as one
  `DIAGNOSTIC_ONLY` GLB and Godot imported its 39 named parts; `3942b`, the
  missing head print and mapping ambiguities still block production. No
  Lxf2ldr geometry or game model was promoted. See the
  [direct GLB journal](T084_DIRECT_GLB_RECOVERY.md).
  A later unmerged source-geometry audit now records all 48+39 source parts
  individually. Four 4910 placement/print transforms and two 7310
  inventory-supported part choices were corrected only in separate diagnostic
  MPDs. Corrected 7310 again rendered and imported into isolated Godot with
  39 named parts. Its missing/conflicting prints and physical variants, plus
  residual 4910 differences, still require review; neither corrected MPD is
  approved for production. See [source geometry audit](T084_SOURCE_GEOMETRY_AUDIT.md).
  A subsequent isolated audit found that Studio's old `30324.dat` wheel and
  subpart cause the visible triangular gaps on 7310. The current official LDraw
  revisions, packed in a diagnostic-only overlay, close the gaps in Three.js
  and Godot; 39/39 parts import, the other 38 geometries and all transforms/
  materials are unchanged, and 4910 renders byte-identically. Source `part:35`
  and the full 7310 remain `REVIEW_REQUIRED` / `DIAGNOSTIC_ONLY` because other
  mold and print identities are unresolved. [Wheel audit](T084_30324_WHEEL_GEOMETRY.md).
  A diagnostic library overlay now recovers 12 missing official LDraw names
  affecting 645 source placements, while retaining mold/print review. A
  repeatable official-section rule materializes 4970's chain and 7646's three
  hoses; both full-source diagnostic MPDs/GLBs render and import into isolated
  Godot as 333/350 named Parts with no omitted dependencies. The static audit
  still flags 56 `ls01` flexible source Parts and six `2573b` placements in raw
  conversion. The current unmerged diagnostic layer materializes 49/56 flex
  Parts by four evidenced families and runs 38/41 sources through complete
  packed MPD, GLB, three captures and isolated Godot checks. Six 8.5L hoses,
  one flexible axle and the six `2573b` placements keep 4990/7313/7699
  blocked. A pinned official colour 189 entry repaired magenta fallbacks in
  four other models. There are 394 unique used-root geometry review cases,
  with 69 automatically captured from three angles. No production use or new
  game model is approved. [Full pass](T084_COMPLETE_FLEX_LIBRARY_PASS.md).
  A separate static inventory/semantic reconciliation now covers all 41 LXF
  sources and 12,853 Parts. It records 114 reversible proxy clusters and 314
  candidate assemblies, with 589 deduplicated identity-review cases; figure,
  mold and source-component heuristics do not authorize production scope.
  An unmerged evidence pass confirms 105 factory lever/hinge assemblies, resolves
  the 4910/4920 semantic boundaries and the major 7646/7647 craft split, and
  emits 34 candidate source-derived
  manifests with per-Part provenance. No nonfigure fan proxy or alternate
  single-Part substitute is approved; 19 multi-build boundaries and 123 direct
  identity decisions remain, plus research-route catalog mismatches.
  [Reconciliation](T084_CANONICAL_RECONCILIATION.md),
  [evidence enrichment](T084_PROXY_ASSEMBLY_ENRICHMENT.md).

- T083 is merged via PR #16; all 35 accepted packages and per-unit T084
  authorization are in `M85UnitDesign/registry.json`. Hover Scout is the only
  T084 model implemented here: an unmerged candidate awaiting director visual
  review. [Production/review](T084_HOVER_SCOUT_PRODUCTION.md) documents the
  editable Blender source, reproducible GLB, three LODs and ordinary-game binding.
  Exported Finder review launch is corrected and verified with all review keys
  and Esc to the prepared game; the app is rebuilt. The unrelated pre-existing
  workflow profile-routing test failure is recorded in the production notes.
  No other production model or T085 HQ work is started in this task.
  Crew's prior acceptance was reconfirmed on
  2026-09-24. T3-Trike was director-accepted on 2026-09-24: 7312 Life on Mars
  is base Escort; after Field Survey Package research it may refit to the 7694
  Mars Mission Survey appearance. T084 is authorized for this unit only and
  remains unstarted. Rapid Rider uses the official LEGO 4920 appearance with one
  driver; the four-passenger adaptation was rejected, and any extra visible
  passenger/cargo state is deferred.
- Granite Grinder is director-accepted via the official LEGO 4940 SOURCE_LOCKED
  target with a restrained short-step movement adaptation; T084 is authorized
  for this unit only and remains unstarted. Its accepted review records the
  official source target and keeps the source gait gap explicit.
- Loader Dozer is director-accepted via the official LEGO 4950 SOURCE_LOCKED
  target with bucket; T084 is authorized but remains unstarted. The researched
  Cutter Package remains separate, and its fitted appearance is not approved by
  this target.
- Chrome Crusher is director-accepted via the official LEGO 4970 SOURCE_LOCKED
  target with one small flat team marker on the outer central frame. T084 is
  authorized for this unit only and remains unstarted.
- Tunnel Transport is director-accepted via the ADAPTED loaded 4980/Chrome
  Crusher target; T084 is authorized for this unit only and remains unstarted.
- Source/construction/state/material sheets and the local visual review are at
  [Batch 01 review](M85UnitDesign/Batch01RockRaiders/review.html) and
  [Expedition Crew review](M85UnitDesign/Batch02Astronauts/review.html).
- Hover Scout's `SOURCE_LOCKED` Production Design Target is the completed LEGO
  4910 shown at step 7 on official instruction page 1. The target adds no
  exterior geometry; its approved game deltas are low hover height, one brief
  signal from the existing forward scanner/tool assembly, and a small flat
  team marker. The old Batch 01 review card remains preserved; the accepted
  decision is recorded in its separately named target review.
- Rover's `SOURCE_LOCKED` Production Design Target is the completed LEGO 7301
  shown at step 7 on page 1 of official instruction PDF 4156314. Its corrected
  review/spec separate that source target, official evidence, a restrained
  accepted survey pulse and a clearly non-authoritative schematic; rear/hidden
  evidence gaps remain disclosed. Conflicting T082 prose and contracts remain
  unchanged.
- Two appearance proposals remain open: Loader Dozer Cutter and Rapid Rider
  with four Crew. The Tunnel Transport loaded target is accepted. Its Design Spec
  resolves the upper-hanger ambiguity; the raster itself does not prove hidden
  load geometry.
- On 2026-09-24 the director corrected Mono Jet's classification: official
  LEGO 7310 is a ground monowheel trike, not an aircraft. Its canonical movement
  and target layers now use Ground. The director accepted its SOURCE_LOCKED T083
  package on 2026-09-24; T084 remains unstarted.
- Solar Explorer is director-accepted on 2026-09-24 via the accepted LEGO 7315
  spacecraft target. Its central solar/lab module deploys as Forward Service;
  cockpit/nose and rear/engine reconnect axially. T084 is authorized for this
  unit only and remains unstarted.
- Mission Fighter is director-accepted on 2026-09-24 via the official LEGO
  7695 MX-11 Astro Fighter SOURCE_LOCKED target. LEGO 5619 Crystal Hawk is a
  separate model and is not part of this unit's target. T084 is authorized for
  Mission Fighter only and remains unstarted.
- MX-41 Switch Fighter T083 is director-accepted on 2026-09-25 via the official
  LEGO 7647 SOURCE_LOCKED target, covering its flight and completed ground
  configurations. T084 is authorized for MX-41 only and remains unstarted.
- Mobile Mining Platform is director-accepted on 2026-09-25 via its ADAPTED
  Production Design Target: shared tracked chassis, Crystal Reaper twin-wheel
  and Ore Drill single-spiral configurations, two independent manipulators and
  directly docked upper module. T084 is authorized for this unit only and has
  not started.
- MX-71 Recon Dropship was director-accepted on 2026-09-25 via its ADAPTED
  Production Design Target: retain the completed LEGO 7692 carrier, including
  its amber cockpit and compact landing supports, with one permitted payload
  below. T084 is authorized for MX-71 only and remains unstarted; final cargo
  clearance remains a T084 production check.
- MT-51 Claw-Tank was director-accepted on 2026-09-25 via its ADAPTED T083
  Production Design Target, using the director-supplied final visual. T084 is
  authorized for MT-51 only and remains unstarted. MT-101 Armored Drilling
  Unit was director-accepted on 2026-09-25 via its SOURCE_LOCKED T083 target;
  the full source-led appearance includes the attached rear aircraft module.
  The official LEGO 7699 book 2 cover anchors the complete configuration;
  instructions support construction and the nested mini-bike relationship.
  No visible game adaptation is proposed. T084 is authorized for MT-101 only
  and remains unstarted.
  MT-201 Ultra-Drill Walker was director-accepted on 2026-09-25 via its
  SOURCE_LOCKED LEGO 7649 target, retaining the detachable observation shuttle
  as a visual module of this unit. T084 is authorized for MT-201 only and has
  not started. ETX Servitor was director-accepted on 2026-09-25 via its
  `ORIGINAL_EXTENDED` T083 target: low black Alien hover worker with paired
  shell valves, protected support/conduit slot, empty cargo cradle and one
  integrated utility clamp. T084 is authorized for ETX Servitor only and has
  not started. Razor Skimmer was director-accepted on 2026-09-26 via its
  `ORIGINAL_EXTENDED` target: a compact low hover skimmer with two short inward-
  swept prongs around an open V and an exposed lime core. T084 is authorized for
  Razor Skimmer only and has not started; exact LEGO elements and connections
  remain unverified. ETX Alien Strike was director-accepted on 2026-09-26 via its `SOURCE_LOCKED`
  LEGO 7693 target; T084 is authorized for this unit only and remains unstarted.
  ETX Alien Infiltrator is director-accepted via the SOURCE_LOCKED LEGO 7646
  target; T084 is authorized for this unit only and remains unstarted. Alien
  Mothership T083 is director-accepted on 2026-09-26 via the
  SOURCE_LOCKED LEGO 7691 target in both source-shown configurations. Worker
  Robot was accepted as SOURCE_LOCKED to the unchanged LEGO 7302 target. Double
  Hover was director-accepted on 2026-09-26 as the unchanged
  SOURCE_LOCKED LEGO 7300 target with symmetric paired runners and grilles,
  centered rider and rear dish, and controls in front. No visible adaptations.
  T084 is not authorized for Double Hover and remains unstarted. Jet Scooter was director-accepted on 2026-09-26 via the unchanged SOURCE_LOCKED
  LEGO 7303 target. T084 is not authorized for it and remains unstarted.
- Aero Skiff T083 was director-accepted on 2026-09-26 as the symmetric
  `SOURCE_LOCKED` LEGO 1195 appearance, using the high-quality visualization
  based on the director-provided completed-set photo and component-layout
  clarification. Earlier offset/asymmetry and second-seat proposals were
  withdrawn. T084 is not authorized or started; no production model is started.
  No production model is started.
- Red Planet Cruiser T083 was director-accepted on 2026-09-26 via its
  `SOURCE_LOCKED` LEGO 7311 Production Design Target: open cruiser of medium
  visual height, two articulated arms with open interpretation of attachments,
  and director-specified hopping on one leg followed by gliding as visual
  movement direction. Gameplay movement rules are unchanged. Official
  instructions and completed-set views correct the older T082 wide-offset,
  two-stage-pedestal description; the T082 record is preserved. T084 is
  authorized for this unit only and remains unstarted. The review PNG capture is
  still missing; the HTML decision screen and source images remain available.
- Recon-Mech RP T083 was director-accepted on 2026-09-26 via its unchanged
  `SOURCE_LOCKED` completed LEGO 7314 target. No visible adaptations. T084
  remains not started and not authorized. The T082 `drill/lance` wording is
  corrected in this package against the official completed model and secondary
  views; the older T082 packet remains unchanged.
- Workflow cleanup is merged and synchronized locally. This synchronization
  preserves all prior T083 content; it does not continue design or infer approval.
- Alien Jet T083 is director-accepted via its unchanged `SOURCE_LOCKED` LEGO
  5617 Production Design Target. T084 is authorized for Alien Jet only and has
  not started.
- Red Planet Protector T083 is director-accepted via the `SOURCE_LOCKED` LEGO
  7313 appearance and official instruction-cover pose; no visible adaptations.
  T084 remains not started and not authorized.

## Blockers and deferred gates

- `BLOCKING_NOW`: Hover Scout visual approval against LEGO 4910 step 7,
  including LEGO colour read, source fidelity and scale against current Crew.
- [Independent Claude audit](T084_CLAUDE_AUDIT.md) applies throughout T084;
  [issue status](T084_ISSUES.md) distinguishes pilot fixes, pending review and
  deferred roster work. It is technical evidence, not canon.

- T083 director-acceptance gate is complete: all 35 unit packages have explicit
  acceptance records. T084 remains authorized only for units marked in the
  registry; Double Hover, Jet Scooter, Aero Skiff, Recon-Mech RP, Red Planet Protector
  and Excavation Searcher are not authorized.
  Only the Hover Scout candidate is implemented; it is not accepted.
- `BLOCKING_LATER`: actual gameplay-camera/model-LOD review belongs to
  T084/T086 after production geometry exists; final animation belongs to T087.
- Martian sources 1195/3750 retain bounded archival evidence gaps. Do not invent
  unseen construction. Preserve their documented later-phase ownership.
- `BLOCKING_LATER — M9 large-battle acceptance`: Stress60 still exposes
  mid-route corridor traffic/yield deadlock. It remains a visible diagnostic
  in full verification before M9, not a blocker for bounded production work.
- Representative 24-mover behavior remains covered by the NUnit suite.
- Failed portal-flow/local-pressure research (`6105cf0`, `f896b01`) is preserved,
  not production-ready. Another traffic coordinator/solver attempt requires
  `ARCHITECTURE REVIEW REQUIRED`; no third movement attempt is authorized.
- M9 acceptance must wait for the required M8.5 T083–T092 production work.

## Next approved action

All 57 director answers and 18 comments remain unchanged. The unmerged
[Part Identity closure pass](T084_PART_IDENTITY_CLOSURE.md) closes 11/105 part
cases through 12 bounded rules: printed heads/panels, logical round joiners,
fixed-engine friction-pin substitutes and instruction-separated disc prints.
138 production blockers remain (94 part + 44 ownership), plus 49 contingent;
306/493 original deferred cases resolved. Routing: 81 further-research,
57 technical-evidence-blocked, zero confirmed human-only. All 34 candidates
preserve exact coverage of 12,853 Parts across 41 source models. Eight models
(1195, 1277, 4910, 4920, 7301, 7303, 7691, 7695) have complete reconciliation
evidence; none is production-ready or authorized. Final geometry, fit, colour,
print and pose remain separate later gates. Two subsequent mixed slope/tile
families yield no safe case closure; no global alias or allocation is guessed.

Next high-impact research is installation-bound allocation of mixed printed
panels and whole digital substitutes among the 37 researchable part cases.
Broad ownership passes remain deprioritized; use new correspondence evidence
for a cascade only. Preserve all 44 open ownership records. No new human
question is confirmed. Keep production modeling and mass export paused.
7313/64230, 7699/32199, 7690 endpoint seating, 7317 Aero Tube variants and
7316/78c13 conflict remain explicit open tracks. The proven 7699 wheel
orientation and original library-pass/game assets are preserved. The Hover
Scout candidate's separate visual acceptance remains pending; this pass
authorizes no production model.

## Detailed records and historical evidence

- [Workflow and verification profiles](AGENT_WORKFLOW.md).
- [Technical decisions](TECH_DECISION_LOG.md).
- [M7 continuity](M7_THREAD_HANDOFF.md) and
  [accepted visual direction](M7_VISUAL_ACCEPTANCE_CANDIDATE.md).
- [M8 command bindings](M8_T073_BINDING_REVIEW.md).
- [T081 asset pipeline](M85_ASSET_PIPELINE.md).
- [T082 reference foundation](M85_SUPER_SCOUT_REFERENCE_INTELLIGENCE.md),
  [progress/closure detail](M85_SUPER_SCOUT_PROGRESS.md),
  [packet index](M85SuperScout/PACKET_INDEX.md) and
  [renewed blind review](M85_T082_CURRENT_BLIND_REVIEW_V1.md).
- [Complete pre-cleanup PROJECT_STATE](Archive/PROJECT_STATE_2026-09-23_pre_workflow_cleanup.md)
  preserves the exact committed 1,409-line narrative, old results and evidence
  paths from `633542a`. Its older open/hold statements are historical only.
