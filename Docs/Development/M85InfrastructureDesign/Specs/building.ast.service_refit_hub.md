# Service & Refit Hub — T085 Design Spec

**building.ast.service_refit_hub · Astronauts · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `292b100a3cba8537ebb0b8558600f1d33f8449d365854de6b1ea8458133fb964`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Technology / refit
- Forward Service, repair, Mission Refit і технології. Модулі змінюються лише для чинних supported configurations.
- Class Huge; source COMPOSITE-ADAPTATION; canonical source sets 7315, 7690
- T082 packet: [building_ast_service_refit_hub.md](../../../../Docs/Development/M85SuperScout/Packets/building_ast_service_refit_hub.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.



## 2. Proposed appearance, LEGO construction and donor allocation
7315: центральні modular interfaces; 7690: command/service hardware. Поєднання двох людських ліній пояснюється двома різними руками.

Низьке незамкнене сервісне кільце: Field arm ліворуч, Mission arm праворуч, racks позаду. Відкритий ingress спереду.

Inherited identity anchors:

- central refit turntable
- contrasting Field and Mission docking arms
- visible replacement-module racks

A broad planted ring carries the turntable; radial service arms and racks remain outside vehicle ingress paths.

7315 and 7690 provide service grammar, but the combined hub is new composition and requires donor disclosure.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: MB-01: низький service ring, дві різні руки, без командного A-frame.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Індексований стіл розвертає лише декоративний assembly jig. Справжній unit Transform не обертається без simulation state. Руки знімають старий візуальний модуль у rack, підносять новий і затискають interface; перехід Escort/Survey споживає MissionRefitJob, а не змінює accepted T3 mesh.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_RefitTurntable → Asset_ServiceRefitHub: Godot +Y / Blender +Z, at visible bearing; inherited rest-to-extreme path below. | bounded indexing rotation | driver: authoritative refit progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_FieldArm → Asset_ServiceRefitHub: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | rack-to-docking arc | driver: repair/refit progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_MissionArm → Asset_ServiceRefitHub: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | opposed docking arc | driver: repair/refit progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Одна рука перевіряє власний connector, jig коротко індексується без машини. Field і Mission акценти лишаються розділеними.
- active: Готовність / власна операційність показана окремим службовим сигналом. Одна рука перевіряє власний connector, jig коротко індексується без машини. Field і Mission акценти лишаються розділеними.
- working: Індексований стіл розвертає лише декоративний assembly jig. Справжній unit Transform не обертається без simulation state. Руки знімають старий візуальний модуль у rack, підносять новий і затискають interface; перехід Escort/Survey споживає MissionRefitJob, а не змінює accepted T3 mesh.
- disabled: Service-сигнал показує недоступність provider; не показувати завершений refit до authoritative completion. Поточний таймер не визначає новий downtime.
- damaged: Відмовляє rack/одна рука як художня ознака; destruction розкриває кільце, інертні модулі падають поруч.
- destroyed: Відмовляє rack/одна рука як художня ознака; destruction розкриває кільце, інертні модулі падають поруч.

## 5. Units, resource inputs/outputs and transfer points
- service · Socket_Service: Центр відкритого кільця, дані чинного ForwardService provider.
- service · Socket_Refit: Connector на Mission arm.
- service · Socket_ModuleStage: Задні racks для old/new decorative module.

Production roster (exact content; empty = none):



Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: research.ast.aerospace_coordination, research.ast.deep_mission_drilling, research.ast.field_survey_package, research.ast.field_sustainment_package, research.ast.heavy_mission_chassis, research.ast.integrated_expedition_command, research.ast.mission_operations_integration, research.ast.mission_refit_protocols, research.ast.specialized_extraction_modules, research.ast.switchframe_actuation

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Service [service]: Центр відкритого кільця, дані чинного ForwardService provider. | Presentation reference only; never gameplay authority.
- Socket_Refit [service]: Connector на Mission arm. | Presentation reference only; never gameplay authority.
- Socket_ModuleStage [service]: Задні racks для old/new decorative module. | Presentation reference only; never gameplay authority.
- Socket_AudioOperations [presentation]: On physical Operations assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Не переносити unit root для красивого повороту стола. Sentinel module swap canon є design requirement, не доведений універсальний MissionRefitSystem API.

## 7. Footprint, scale, orientation and selection
Mask 7×7 cells (14×14 world units envelope); rotatable=False; productionExit=null. Proposed hero height=1.6 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
1111111
1111111
1111111
1111111
1111111
1111111
1111111
```

## 8. Materials, color, physical lamps and texture requirements
Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.

- Field Systems use rugged exposed blue-gray construction; Mission Systems use cleaner white-orange modular shells. Neither lineage is a tier.
- Silhouette, openings, load paths, wheel/leg contacts, transformation seams and carried payloads remain geometry.
- Orange identifies mission function and equipment; blue transparent areas remain glass or bounded signals rather than universal glow.
- Baked lighting, fake panel shadows, photographic wear and unreadable micro-labels are prohibited.

Geometry must carry:

- central turntable
- contrasting docking arms
- visible module racks

Inherited texture requirements (not authored, not accepted here):

- {"id": "ast_field_frame_surface", "purpose": "Restrained molded and brushed variation for rugged blue-gray Field Systems frames without faking structural seams.", "channels": "Tangent-space normal and linear roughness; body color stays parametric.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 3 m repeat across connected frames.", "lodFallback": "Half strength at Combat; master roughness only at Strategic.", "provenance": "Project-authored procedural source informed by verified Field Systems surfaces; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ast_mission_shell_surface", "purpose": "Very subtle clean-shell roughness variation for white-orange Mission Systems hulls without weathering them into Raider machinery.", "channels": "Tangent-space normal and linear roughness; no photographic albedo or baked highlights.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 4 m repeat with continuous phase across large shells.", "lodFallback": "Normal removed at Strategic; clean master-material blocks remain.", "provenance": "Project-authored procedural source informed by verified Mission Systems panels; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ast_service_insignia_decals", "purpose": "Expedition insignia, docking marks, module IDs, service arrows and broad safety bands.", "channels": "sRGB RGBA decal atlas; alpha is coverage only.", "resolution": "1024x1024", "texelDensity": "Minimum 256 px/m for Close/Combat readable marks", "tiling": "Atlas placement; only broad authored bands may repeat.", "lodFallback": "Keep insignia and large docking bands at Combat; remove labels at Strategic.", "provenance": "Project-authored vector master exported to raster; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ast_console_signal_atlas", "purpose": "Navigation, scan, refit, extraction and flight-operation displays plus bounded status lights.", "channels": "sRGB color/alpha with separate linear emission mask.", "resolution": "1024x1024", "texelDensity": "Screen-space atlas; not world-density bound.", "tiling": "Non-tiling stable panel IDs shared by Field and Mission variants.", "lodFallback": "Replace panels with one bounded Signal or Lamp block at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: MB-01: низький service ring, дві різні руки, без командного A-frame. Не переносити unit root для красивого повороту стола. Sentinel module swap canon є design requirement, не доведений універсальний MissionRefitSystem API.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/ResearchSystem.cs", "fields": "ResearchJob.TotalTicks/RemainingTicks; completed research IDs", "use": "Object-specific research display; no invented unlock.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/MissionRefitSystem.cs", "fields": "MissionRefitJob.OldConfiguration/NewConfiguration/RemainingTicks; MissionRefitState.CurrentConfiguration", "use": "Only existing T3 refit, not generic module-change API.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Exact 7315/7690 donor modules require director approval as one explained composition.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_astronauts_service_refit_hub.png)
