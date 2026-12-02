# Power Coupler — T085 Design Spec

**building.ali.power_coupler · Aliens · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `a39ff17ddbcecf96d1108683b9d1f7097eedbd9bb2479cf39dc0f7b4ecdee030`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Energy
- Незалежна Energy генерація Aliens. Не підміняє Crystal Charge economy.
- Class Small; source NEW GAME CONTENT; canonical source sets 7691, 7646
- T082 packet: [building_ali_power_coupler.md](../../../../Docs/Development/M85SuperScout/Packets/building_ali_power_coupler.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.

- Authority refinement: Docs/Canon/02A_ALIEN_BIOMECHANICAL_SOURCE_RECONCILIATION.md
- Authority refinement: Content/Presentation/SuperScout/alien_biomechanical_policy.json

## 2. Proposed appearance, LEGO construction and donor allocation
7691/7646: black curved vanes та lime conduit grammar. T085 обирає дві opposed couplers на низькому three-point base.

Дві чорні дуги з нахилом до тонкого lime conductor, три короткі feet. Центральний gap відкритий, без giant crystal або reactor tower.

Inherited identity anchors:

- paired opposing black arcs
- thin central lime conductor
- low three-point landing base

Three low supports carry two opposing arcs around a narrow conductor; energy paths remain physically connected to the base.

New energy structure from 7691/7646 conduits; no generic turbine, reactor tower or free-floating orb.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: Resonance Core: два arcs і тонкий conductor, без claw-cassette/ring.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Дуги обертаються навколо lower pin hinges до operating focus angle і защіпаються у fixed stops. Під час роботи малий regulation-vane робить коротку корекцію, conductor не левітує й не розтягується. Енергія читається в одному bounded signal, не в emission всіх lime parts.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_CouplerLeft → Asset_PowerCoupler: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | construction-open to operating focus angle | driver: construction/energy state | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_CouplerRight → Asset_PowerCoupler: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | mirrored focus angle | driver: construction/energy state | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Мала несинхронна regulation-корекція, потім довга stable generation поза. Дуги лишаються впізнаваними.
- active: Готовність / власна операційність показана окремим службовим сигналом. Мала несинхронна regulation-корекція, потім довга stable generation поза. Дуги лишаються впізнаваними.
- working: Дуги обертаються навколо lower pin hinges до operating focus angle і защіпаються у fixed stops. Під час роботи малий regulation-vane робить коротку корекцію, conductor не левітує й не розтягується. Енергія читається в одному bounded signal, не в emission всіх lime parts.
- disabled: Grid brownout не вимикає власну Energy generation. Повний collapse signal лише при власному non-operational state.
- damaged: Пошкоджена дуга втрачає outer panel, destruction conductor лишається прикріпленим до base до розпаду.
- destroyed: Пошкоджена дуга втрачає outer panel, destruction conductor лишається прикріпленим до base до розпаду.

## 5. Units, resource inputs/outputs and transfer points
- out · Socket_Energy: Нижній conductor interface, abstract energy-domain output.
- service · Socket_CouplerLeft: Внутрішня кромка лівої дуги.
- service · Socket_CouplerRight: Внутрішня кромка правої дуги.

Production roster (exact content; empty = none):



Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: 

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Energy [out]: Нижній conductor interface, abstract energy-domain output. | Presentation reference only; never gameplay authority.
- Socket_CouplerLeft [service]: Внутрішня кромка лівої дуги. | Presentation reference only; never gameplay authority.
- Socket_CouplerRight [service]: Внутрішня кромка правої дуги. | Presentation reference only; never gameplay authority.
- Socket_AudioOperations [presentation]: On physical Operations assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Не показувати commitment drawer, Charge slots або пов’язаний з Crystals fuel intake.

## 7. Footprint, scale, orientation and selection
Mask 4×4 cells (8×8 world units envelope); rotatable=False; productionExit=null. Proposed hero height=1.7 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
1111
1111
1111
1111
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

- opposed black arcs
- thin central conductor
- low three-point base

Inherited texture requirements (not authored, not accepted here):

- {"id": "ali_black_hull_surface", "purpose": "Restrained molded armored-shell roughness; distinguish exterior armor from source-grounded living interior systems, without inventing wet skin or panel structure (Phase 02A).", "channels": "Tangent-space normal and linear roughness; black body color remains parametric.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space 4 m repeat across connected hull modules.", "lodFallback": "Half strength at Combat; master roughness only at Strategic.", "provenance": "Project-authored procedural source informed by verified Mars Mission Alien hulls; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_lime_conduit_surface", "purpose": "Controlled variation on lime conduits, energy rails and translucent housings while preserving their physical path.", "channels": "Linear roughness and restrained emissive mask; geometry defines every conduit.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized conduit UVs", "tiling": "Short trim regions aligned to conduit direction; no phase reset at joints.", "lodFallback": "Collapse to one bounded lime Signal strip at Strategic.", "provenance": "Project-authored procedural/trim source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_crystal_containment_mask", "purpose": "Facet-localized Charge intensity and containment contact masks without baked glow or fake crystal depth.", "channels": "Linear roughness, transmission control and separate emission mask.", "resolution": "1024x1024", "texelDensity": "Object-local crystal atlas; not world-density bound.", "tiling": "Non-tiling per approved crystal form.", "lodFallback": "One faceted Glass mass and bounded emission at Strategic.", "provenance": "Project-authored procedural crystal source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "ali_bay_state_signal_atlas", "purpose": "Launch, docking, transformation, Charge and configuration state indicators on mechanical interfaces.", "channels": "sRGB color/alpha with separate linear emission mask.", "resolution": "512x512", "texelDensity": "Screen-space and trim atlas; not world-density bound.", "tiling": "Non-tiling stable interface IDs.", "lodFallback": "One directional Signal block per active interface at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: Resonance Core: два arcs і тонкий conductor, без claw-cassette/ring. Не показувати commitment drawer, Charge slots або пов’язаний з Crystals fuel intake.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Exact 7691/7646 donor arcs require a composed-design comparison before production.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_aliens_power_coupler.png)
