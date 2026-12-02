# Engineering Workshop — T085 Design Spec

**building.rock_raiders.engineering_workshop · RockRaiders · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `d319701747ba51b2a8d174e7f2b91887e361b742d8cbe9163bf5cdda7cafa758`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Heavy production / technology
- Важке виробництво Drill Craft, Granite Grinder, Chrome Crusher і Tunnel Transport; промислові дослідження.
- Class Huge; source COMPOSITE-ADAPTATION; canonical source sets 4940, 4970, 4990
- T082 packet: [building_rock_raiders_engineering_workshop.md](../../../../Docs/Development/M85SuperScout/Packets/building_rock_raiders_engineering_workshop.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.



## 2. Proposed appearance, LEGO construction and donor allocation
4940/4970: важкі опори й інструментальна мова; 4990: кран/портал. Стаціонарна підйомна ферма — композиція, не нова бойова машина.

Висока задня ферма і дві глибокі бокові опори обрамляють величезний центральний двір. Стелажі великих модулів позаду бокових опор; жодного порога поперек exit.

Inherited identity anchors:

- huge machine-width exit
- towering drill or lift rig
- reinforced asymmetrical frame

Deep side foundations and a reinforced rear tower carry the overhead lift/tool rig while the center remains open for Huge production clearance.

The Workshop combines 4940/4970/4990 industrial grammar only to support canon production/technology; it gains no defensive weapon.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: HQ: висока відкрита підйомна ферма без командної щогли; великий центральний прохід і стелажі важких модулів.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Подвійний рейковий візок переносить траверсу; двоточковий трос піднімає модуль без неможливого перевороту. Після опускання інструментальна стріла коротко приєднує вузол і повертається. Для авіатранспорту показувати модулі ротора на боковому стелажі, але не запускати самостійний ігровий об’єкт.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_HeavyGantry → Asset_EngineeringWorkshop: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | slow bounded travel across assembly floor | driver: production or technology work cycle | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_LiftRig → Pivot_HeavyGantry: Named linear guide or existing Tube path, not free world translation. | vertical hoist path sized for major modules | driver: production progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_ToolRig → Asset_EngineeringWorkshop: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | hinged aim from stow to assembly contact | driver: production progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Порожній підвіс перевіряє натяг, мала сервісна головка обслуговує власний стенд. Високий кран переважно стоїть — це важка машина, а не карусель.
- active: Готовність / власна операційність показана окремим службовим сигналом. Порожній підвіс перевіряє натяг, мала сервісна головка обслуговує власний стенд. Високий кран переважно стоїть — це важка машина, а не карусель.
- working: Подвійний рейковий візок переносить траверсу; двоточковий трос піднімає модуль без неможливого перевороту. Після опускання інструментальна стріла коротко приєднує вузол і повертається. Для авіатранспорту показувати модулі ротора на боковому стелажі, але не запускати самостійний ігровий об’єкт.
- disabled: Вантаж зупиняється на підвісі; показати механічний стопор на візку. Затримка виробництва та заблокований випуск читаються різними сигналами.
- damaged: Спершу пошкоджуються зовнішній інструмент і стелаж; при знищенні ферма ламається великими вузлами, зберігаючи відмінну від штабу форму уламків.
- destroyed: Спершу пошкоджуються зовнішній інструмент і стелаж; при знищенні ферма ламається великими вузлами, зберігаючи відмінну від штабу форму уламків.

## 5. Units, resource inputs/outputs and transfer points
- out · Socket_ProductionExit: Передній Huge exit 5×5 cells.
- service · Socket_HeavyAssembly: Центр двору під траверсою.
- connection · Socket_Worksite: Задня сервісна кромка.
- effect · Socket_LiftVfx: Захват траверси; не точка появи готової машини.

Production roster (exact content; empty = none):

- unit.rock_raiders.chrome_crusher
- unit.rock_raiders.drill_craft
- unit.rock_raiders.granite_grinder
- unit.rock_raiders.tunnel_transport

Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: research.rr.advanced_power_distribution, research.rr.high_capacity_processing, research.rr.reinforced_drilling_assemblies

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Interaction [presentation]: Accessible fixed service face next to the object-specific input/service datum. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_ProductionExit [out]: Передній Huge exit 5×5 cells. | Presentation reference only; never gameplay authority.
- Socket_HeavyAssembly [service]: Центр двору під траверсою. | Presentation reference only; never gameplay authority.
- Socket_Worksite [connection]: Задня сервісна кромка. | Presentation reference only; never gameplay authority.
- Socket_LiftVfx [effect]: Захват траверси; не точка появи готової машини. | Presentation reference only; never gameplay authority.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_AudioGantry [presentation]: On physical Gantry assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Повна повітряна/наземна clearance Tunnel Transport — пізніша T086 перевірка. Видима підготовка не затримує spawn.

## 7. Footprint, scale, orientation and selection
Mask 8×8 cells (16×16 world units envelope); rotatable=False; productionExit={"width": 5, "depth": 5, "largestFootprint": "Huge"}. Proposed hero height=3.4 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
11111111
11111111
11111111
11111111
11111111
11111111
11111111
11111111
```

## 8. Materials, color, physical lamps and texture requirements
Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.

- Clean molded polymer uses the accepted M7 master material and does not require photographic albedo.
- Dark turquoise and industrial gray carry the largest areas; hazard yellow and translucent neon green remain functional accents.
- Chrome/silver is restricted to drills, cutters, clamp faces and other high-wear tools.
- Baked lighting, fake silhouette structure, per-brick texture phase resets and illegible micro-noise are prohibited.

Geometry must carry:

- huge exit void
- tower/gantry silhouette
- reinforced asymmetric supports
- readable staged modules

Inherited texture requirements (not authored, not accepted here):

- {"id": "rr_heavy_frame_surface", "purpose": "Subtle large-scale molded/painted industrial surface variation on broad frames without drawing false seams.", "channels": "Tangent-space normal plus linear roughness; body color remains a material parameter.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space field, 4 m repeat; no per-part phase reset.", "lodFallback": "Half strength at Combat; disabled at Strategic in favor of master-material roughness.", "provenance": "Project-authored procedural source; human review required before production use.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_tool_wear", "purpose": "Directional scuff and cutting wear on drill, scoop, cutter and clamp contact surfaces only.", "channels": "Linear wear mask, tangent-space normal and roughness variation; no baked highlights.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized tool UVs", "tiling": "Non-tiling trim/atlas regions aligned to the mechanical wear direction.", "lodFallback": "Normal and fine mask removed at Strategic; Tool material and silhouette remain.", "provenance": "Project-authored procedural source informed by the official tool surfaces; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_hazard_and_service_decals", "purpose": "Hazard stripes, service arrows, bay limits, lift points and restrained equipment labels.", "channels": "sRGB RGBA decal atlas; alpha is coverage, never shadowing.", "resolution": "1024x1024", "texelDensity": "Minimum 256 px/m on readable Close/Combat labels", "tiling": "Atlas placement only; stripes may repeat along authored straight runs without stretching.", "lodFallback": "Keep only broad hazard bands at Combat; remove text and micro-labels at Strategic.", "provenance": "Project-authored vector master exported to raster; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_console_and_signal_atlas", "purpose": "Geological readouts, service-state lamps and operational signal faces.", "channels": "sRGB color/alpha plus separate linear emission mask; transparent polymer is not automatically emissive.", "resolution": "512x512", "texelDensity": "Screen-space authored atlas; one texel density is not applicable.", "tiling": "Non-tiling atlas with stable panel IDs.", "lodFallback": "Replace screens with one bounded Signal or Lamp color block at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: HQ: висока відкрита підйомна ферма без командної щогли; великий центральний прохід і стелажі важких модулів. Повна повітряна/наземна clearance Tunnel Transport — пізніша T086 перевірка. Видима підготовка не затримує spawn.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/ProductionSystem.cs", "fields": "Production.Count/SpawnBlocked; ProductionQueueItem.TotalTicks/RemainingTicks/RapidFabricationUsed", "use": "Object-specific assembly/release; no extra production time.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/ResearchSystem.cs", "fields": "ResearchJob.TotalTicks/RemainingTicks; completed research IDs", "use": "Object-specific research display; no invented unlock.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- The final Huge production clearance and skyline need the full-roster building scale board before design approval.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_rock_raiders_engineering_workshop.png)
