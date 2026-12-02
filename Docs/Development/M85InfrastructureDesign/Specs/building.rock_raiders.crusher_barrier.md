# Crusher Barrier — T085 Design Spec

**building.rock_raiders.crusher_barrier · RockRaiders · REVIEW_PENDING · T086 NOT AUTHORIZED**

Design version: `f5d4c620364ab2a37cabeb1a0b848b78fedbe2e425faeba55ea50f9008399cfd`. No automatic director acceptance.

## 1. Confirmed canonical identity and T082 correspondence
- Anti-ground defense
- Низька промислова оборона проти наземних легких атакувальників; фізична перепона й контактний удар.
- Class Small; source NEW GAME CONTENT; canonical source sets 4950
- T082 packet: [building_rock_raiders_crusher_barrier.md](../../../../Docs/Development/M85SuperScout/Packets/building_rock_raiders_crusher_barrier.md)
- Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit.



## 2. Proposed appearance, LEGO construction and donor allocation
4950 Loader і 4958 Chain Dozer: лопата/лезо й бічні важелі; HQ: опори. Вибрано коротку горизонтальну подачу леза, не scoop-arc.

Широка низька поперечина на трьох planted pad; лезо спереду між двома бічними циліндрами, задня сервісна коробка в укритті балки.

Inherited identity anchors:

- ground-hugging reinforced barrier
- loader-derived ram or crusher face
- side hydraulic braces

A ground-hugging crossbeam carries the ram face between two wide side braces; contact force routes backward into visible foundation pads.

This is approved new content derived from Loader mechanics; no turret, projectile or bunker enclosure may be added.

**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**

Proposed distinctions: Deflector Arm: поперечна низька стіна проти довгої бокової руки.

Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.

## 3. Physical mechanism and animation character
Два паралельні штоки штовхають одне жорстке лезо вздовж коротких напрямних. Підготовка навантажує бічні шарніри, подача один раз відповідає attack event, потім повернення і важке осідання. Не стискати тверде LEGO-лезо чи фундамент.

Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.

- Pivot_CrusherFace → Asset_CrusherBarrier: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | short horizontal shove or hinged scoop arc from guarded rest to contact extreme | driver: authoritative anti-ground attack progress | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_BraceLeft → Asset_CrusherBarrier: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | small compression at visible hydraulic joint | driver: contact/recoil presentation | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.
- Pivot_BraceRight → Asset_CrusherBarrier: Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint. | small compression at visible hydraulic joint | driver: contact/recoil presentation | Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.

## 4. Construction, idle, active, working, disabled, damage and destruction
Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.

Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.

- idle: Перевірка зворотного клапана/короткий хід порожньої службової тяги; головне лезо лишається в захисній позиції. Не показувати атаки без цілі.
- active: Готовність / власна операційність показана окремим службовим сигналом. Перевірка зворотного клапана/короткий хід порожньої службової тяги; головне лезо лишається в захисній позиції. Не показувати атаки без цілі.
- working: Два паралельні штоки штовхають одне жорстке лезо вздовж коротких напрямних. Підготовка навантажує бічні шарніри, подача один раз відповідає attack event, потім повернення і важке осідання. Не стискати тверде LEGO-лезо чи фундамент.
- disabled: За даними поточного content continuous demand = 0: не нав’язувати brownout блокування. Загальний disabled лише коли авторитетна оборона неопераційна.
- damaged: Пошкодження відкриває один циліндр, ударна панель відколюється при destruction. Blocking визначає simulation, а не форма візуально впалого леза.
- destroyed: Пошкодження відкриває один циліндр, ударна панель відколюється при destruction. Blocking визначає simulation, а не форма візуально впалого леза.

## 5. Units, resource inputs/outputs and transfer points
- out · Socket_RamContact: Середина передньої площини леза, контактна дія без projectile.
- effect · Socket_ImpactVfx: Точка контакту на лезі.
- service · Socket_Service: Задня низька клапанна коробка.

Production roster (exact content; empty = none):



Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.

Research providers: 

## 6. Sockets, pivots, attachment and connection contracts
- Socket_Selection [presentation]: Ground footprint centre; fixed root; authoritative mask selection. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Health [presentation]: Above highest hero mass at current LOD; fixed readable health anchor. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_RamContact [out]: Середина передньої площини леза, контактна дія без projectile. | Presentation reference only; never gameplay authority.
- Socket_ImpactVfx [effect]: Точка контакту на лезі. | Presentation reference only; never gameplay authority.
- Socket_Service [service]: Задня низька клапанна коробка. | Presentation reference only; never gameplay authority.
- Socket_AudioHydraulic [presentation]: On physical Hydraulic assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_AudioImpact [presentation]: On physical Impact assembly; stop when source state stops. | T082 inherited; metre transform/attachment verified with actual T086 mesh.
- Socket_Lamp [presentation]: On separate physical lamp housing of fixed service face; not on whole transparent body. | T082 inherited; metre transform/attachment verified with actual T086 mesh.

Немає розворотної башти. Короткий рух леза не збільшує дальність чи відштовхування понад канон.

