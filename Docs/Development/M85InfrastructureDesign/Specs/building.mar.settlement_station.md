# Settlement Station — T085 Design Spec

**building.mar.settlement_station · Martians · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `8217b521a045c620ee846e6762c1817003dcfd304fb525a122d25b05fed266eb`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Expansion / network node
- Незалежне expansion settlement, Worker production, local resource pool; потім Station network.
- Class Huge; source COMPOSITE-ADAPTATION; canonical source sets 7317
- T082 packet: [building_mar_settlement_station.md](../../../../Docs/Development/M85SuperScout/Packets/building_mar_settlement_station.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.



## 2. Proposed appearance, LEGO construction and donor allocation
7317: raised four-leg platform + central Tube junction + sled/local storage. Не зменшена копія всього Hangar.

Невисока four-leg open control platform над одним dominant junction. Local receiving shelf зліва, Worker bay спереду; perimetral collars відкриті без високої air deck.

Inherited identity anchors:

- raised four-leg control platform
- central Tube junction
- multiple visible network sockets

Four planted legs carry the open control deck above one central junction; three outward link couplers and local service zones load into the lower frame without blocking exits.

A composed 7317 Station may reuse raised platforms and endpoint arches, but cannot become a reduced Hangar or an inert Tube stop.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: Hangar: одна low four-leg platform без air-deck/tall pump skyline.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Indexed junction vane показує активний маршрут, не переобчислює його. WorkerGate висувається вздовж бокової guide; окремий Tube throat gate працює на authoritative transfer. У disconnected стані зберігається local receiving та worker exit.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_RouteJunction → Asset_SettlementStation: Godot +Y / Blender +Z, at visible bearing; inherited rest-to-extreme path below. | indexed alignment between active link directions | driver: network route presentation | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_WorkerGate → Asset_SettlementStation: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | closed local bay to clear Worker release | driver: production progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Мала pointer-корекція над local console, порожній gate перевіряє короткий хід. Станція не мертва без мережі, але не симулює transit.
- active: Готовність / власна операційність показана окремим службовим сигналом. Мала pointer-корекція над local console, порожній gate перевіряє короткий хід. Станція не мертва без мережі, але не симулює transit.
- working: Indexed junction vane показує активний маршрут, не переобчислює його. WorkerGate висувається вздовж бокової guide; окремий Tube throat gate працює на authoritative transfer. У disconnected стані зберігається local receiving та worker exit.
- disabled: Isolation показує open uncoupled collars, а не зруйнований корпус. Blocked Tube exit показує stationary berth cue.
- damaged: Падає одна зовнішня shelf; destruction platform осідає на four supports і junction роз’єднується.
- destroyed: Падає одна зовнішня shelf; destruction platform осідає на four supports і junction роз’єднується.

## 5. Units, resource inputs/outputs and transfer points
- out · Socket_ProductionExit: Ground Worker exit 2×2 Tiny.
- in · Socket_ResourceReceive: Ліва local storage shelf.
- service · Socket_TubeExit: Runtime route-selected cardinal gate.
- connection · Socket_Link01: Логічний channel 1.
- connection · Socket_Link02: Логічний channel 2.
- connection · Socket_Link03: Логічний channel 3.
- connection · Socket_Link04: RedundantRouting reserve +1, не baseline.

Production roster (exact content; empty = none):

- unit.martians.worker_robot

Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: 

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_ProductionExit [out]: Ground Worker exit 2×2 Tiny. | Presentation reference only; never gameplay authority.
- Socket_TubeExit [service]: Runtime route-selected cardinal gate. | Presentation reference only; never gameplay authority.
- Socket_ResourceReceive [in]: Ліва local storage shelf. | Presentation reference only; never gameplay authority.
- Socket_Link01 [connection]: Логічний channel 1. | Presentation reference only; never gameplay authority.
- Socket_Link02 [connection]: Логічний channel 2. | Presentation reference only; never gameplay authority.
- Socket_Link03 [connection]: Логічний channel 3. | Presentation reference only; never gameplay authority.
- Socket_AudioOperations [presentation]: On physical Operations assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Link04 [connection]: RedundantRouting reserve +1, не baseline. | Presentation reference only; never gameplay authority.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

3 baseline / 4 researched connections; station functionality не залежить від декоративного multiway switch.

## 7. Footprint, scale, orientation and selection
Mask 7×7 cells (14×14 world units envelope); rotatable=False; productionExit={"width": 2, "depth": 2, "largestFootprint": "Tiny"}. Proposed hero height=1.9 cells, pending actual fit.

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

- Blue and sand-red open construction, translucent Tube routes and visible mechanical actions define Martians; do not restyle them as smooth black/lime Aliens.
- Pumps, legs, runners, clamps, cranes, switches and docking platforms must expose their parent, load path and practical function.
- Lime and other transparent parts do not emit automatically; emission is reserved for route, pressure, sensor, weapon and operating-state signals.
- Silhouette, Tube walls, connections, open platforms, planted contacts and moving mechanisms remain geometry; textures may not fake them.

Geometry must carry:

- raised four-leg platform
- central Tube junction
- three visible sockets and local service area

Inherited texture requirements (not authored, not accepted here):

- {"id": "mar_open_frame_surface", "purpose": "Restrained molded variation for blue, sand-red and neutral open frames without faking connections or turning Martians into polished Alien machines.", "channels": "Tangent-space normal and linear roughness; body colors remain parametric.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 3 m repeat across connected structural frames.", "lodFallback": "Half strength at Combat; master roughness only at Strategic.", "provenance": "Project-authored procedural source informed by verified Life on Mars machinery; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_pneumatic_tube_surface", "purpose": "Controlled transparent Tube, hose and pressure-window response with readable interiors and no baked cargo or glow.", "channels": "Linear roughness, transmission control and restrained color mask; geometry defines walls, couplers and contents.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized Tube and hose UVs", "tiling": "Continuous trim along each physical route; phase remains continuous through generated spans.", "lodFallback": "Simplified transparent route with opaque end couplers at Combat; one translucent route band at Strategic.", "provenance": "Project-authored procedural/trim source informed by verified 7317 Tubes; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_mechanism_service_surface", "purpose": "Subtle functional wear and lubrication variation for pivots, claws, runners, pumps and open handling machinery.", "channels": "Tangent-space normal, linear roughness and restrained tool-contact mask; no baked structural shadows.", "resolution": "1024x1024", "texelDensity": "384 px/m at Close on mechanism islands", "tiling": "Shared trim regions aligned to mechanical travel; no per-part noise reset.", "lodFallback": "Retain broad Tool/Neutral material split at Combat; merge to Tool master at Strategic.", "provenance": "Project-authored procedural/trim source informed by audited 7313/7314/7316/7317 mechanisms; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_route_signal_atlas", "purpose": "Route direction, Station identity, loading, pressure, detection and displacement-state indicators.", "channels": "sRGB color/alpha with separate linear emission mask.", "resolution": "1024x1024", "texelDensity": "Screen-space and trim atlas; not world-density bound.", "tiling": "Non-tiling stable interface IDs; directional route arrows may repeat at fixed spacing.", "lodFallback": "One route direction and one operating Signal per asset at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: Hangar: одна low four-leg platform без air-deck/tall pump skyline. 3 baseline / 4 researched connections; station functionality не залежить від декоративного multiway switch.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/ProductionSystem.cs", "fields": "Production.Count/SpawnBlocked; ProductionQueueItem.TotalTicks/RemainingTicks/RapidFabricationUsed", "use": "Object-specific assembly/release; no extra production time.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Ecs/Components.cs", "fields": "ResourceReceiver.AcceptedType/PendingHauledAmount; ResourceBank.Type/ProcessedAmount; ResourceCarrier.Type/Amount", "use": "Delivery/process cue only when legal receiver event/state exists; content role alone does not prove runtime receiver registration.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/TubeGraphSystem.cs", "fields": "TubeStation.ConnectionLimit/ConnectionCount; TubeLink.EndpointA/EndpointB/IsOperational; world.TubeRoutes", "use": "Consume route endpoints/cells; no new routing solver.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/TubeTransferSystem.cs", "fields": "TubeTransfer.State/TotalTravelTicks/RemainingTicks/CurrentEdgeIndex; IsEligibleContentType", "use": "Approaching/Queued/Loading/Travelling/Unloading/ExitBlocked/Returning/ArrivalRecovery. Passenger truth differs from cosmetic pooled-resource traffic.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Exact 7317 platform, endpoint and local-storage donor allocation needs one disclosed composed-design review.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_martians_settlement_station.png)
