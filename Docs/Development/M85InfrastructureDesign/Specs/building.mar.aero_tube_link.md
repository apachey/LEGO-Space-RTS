# Aero Tube Link — T085 Design Spec

**building.mar.aero_tube_link · Martians · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `2587137c47c6fcdcca384c4e4af4f0012a8f1b0056db2527e538c261ac792801`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Network connection
- Деструктивний route між двома eligible Stations; Tube-eligible unit transit та resource-pool connectivity.
- Class Tiny; source OFFICIAL-ADAPTED; canonical source sets 7317, 3750
- T082 packet: [building_mar_aero_tube_link.md](../../../../Docs/Development/M85SuperScout/Packets/building_mar_aero_tube_link.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.



## 2. Proposed appearance, LEGO construction and donor allocation
7317: transparent span/end couplers/hypersled corridor. 3750 accessory evidence обмежене; не надавати його непідтвердженим деталям exact part authority.

Ортогональний runtime route з прозорими straight spans, механічними collars на обох кінцях і planted supports. Bend modules відповідають уже вибраним route cells. 1×1 definition mask не довжина готової лінії.

Inherited identity anchors:

- continuous transparent tube
- distinct end couplers
- visible internal sled corridor

Project-generated route supports carry a continuous Tube between two Station couplers; bends remain readable and never create arbitrary player-drawn geometry.

7317 proves the complete Tube/sled system. 3750 has no modelable interior evidence and therefore fixes no coupler, sled or route geometry until better evidence appears.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: Station: continuous transparent span, без control platform чи production exit.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Construction з’єднує supports/spans по legal route; end collars затискаються навколо власної осі. Real passenger sled cue рухається за CurrentEdgeIndex/RemainingTicks, а не render speed. BrokenRoute Returning/ArrivalRecovery показують повернення/очікування, не завершене прибуття. Resource traffic — обмежений cosmetic cue pooled state, без strategic packets.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_CouplerStart → Asset_AeroTubeLink: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | unsealed construction pose to locked pressure seal | driver: construction and active-link state | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_CouplerEnd → Asset_AeroTubeLink: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | mirrored seal motion | driver: construction and active-link state | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_SledGuide → Asset_AeroTubeLink: Named linear guide or existing Tube path, not free world translation. | continuous interior path from origin to destination | driver: resource-flow or eligible-unit transfer presentation | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Порожня активна Tube має статичну direction arrow і рідкий regulator check на end collar; не безкінечні порожні sled.
- active: Готовність / власна операційність показана окремим службовим сигналом. Порожня активна Tube має статичну direction arrow і рідкий regulator check на end collar; не безкінечні порожні sled.
- working: Construction з’єднує supports/spans по legal route; end collars затискаються навколо власної осі. Real passenger sled cue рухається за CurrentEdgeIndex/RemainingTicks, а не render speed. BrokenRoute Returning/ArrivalRecovery показують повернення/очікування, не завершене прибуття. Resource traffic — обмежений cosmetic cue pooled state, без strategic packets.
- disabled: IsOperational=false вимикає flow, лишає continuous pipe видно. ExitBlocked тримає cue біля Station; disconnected cue не проходить через зруйнований span.
- damaged: Пошкодження vent у точному hit span тільки за відомим event/location; без нього на end coupling. Destruction робить severed gap без фізичного route rerouting чи нових collision cells.
- destroyed: Пошкодження vent у точному hit span тільки за відомим event/location; без нього на end coupling. Destruction робить severed gap без фізичного route rerouting чи нових collision cells.

## 5. Units, resource inputs/outputs and transfer points
- connection · Socket_LinkStart: Runtime EndpointA route-start datum.
- connection · Socket_LinkEnd: Runtime EndpointB route-end datum.
- service · Socket_TubePath: Readonly path sampled from world.TubeRoutes.
- effect · Socket_DamageVfx: Відомий hit span або чесний end-coupler fallback.

Production roster (exact content; empty = none):



Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: 

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_LinkStart [connection]: Runtime EndpointA route-start datum. | Presentation reference only; never gameplay authority.
- Socket_LinkEnd [connection]: Runtime EndpointB route-end datum. | Presentation reference only; never gameplay authority.
- Socket_TubePath [service]: Readonly path sampled from world.TubeRoutes. | Presentation reference only; never gameplay authority.
- Socket_DamageVfx [effect]: Відомий hit span або чесний end-coupler fallback. | Presentation reference only; never gameplay authority.
- Socket_AudioPressure [presentation]: On physical Pressure assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Показувати тільки TubeTransferSystem.IsEligibleContentType; не всю Martian армію. Шлях, endpoint, footprint і topology лишаються authored SimCore.

## 7. Footprint, scale, orientation and selection
Mask 1×1 cells (2×2 world units envelope); rotatable=False; productionExit=null. Proposed hero height=0.8 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
1
```

## 8. Materials, color, physical lamps and texture requirements
Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.

- Blue and sand-red open construction, translucent Tube routes and visible mechanical actions define Martians; do not restyle them as smooth black/lime Aliens.
- Pumps, legs, runners, clamps, cranes, switches and docking platforms must expose their parent, load path and practical function.
- Lime and other transparent parts do not emit automatically; emission is reserved for route, pressure, sensor, weapon and operating-state signals.
- Silhouette, Tube walls, connections, open platforms, planted contacts and moving mechanisms remain geometry; textures may not fake them.

Geometry must carry:

- continuous transparent route
- mechanical end couplers
- visible internal sled corridor

Inherited texture requirements (not authored, not accepted here):

- {"id": "mar_open_frame_surface", "purpose": "Restrained molded variation for blue, sand-red and neutral open frames without faking connections or turning Martians into polished Alien machines.", "channels": "Tangent-space normal and linear roughness; body colors remain parametric.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 3 m repeat across connected structural frames.", "lodFallback": "Half strength at Combat; master roughness only at Strategic.", "provenance": "Project-authored procedural source informed by verified Life on Mars machinery; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_pneumatic_tube_surface", "purpose": "Controlled transparent Tube, hose and pressure-window response with readable interiors and no baked cargo or glow.", "channels": "Linear roughness, transmission control and restrained color mask; geometry defines walls, couplers and contents.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized Tube and hose UVs", "tiling": "Continuous trim along each physical route; phase remains continuous through generated spans.", "lodFallback": "Simplified transparent route with opaque end couplers at Combat; one translucent route band at Strategic.", "provenance": "Project-authored procedural/trim source informed by verified 7317 Tubes; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_mechanism_service_surface", "purpose": "Subtle functional wear and lubrication variation for pivots, claws, runners, pumps and open handling machinery.", "channels": "Tangent-space normal, linear roughness and restrained tool-contact mask; no baked structural shadows.", "resolution": "1024x1024", "texelDensity": "384 px/m at Close on mechanism islands", "tiling": "Shared trim regions aligned to mechanical travel; no per-part noise reset.", "lodFallback": "Retain broad Tool/Neutral material split at Combat; merge to Tool master at Strategic.", "provenance": "Project-authored procedural/trim source informed by audited 7313/7314/7316/7317 mechanisms; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "mar_route_signal_atlas", "purpose": "Route direction, Station identity, loading, pressure, detection and displacement-state indicators.", "channels": "sRGB color/alpha with separate linear emission mask.", "resolution": "1024x1024", "texelDensity": "Screen-space and trim atlas; not world-density bound.", "tiling": "Non-tiling stable interface IDs; directional route arrows may repeat at fixed spacing.", "lodFallback": "One route direction and one operating Signal per asset at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: Station: continuous transparent span, без control platform чи production exit. Показувати тільки TubeTransferSystem.IsEligibleContentType; не всю Martian армію. Шлях, endpoint, footprint і topology лишаються authored SimCore.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/TubeGraphSystem.cs", "fields": "TubeStation.ConnectionLimit/ConnectionCount; TubeLink.EndpointA/EndpointB/IsOperational; world.TubeRoutes", "use": "Consume route endpoints/cells; no new routing solver.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Simulation/TubeTransferSystem.cs", "fields": "TubeTransfer.State/TotalTravelTicks/RemainingTicks/CurrentEdgeIndex; IsEligibleContentType", "use": "Approaching/Queued/Loading/Travelling/Unloading/ExitBlocked/Returning/ArrivalRecovery. Passenger truth differs from cosmetic pooled-resource traffic.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.
- BLOCKING_LATER: 3750 exact hypersled/coupler details are unverified; use audited7317 grammar, no invented3750 topology.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Locate modelable 3750 evidence before assigning it any exact coupler or hypersled detail; 7317 remains the production geometry authority meanwhile.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_martians_aero_tube_link.png)