## 7. Footprint, scale, orientation and selection
Mask 3×1 cells (6×2 world units envelope); rotatable=True; productionExit=null. Proposed hero height=0.8 cells, pending actual fit.

T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.

Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.

Mask rows (unchanged):

```text
111
```

## 8. Materials, color, physical lamps and texture requirements
Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.

- Clean molded polymer uses the accepted M7 master material and does not require photographic albedo.
- Dark turquoise and industrial gray carry the largest areas; hazard yellow and translucent neon green remain functional accents.
- Chrome/silver is restricted to drills, cutters, clamp faces and other high-wear tools.
- Baked lighting, fake silhouette structure, per-brick texture phase resets and illegible micro-noise are prohibited.

Geometry must carry:

- low barrier thickness
- ram/scoop face
- hydraulic braces and foundation pads

Inherited texture requirements (not authored, not accepted here):

- {"id": "rr_heavy_frame_surface", "purpose": "Subtle large-scale molded/painted industrial surface variation on broad frames without drawing false seams.", "channels": "Tangent-space normal plus linear roughness; body color remains a material parameter.", "resolution": "2048x2048", "texelDensity": "256 px/m at Close", "tiling": "Shared model-space field, 4 m repeat; no per-part phase reset.", "lodFallback": "Half strength at Combat; disabled at Strategic in favor of master-material roughness.", "provenance": "Project-authored procedural source; human review required before production use.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_tool_wear", "purpose": "Directional scuff and cutting wear on drill, scoop, cutter and clamp contact surfaces only.", "channels": "Linear wear mask, tangent-space normal and roughness variation; no baked highlights.", "resolution": "1024x1024", "texelDensity": "512 px/m on localized tool UVs", "tiling": "Non-tiling trim/atlas regions aligned to the mechanical wear direction.", "lodFallback": "Normal and fine mask removed at Strategic; Tool material and silhouette remain.", "provenance": "Project-authored procedural source informed by the official tool surfaces; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_hazard_and_service_decals", "purpose": "Hazard stripes, service arrows, bay limits, lift points and restrained equipment labels.", "channels": "sRGB RGBA decal atlas; alpha is coverage, never shadowing.", "resolution": "1024x1024", "texelDensity": "Minimum 256 px/m on readable Close/Combat labels", "tiling": "Atlas placement only; stripes may repeat along authored straight runs without stretching.", "lodFallback": "Keep only broad hazard bands at Combat; remove text and micro-labels at Strategic.", "provenance": "Project-authored vector master exported to raster; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}
- {"id": "rr_console_and_signal_atlas", "purpose": "Geological readouts, service-state lamps and operational signal faces.", "channels": "sRGB color/alpha plus separate linear emission mask; transparent polymer is not automatically emissive.", "resolution": "512x512", "texelDensity": "Screen-space authored atlas; one texel density is not applicable.", "tiling": "Non-tiling atlas with stable panel IDs.", "lodFallback": "Replace screens with one bounded Signal or Lamp color block at Strategic.", "provenance": "Project-authored vector/procedural source; human review required.", "state": "SPECIFIED_NOT_AUTHORED"}

## 9. Production geometry and LOD/performance
After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.

T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.

Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.

Asset-specific hero retention: Deflector Arm: поперечна низька стіна проти довгої бокової руки. Немає розворотної башти. Короткий рух леза не збільшує дальність чи відштовхування понад канон.

## 10. Existing events/state bindings and unavailable readouts
Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.

- {"authority": "AVAILABLE_PRESENTATION_SNAPSHOT", "source": "SimCore/Runtime/Presentation/PresentationSnapshot.cs", "fields": ["ContentType", "Owner", "Position", "Orientation", "BuildingWidth", "BuildingHeight", "IsConstructionSite", "ConstructionProgressBasisPoints", "IsEnergyConsumer", "IsPowered", "HasHealth", "CurrentHitPointsRaw", "MaximumHitPointsRaw", "LastDamageTick", "IsDestroyed", "DestructionProgressBasisPoints", "NonBlockingDebrisTicks", "PersistentDebris"], "use": "Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload."}
- {"authority": "EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT", "source": "SimCore/Runtime/Ecs/Components.cs", "fields": "WeaponState.FireSequence/LastFiredTarget/WeaponProfile; Stability where applicable", "use": "Existing state types are not proof of building weapon registration. Infrastructure fire/target/eligibility binding needs later audit; idle fallback now.", "limitation": "Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read."}

## 11. Dependencies and genuinely unresolved evidence
- BLOCKING_LATER: Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.
- BLOCKING_LATER: Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.
- DIAGNOSTIC: 4958 Chain Dozer is a canon-listed motif; no separate audited4958 geometry in this packet. Use4950 audited loader construction as primary.

Inherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):

- Greybox review must choose horizontal shove versus short scoop arc based on silhouette clarity; both preserve the same canon contact behavior.

BLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.

## 12. Single shared review and production boundary
ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.

[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.

- [T082 reference/comparative appearance; not T085 accepted target or production geometry](../../../../Docs/Development/M85SuperScout/Silhouettes/FullV2/Renders/building_rock_raiders_crusher_barrier.png)
