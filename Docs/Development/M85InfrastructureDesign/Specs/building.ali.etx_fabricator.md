# ETX Fabricator — T085 Design Spec

**building.ali.etx_fabricator · Aliens · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `dd43ec4a5666459833e048b1891917c6a7aeeb1b3cd25fb85ac027c3c461c28d`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Light production
- Випуск Servitor, Razor Skimmer та Alien Jet; light production і чинний Rapid Fabrication.
- Class Large; source NEW GAME CONTENT; canonical source sets 7691, 7690
- T082 packet: [building_ali_reconfiguration_dock.md](../../../../Docs/Development/M85SuperScout/Packets/building_ali_reconfiguration_dock.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.

- Authority refinement: Docs/Canon/02A_ALIEN_BIOMECHANICAL_SOURCE_RECONCILIATION.md
- Authority refinement: Content/Presentation/SuperScout/alien_biomechanical_policy.json

## 2. Proposed appearance, LEGO construction and donor allocation
7691: subcraft-bay grammar; 7690: малий Alien crescent, лише Alien компонент mixed set. Низькі hull halves і feed arms — нова композиція.

Дві низькі чорні crescent halves обрамляють відкриту front channel; feeding arms зверху з боків, resource interface позаду. Planted supports зовні channel.

Inherited identity anchors:

- curved docked-hull shell
- open forward fabrication channel
- overhead crystal feed arms

Two low hull halves carry feed arms around one unobstructed forward channel and transfer loads into outer landing supports.

New structure uses 7691 bay and 7690 small-craft grammar; no terrestrial conveyor factory or sealed black box.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: Command Core: нижчий twin shell, довга front channel, без raised command hub.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Feed arms із shoulder/elbow pin hinges підносять decorative shell module до assembly cradle. Clamps підтримують модуль, lime conduit має slack біля elbow. RapidFabrication змінює читаний ритм/інтенсивність, але не додає timer чи autonomous actor.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_FeedArmLeft → Asset_ETXFabricator: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | resource rest to assembly contact arc | driver: production progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_FeedArmRight → Asset_ETXFabricator: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | mirrored assembly arc | driver: production progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Одне плече перевіряє clamp над edge, інше спокійно стоїть. Channel порожній без production job; living conduit не пульсує всім корпусом.
- active: Готовність / власна операційність показана окремим службовим сигналом. Одне плече перевіряє clamp над edge, інше спокійно стоїть. Channel порожній без production job; living conduit не пульсує всім корпусом.
- working: Feed arms із shoulder/elbow pin hinges підносять decorative shell module до assembly cradle. Clamps підтримують модуль, lime conduit має slack біля elbow. RapidFabrication змінює читаний ритм/інтенсивність, але не додає timer чи autonomous actor.
- disabled: Контактні feed-cues зупинені; open channel лишається видимим. SpawnBlocked показує held finished silhouette та stop-mark, не безперервне повторне виробництво.
- damaged: Відривається один arm guard, destruction розводить low hull halves та відкриває сухі supports.
- destroyed: Відривається один arm guard, destruction розводить low hull halves та відкриває сухі supports.

## 5. Units, resource inputs/outputs and transfer points
- in · Socket_ResourceReceive: Задній resource clamp: не нова вимога доставки для кожного queue item.
- service · Socket_Assembly: Центральна cradle, decorative construction.
- out · Socket_ProductionExit: Front channel 3×3 Small.

Production roster (exact content; empty = none):

- unit.aliens.alien_jet
- unit.aliens.etx_servitor
- unit.aliens.razor_skimmer

Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: 

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_ProductionExit [out]: Front channel 3×3 Small. | Presentation reference only; never gameplay authority.
- Socket_Assembly [service]: Центральна cradle, decorative construction. | Presentation reference only; never gameplay authority.
- Socket_ResourceReceive [in]: Задній resource clamp: не нова вимога доставки для кожного queue item. | Presentation reference only; never gameplay authority.
- Socket_AudioOperations [presentation]: On physical Operations assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Не створювати mini-Servitor work entities під час assembly. Exact donor joints/parts ще не доведені.

## 7. Footprint, scale, orientation and selection
Mask 6×6 cells (12×12 world units envelope); rotatable=False; productionExit={"width": 3, "depth": 3, "largestFootprint": "Small"}. Proposed hero height=1.5 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
111111
111111
111111
111111
111111
111111
```

## 8. Materials, color, physical lamps and texture requirements
Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.

- Black/lime armored biomechanical craft combine skeletal supports, living conduits and bio-organic systems under Phase 02A; no purple recoloring, generic nests or unrelated insect anatomy.
- Every shell, hinge, docking bay, containment claw, living conduit and energy path must have an identified parent, connection, load path and function; biological technology is not human robotics or magic.
- Translucent lime is not automatically emissive; emission marks active Charge, weapon, scan, docking or construction state only.
- Silhouette, transformation seams, open channels, planted contacts and crystal forms remain geometry; textures may not fake them.
- Official cutaways complement exterior instructions; biological labels, visual inference and new anatomy must be distinguished. Preserve accepted exterior designs, gameplay and review gates.
- Living conduit flex and restrained internal pressure motion are reviewed presentation adaptations; construction still unfolds and connects, destruction is LEGO assembly failure without gore.

Geometry must carry:

- low curved shell
- open forward channel
- paired overhead feed arms

Inherited texture requirements (not authored, not accepted here):

- {"id": "ali_black_hull_surface", "purpose": "Restrained molded armored-shell roughness; distinguish exterior armor from source-grounded living interior systems, without inventing wet skin or panel structure (Phase 02A).", "channels": "Tangent-space normal and linear roughness; black body color remains parametric.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 4 m repeat across connected hull modules.", "lodFallback": "Half strength at Combat; master roughness only at Strategic.", "provenance": "Project-authored procedural source informed by verified Mars Mission Alien hulls; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_lime_conduit_surface", "purpose": "Controlled variation on lime conduits, energy rails and translucent housings while preserving their physical path.", "channels": "Linear roughness and restrained emissive mask; geometry defines every conduit.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized conduit UVs", "tiling": "Short trim regions aligned to conduit direction; no phase reset at joints.", "lodFallback": "Collapse to one bounded lime Signal strip at Strategic.", "provenance": "Project-authored procedural/trim source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_crystal_containment_mask", "purpose": "Facet-localized Charge intensity and containment contact masks without baked glow or fake crystal depth.", "channels": "Linear roughness, transmission control and separate emission mask.", "resolution": "1024x1024", "texelDensity": "Object-local crystal atlas; not world-density bound.", "tiling": "Non-tiling per approved crystal form.", "lodFallback": "One faceted Glass mass and bounded emission at Strategic.", "provenance": "Project-authored procedural crystal source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_bay_state_signal_atlas", "purpose": "Launch, docking, transformation, Charge and configuration state indicators on mechanical interfaces.", "channels": "sRGB color/alpha with separate linear emission mask.", "resolution": "512x512", "texelDensity": "Screen-space and trim atlas; not world-density bound.", "tiling": "Non-tiling stable interface IDs.", "lodFallback": "One directional Signal block per active interface at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: Command Core: нижчий twin shell, довга front channel, без raised command hub. Не створювати mini-Servitor work entities під час assembly. Exact donor joints/parts ще не доведені.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/ProductionSystem.cs", "fields": "Production.Count/SpawnBlocked; ProductionQueueItem.TotalTicks/RemainingTicks/RapidFabricationUsed", "use": "Object-specific assembly/release; no extra production time.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Ecs/Components.cs", "fields": "ResourceReceiver.AcceptedType/PendingHauledAmount; ResourceBank.Type/ProcessedAmount; ResourceCarrier.Type/Amount", "use": "Delivery/process cue only when legal receiver event/state exists; content role alone does not prove runtime receiver registration.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Exact Mothership-bay and 7690 donor modules require a composed-design proposal before approval.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_aliens_etx_fabricator.png)
