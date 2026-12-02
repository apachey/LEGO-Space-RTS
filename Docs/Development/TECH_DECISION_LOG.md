# LEGO SPACE RTS — TECHNICAL DECISION LOG

This file records implementation-level technical decisions.

It does NOT override or replace Docs/Canon/.

If an implementation decision conflicts with canonical design or architecture,
the conflict must be escalated before implementation.

---

## Current engine amendment

Godot 4.7.1-stable .NET is the current engine host.

C# remains the implementation language.

SimCore remains engine-independent and authoritative for gameplay simulation.

The previous Unity-specific host decision is superseded only at the
engine-integration layer.

---

## 2026-08-09 — Repository-local development harness

- Local automation discovers the exact Godot 4.7.1-stable .NET executable, with `GODOT_BIN` retained only as an explicit fallback.
- Project targets remain unchanged. `global.json` declares .NET 8 as the minimum SDK line and permits later installed SDK majors; local scripts opt `net8.0` tools into major runtime roll-forward when a native .NET 8 runtime is absent.
- Fast verification runs all independent stages and reports every executed `PASS`, `FAIL`, or `SKIPPED` result instead of stopping at the first defect. Full verification adds the documented Phase 10 repeated determinism, replay, snapshot, stress, content-regeneration, and macOS export checks.
- Godot/macOS integration remains authoritative on the local Mac. Pull Request CI covers only portable source/content validation and engine-independent .NET/SimCore execution.
- Repository Git hooks are opt-in through `tools/setup-git-hooks.sh`; normal implementation commits cannot include `Docs/Canon/`, and direct pushes to remote `main` require an explicit human override.
- The imported `Tools/` directory is normalized to lowercase `tools/` so the documented commands work identically on macOS and case-sensitive CI filesystems.

These are implementation workflow decisions only. They do not change game canon or authoritative simulation rules.

---

## 2026-08-09 — M2 bounded cohort reflow and Heavy-first local resolution

- Multi-unit Move commands carry a minimal per-unit `FormationIntent`: command
  cohort ID, shared anchor/heading, deterministic slot, footprint spacing,
  current column count and last reflow tick. No persistent traffic manager,
  passage coordinator or future movement scheduler is introduced.
- Authoritative snapshot format advances from v1 to v2 so active and queued
  formation intent survives save/restore and participates in state hashing.
- A cohort may reflow at most once per canonical three-second non-progress
  interval. Reflow narrows columns; an impractical exact slot may settle at the
  mover's current legal position only after it has reached the calculated
  formation envelope around the command anchor.
- Local candidate selection is deterministic Heavy-first by footprint, then
  Entity ID. A lower-priority mover evaluates sidestep/turn-around escape
  against a briefly waiting right-of-way mover; a bounded final safety pass
  cancels unsafe steps after all local choices are known.
- The M2 blocking fixture uses 24 mixed movers: two ten-unit constrained-route
  cohorts plus dedicated Small/Huge pairs for controlled opposing-friendly
  traffic and Excavatable route refresh. This preserves every Phase 09B gate
  requirement without turning the fixture into a general 12-vs-12 traffic
  scheduling benchmark.

These are implementation decisions within Movement Architecture v2 and do not
change gameplay canon.

---

## 2026-08-09 — M3 deterministic resource-node foundation

- M3 begins with dependency task T030 only. Worker job acquisition, mining
  cadence, payload carrying and delivery remain T031 rather than being folded
  into the resource-node component.
- Canonical Ore definitions use stable IDs and the Phase 04 capacities: Small
  600, Standard 900, Rich 1,350 and Deep contested seam 2,400. All use finite
  depletion; authored model thresholds expose readable full, reduced, low,
  critical and exhausted presentation states without hidden yield modifiers.
- The prototype map authors two Standard deposits per starting side for the
  canonical 1,800 safe starting Ore. Resource nodes are neutral heterogeneous
  ECS entities rather than stationary movement agents.
- Content format v3 and compiled-map format v2 add resource definitions and
  authored node spawns. Their readers retain compatibility with content v2 and
  map v1 respectively.
- Snapshot format v3 adds an ordered component mask per entity so authoritative
  snapshots can represent both movers and resource nodes. The reader retains
  M2 snapshot-v2 compatibility; resource capacity, remaining amount and model
  thresholds participate in deterministic state hashing.

These are implementation decisions within the approved M3 architecture and do
not change gameplay canon.

---

## 2026-08-09 — M3 deterministic worker harvesting and hauled-resource boundary

- T031 adds a queueable entity-targeted Harvest command. Only authoritative
  Worker entities can accept it; mixed selections leave non-workers unchanged.
- Basic Crew use the canonical 30-tick / 1.5-second Ore cadence and eight-Ore
  payload. Task phase, extraction progress, resource/receiver targets and cargo
  are ECS state rather than presentation timing.
- Outside the later Worksite-service implementation, Crew physically return
  full or final partial loads to the nearest owned HQ receiver. One starting HQ
  receiver is authored per player; no resource teleports and no player-issued
  hauler micro or persistent logistics manager is introduced.
- Receiver inventory is stored as hauled-but-unprocessed material. T031 does
  not create a spendable bank; T032 owns banking and whole-system conservation
  from finite deposits through carried, hauled and processed states.
- Snapshot format v4 / simulation protocol v2 add Worker, ResourceCarrier and
  ResourceReceiver state plus queued entity targets. Readers retain snapshot
  v2/v3 compatibility. Compiled-map format v3 adds authored starting receivers
  while retaining v1/v2 reads.
- Prototype content format v4 stores the canonical Crew extraction cadence and
  carry capacity in compiled gameplay metadata; the v2/v3 readers apply the
  same canonical baseline when loading older Worker definitions.

These are implementation decisions within the approved M3 economy and Rock
Raider resource-flow canon. They do not change gameplay canon.

---

## 2026-08-10 — M3 local resource banking and conservation boundary

- T032 models processed Ore as an authoritative local `ResourceBank` component
  on each receiver rather than a universal player wallet. This preserves the
  later Worksite connectivity and pool-split rules without implementing the
  T049 Worksite graph early.
- Banking executes in stable Entity ID order before harvesting. Material
  delivered during a tick therefore remains explicitly hauled at the receiver
  until the next tick, when the complete waiting amount moves into that local
  processed reserve.
- Canon specifies HQ emergency receiving but no separate numerical HQ
  processing cadence. T032 therefore does not invent an Ore-per-second rate;
  mature Ore Processing Plant throughput remains later approved work.
- Conservation diagnostics measure raw deposit remainder, carried payload,
  hauled receiver inventory and processed reserves as one closed quantity.
  Construction spending and reservation are excluded until T033 introduces
  their authoritative transaction boundary.
- Snapshot format v5 / simulation protocol v3 add resource-bank state.
  Snapshot v2-v4 reads remain supported; legacy receivers are upgraded with an
  empty local bank during load so they continue under current simulation rules.

These are implementation decisions within approved M3 resource-flow canon.
They do not change gameplay canon.

---

## 2026-08-10 — M3 authoritative construction placement boundary

- T033 compiles explicit footprint masks, rotation, Ore/Energy cost, build
  ticks and authored production-exit reservations for the four first-playable
  Rock Raider buildings. Rectangular prototype masks use the same data path as
  future non-rectangular structures.
- A Build command contains the final Stable Content ID, integer build-cell
  anchor, legal 90-degree orientation and candidate builders. SimCore
  revalidates builder ownership/eligibility, completed-HQ prerequisite,
  terrain/elevation, occupancy, resource access, production exit and local Ore
  affordability in deterministic Entity ID order.
- A valid order creates the Construction Site with its final Entity ID and
  immediately applies its final footprint to authoritative map topology. T034
  will progress that same entity to a completed building rather than spawning
  a replacement.
- Full Ore cost moves from one nearest eligible local reserve into the site's
  reservation. Conservation includes this reserved state. Cancelling an
  unstarted site returns the reservation in full and releases the footprint.
- Starting HQ reserves contain the canonical 500 processed Ore from Phase 04,
  so the first approved building can be placed immediately rather than making
  T033 depend on an unintended pre-build harvesting delay.
- Energy costs are compiled and retained on Construction Sites, but are not
  rejected against an Energy Domain before the scheduled T037 implementation.
  This staged enforcement keeps T033 playable without inventing a temporary
  energy wallet or implementing T037 early.
- Starting HQs now own their canonical 8x8 gameplay footprints. Crew delivery
  targets the accessible building perimeter, preserving physical hauling after
  the HQ becomes navigation-blocking.
- Snapshot format v6 / simulation protocol v4 add Building and
  ConstructionSite state plus Build command fields. Replay format v2 adds the
  same command payload; current readers retain prior snapshot/replay support.

These are implementation decisions within approved M3 construction canon.
They do not change gameplay canon.

---

## 2026-08-10 — M3 deterministic construction jobs and commitment

- T034 adds the canon-listed Builder component rather than extending Worker
  harvesting state into a second responsibility. A Builder owns one active
  Construction Site target and may queue additional Construct orders in the
  existing per-unit deterministic command queue.
- Construction begins only when an assigned Crew reaches the accessible edge
  of the site's already-reserved footprint. One Crew contributes one work tick
  per simulation tick, matching the compiled canonical build time; additional
  eligible Crew contribute in stable Entity ID order.
- The first physical work tick commits exactly 20% of Ore (integer costs round
  upward to avoid under-commitment). The remaining 80% is consumed by an
  integer cumulative-progress formula, eliminating fractional accumulation and
  guaranteeing the full cost is consumed on the final tick.
- Started cancellation refunds all still-reserved Ore plus integer 50% of
  consumed Ore. Unstarted cancellation retains the T033 full-refund behavior.
- Completion removes ConstructionSite state and changes Building state to
  Completed on the same Entity ID. No replacement entity or presentation-only
  completion timer is introduced.
- Snapshot format v7 / simulation protocol v5 add Builder state and consumed
  construction Ore. Replay v3 recognizes contextual AssistConstruction while
  retaining v1-v2 reads; snapshot readers retain v2-v6 compatibility.

These are implementation decisions within approved M3 construction canon.
They do not change gameplay canon.

---

## 2026-08-10 — M3 deterministic production queues and spawn boundary

- T035 adds one fixed-capacity authoritative `Production` component per
  completed producer. Its eight queue slots retain Stable Unit ID, local
  funding reserve, Ore commitment, Energy/Crystal requirements, reserved OC
  metadata and tick progress without introducing an unordered collection.
- Queue acceptance withdraws the full Ore cost from the nearest eligible owned
  local reserve in deterministic distance/Entity-ID order. Operations Capacity
  and Energy requirements are retained but not enforced before their scheduled
  T036 and T037 systems.
- Only the active first item advances. Completion validates the producer's
  compiled exit footprint, checks deterministic candidate positions and
  creates a short-lived reservation within the production-system tick before
  spawning the entity. A blocked completion remains at zero ticks in the
  facility and retries without speculative entity creation.
- Produced entities use compiled movement, footprint, selection, vision and
  Worker/Builder metadata. A legal rally becomes a normal authoritative Move
  command; a produced Crew rallied directly to an Ore node enters the existing
  authoritative harvesting flow.
- Snapshot format v8 widens the component mask to 32 bits and adds Production
  state. Snapshot v2-v7 readers remain supported and attach empty queues to
  legacy completed producers. Simulation protocol v6, replay v4 and prototype
  content v6 carry the corresponding command and production-definition data.

These are implementation decisions within approved M3 production canon. They
do not change gameplay canon.

---

## 2026-08-10 — M3 derived Operations Capacity and canonical opening

- T036 stores canonical OC cost on compiled mobile-unit definitions and OC
  provision on compiled building definitions. Production metadata must match
  its produced unit's OC value, preventing queue and active-state disagreement.
- Per-player `active / reserved / maximum` is a derived authoritative cache.
  Stable Entity ID iteration sums active units, all fixed production-queue
  reservations and completed provider buildings, then clamps maximum to the
  canonical competitive ceiling of 100.
- Production re-derives OC before each order, so several commands accepted in
  one tick observe earlier reservations. A rejected over-cap order does not
  withdraw Ore. Completion naturally changes reserved OC into active OC because
  the queue item is removed only after the new entity is created.
- Derived OC is not duplicated in snapshot bytes. Snapshot v8 already preserves
  every authoritative input — entity content identity, ownership, buildings and
  production queues — and recalculates the cache after load. This keeps protocol
  v6 compatible while ensuring deterministic restore and continuation.
- The M2 DEV map retains its authored 18/8 mixed movement cohorts for headless
  engineering gates. The player-facing Godot composition now uses a separate
  scenario construction path over the same compiled map geometry/resources,
  replacing only the opening mobile roster with the approved canonical six Crew
  per player. Each starting HQ therefore presents the canonical `6 / 16 OC`.

These are implementation decisions within approved M3 Operations Capacity and
opening-roster canon. They do not change gameplay canon.

---

## 2026-08-10 — M3 deterministic Energy Domain foundation

- T037 adds authoritative Energy Domain and domain-membership components.
  Starting HQs root separate domains with the canonical 120 stored Energy,
  150 reserve capacity and +2 E/s auxiliary generation. Construction Sites
  inherit the funding HQ's domain; a completed expansion HQ becomes a new
  independent domain. T049 remains responsible for later Worksite-zone graph
  overlap, merge and split behavior.
- Compiled building metadata supplies generation, reserve capacity and
  continuous demand. Domain totals are recalculated only on topology/content
  events such as initialization and building completion; the normal 20 Hz
  system updates only cached domains. A deterministic raw fixed-point remainder
  makes every 20 ticks equal the exact integer E/s rate.
- Construction now reserves its full one-time Energy cost with Ore. Physical
  work commits the same canonical 20% initial share and progressive 80%; cancel
  refunds all unspent Energy plus half of consumed Energy. Production withdraws
  its one-time Energy cost before accepting a queue item and leaves Ore untouched
  when Energy is insufficient.
- A deficit drains reserve to zero, but T037 does not disable structures.
  Deterministic priority grouping and powered/unpowered effects remain the
  separately scheduled T038 Brownout task.
- Snapshot format v9 / simulation protocol v7 persist domain reserve,
  membership, cached flow and construction Energy commitment while retaining
  v2-v8 reads. Prototype content v8 adds canonical Rock Raider generation,
  reserve-capacity and demand values.

These are implementation decisions within approved M3 Energy canon. They do
not change gameplay canon.

---

## 2026-08-10 — M3 deterministic Brownout ordering and state

- T038 adds a per-consumer authoritative `PowerState` with persistent
  High / Normal / Low priority. Completed consumers are ordered first by their
  compiled canonical functional class, then player priority, then Entity ID.
  Each consumer is either fully powered or disabled; no fractional allocation
  or presentation-owned shutdown decision is permitted.
- Recalculation is event-driven: domain topology/metrics, reserve crossing zero,
  refunds and priority commands recalculate the powered set. The normal 20 Hz
  Energy tick consumes only cached powered demand during Brownout. A transition
  revision and event kind change once when the Brownout or powered set changes,
  preventing repeated per-tick alert events.
- An unpowered Vehicle Service Bay retains its production queue and exact tick
  progress; an unpowered Ore Processing Plant retains delivered pending Ore
  until processing resumes. Field units remain outside the building-power
  component and therefore remain controllable as required by canon.
- Snapshot format v10 / simulation protocol v8 add powered state and Brownout
  domain fields. Replay v5 and command serialization add authoritative priority
  changes plus a development-only reserve-drain command. Prototype content v9
  carries the canonical functional classes. Existing snapshot v2-v9 and replay
  v1-v4 reads remain supported.

These are implementation decisions within approved M3 Brownout canon. They do
not change gameplay canon.

---

## 2026-08-10 — M3 Basic HUD hierarchy and developer-tool separation

- T039 introduces the first player-facing Phase 07/08 HUD skeleton in the
  Godot presentation layer: top resources/OC and one bottom selection/state
  area. It does not move gameplay authority out of SimCore or add a second
  source of economic truth.
- The compact Energy display uses aggregate reserve, capacity, generation,
  demand and net rate. Its popover exposes the current prototype domain without
  turning permanent HUD space into a domain spreadsheet. Domain-count and
  segmentation presentation remains dependent on the later T049 topology.
- Energy priority is deliberately contextual. Its controls are instantiated in
  the selected-building status panel and hidden unless the selection contains
  an owned Energy consumer. Brownout alerts describe the domain-level cause;
  individual building state remains local. This preserves the canon requirement
  that normal priority adjustment is rare rather than routine macro labor.
- Existing engineering metrics, navigation overlays and destructive Brownout
  trigger remain available through a hidden F8 developer panel. All developer
  overlays default off. Normal Move feedback is a small unnumbered translucent
  ring with a bounded lifetime rather than a numbered marker or permanent path.
  They no longer compete visually with the economy display or represent
  intended player interaction frequency.
- The separate permanent Production panel was removed after human HUD review.
  A portrait/view slot is reserved inside the unified selection area, while
  production actions and the facility queue appear contextually only when the
  relevant building is selected. This retains the implemented M3 interaction
  without implying that production deserves permanent global screen space. The
  contextual column retains its width while hidden. Human review clarified
  that the residual HQ-selection defect is vertical growth of the bottom panel
  beyond its intended bounds rather than horizontal reflow; it remains accepted
  non-blocking UI polish and is not considered fixed by the width reservation.
- The fixed-size Label3D construction percentage is rejected: Godot scales that
  mode as if the camera were one world unit away, producing a giant blurred
  billboard in the strategic camera. World presentation uses a compact bar;
  exact progress remains in the selection panel. Dedicated construction visual
  smoke protects this boundary.
- Explored fog must eventually render per-player last-known resource/structure
  records, not current hidden SimCore state. The present stateless presentation
  snapshot continues to omit those entities until a separately reviewed,
  serialized knowledge model is implemented with multiplayer fog filtering.
- T039 does not pre-implement the later minimap, complete 3×4 command grid, F3
  production drawer, full queue editing or final faction art. Runtime smoke and
  static validation instead protect the Basic HUD anchors and hidden developer
  boundary appropriate to this milestone.

These are implementation decisions within approved M3 HUD and UX canon. They
do not change gameplay canon.

---

## 2026-08-10 — M4 deterministic targeting authority and priority order

- T040 adds authoritative `Targetable` and `Targeting` components. Target class,
  ground/true-air layer, semantic role flags, legal target masks, acquisition
  radius and current target live in SimCore; Godot only performs visible-object
  hit testing and presents the resulting target ring.
- Acquisition runs after visibility/LoS in the locked 20 Hz system order and
  queries the existing deterministic spatial buckets. Candidates must be alive,
  visible, hostile and legal for the attacker's layer/class masks. Canonical
  role priority is resolved before distance, with Entity ID as the final tie.
- Direct Attack is a queueable versioned command. It overrides automatic
  priority while legal and is cleared on target loss or loss of shared-player
  visibility, preventing exact through-fog tracking. T040 does not invent
  weapon firing, damage or a temporary chase authority; those remain scheduled
  M4 systems.
- Snapshot format v11 / simulation protocol v9 add the two combat components;
  replay v6 admits Attack commands and queued Attack orders; prototype content
  v10 carries canonical first-playable target metadata. Existing supported
  snapshot and replay readers remain intact.

These are implementation decisions within approved M4 targeting and combat UX
canon. They do not change gameplay canon.

---

## 2026-08-10 — M4 authoritative weapon readiness and firing events

- T041 adds compiled `WeaponDefinition` records and per-entity authoritative
  `WeaponState`. The state records the stable weapon profile, remaining cooldown,
  monotonic firing sequence and last fired target/tick. Godot consumes the
  sequence for a short muzzle flash but never authorizes firing.
- Weapons execute after T040 targeting in stable Entity ID order. Each 20 Hz
  step advances an active cooldown, then a ready weapon revalidates target
  legality, shared visibility, exact fixed-point range, minimum range and combat
  LoS before emitting a firing event and starting the full canonical cooldown.
  Readiness is retained while no eligible in-range target exists.
- Prototype content v11 defines the canonical first-playable weapon profiles:
  Crew 24 ticks, Hover Scout 30, Loader Dozer 27 and Chrome Crusher 32. Damage,
  type and delivery metadata are compiled now for later common resolvers, but
  T041 applies no HP change. The built-in catalog uses the compiler's canonical
  stable-key ordering so identical built-in and compiled definitions produce
  the same compatibility hash.
- Snapshot format v12 / simulation protocol v10 persist weapon readiness and
  firing history while retaining supported v2-v11 readers. Replay remains v6
  because no command representation changed.
- T041 does not create projectile records, resolve damage/armor, implement
  contact approach slots/facing/moving-contact rules or add combat chase. Those
  remain T042-T044 and cannot be inferred from the presentation flash.
- The game director explicitly deferred rather than accepted the human T040
  interaction gate so automated T041 work could proceed on a stacked branch.
  Both human gates remain pending before T042 begins.

These are implementation decisions within approved M4 weapon and combat-system
canon. They do not change gameplay canon.

---

## 2026-08-11 — M4 shared transformation foundation and roster rollout boundary

- Phase 03/06 canon distinguishes player-facing tactical transformations from
  deployment, Mission Refit, automatic machinery and visual-only folding. The
  canonical state-change roster currently includes MX-41 Switch Fighter, Solar
  Explorer, MT-201 Ultra-Drill Walker, ETX Alien Strike, ETX Alien Infiltrator,
  Red Planet Protector and Excavation Searcher. Physical transformability by
  itself does not create another command.
- The official LEGO instruction archive corroborates the source-set identities
  and physical models behind this roster: 7647 MX-41 Switch Fighter, 7646 ETX
  Alien Infiltrator, 7693 ETX Alien Strike, 7649 MT-201 Ultra-Drill Walker,
  7315 Solar Explorer and 7316 Excavation Searcher. Gameplay states, timings and
  roles remain governed by project canon rather than inferred from packaging.
- T048 therefore implements one reusable, data-driven authoritative state
  machine and proves it end-to-end with MX-41 instead of cloning seven unit-
  specific transform systems or prematurely adding the unimplemented roster.
  Each later unit supplies its own two mode bundles, duration, cancellation,
  target-layer and lock data while specialized consequences remain owned by
  their scheduled systems: Forward Service, siege/deployment, Surge,
  Stability/Sweep and Brace/Clamp.
- Cancellation retains the actual normalized progress already reached and
  reverses that presentation over the canonical rollback duration. It never
  changes the source mode early or visually snaps to its source height.

These decisions apply the approved Phase 03/06/07/09 transformation architecture
without changing gameplay canon.

---

## 2026-08-11 — M5 T049 deterministic Worksite graph and local-pool access

- The game director explicitly advanced the task sequence from merged M3 to
  M5 T049. This defers but does not complete or remove M4 T040-T048.
- Worksite service radius is compiled building metadata: Rock Raiders HQ is 18
  build cells and Vehicle Service Bay is 12. Completed nodes connect only when
  same-owner circular service zones overlap. The lowest Entity ID is the stable
  component root, so insertion order cannot change component identity.
- Graph recomputation is event-driven. It runs for scenario initialization and
  building lifecycle events, not every simulation tick. Cached WorksiteNode,
  WorksiteMember and WorksiteComponent state is authoritative, hashed and
  serialized.
- Processed Ore remains in its physical HQ ResourceBank. Accessibility is a
  component query rather than a global wallet. Orders may debit several local
  banks within one connected component, choosing the nearest funding endpoint
  and then stable Entity-ID order. Cancellation refunds return to that funding
  endpoint; disconnected components are never combined.
- Energy Domain identity follows Worksite component identity. Merge adds the
  prior component reserves. Split apportions raw fixed-point reserve by the
  surviving local reserve capacity in deterministic root order, assigning the
  integer remainder to the last stable component. This conserves represented
  Energy exactly while keeping local generators/capacity with their buildings.
- The exact capacity of Phase 04's promised short local buffer for a component
  with no surviving reserve-capacity structure is not canonically specified.
  T049 does not invent that balance value; it remains a required decision before
  later destruction gameplay can create that edge state.
- The Basic HUD chooses the selected structure's Worksite when possible and
  otherwise the first stable player component. It shows component-local Ore and
  Energy plus total component count, while SimCore remains authoritative.
- Snapshot v11 / simulation protocol v9 / replay v6 add Worksite topology.
  Prototype content schema and binary format v10 add service radius with legacy
  defaults for prior compiled content.

These decisions implement existing Phase 04/09 Worksite canon. They do not
change gameplay canon.

---

## 2026-08-11 — M5 T050 authored Excavatable topology boundary

- Each authored Excavatable Feature now has a stable key, canonical terrain
  class, required-Energy metadata, visual-profile ID, local navigation mask and
  explicit post-opening buildability. The prototype feature is a 25-Energy
  Fractured Rock Wall whose opened route remains non-buildable; this preserves
  Phase 05's rule that excavation and buildability are orthogonal layers.
- The dense MapGrid remains the authoritative pathing/LoS raster, while a
  deterministic ECS Excavatable component provides the feature's authoritative
  gameplay identity and Blocked/ActiveExcavation/Open state. Scenario creation
  binds map features to entities in ascending authored feature-ID order.
- Opening is one-way and idempotent. A successful transition removes the
  Excavatable, Impassable and GroundOccluder flags, increments topology exactly
  once, rebuilds only the affected HPA clusters plus their existing one-cluster
  neighbor halo, and invalidates only spatially affected route corridors.
  Opened ground has no faction ownership restriction.
- T050 implements the scheduled topology/local-rebuild slice. It deliberately
  does not invent per-machine progress rates or an exact excavation duration
  within canon's 15–35 / 30–60 second ranges. The existing F9/debug command is
  retained as the deterministic completion trigger until the separately scoped
  excavation execution/order layer has approved exact timing and eligibility
  data.
- Snapshot v12 / simulation protocol v10 / replay v7 add authoritative feature
  components and full map-feature metadata. Compiled map/source schema v4 adds
  the same metadata while readers retain legacy compiled maps and snapshots.

These decisions implement existing Phase 05/09 excavation-topology canon. They
do not change gameplay canon.

---

## 2026-08-15 — M4/M5 integration format boundary

- The independently developed and accepted M4 and M5 branches both used
  snapshot format 19 / simulation protocol 17 for different binary layouts.
  The combined implementation therefore writes snapshot format 20 / protocol
  18 and replay format 15.
- Snapshot format 20 uses a 64-bit entity-component mask so the complete M4
  combat/transport/transformation state and M5 worksite/excavation/refit/
  resonance state have non-overlapping authoritative bits.
- The reader preserves the merged M4 snapshot 19 / protocol 17 layout as the
  public predecessor. The unmerged, branch-only M5 format-19 layout and replay
  versions 7–14 are intentionally not treated as compatible public formats.
- M4 command identifiers 11–15 remain stable. M5 commands receive identifiers
  16–18 in the combined protocol.
- Combined prototype content writes binary format 16 / source schema 15; the
  format-15 reader remains compatible and supplies canonical legacy Worksite
  service radii for M4-era compiled content.

This is an approved serialization/protocol integration decision. It does not
change gameplay canon.

---

## 2026-08-20 — Pre-M6 immutable endpoints and bounded formation arrival

- The game director approved the StarCraft-like command model in which one
  multi-unit Move creates a legal endpoint cloud and assigns every selected
  unit one immutable final endpoint immediately.
- Canonical role bands remain intact. Within a role band, deterministic
  minimum-total-distance matching chooses endpoints with Entity ID as the final
  tie-break.
- The approved formation-arrival sequencer is limited to the destination zone.
  Later rows may use deterministic temporary route goals until earlier rows
  complete, but `NavigationAgent.Target` remains the final endpoint and is never
  replaced by a staging or current-position value.
- Temporary arrival goals are derived from serialized FormationIntent every
  tick. They add no persistent manager state and require no snapshot, protocol,
  replay or content-format change.
- This decision does not approve a portal-flow controller, passage scheduler,
  direct authoritative position pushing, or an external movement dependency.
- The sequencer restores the honest representative 24-mover M2 scenario to
  PASS, but it does not satisfy the separate legal 60-mover mid-route traffic
  gate. That remaining architecture is not approved by this entry.

This is an approved bounded movement-architecture decision. It does not change
gameplay canon.

---

## 2026-08-20 — Pre-M6 bounded local-pressure experiment rejected

- After the legal 60-mover fixture isolated a mid-route traffic/yield failure,
  the game director approved one final clean-room experiment inside the existing
  local-separation candidate scorer.
- The experiment added no persistent state or subsystem: stuck movers weighted
  existing legal candidates by nearby friendly pressure and could use at most a
  two-times local corridor-deviation window. Normal movement integration,
  terrain legality and Heavy priority remained authoritative.
- Release build, focused movement regressions and the honest representative M2
  acceptance remained green, but first-phase stress completion stayed 4/60.
  Deadlocks increased from 43 to 47 and oscillations from 3,504 to 12,831.
- The experiment was rejected and removed. It is not an accepted architecture
  and must not be resurrected by tuning weights or widening the corridor again.
- Canon at the time made the preserved 60-mover stress blocking before **M6
  networked 1v1 acceptance**, not before M6 implementation started. The
  verified endpoint/arrival work could therefore be integrated and M6
  development begin. The later M6 closeout entry supersedes that milestone
  assignment.
- A further traffic-coordination architecture still requires separate approval.
  Accepting M6 while the stress remains red would instead require an explicit
  canon amendment to the gate classification.

This records a rejected technical experiment and the resulting stop boundary.
It does not change gameplay canon.

---

## 2026-08-20 — M6 T058 Godot ENet raw-packet carrier

- Phase 09A replaces T058's obsolete Unity Transport wording with a Godot
  packet carrier. Godot 4.7.1 `ENetMultiplayerPeer` is used directly for raw
  packets; the project does not use node RPCs as gameplay authority.
- The T058 server carrier accepts at most two clients. The two-connection limit
  is configured at ENet host creation and new connections are refused while
  both slots are occupied.
- Three logical channels preserve the canonical transport separation:
  reliable ordered for future commands/control, unreliable sequenced for future
  regular snapshots and reliable bulk for future manifests/reconnect payloads.
  T058 carries opaque byte arrays only and assigns no gameplay meaning to them.
- The normal verification harness starts the production dedicated host on a
  loopback UDP port, connects two ENet clients, validates distinct peer IDs and
  exchanges targeted packets through every logical channel.
- T059 owns command decoding/validation/authority. T060 owns snapshot cadence,
  deltas and acknowledgment baselines. Neither is implemented by this carrier.

This implements the approved Godot transport boundary without changing
gameplay canon or SimCore command semantics.

---

## 2026-08-20 — M6 T059 project-owned server command authority

- A versioned project-owned command protocol now rides T058's reliable-ordered
  ENet channel. It defines a server session welcome, bounded command request and
  deterministic accepted/rejected acknowledgment; ENet still has no gameplay
  authority and T060 snapshot packets remain separate.
- The server assigns the first two peers distinct player slots and
  cryptographically random nonzero session tokens. Client-supplied player slots
  and execution ticks are never authoritative.
- A fresh session begins at client sequence 1 and accepts exactly the next
  sequence. Authenticated rejected commands consume their sequence, duplicates
  cannot execute twice, and a new session token resets the sequence boundary.
- Security rate limiting is bounded at 64 authenticated command attempts per
  authoritative simulation tick per session. This is a transport-abuse ceiling,
  not a gameplay balance rule.
- Validation rejects malformed/version-incompatible/oversized packets, debug
  commands, unsorted or duplicate Entity IDs, missing or foreign entities,
  ineligible command sources, hidden or illegal targets and the implemented
  resource, Energy/Charge, technology, state, placement and Forward Service
  failures. Authoritative gameplay systems still revalidate mutable legality
  when the accepted command executes.
- A valid request is reconstructed with the bound server player slot and the
  next legal 20-Hz simulation tick before entering the existing deterministic
  `CommandBuffer`. Offline `CommandEnvelope`, snapshot format 20, simulation
  protocol 18, replay format 15 and content format 16 remain unchanged.
- The dedicated-server entry now loads compiled authoritative gameplay data and
  advances SimCore without rendering. The normal verification harness exercises
  the real carrier with two clients, three accepted commands and six rejected
  forgery/replay/malformed/debug cases.

This implements approved T059 authority and security requirements. It changes
no gameplay canon and deliberately leaves state replication to T060.

---

## 2026-08-20 — M6 T060–T061 acknowledged snapshots and recipient knowledge

- The authoritative 20-Hz host publishes state every two ticks on the
  unreliable-sequenced channel. Each client acknowledges the newest applied
  snapshot on reliable-ordered transport; the server only delta-encodes against
  a retained, explicitly acknowledged baseline.
- Structural deltas contain stable-ID entity/projectile upserts and removals.
  Client reconstruction retains a bounded baseline history, so a delta remains
  valid when its acknowledged baseline is older than the latest rendered frame.
- Replication is presentation-only and cannot recreate `SimulationWorld`.
  Recipient snapshots include legal visible presentation, recipient fog bitsets
  and only that player's economy/capacity/charge, production queues, unit orders,
  Energy Domains, Worksites and Tube-network summaries. Deflate compression from
  the standard .NET library keeps the initial two-player smoke payload below
  ENet's MTU without a new dependency.
- Hidden enemy entities are absent rather than marked hidden. Loss of visibility
  is a removal transition; last-known presentation remains client-side. Entity
  references embedded in visible weapon/repair presentation are cleared when
  their target is neither owned nor currently visible to the recipient.
- Fixed-point interpolation helpers expose position and shortest-arc orientation
  sampling without changing authoritative simulation state.

This implements the canonical 10-Hz delta and no-hidden-data boundary. It does
not change fog gameplay, simulation authority or gameplay canon.

---

## 2026-08-20 — M6 T062 retained-session reconnect

- A disconnected authenticated session is retained for 60 authoritative seconds
  with its cryptographic token, player slot and last processed command sequence.
  Reserved slots cannot be claimed by a fresh session during that window.
- Reconnect requires exact simulation protocol, gameplay content and initial map
  hashes. A valid new peer is rebound to the retained identity; invalid, expired
  or mismatched requests receive no authoritative state.
- The server responds on reliable-bulk transport with a current full legal
  recipient snapshot plus the player's pending accepted commands, unit order
  queues and production queues. Regular acknowledged snapshot streaming then
  resumes from a new full baseline.
- The loopback acceptance disconnects player 0 while player 1 remains connected,
  restores sequence 1 on a replacement ENet peer and proves sequence 2 executes
  exactly once after the rebind.

This adds reconnect state restoration without host migration, gameplay changes
or hidden-state disclosure.

---

## 2026-08-20 — M6 T063 post-match authoritative network replay

- The dedicated server records only commands accepted by T059 authority, along
  with the initial authoritative snapshot, gameplay/map hashes and deterministic
  seed field. Development state hashes are stored every 20 ticks and full seek
  snapshots every 200 ticks.
- Replay format 16 adds ordered hash/seek checkpoints and the authoritative final
  tick/hash while retaining a tested reader for replay format 15.
- Playback can start from the nearest seek checkpoint, verifies its snapshot
  hash, replays later commands and stops immediately on a scheduled hash mismatch.
- Authoritative replay bytes are unavailable during an active match so replay
  delivery cannot bypass T061 fog filtering. After explicit match completion,
  an authenticated client may request the finalized log on reliable-bulk
  transport.
- Replays are divided into independently bounded 48-KiB chunks with transfer
  metadata and a whole-file deterministic hash. The client assembler accepts
  out-of-order chunks, rejects inconsistent metadata and publishes bytes only
  after the complete hash verifies.

This implements server-log playback and seekability without changing gameplay
canon or the authoritative 20-Hz simulation.

---

## 2026-08-20 — M6 accepted; 60-mover scale gate deferred to M9

- The game director accepted the complete verified M6 T058–T063 network stack.
- The preserved Stress60 failure is isolated to large-scale mid-route friendly
  traffic/yield behavior. It does not invalidate the green representative
  24-mover movement gate or the real two-client M6 transport, command, snapshot,
  privacy, reconnect and replay acceptances.
- Stress60 remains unchanged and continuously visible as
  `BLOCKING_LATER — M9 large-battle acceptance` during M7–M8. The verification
  mode that promotes it to blocking is `./tools/verify.sh --m9-acceptance`.
- This matches M9's canonical stable-large-battle exit and Phase 09B's rule that
  one torture fixture must not silently force a broad architecture rewrite.
- Any earlier third movement-architecture attempt still requires explicit
  architecture review; a catastrophic regression in accepted normal movement
  remains blocking immediately.

This is an explicitly approved technical-canon gate reclassification. It does
not change gameplay, movement behavior, thresholds or performance targets.

---

## 2026-08-20 — M7 T064 Godot-native LEGO material masters

- The Unity/URP task label is implemented on the approved Godot host as a small
  centralized `StandardMaterial3D` family: molded polymer, tool metal, rubber,
  transparent polymer, Crystal and terrain.
- Built-in Godot PBR is the baseline because it already provides the required
  albedo, metallic, roughness, transparency and emission controls. A custom
  shader is deferred until a measured visual or performance need justifies it.
- Faction body colors are parameters. Team identity remains a separate small
  Identification Tile material rather than a body recolor.
- A fixed presentation-only Material Lab displays all six families,
  five source-palette swatches and the complete canonical polymer roughness
  range under one fixed neutral lighting rig. Its automated smoke validates
  configuration, not subjective art quality.
- The existing prototype terrain and placeholder entity materials now consume
  the same centralized family. SimCore, content formats, gameplay and network
  state remain unchanged.

The exact palette match, highlight width, dark-value lift, transparency and
emission remain game-director art-direction gates before T064 is accepted.

---

## 2026-08-20 — Reopen visual art direction and replace generated comparisons

- The game director explicitly suspended Phase 08 rendering, material,
  lighting, palette and general visual-style authority. The document remains a
  historical/source-research reference; no replacement visual canon exists
  during M7 exploration.
- The first T064 Material Lab remains useful engineering infrastructure but is
  not accepted as the art-direction method or final material system.
- Image-generated style comparisons are rejected as representative evidence
  because they did not preserve scene invariants, used infeasible detail and
  collapsed distinct prompts into near-identical results.
- M7 now uses one code-native Style Lab: the same optimized Blender test model,
  animation, camera and composition under genuinely different Godot materials,
  shaders, light rigs, effects and terrain treatments.
- Palette ratios and transparent-material semantics are reviewed separately.
  Saturated transparent elements are non-emissive unless their authored
  function is energy, lighting or a luminous resource.

This changes presentation direction only. SimCore, gameplay, networking,
formats, Phase 07 functional UX and deterministic architecture are unchanged.

---

## 2026-08-21 — Palette massing correction and explicit faction light language

- Inventory part counts are rejected as a color-ratio proxy. Palette candidates
  must be weighted by assembled visible surface area; small pins and connectors
  cannot outweigh large hull panels.
- Rock Raiders earth brown is restored as a major 18% vehicle surface. The 7316
  Excavation Searcher is corrected to a dominant 42% tan/beige surface.
- Two identical abstract 3D carriers use exactly 100 equal visible panels per
  model so one panel equals one percentage point and color massing can be
  reviewed on an object rather than only in bars.
- Emission is role-bound, not hue-bound. The implemented light map is Rock
  Raiders neon orange/lime; Mars Mission astronauts blue; Mars Mission aliens
  neon lime; Life on Mars astronauts red plus warm light through clear lenses;
  and Life on Mars Martians red/orange/lime/blue.
- The first four-style review selected no direction. Material realism and
  graphic toon remain weak candidates; clean PBR and hand-painted/retro are
  retained only as comparison anchors.

This is non-canonical art-direction exploration. No visual style or palette is
locked, and gameplay, SimCore and network architecture remain unchanged.

---

## 2026-08-22 — Research-driven M7 Style Lab round 2

- Round 1's clean PBR, material realism, graphic toon and hand-painted/retro
  categories are retired as forward candidates after selecting no direction.
- The game director's new visual research is stored as a non-canonical
  development brief. It centers the search on volumetric mechanical 3D,
  readable broad forms, visible LEGO construction logic and clean RTS-scale
  presentation without photoreal or tabletop premises.
- One invariant Raider carrier now compares Industrial Mass, Heroic RTS,
  Constructive LEGO and Graphic Volume. Geometry, camera, animation, semantic
  palette and timing remain fixed; only materials, shaders, lighting, terrain
  and VFX rendering vary.
- The carrier uses the accepted Rock Raiders massing and semantic light roles:
  earth brown is structural, orange/lime signals are emissive, and canopy glass
  is not emissive.
- All four treatments passed the real Godot renderer, full regression and direct
  exported-build capture. This makes them valid review evidence, not accepted
  art direction.

This is non-canonical presentation research. It changes no gameplay, SimCore,
networking, format or deterministic architecture, and it locks no visual style.

---

## 2026-08-22 — Separate outline from M7 rendering direction

- First Round 2 review currently favors Heroic RTS without accepting it. The
  useful ingredients are Industrial color depth, Heroic color/bloom and
  Constructive molded highlights.
- Overt warm key lighting is rejected. Industrial is moved close to neutral and
  Heroic retains only a restrained warm key against its cool fill.
- Outline is no longer bundled with Graphic Volume. It is an independent,
  off-by-default presentation toggle available on every treatment through `O`
  or `--m7-outline off|on`.
- Automated smoke covers all four styles with outline off and Heroic RTS with
  outline on. Exported-build captures provide the same-style A/B evidence.

This is non-canonical presentation refinement. It locks no rendering style and
changes no gameplay, SimCore, networking, formats or deterministic behavior.

---

## 2026-08-22 — Replace preset-style selection with a realtime Look Profile

- Bundled style variants are retired as the primary art-direction workflow.
  They did not let the game director isolate material, light, post, outline and
  VFX decisions or judge them in a representative gameplay composition.
- The new M7 Look Lab is presentation-only and uses the Phase 07 camera contract:
  36-degree perspective, 24–72 build-cell zoom and the normal 44-cell default.
- One continuous `schemaVersion: 1` JSON profile owns independent camera, scene,
  shading, material-family, glass, emission, lighting, post, outline, VFX,
  ground and HUD parameters. Copy exports the full state, never a diff.
- Material identity is semantic rather than a recolor: painted shell,
  structural earth, accent, dark mechanisms, tool steel, rubber, building shell
  and ground rock have separate physical responses.
- Outline uses Forward+ depth and normal/roughness buffers. The old inverted-hull
  pass is retired; silhouettes and creases are controlled independently, and
  rough terrain is excluded from crease noise.
- The legacy Style, Palette and Material labs remain preserved. The Palette Lab
  stays accepted; no rendering profile becomes canon without explicit
  game-director approval.

This is non-canonical presentation tooling. It adds no dependency and changes no
gameplay, SimCore authority, networking, format or deterministic behavior.

---

## 2026-08-22 — Repair the Look Lab around observable controls

- The game director's schema-1 profile becomes the schema-2 review baseline,
  except for a bright-blue background selected while that control was not
  observable. Schema 1 remains paste-compatible and migrates forward.
- HUD, health, selection and target fixtures are removed because interface art
  direction is a separate phase. The arbitrary scorch overlay is removed rather
  than polished without an accepted damage language.
- Every emissive role now writes HDR emission and may drive same-hue edge/halo
  and local-light response. Tracer and fire use the same observable energy
  language; muzzle/impact/fire move to GPU particles.
- Film grain and posterization dither are static. Ground tracks use depth-tested
  tread geometry. Impact position is derived from the target's exterior face.
- Four generated grayscale detail maps are accepted only as non-canonical
  look-development inputs for paint, brushed metal, rubber and quarry ground.
  They do not establish a production texture or normal/ORM pipeline.
- A live ground normal-strength control is not shipped after two materially
  different shader implementations produced invalid terrain rendering. A later
  normal/ORM pipeline requires a separately reviewed implementation task.

This changes presentation tooling only. It changes no gameplay, SimCore,
networking, serialization format, dependency or visual canon.

---

## 2026-08-22 — T065/T066 shared animation drivers and bounded VFX pools

- Godot presentation now owns a reusable animation-state driver and mechanical
  rig binding. Inputs are immutable presentation state; output controls wheel,
  suspension, functional tool, recoil, transformation and damage presentation
  only and never writes authoritative state.
- Animation parameter significance follows the preserved architecture: Tier A
  every render frame, Tier B approximately 30 Hz and Tier C approximately 15
  Hz. Transform interpolation and entity placement remain independent.
- Weapon-fire effects use a per-source monotonic high-watermark so repeated
  snapshots, reconnect restore or presentation rebuild do not replay already
  observed cosmetic events.
- The Godot host prewarms fixed-capacity generic pools. Projectile views,
  particle muzzle bursts and contact impacts are reused; budget overflow drops
  only cosmetic presentation and records telemetry.
- The M7 Look Lab consumes the same implementations, advances to schema 3 and
  exposes independent animation response, tier override, VFX budget, preview
  load and live pool telemetry controls. Schema 1 and 2 remain paste-compatible.

This implements T065/T066 presentation infrastructure without a new dependency,
gameplay change, SimCore mutation, network-format change or visual-canon choice.

## 2026-08-22 — T068 retained HUD frame and separate art-direction profile

- Phase 09A supersedes the old Unity `UI Toolkit` name with Godot
  `Control`/container UI in C#. T068 implements the intended architecture, not
  the superseded host technology.
- Production HUD state is projected into a one-way `HudFrame`. A retained
  `HudView` owns layout and widgets and only updates when the frame signature
  changes; it does not rebuild the visual tree per render frame.
- Mixed selections are bounded to eight pooled type cards and commands to the
  canonical 3×4 grid. The implementation never creates one elaborate portrait
  per selected entity.
- The view owns the Phase 07 anchors, 96% default safe area, independent UI/text
  scaling and central-width bounds. Godot's project base remains 1920×1080 with
  `canvas_items` stretch; HUD dimensions remain presentation-only.
- HUD art direction uses its own schema-1 `M7HudProfile` and laboratory rather
  than re-entering the world-rendering Look Lab. This keeps currently open
  visual choices editable without weakening the canonical functional layout.
- T069 owns the real minimap. T068 only reserves and labels its bottom-left
  view contract. T073 still owns the complete command catalog; unavailable
  target-mode slots remain explicit rather than silently inventing commands.

This changes Godot presentation architecture only. SimCore, commands, gameplay,
networking and serialization formats are unchanged.

## 2026-08-22 — T069 client-legal retained minimap layers

- The production HUD and HUD Lab share one retained `HudMinimapView`; T069 does
  not create a separate debug renderer that could drift from player behavior.
- Static terrain is cached by topology revision. Viewer fog and bounded marker,
  line and ping frames update at the HUD's 10-Hz cadence; marker positions are
  visually interpolated while the camera viewport polygon updates every render
  frame.
- Current contacts come from the existing viewer-filtered
  `PresentationSnapshot`. Presentation memory retains only last-observed enemy
  structures and resources under explored fog. Hidden enemy mobiles and true
  air are never reconstructed from `SimulationWorld`.
- Enemy Tube memory is segment-based: adjacent route cells are learned only
  while visible, remain as known infrastructure under explored fog and are
  removed when renewed visibility disproves them. Visible enemy Surge anchors
  likewise originate only from the filtered presentation snapshot.
- Four bounded `MultiMeshInstance2D` channels encode mobile, true-air,
  structure and resource symbol shapes. This avoids a `Control`/node per marker
  while leaving all readability colors and opacities in schema-2
  `M7HudProfile`.
- Minimap left-click/drag uses the presentation camera. Right-click reuses the
  existing Move/rally commands and queued modifier after converting the pixel
  to the exact canonical build-cell center.
- Attack-move targeting and networked team pings remain T073 work because no
  current target-mode/ping command path exists. T069 does not change the command
  packet, recipient snapshot or replay format to approximate them.

This changes Godot presentation/input integration only. SimCore, gameplay
rules, network formats, replay formats and visual canon are unchanged.

## 2026-09-01 — T071 versioned wide infrastructure footprints and Crystal costs

- The canonical infrastructure roster includes a 10×8 Flight Operations Pad
  and a 9×9 Aero Tube Hangar, so the former single-`ulong` 8×8 building mask
  cannot represent all 31 entries. `BuildingDefinition` now stores low and high
  64-bit mask words and bounds the current source to 10×10 cells.
- Four canonical structures cost one Crystal. Building costs therefore now
  carry Ore, Energy and Crystals consistently with unit-production costs.
- Prototype source schema 16 requires the explicit Crystal field. The compiler
  remains able to read schema 15, defaulting missing Crystal costs to zero.
- Compiled content format 17 writes the second mask word and Crystal cost. Its
  reader remains backward-compatible with formats 2–16, treating their masks
  as the low word and their building Crystal cost as zero.
- Aero Tube Link stores its canonical base cost/time and 1×1 span archetype in
  the generic definition. Its existing authoritative Tube system continues to
  apply the canonical per-length cost/time rules. The generic entity definition
  preserves the canonical 320-HP functional-span durability reference; a
  damageable placed-span realization remains later command/reference/system
  binding rather than a T071 claim. Resonance demand per committed Crystal
  likewise remains authoritative in the existing Resonance system rather than
  being flattened into static data.
- Canon does not provide final nonrectangular masks, structure sight values,
  production-exit geometry or default configurable-defense modes. T071 does
  not invent them; later M8 command/reference work may bind only values already
  established by canon.
- Importing definitions does not make the new infrastructure legally
  constructible. Until T073 supplies the complete faction/research command
  catalog, authoritative placement and network validation retain the four
  already playable M3 Rock Raiders structures. This also keeps Crystal-bearing
  infrastructure data-only until its legal command path can reserve and refund
  every canonical resource cost.

This is a backward-readable content-format evolution required to represent
existing canon. It changes no gameplay canon, snapshot/network protocol,
dependency or visual direction.

## 2026-09-01 — T072 data-only research DAG and effect-reference boundary

- The canonical Phase 04 research roster is 38 definitions: 9 Rock Raider, 10
  Astronaut, 10 Alien and 9 Martian technologies. Each definition stores its
  faction, physical source building, exact Ore/Energy/Crystal cost, 20-Hz
  research duration, categories, prerequisite groups, unlock tags, parameter
  modifiers and stable presentation/localization references.
- Prerequisite groups are ANDed; alternatives inside a group are ORed. The
  schema distinguishes completed research, owned buildings and authoritative
  state thresholds. It also preserves whether a threshold is checked at start
  or maintained while researching, which is required for the Alien four-
  committed-Crystal gate.
- Source-building bindings come from the Phase 04 Rock Raider structure column
  and technology trees together with Phase 03's faction technology roles:
  Astronaut research uses the Service & Refit Hub, Alien research uses the
  Resonance Core or Reconfiguration Dock branch, and Martian research uses the
  Routing Laboratory. The five alternatives for Integrated Expedition Command
  are exactly the five technologies listed under Phase 04 `MISSION SYSTEMS`.
- Content unlocks resolve against the imported unit/building catalog. Capability
  tags and parameter targets use explicit stable namespaces. The catalog rejects
  duplicate technologies, invalid factions/providers, unresolved or
  cross-faction content effects, malformed prerequisites and every possible
  research cycle, including edges inside an any-of group.
- Advanced Excavation Systems and Grand Network Integration retain separate
  Searcher capability tags. T073 must require both when it defines the Searcher
  production command; T072 does not incorrectly make either technology
  sufficient on its own.
- Prototype source schema 17 adds the research source. Compiled content format
  18 appends the research payload after format-17 data; formats 2–17 remain
  readable with an empty research catalog.
- T072 is intentionally data-only. It does not add research jobs, queues,
  completion state, commands, UI, network payloads or effect application, and
  it does not rewire the retained M5 proof flags. Those runtime bindings belong
  to T073 and later complete-reference closure.

This changes compiled gameplay content and its compatibility hash without
changing gameplay canon, snapshot/network/replay formats, dependencies or
visual direction.

## 2026-09-07 — T073 guarded command/action catalog checkpoint

- Prototype source schema 18 and compiled content format 19 add the complete
  31-building construction prerequisite table, all 35 canonical unit-production
  recipes and 35 stable command-family definitions. Formats 2–18 remain
  readable.
- Construction and production prerequisites use the same deterministic
  AND-of-OR representation. Runtime validation rejects missing, duplicate,
  cross-faction and cyclic building references, invalid producer/unit bindings,
  OC disagreement, malformed command codes and incomplete command catalogs.
- Public command enum values 1–18 retain their accepted byte representation.
  Values 19–35 reserve stable catalog/network identities, but `CommandEnvelope`
  intentionally rejects them until their payloads and authoritative handlers
  land. Snapshot 20, simulation protocol 18, replay 16 and command packet 1 are
  unchanged.
- The complete recipe table does not silently activate unfinished production.
  Scenario creation, construction completion, legacy snapshot hydration, local
  input and server validation retain the four accepted M3 Raider products until
  Crystal/research accounting, faction Energy domains and authored exits are
  bound.
- Missing numeric and accounting rules are isolated in
  `Docs/Development/M8_T073_BINDING_REVIEW.md` as explicit proposals, not canon.
  T073 remains open until the game director approves or amends them and the
  affected runtime commands are implemented.

This is a guarded data/compatibility checkpoint. It changes no gameplay canon,
dependency, visual direction or existing network/snapshot/replay layout.

## 2026-09-08 — T073 approved guarded runtime bindings

- The game director approved the six implementation decisions recorded in
  `M8_T073_BINDING_REVIEW.md`: cancellation accounting, 13 production exits,
  explicit excavation durations, Astronaut/Alien Energy membership, Settlement
  Station reserve and the exact Defense Node combat-pressure rule.
- Production, research and Mission Refit use one deterministic cancellation
  calculation: no-progress jobs refund fully; active jobs commit 20% of
  Ore/Energy and consume the remaining 80% linearly; cancellation returns
  unspent plus half consumed; Crystals commit at 50% progress. Existing
  Service/Refit facility-destruction handling remains separate and unchanged.
- Crystal-bearing construction now reserves its authored Crystal rather than
  receiving a free runtime path when the 31-building catalog is enabled.
- Astronaut 18-cell areas merge transitively while remaining separate from
  Forward Service. Alien membership uses nearest operational Command Core,
  distance then `EntityId`, and deterministically preserves one Resonance Core
  per Command Core. Faction topology merges and splits preserve pooled reserve.
- Settlement Station stores 150 Energy and retains Self +1 Energy/s. Defense
  Node mode changes take 120 ticks and pause until 80 ticks have elapsed since
  the most recent hostile damage dealt or received.
- Snapshot format 21 and simulation protocol 19 serialize the new job and
  faction state. Snapshot 20 remains readable; replay 16 and command packet 1
  remain unchanged.
- Focused T073 tests pass 30/30. The relevant deterministic, snapshot/replay,
  content, M5-faction and M6-network compatibility selection passes 107/107.
- The requested single full verification run passed 308/308 NUnit tests and
  every runtime/build/content/M6/M7 blocking stage. Its summary retained one
  blocking static-validation failure because the validator still expected the
  former Settlement Station reserve of 0. After aligning that guard with the
  approved 150 reserve, standalone static/source validation passes. The prior
  HUD-lab mutex teardown did not recur. Stress60 remains the known 2/60
  `BLOCKING_LATER` M9 diagnostic.

This implements approved gameplay canon without a dependency, visual-direction
change or T074 work.

## 2026-09-08 — T074 complete roster-reference gate

- The shipping content compiler now runs one aggregate closure gate after both
  the canonical catalog and authored map are compiled. Generic and legacy
  catalogs remain readable; strict 35-unit/31-building/38-research/35-command
  counts apply only to the shipping M8 build path.
- The gate validates cross-section stable-ID uniqueness, faction and roster
  completeness, movement/weapon/presentation/localization references,
  production coverage, the approved producer exits, exact Aero Tube eligibility
  and authored map starts/spawns/resources/features.
- Runtime systems and the retained M5 acceptance fixture now share canonical
  T070 roster IDs instead of older faction abbreviations. The engineering-only
  synthetic M5 target IDs remain local fixture identities and do not represent
  shipping roster entries.
- Eight intentionally broken fixtures cover duplicate IDs, missing visuals,
  invalid weapons, research cycles, missing producers, illegal Tube units, bad
  starts and impossible producer exits with explicit diagnostics.
- Targeted roster/M5 coverage passes 57/57. Full verification passes 317/317
  tests and every T074-relevant runtime, content, network and export stage, with
  one known Godot HUD-process mutex failure after that fixture printed PASS;
  the affected and remaining HUD fixtures pass when rerun separately. Stress60
  remains the preserved 2/60 `BLOCKING_LATER` M9 diagnostic.

This changes no gameplay values, dependency, content/snapshot/network/replay
format or visual direction.

## 2026-09-08 — Insert M8.5 full content and presentation production

- The game director explicitly approved a new blocking production milestone
  between M8 and M9. The previous sequence established a limited M7 vertical
  slice and complete M8 gameplay data but left the production of the full
  player-facing roster, interface art and audio without a milestone owner.
- `Docs/Canon/09C_FULL_CONTENT_AND_PRESENTATION_PRODUCTION_AMENDMENT.md`
  initially defined M8.5 as tasks T081–T091. The 2026-09-09 Super Scout
  decision below expands the current range to T081–T092. Existing T001–T080 IDs
  remain stable; task number order does not override milestone dependency order.
- M8.5 covers production design and integrated models for all 35 units and 31
  infrastructure entries, full-roster animation/VFX/destruction, complete
  icons/cards/portraits, the M9-required frontend/menu/UI presentation, audio
  SFX/ambience and final integrated acceptance.
- M7 still owns selection and game-director acceptance of the visual production
  standard. M8 still owns functional roster data. Neither a style laboratory
  nor a data definition may be presented as a substitute for a completed
  player-facing asset.
- M9 retains T075–T080 and its AI, save/load, performance, network soak and
  Skirmish Alpha responsibilities, but cannot close with primitive full-roster
  placeholders or unresolved production presentation.
- Music, voice acting and localization recording are not made blocking by this
  decision. They require separate approved scope if added later. No dependency,
  external asset pack or service is authorized by the roadmap amendment.

## 2026-09-09 — Add M8.5 Super Scout reference-intelligence gate

- The game director explicitly added a deep, detailed preproduction research
  task for every unit and building so production does not begin from shallow
  image boards or implicit assumptions.
- Phase 09C now assigns T082 to Super Scout reference intelligence. Because no
  M8.5 task has begun and Phase 09C is still isolated on its roadmap branch,
  the former T082–T091 labels move to T083–T092 without colliding with an
  implementation or merged public format. T001–T080 remain unchanged.
- T082 produces 66 evidence-backed asset packets, multi-angle source ledgers,
  silhouette/construction/scale/animation contracts and full-roster comparison
  matrices. It explicitly identifies special source-supported mechanisms,
  variants, common misrepresentations, genericization risks and unresolved
  canon questions.
- Acceptance is outcome-based: the complete representative roster must remain
  identifiable in blind gameplay-scale silhouette review, animation intent must
  be directly buildable, and consequential unknowns must be resolved or
  escalated. Reference volume alone is not a pass.
- `Docs/Development/M85_SUPER_SCOUT_REFERENCE_INTELLIGENCE.md` is the execution
  specification and fixed packet template. Generated imagery may support later
  ideation but is not accepted as source evidence.
- The game director additionally requires an explicit anti-slop quality gate:
  every major assembly must have understood identity, function and credible
  LEGO-derived construction rather than unexplained generated detail.
- Every packet includes a buildable animation/rig contract and a
  geometry-versus-texture/material plan. Required texture sets must be generated,
  integrated and reviewed with documented channels, scale and provenance.
- Passing internal audits only makes an asset ready for director review. The
  candidate is shown in reproducible gameplay and state/animation views,
  corrected from game-director feedback and reaches PASS only after explicit
  acceptance; unresolved consequential choices are asked rather than guessed.

## 2026-09-09 — T081 production asset interchange and validation contract

- M8.5 production uses the existing Blender 4.4+ DCC, deterministic GLB export
  and Godot 4.7.1 built-in scene import. The shipping build consumes GLB and
  does not depend on Blender. No package, plugin, service or external asset
  library is added.
- The locked scale is one Blender metre to one Godot world unit and two world
  units per authoritative build cell. Blender positive Y is the authored
  forward axis and imports as Godot negative Z; roots retain identity transforms
  at ground contact or authoritative footprint centre.
- Production assets carry three explicitly authored LODs (Close, Combat and
  Strategic), semantic geometry/material names, mechanical pivots,
  presentation-only sockets and a provenance/review sidecar. LOD complexity
  must strictly decrease without losing gameplay-scale identity or function.
- The first round trip exposed and corrected an initially inverted authored
  forward convention before roster production. The non-roster technical
  vehicle now proves 868/332/168 triangles, six pivots, six sockets, semantic
  material binding, exact 24/44/72-cell Godot views and byte-identical Blender
  regeneration.
- This fixture validates the production path only. It cannot count toward the
  35-unit roster, replace T082 evidence, or satisfy T083/T085 model production.
  After accepting its scale, orientation and LOD progression, the game director
  requested an orbitable review and then corrected the wheel pivots from two
  shared midpoints to four individual wheel centres. The corrected fixture was
  explicitly accepted on 2026-09-09, completing T081 and unblocking T082.

This changes no gameplay value, authoritative simulation, public data format,
dependency or accepted M7 visual direction.

## 2026-09-09 — Start T082 with a roster-locked identity/source baseline

- T082 begins from the authoritative runtime roster rather than a hand-copied
  art list. The first corpus pass contains exactly 35 unit and 31 infrastructure
  stable IDs and validates faction, footprint and canonical source
  classification against `Content/PrototypeEntities.json`.
- Every asset now has a generated A–I packet with its source family, silhouette
  thesis and three non-removable identity anchors. Packets remain explicitly
  `HOLD` until multi-angle evidence, construction, animation, texture and
  cross-roster confusion work is complete.
- A shared 39-source ledger records official instruction and archival inventory
  references with retrieval confidence and rights notes. Reference images are
  not redistributed in the repository.
- The generated form is intentional: one structured baseline produces all 66
  review packets, the identity/source matrix and the first 31-pair confusion
  register, while validation prevents roster drift or a partially generated
  corpus from looking complete. Each confusion pair records exactly three
  required visible differences.

This is a research/preproduction implementation decision only. It changes no
gameplay, simulation, public data format, dependency, canon or accepted visual
direction, and it does not approve any T083/T085 production design.

## 2026-09-09 — Make official instruction PDFs the traceable T082 evidence unit

- Source confidence now depends on locating a direct official LEGO PDF rather
  than merely loading the set landing page. The shared index records every
  exact PDF URL while keeping missing older/promotional sources explicit.
- This recovered direct primary manuals for seven sources that had remained
  archival in the initial pass, including the 4990 Rock Raiders HQ. The corpus
  now has 35 direct-PDF sources and four archival gaps.
- Faction-deep visual audits record the PDF page count and hash,
  construction-critical page ranges, orthogonal-view/mechanism coverage,
  source-supported findings and missing evidence. Temporary PDFs and rendered
  contact sheets are not redistributed.
- Rock Raiders is the first completed source-family audit: seven manuals are
  visually audited and 1277/4930 remain explicit gaps. Manual evidence proves
  source construction and mechanism only; it does not silently approve the
  adaptation boundary of any game asset.

This changes no gameplay, simulation, public data format, dependency, canon or
accepted visual direction. All affected asset packets remain `HOLD`.

## 2026-09-09 — Record Astronaut source-derived construction and motion boundaries

- All 18 mapped Astronaut sources are now visually audited across 23 official
  instruction books. The evidence records exact hashes, page ranges, view
  coverage, construction findings and remaining adaptation gaps without
  redistributing the manuals.
- Evidence is keyed by both faction and source set. Mixed playsets often contain
  opposing human and Alien models under one set number, so a shared set ID alone
  must never inject one side's construction findings into the other side's
  asset packet.
- The audit preserves the source-line split instead of averaging every asset
  into generic white science fiction: Field Systems remain exposed, rugged and
  modular, while Mission Systems retain cleaner white/orange carrier, gantry,
  tool and articulated-machine construction.
- A manual's rebuild sequence proves geometry and attachment intent, but does
  not automatically define an in-game animation. In particular, the MX-41
  cockpit hull is manually separated during the source transformation; its
  production transform must maintain a credible continuous mechanical
  connection while preserving the verified ground and flight silhouettes.
- Similar boundaries remain explicit for the MX-71 payload release, MT-201
  deployment/gait, MT-51 attack cycle and MT-101 contact drilling. Their motion
  contracts will be completed later in T082 and may communicate, but never
  determine, authoritative gameplay timing.

This is a source-traceability and production-handoff decision only. It changes
no gameplay, simulation, public data format, dependency, canon or accepted
visual direction. All affected packets remain `HOLD`.

## 2026-09-09 — Preserve distinct Alien machines inside the shared craft language

- Eight faction-mapped Alien sources are visually audited across ten official
  instruction books. Mixed-set evidence remains explicitly keyed by faction and
  set, and generated packet headings expose that key for review and regression
  validation.
- The small black/lime craft are a related family, not one interchangeable
  silhouette. The direct 5617 Jet is a tiny open swept plate; 7645 supplies a
  long split-nose blade skimmer; 7690/7697 supply different broken crescents;
  and 7692 supplies a narrow vertical twin-blade frame. The production Razor
  Skimmer must deliberately select a coherent subset during semantic
  construction rather than average every source into generic Alien geometry.
- The 7646 Infiltrator's source conversion is specifically three-legged: two
  curved side modules and the long central nose rotate down from the flight
  form. It must not become a generic insect or four/six-legged spider.
- The 7691 Mothership source proves a flattened circular carrier with an open
  machinery channel, directional tail blades and several independently readable
  subcraft. The 7693 Strike proves hinged widening modules but not the game's
  final planted siege contacts or high-output weapon path; those remain explicit
  later T082 adaptations.
- Three unverified identity-baseline assumptions were corrected from source
  evidence: the 5617 Jet uses paired lime arches rather than folding nose
  panels; the Infiltrator has three planted members rather than a paired-leg
  read; and the Mothership is an interrupted circular carrier with a directional
  tail rather than an abstract four-lobed radial craft.

This is a source-traceability and production-handoff decision only. It changes
no gameplay, simulation, public data format, dependency, canon or accepted
visual direction. All affected packets remain `HOLD`.

## 2026-09-09 — Complete faction source-page coverage with Martian mechanical evidence

- Eight mapped Martian sources are visually audited across eight official
  instruction books. Sets 1195 and 3750 retain explicit archival gaps. Together
  with the previous faction passes, every one of the 39 relied-upon source
  families now has a faction-scoped audit record rather than an unmarked
  evidence state.
- The tiny machines were initially recorded as three distinct source plans:
  7300 is a short twin-runner sled with unlike rear modules, 7303 is a long
  tube-sided sled with clustered nose nozzles, and 7302 was incorrectly read as
  a low four-spoke platform. The 7302 claim is superseded by the 2026-09-10
  complete-set/topology correction below: it is a two-legged walker.
- The 7313 Protector and 7314 Recon-Mech prove different modular biped/craft
  rebuilds. The former separates wedge craft, twin-foot body and paired emitter
  arms; the latter separates an asymmetric drill/claw upper craft, leg block
  and rear pressure tank. Both manuals use hand-separated modules, so they prove
  geometry but not continuous game transformation, gait, detection or attack
  timing.
- The 7316 evidence isolates the primary Martian many-legged Excavation
  Searcher from a separate human support rig and a cross-set humanoid rebuild.
  The 7317 evidence establishes an open hangar, endpoint stations, docking
  arches, sleds, couplers, a three-chamber pressure unit and long physical Tube
  paths; later adapted buildings must divide those shared modules explicitly.
- Source-disproved baseline claims about circular Double Hover pads, a
  four-spoke Worker Robot, oversized Jet Scooter side pods, a narrow
  sensor-led Recon-Mech,
  an orange-canopy Protector and a reciprocating source pump were corrected.
  Source paint does not override the approved canonical Martian palette.

This is a source-traceability and production-handoff decision only. It changes
no gameplay, simulation, public data format, dependency, canon or accepted
visual direction. All affected packets remain `HOLD`.

## 2026-09-10 — Make Super Scout production contracts structured and source-bounded

- The first faction-internal production-contract batch covers all 16 Rock
  Raiders assets. It records semantic part purpose, load path, repeated modules,
  adaptation boundaries, locomotion/contact behavior, named pivots, state beats,
  presentation sockets and geometry-retained forms as structured source data;
  packets and comparison matrices are generated from that data.
- Contracts distinguish `SOURCE_VERIFIED`, `CANON_DERIVED_ADAPTATION` and
  `SOURCE_BOUNDED_PROVISIONAL` instead of allowing a plausible description to
  masquerade as source fact. Crew and Drill Craft were initially provisional;
  the 2026-09-10 archival-evidence correction below reclassifies both as
  canon-derived adaptations.
- Rock Raiders share four specified-but-not-authored texture families: broad
  frame normal/roughness variation, localized directional tool wear, a
  hazard/service decal atlas and a console/signal atlas. Each has an explicit
  purpose, channel treatment, resolution, texel-density rule, tiling behavior,
  Strategic-LOD fallback and project-authored provenance requirement.
- No bespoke Raider texture is justified in this draft. Clean molded polymer
  remains on the accepted M7 master materials, while silhouette, openings,
  joints, tool edges and LEGO-derived connection logic remain geometry.
- The generator and validator now require exact 16-asset faction coverage,
  stable `Pivot_`/`Socket_` naming, common selection/health sockets, valid
  material roles, valid texture references, explicit unresolved decisions and
  unchanged packet HOLD language.

This is preproduction implementation detail only. It changes no gameplay,
simulation, public runtime format, dependency, canon or accepted visual
direction, and it does not authorize T083/T085 production modeling.

## 2026-09-10 — Audit complete sets and decomposable modules before asset mapping

- The earlier T082 pass treated some source-set assignments too narrowly.
  Archival evidence now establishes 1277 as a low open hovercraft with twin ice
  saws and paired side lift/engine pods, and 4930 as five crew minifigures plus
  a tiny control/equipment stand, tools and a crystal boulder. Their Rock
  Raiders contracts are now labeled canon-derived adaptations rather than
  source-bounded guesses.
- The 7302 Worker Robot correction reverses an incorrect four-spoke reading.
  Its official construction sequence builds exactly two mirrored articulated
  legs ending in two broad feet. The error came from counting apparent
  protrusions in a final view without tracing their physical connections and
  ground-contact roles.
- T082 now requires a complete-set inventory before roster assignment. Every
  separately built model, detachable module, minifigure, equipment item,
  resource and opposing-faction build is recorded independently. Set 7691 is
  the reference case: its carrier, long front craft, two seated side craft and
  two disc-like jetpack modules must all be understood before production
  mapping. The later director clarification below keeps them within one
  unfolding Mothership rather than assigning them automatically to separate
  roster assets.
- Official games may supply method precedents when no set directly matches a
  required asset. The CrystAlien Conflict Training Camp's 2-by-2 repetition of
  Dropship-like nose modules demonstrates recomposition, but the project must
  disclose exact donors, connections, new work and rejected alternatives and
  obtain director approval rather than copying it.
- Released official subassemblies and promotional material are usable evidence;
  combination/alternate builds must be precisely labeled; unreleased official
  material is ideation-only until a canon check and director decision;
  alternative official versions require review; fan MOCs remain excluded.
- A topology claim must now be supported by both a traced construction
  connection and a completed-model/product view. Generated packets repeat the
  one-set/many-assets and donor-disclosure rule so future production work cannot
  silently regress to one-set/one-unit assumptions.

This corrects research method and production evidence only. It changes no
gameplay, simulation, public format, dependency or canon. T082 remains `HOLD`.

## 2026-09-09 — Non-intrusive macOS Godot automation

- Routine Godot verification is permanently headless and disables Godot's
  in-process crash handler. It must not open the editor or game window.
- Godot 4.7.1 intermittently aborted during native macOS teardown after a smoke
  fixture had already printed PASS, producing distracting system crash dialogs
  and false host-process failures. Disposable smoke runs now preserve their
  real result code and exit directly only after the fixture has completed and
  reported PASS/FAIL, bypassing that teardown path.
- The direct exit is limited to macOS headless runs, explicit automated capture
  runs, and smoke runners. Normal playable/editor sessions still perform normal
  Godot shutdown, so real player-session failures are not concealed.
- A real renderer is required to create viewport screenshots; Godot's headless
  dummy renderer cannot produce them. Visible capture scripts are therefore
  excluded from routine automated verification and may run only when new visual
  evidence is materially required and announced to the user.

This changes no gameplay, deterministic simulation, production rendering,
public data format or dependency.

## 2026-09-10 — Make disposable Godot smoke activation explicit

- Repeated Look Lab launches showed that inferring automated-smoke mode from
  `--headless` was not reliable enough to protect every disposable Godot
  process from the unstable native teardown path.
- Every routine verification, export smoke and project-owned capture route now
  passes `--automated-smoke-immediate-exit` explicitly. The smoke helper prints
  an immediate-exit marker only after preserving the fixture's real result.
- Repository validation rejects verification or export scripts that omit the
  explicit marker. Eight consecutive Look Lab launches and the complete full
  verification passed; the macOS diagnostic-report count remained 11 before
  and after the accepted full run.
- Ten reports created by mistakenly overlapping two earlier full verification
  attempts, plus one report from the later repeated Look Lab reproduction, are
  recorded as failed attempts rather than hidden or called successful runs.

This changes no gameplay, deterministic simulation, production rendering,
public data format or dependency. Normal player/editor shutdown is unchanged.

## 2026-09-10 — Preserve 1277 twin saws and one unfolding Mothership

- The game director explicitly replaced the Drill Craft's prior single
  oversized-drill visual canon with the source model's two small mirrored ice
  saws. The low hover sled, paired side pods and exposed operator remain the
  other defining masses. Excavation role, contact range, damage, timing, cost
  and counterplay are unchanged.
- The 7691 Mothership remains one selectable carrier/support unit. Its main
  hull, front craft, side craft and jetpack modules are analyzed separately so
  their connections are understood, but production must present them as
  integrated sections/bay contents that can open and unfold with the flagship.
- Producing Alien units inside the Mothership is retained as a game-director
  proposal, not a locked mechanic. Eligible roster, price, build time, capacity
  interaction and any unfolded-state requirement need a later explicit
  gameplay/balance decision.

This is an explicit visual/source-mapping canon change. It does not change
simulation statistics, public formats, architecture or dependencies.

## 2026-09-10 — Keep Astronaut Field and Mission construction distinct

- The T082 Astronaut production-contract draft covers all 13 units and eight
  infrastructure entries with semantic parts, structural load paths, repeated
  modules, adaptation boundaries, contacts, pivots, state beats and sockets.
- Field Systems retain rugged exposed blue-gray frames, unusual wheels and
  separable expedition modules. Mission Systems retain cleaner white-orange
  shells, standardized equipment interfaces, transformation seams and visible
  payload/service mechanisms. Shared insignia and docking interfaces unify the
  faction without averaging the two lineages into generic white science
  fiction.
- Four reusable texture families are specified but not authored: Field frame
  surface, Mission shell surface, service/insignia decals and console/signal
  panels. Load-bearing construction, silhouette, large openings, suspension,
  transformation seams and carried payloads remain geometry.
- Composite buildings and the Mobile Mining Platform keep explicit unresolved
  donor-selection reviews. The contracts do not silently approve a final
  Frankenstein arrangement or any production model.

This is preproduction implementation detail only. It changes no gameplay,
simulation, public format, dependency or canon. All packets remain `HOLD`.

## 2026-09-21 — Separate the renewed current blind review from historical boards

- Historical V/S-code boards remain immutable records of the exact images and
  outcomes previously reviewed. They are not overwritten when a later
  appearance becomes the current selection.
- `CurrentBlindReviewV1` reads the exact hash-locked 66-entry current-selection
  manifest, verifies each selected image and produces a new `R01`–`R66` order.
  It removes colour cues and preserves one scale/order contract across two
  pages each at 24, 44 and 72 camera cells.
- The two 24-cell pages are reviewed together first. A wrong, uncertain or
  indistinguishable result stops the sequence for revision and a fresh blind
  version; 44 and then 72 cells unlock only after the preceding width passes.
- One primary view is reviewed per roster identity. ETX Defense Node's second
  stored configuration remains a preserved alternate and is not counted as a
  67th asset. Identity-bearing answer-key data stays withheld until blind
  responses are recorded.

This changes the T082 review protocol only. It changes no gameplay, simulation,
public format, dependency, architecture or canon. T082 remains `HOLD`.

## 2026-09-22 — Advance current blind review diagnostically without inventing scores

- After seeing both 24-cell pages, the director said “йдемо далі, наче все
  зрозуміло”. Record that verbatim as a qualitative go-ahead, not as 66 raw
  identifications or a formal 66/66 recognition pass.
- This supersedes the 2026-09-21 requirement for complete per-code answers
  *before displaying the next diagnostic width*. Both 44-cell pages may now be
  shown in the same R-code order, while 72 remains withheld pending feedback.
- The original final-acceptance safeguard remains: uncertainty, collision or
  wrong identity requires revision and a new blind version; explicit
  complete-corpus game-director evidence and acceptance are still required
  before T082 passes or any roster packet becomes production-ready.
- Keep the answer key withheld throughout this diagnostic blind review.

This changes review cadence, not gameplay, simulation, dependency, architecture
or canon. T082 remains `HOLD`.

## 2026-09-23 — Open the 72-cell diagnostic view after qualitative 44-cell feedback

- After both 44-cell pages, the director said “все гуд”. Preserve this exact
  general assessment without inventing per-code identifications or a formal
  66/66 pass.
- Show both prepared 72-cell pages in the same R-code order. The 24/44/72
  board bytes, answer key and source selection remain unchanged. Keep the key
  withheld while the blind view is active.
- T082 remains `HOLD`; a general approval of a review scale does not approve
  production models or bypass the full-roster recognition and evidence gate.

This changes review progress only, not gameplay, simulation, dependency,
architecture or canon.

## 2026-09-23 — Close the three-scale diagnostic, not the T082 gate

- The director responded “все гуд” after both 72-cell pages. Preserve the
  response verbatim as positive qualitative feedback. No R-code-specific
  identifications were supplied at any width, so no 66/66 score is inferred.
- The R-code order, six board images, selection hashes and withheld answer key
  remain unchanged. The diagnostic scale sequence is complete; T082 and all
  production packets remain `HOLD`.
- The exit audit records the remaining source/construction decisions, bounded
  Martian archival gaps, and actual gameplay-camera proof required before one
  final corpus-acceptance decision. It does not make gameplay or canon choices.

This is review-state bookkeeping and evidence audit only. Gameplay, simulation,
dependencies, architecture and canon are unchanged.

## 2026-09-12 — Correct ETX Alien Strike to an exclusively airborne unit

- The game director rejected the unsupported 7693 siege/deployment reading.
  ETX Alien Strike is one continuous flying craft; its source hinges articulate
  panels within the airborne silhouette and never create legs, planted braces
  or a ground state.
- The craft keeps its mid-game structure-assault job and existing economy
  commitment, but applies that pressure while remaining true air. Its
  counterplay is anti-air/interception plus the existing minimum range, not a
  vulnerable deployment transition.
- The state-change command and siege-deployment unlock tag no longer include
  ETX Alien Strike. Surge still improves its weapon cadence but does not invent
  a transformation.
- The internal key `research.ali.siege_phase_coupling` is retained temporarily
  as a compatibility identifier so existing compiled content, saves and replays
  are not broken. Its player-facing canonical concept is now **Aerial Strike
  Coupling**, and it unlocks only the airborne unit.

This is an explicitly authorized gameplay/source canon correction. It changes
Alien Strike's state model and counterplay, but does not change public data
formats, architecture or dependencies.

## 2026-09-10 — Use deterministic concept silhouettes before T082 production modeling

- Every roster asset receives an explicit concept recipe made from five
  reviewable concerns: core mass, locomotion/contact, hero mechanism,
  structural frame and identity-bearing negative space. The recipe also records
  width, height and length ratios without changing the authoritative footprint.
- Blind sheets randomize the complete 66-asset roster behind stable S-codes and
  remove names, factions, roles, colours, icons and selection rings. The same
  codes and one camera-ratio scale rule are reused at 24, 44 and 72 cells; a
  separate answer key prevents automatic self-acceptance.
- The vector generator also produces labeled faction proportion boards, a
  relative-scale lineup and a building skyline/access/network audit. Building
  production-exit sizes come from authoritative runtime content; white openings
  are visual obligations and never new gameplay data.
- The concept geometry is intentionally cheaper than 3D production art. It may
  reveal an identity collision and be revised, but it cannot satisfy model,
  construction, material, animation, gameplay-camera or director-acceptance
  gates by itself.

This is a preproduction review method only. It changes no gameplay, simulation,
public format, dependency, architecture or canon. T082 remains `HOLD`.

## 2026-09-11 — Reject category-primitive silhouettes after a 0/66 blind result

- The game director recognized none of the 66 assets on the first 24-cell blind
  sheets. This rejects the output rather than blaming scale or reviewer memory.
- The failed generator encoded a core, locomotion, hero tool, frame and negative
  space with generic vector primitives. Although deterministic and unique by
  fingerprint, those primitives described vehicle categories rather than the
  specific source constructions required by T082.
- The rejected V1 files remain reproducible diagnostic evidence. Their 44- and
  72-cell reviews are cancelled because enlarging or shrinking an unrecognizable
  identity does not repair it.
- A materially different four-asset Pilot V2 reconstructs isolated concept
  renders from hash-verified instruction pages. Generated imagery is marked as
  a review aid and never replaces the official/archival source evidence. The
  pilot must pass basic blind recognition before this method expands to 66
  assets or exact gameplay-camera scales.

This changes the T082 review method only. It changes no gameplay, simulation,
public format, dependency, architecture or canon. T082 remains `HOLD`.

## 2026-09-10 — Keep Alien production mechanical and craft-derived

- The T082 Alien production-contract draft covers all six units and six
  infrastructure entries with semantic parts, structural load paths, repeated
  modules, adaptation boundaries, contacts, pivots, state beats and sockets.
- Black hull construction, bright-lime conduits and bounded crystal/energy
  hardware carry the shared faction language. Organic tissue, insect bodies,
  nests, tentacles and generic black-neon towers remain excluded.
- The original draft treated both Alien Strike and Infiltrator as transforms.
  The 2026-09-12 canon correction supersedes that Strike assumption: only the
  Infiltrator retains explicit planted contacts, while Alien Strike remains
  exclusively airborne. Razor Skimmer and ETX Servitor retain unresolved
  donor-selection reviews instead of silently averaging source craft.
- Alien Mothership remains one selectable unit whose integrated craft sections
  and bays unfold. Possible internal unit production remains a separate
  game-director proposal; eligible units, price, build time, capacity and state
  requirements are not introduced by this contract.
- Four reusable texture families are specified but not authored: black hull,
  lime conduit, crystal containment and bay/state signals. Identity-bearing
  masses, openings, connections, crystal cages and transformation seams remain
  geometry.

This is preproduction implementation detail only. It changes no gameplay,
simulation, public format, dependency or canon. All packets remain `HOLD`.

## 2026-09-10 — Preserve Martian mechanics and bound archival gaps

- The T082 Martian production-contract draft covers all eight units and nine
  infrastructure entries with semantic parts, structural load paths, modules,
  adaptation boundaries, contacts, pivots, state beats and sockets.
- Open blue/sand-red construction, pneumatic Tubes, asymmetrical equipment and
  visible mechanical work remain the faction language. Martians may not become
  smooth Alien-like energy machines or generic conventional factories.
- The corrected 7302 Worker remains a two-legged open biped. Protector Stance
  and Searcher Brace/Clamp receive credible continuous connected motions rather
  than reproducing hand-separated source rebuilds or changing gameplay state.
- The 7317 Hangar source is divided deliberately among Hangar, Settlement,
  Pressure, Routing and Link functions. Each keeps its own silhouette and clear
  physical route rather than becoming a repeated generic Tube building.
- The 1195 archival gap fixes no Aero Skiff connection or lift geometry; the
  safe draft uses verified 7317 platform/docking grammar. The 3750 gap fixes no
  Link coupler or sled detail because 7317 independently proves the complete
  Tube system. Better evidence may refine, but may not silently replace, these
  boundaries.
- Four reusable texture families are specified but not authored: open frame,
  pneumatic Tube, mechanism/service and route/signal surfaces. Structural and
  moving forms remain geometry.
- The generated matrix functions now receive a faction label explicitly,
  correcting stale Rock Raiders headings on Astronaut and Alien matrices.

This is preproduction implementation detail only. It changes no gameplay,
simulation, public format, dependency or canon. All packets remain `HOLD`.

## 2026-09-27 — T084 Hover Scout production pilot (candidate, unmerged)

Scope: first Hover Scout model only, accepted base `4858c32`; no canon,
SimCore, viewProfile/hash, dependencies, roster/HQ or movement changes.

- Each authored LOD owns actual scanner mesh children under yaw then pitch.
  Sidecar maps the same logical API to GLB-unique per-LOD names; the runtime
  sets all three. Normal gameplay keeps them at rest per T083. Review motion
  is explicitly diagnostic. Historical T081 fixture is preserved.
- Nine authored LEGO material slots are bound to source-coloured M7 material
  instances. Source polymer is nonmetallic; transparent source lenses/visor
  do not emit. Only the flat tile slot is recoloured by team. A short signal
  uses an existing presentation event/socket, not new simulation truth.
- Stable ContentId selects the production GLB in UnitViewManager. The existing
  actor wrapper, input, UI/health/selection and other-unit primitive fallbacks
  remain. Ground-origin model receives translation, never footprint rescaling.
- Model-local stud scale is .32 world units. Existing Crew proxy height is 1.45;
  pilot proportions are approximately 1.52 tall. This is a candidate for visual
  judgement, not a universal LEGO-mm/roster rule.
- Blender 4.4.0 build 05377985c527 is recorded and version-gated. Independent
  regeneration produces identical GLB bytes. New version needs revalidation.
- Runtime geometry is joined by assembly/material: 12 mesh/surfaces per LOD;
  ceilings 16 surfaces and 11000/4000/2000 triangles. These are pilot technical
  budgets, not new canonical global limits. Zoom LODs preserve the silhouette.
- Sidecar validator checks transformed bounds, actual descendants, sockets,
  material slots, counts, import settings and content hash. Runtime asserts
  pivot motion, team isolation and zoom switching. Original T081 still checked.
- 45-model rendering is DIAGNOSTIC. Full mixed battle and remaining audit
  issues are BLOCKING_LATER; director appearance acceptance is BLOCKING_NOW.

Records: [production/review](T084_HOVER_SCOUT_PRODUCTION.md),
[independent audit](T084_CLAUDE_AUDIT.md), [issue status](T084_ISSUES.md).

## 2026-09-27 — Normalize private LDraw library audit scale

- For private `SourceModelAudit` imports, use one game-relative coefficient:
  20 LDU per brick pitch maps to 0.32 world units, or 0.016 world units/LDU.
  LDraw's 0.4 mm/LDU documents source proportions; it is not used as Blender
  metres or as the game's asset size. The brick (24 LDU) and plate (8 LDU)
  height ratios remain unchanged.
- A standard figure about five brick pitches tall is about 1.60 world units at
  this coefficient, close to the T081 pilot proportions (about 1.52) and the
  existing Crew proxy (1.45). This is a shared source-audit normalization, not
  automatic acceptance of every production unit's final dimensions.
- LDraw's negative-Y up axis maps to Blender +Z. Inspecting the isolated Scout
  shows its control console (2342.dat) 40 LDU along source -Z from the pilot's
  hips (3815.dat); this local forward direction maps to Blender +Y. Source +X
  maps to Blender -X. Other source models need their own forward evidence before
  conversion; the set-wide MPD origin is not forward-axis evidence.
- This decision covers only private LEGO source inspection. It changes no
  game asset, camera, T083 package, canon, simulation, or public format. No
  library batch conversion is authorized or performed here.

## 2026-09-27 — T084 single-source digital LEGO preparation

Director-authorized scope: reusable source preparation, only 4910/7647/7317
controls; preserve existing Hover Scout and audit. `tools/lego_prepare.py` is
a bounded file compiler, not a persistent library coordinator. LXF Rigid/Joint
connectivity plus authored groups supplies candidates; manual JSON distinguishes
independent objects/modules/figures/accessories. MPD placement paths are bound
to source SHA256 to prevent silent reuse after reordered export. Blender keeps
per-placement IDs, colours, source pose and mechanical ownership; future LOD
merges must remain within matching assembly/mechanism keys. No automatic
animation, inferred neutral pose, universal scale acceptance, gameplay change,
new dependency or T087 implementation. CPU-only optional preview, hard timeout,
Python exit-code propagation and no automatic retry. Full evidence and limits:
[T084 digital preparation](T084_DIGITAL_MODEL_PREPARATION.md).

## 2026-09-28 — T084 corrected single-set catalogues

- Pair by original LXF Part order with a measured full Stud.io MPD where
  available; use the paired 690-Part control for the 7317 central module.
  Other 7317 components use exact source design geometry, installed Studio
  axis-angle/local rules and verified identity aliases. Ambiguous or absent
  local mapping remains a named catalogue exception. A render is not a
  production-geometry acceptance.
- Preserve one source Part ID and its Bone pose through grouping; a private
  SHA-pinned `overrides.json` partitions connected components and may split
  a small rider from its vehicle by explicit Part IDs. A source Joint records
  possible physical motion only; no animation is enabled.
- Treat the large 7317 tubes, stations and hangar as modules of one linked
  source construction. Connectivity alone cannot create game buildings.
  Exact 305→2335 alias geometry does not excuse the unresolved `part:903`
  pose, and the 4150/14769 underside is a real physical variant.
- One-set rendering uses original LDraw colours, a bounded Blender process,
  embedded catalogue images and a per-set cache. No dependency, game model,
  scale, T083, SimCore or canon change. See
  [catalogue evidence](T084_CORRECTED_CATALOGS.md).

## 2026-09-29 — T084 diagnostic browser path after Loader failure

- Preserve the existing Lxf2ldr conversion rules. A thin Node wrapper records
  LXF source-ref provenance and checks 48/48 and 39/39 part coverage; its MPDs
  hash-identically to the earlier uninstrumented converter output.
- Use the official Three.js LDrawLoader and packLDrawModel.mjs for diagnostic
  views. The apparent 4910 hang was a rejected missing subobject: four files
  are present in Studio's `UnOfficial/parts`, outside the prior Official-only
  path. A read-only symlink overlay exposes exact filenames and contents.
- Treat every converted view as diagnostic until physical variants, print
  orientation and world transforms are checked against source evidence.
  4910 preserves its 29+19 assembly ownership but has measured shape/pose
  differences; 7310 retains 39 placements but `3942b` and the missing head
  print block production approval. The browser path does not emit production
  GLB or change an accepted game model.
- Blender 4.4 and isolated official 4.5.14 both crash in Metal before Python
  on this host. Do not make the diagnostic path depend on Blender startup;
  revisit production export only with a new host-level hypothesis. Detailed
  commands, logs and machine evidence are in [the recovery journal](T084_PIPELINE_RECOVERY.md).

## 2026-09-29 — T084 direct GLB export control (unmerged)

- For the trusted Stud.io 4910 MPD only, the existing Three.js 0.186.1
  `LDrawLoader` and official `GLTFExporter` can emit separate 29/19-part GLBs
  without Blender. Preserve a named node per placement, identity assembly
  root and an explicit LDraw-to-Godot source frame at the established scale.
- Isolated Godot 4.7.1 import and source/GLB re-import match part identities,
  triangles, materials and bounds. GLB re-import splits the internal meshes of
  two printed station parts; retain the strict structural REVIEW until its
  acceptance rule is explicit. Do not infer that this validates Lxf2ldr part
  choices, production pivots/LOD or game integration.
- Clean staged replay produced byte-identical GLBs. The narrow exporter,
  comparison and full logs are in [the direct GLB journal](T084_DIRECT_GLB_RECOVERY.md).

## 2026-09-29 — T084 printed-part GLB structure and 7310 diagnostic continuation

- Replace a mesh-node-count equality gate with a stricter representation-neutral
  rule: one unique named parent per source placement, no orphan meshes, and
  identical oriented world-space triangle multisets by material name, sRGB
  color, alpha, transparency and sidedness at 0.00001 Godot-unit precision.
  The rule passed all 48 trusted 4910 parts, rejected four injected defects,
  and Godot moved every descendant mesh through its part parent. Internal
  print mesh partitioning is safe under that rule; the prior structural REVIEW
  is closed for this MPD only. Godot visual control images were captured in an
  isolated scene.
- Permit the same direct transport path for the existing 7310 Lxf2ldr MPD
  only with `DIAGNOSTIC_ONLY` GLB metadata and named unresolved variants.
  Independent Godot import/render passed 39 parts, 25,493 triangles and scale.
  Do not promote its physical part choices, missing print or source pose to
  production. Evidence and limits: [direct GLB journal](T084_DIRECT_GLB_RECOVERY.md).

## 2026-09-29 — T084 pinned LDraw library QA overlay (unmerged)

- Compare every selected Studio Official/UnOfficial file and recursive dependency
  against SHA-pinned official LDraw 2026-08, but do not replace a named LEGO
  mold merely because the official file is newer. Keep source mapping validity
  separate from technical library geometry status.
- Keep the installed Studio library read-only. Pin only six files in an isolated
  overlay for two evidenced dependency repairs: the previously verified 30324
  wheel parent/subpart/primitive and 2654a's same-name missing subpart/primitive
  chain. Fingerprint recursive dependencies so an update invalidates all users.
- Treat the official packer's zero exit as insufficient: source-selected LDraw
  names must resolve before a packed model may be rendered. 4970 and 7646 are
  blocked on `63965a.dat`/`ls01.dat`; diagnostic coverage is not production
  approval. Full evidence: [T084 library QA](T084_LDRAW_LIBRARY_QA.md).

## 2026-09-30 — T084 diagnostic missing-part recovery (unmerged)

- Stage the 12 selected names absent from Studio but present in pinned official
  LDraw, their absent descendants and any root-specific variant subparts in a
  shared **diagnostic-only** overlay. Keep shared Studio primitives untouched;
  record revision mismatches and invalidate only dependent model fingerprints.
  A resolved file and dependency graph do not certify the LXF mold or print.
- Treat Lxf2ldr `ls01.dat` as an LSynth control marker. For the evidenced
  `60169` chain and `57539` hose families, materialize the official LDraw
  sections against source Bone/provenance data in derived MPDs, leaving the
  original MPDs/LXF unchanged. Unsupported families remain blocked; no empty
  placeholder or silent missing-segment success is allowed.
- Export 4970/7646 only as marked diagnostic GLBs through existing Three.js,
  then require independent Godot part/triangle/dimension/palette checks. Their
  flexible poses and source physical variants remain `REVIEW_REQUIRED` for
  production. [Evidence](T084_MISSING_PART_RECOVERY.md).

## 2026-09-30 — T084 complete diagnostic library pass (unmerged)

- Extend the existing Bone sweep to the whole `TECHNIC_FLEX-SYSTEM_HOSE`
  family using the pinned official 77/u9053 cross section. Serialize joined
  LDraw quads to avoid gaps between straight segments. Keep all resulting
  flexible geometry `REVIEW_REQUIRED` for physical pose and roll. Refuse the
  8.5L hose and flexible axle families until section spacing and end alignment
  can be proven; do not implement set-specific substitutions.
- Refuse a bare `2573b → 2573` rename: the LDraw authors describe an
  orientation correction and compensating moved-to matrix, but the current
  pinned official release provides neither `2573b` nor that matrix.
- Append only the pinned official colour-189 definition to the isolated
  diagnostic overlay, preserving all other installed Studio definitions.
  Treat magenta fallback material as a browser-export failure and fingerprint
  the added colour only in affected model caches.
- Allow complete packed MPD, three-view GLB and isolated Godot checks for
  technically unblocked sources only. Keep diagnostic transport separate
  from mold, print, flex, semantic assembly and production approval. Cache
  paired old/official geometry comparisons by recursive SHA-256 closure and
  rank evidence signals; hash differences alone are never defect proof.
  [Evidence](T084_COMPLETE_FLEX_LIBRARY_PASS.md).

## 2026-10-01 — T084 Human Review Workbench UX (unmerged)

- Follow the director's one-screen/one-question requirement with a Ukrainian
  presentation layer over the existing review data. Show exact target geometry
  alone by default; complementary source geometry is optional translucent
  context. Preserve packed-MPD hash/coverage guards and every original source.
- Replace mandatory human notes with button-derived provenance in the existing
  note field plus optional user text. Keep override schema/enum compatibility
  and the candidate-only rebuild with `production_authorized=false`.
- Auto-select a unit only when there is one candidate. For ambiguous sets,
  require a human-name selection before saving an included role; never guess.
  Missing/identical geometry and unrendered composite clusters remain open.
- Keep reproducible UI/server templates and installation separate from queue
  rebuilds. Resolve existing library primitive/subpart URLs read-only and serve
  their exact bytes; do not repair or substitute source geometry in the UI.
- After director login, run Claude as an independent read-only reviewer with
  only Read and no MCP/customizations/write/command tools. Preserve its complete
  static report and the earlier failed-auth evidence. Critically apply bounded
  mobile/navigation/missing-image corrections, hide the box in isolated view,
  and retain all role mappings, override semantics and acceptance requirements.
  Human UX acceptance remains open. [UX evidence](T084_HUMAN_REVIEW_WORKBENCH_UX.md).

## 2026-10-01 — Workbench comment persistence and input ambiguity (unmerged)

- Save optional comments independently, await their flush before navigation and
  answers, and retain a browser-local draft across interrupted saves. Preserve
  the v1 file and old decisions; unanswered comments do not invent a role.
- Require targeted decision/comment preconditions at the local write boundary;
  reject stale tabs and preserve different per-case comments during group choices.
- Fix the left SOURCE_OFFICIAL presentation boundary to record the source design
  identity. Retain the three old ambiguous groups, mark them for explicit human
  re-confirmation, and add displayed-label/version provenance for new choices.
- Serve only additional image files actually referenced by approved review pages;
  handle embedded/external images and load errors without exposing developer HTML.
- Treat the director's nine geometry comments as open evidence rather than
  automatic geometry/canon edits or production approval. Rebuild remains
  candidate-only with exact source membership and false authorization.
  [Reproduction, audit and verification](T084_HUMAN_REVIEW_INPUT_FIXES.md).


## 2026-10-01 — T084 post-review evidence additions (unmerged)

Director authorization: apply the completed 57-question review unchanged and
research deferred cases automatically, without production export. Definite human
choices always win; an UNSURE record can be complemented by separately pinned
official evidence. `t084_resolve_review.py` produces reversible research records;
small rebuild/reduction hooks consume them after validating input/reference
hashes. Source geometry conversion, canonical reconciliation and enrichment
algorithms are unchanged. Missing evidence remains explicit; no new human queue
is inferred merely because a substitute renders.

Catalog correspondence closure requires explicit official LDraw catalog labels
or identity-frame aliases, selected converter mapping, unique set/color inventory
identity and exact aggregate quantities. This closes a logical correspondence,
not physical mold/print/pose QA. Shared human decisions require the same complete
comparison signature and no print or set-scoped policy. Completed/answered cases
are excluded from unresolved queue counts but their source records remain.

Official component evidence complements four 7699 UNSURE choices and assigns
four detached 7648 members to the director-selected owner. The authored 2573b
rotation plus six source axle alignments proves an old-frame official-wheel
correction in a separate raw diagnostic MPD; no library/game asset is promoted.
64230 hose mismatch and 32199 flex remain unresolved. All 34 candidates stay
unauthorized and all original source/override records remain intact. See
[applied review and exact remainder](T084_APPLIED_HUMAN_REVIEW.md).

## 2026-10-01 — T084 reusable blocker evidence (unmerged)

The director authorized autonomous closure of the frozen 393 reconciliation
blockers, preserving all 57 answers and pausing production export. Research
grouping does not authorize cross-colour, cross-print or cross-set extrapolation.
Seven bounded evidence rules close 56 baseline blockers; 337 remain. All-scope
additions total 62 records, so the original 493 deferred cases have 105 closures.

Use explicit numeric LEGO aliases from the pinned official palette, not Studio's
incorrect Earth Orange mapping or RGB resemblance. A uniform inventory colour
is usable only with a unique selected catalog root and exact full-set aggregate
quantity; preserve fan colour separately. A real unique catalog-labelled print
can specify a required correction without approving the current wrong print.
Same logical modern mold is acceptable, with independent colour/quantity/print
and physical appearance gates. Incomplete cases remain open and uncounted.

Effective scope mechanically applies existing automatic, human and separately
pinned research ownership; stale original targets cannot override human
exclusions. Backpack, magnet and projectile ownership follows official
instructions and already established owners, without new gameplay or poses.
1/34 has complete reconciliation evidence; 0/34 is production-ready. Native
sources, canon, T083, SimCore, scale, game assets and human answers are unchanged.
Flex families now have additional original/template and LSynth end-profile
evidence, but neither 7313/64230 nor 7699/32199 is promoted. See
[conditions, residual gates and executed verification](T084_PRODUCTION_BLOCKER_RESOLUTION.md).

## 2026-10-01 — T084 track/Aero Tube composites (unmerged)

Three bounded family rules close 12/337 reconciliation blockers, covering 208
source Parts; 325 remain. Canonical quantity belongs to a reversible aggregate,
not each fan link/pulley/brick. All source Parts remain covered individually.
Modern molds and genuine composite substitutions stay distinct. Correspondence
never approves approximate fan geometry, tube length, endpoint seating or pose.

Use exact rigid design/material/relative-position/rotation signatures, native
ring axes, distinct end ports, official installation steps and inventory counts
together. 7690's 5 spatial groups are 4 physical runs: one axial seam has no
joiner; two endpoint seating errors stay explicit appearance corrections.
7317 has 9 short and 4 long joiner signatures, matching BrickLink's redesign
note; the pinned inventory's 13-long normalization is not authority to replace
all short joins. Source/inventory colour difference also remains open. Loose
7697 tread templates are not silently discarded or counted as extra belts.

A frozen 337-case ledger preserves the previous 393-case report, all prior
research, human answers/comments, source models and false authorization.
All34 candidates have exact source coverage; 1 reconciliation-complete and
0 production-ready. See [family evidence, gates and verification](T084_TRACK_AERO_FAMILY_RESOLUTION.md).

## 2026-10-01 — T084 complete Rock Raiders cab-frame allocation (unmerged)

One evidence rule maps each hash-verified 41-Part Brown lattice in
4940/4950/4970/4980 to one Brown 30298 aggregate, closing 10/325 blockers.
315 remain; 1/34 candidates has complete reconciliation evidence, 0 production
ready. Official installation pages, pinned inventory, shared rear hinge/bridge
structure and separate full native pose records jointly constrain application.
Do not treat component clip mold suffixes as cage equivalence. Aggregate quantity
is one; all source Parts and accepted ownership remain, including 4980's detached
clips. Both family caches now merge allocations by identity and reject conflicting
records rather than discarding previous family allocations. Physical cage geometry
and fitting remain separate gates; production_authorized=false. All 57 answers
and 18 comments are byte-identical; no human session or production export.
Next research: complete 72504 ribbed-hose representations versus 78c04/10/13/14.
See [bounded evidence, regressions and executed verification](T084_COCKPIT_FRAME_RESOLUTION.md).

## 2026-10-01 — T084 complete ribbed-hose run correspondence (unmerged)

Five context-constrained rules allocate 14 whole hoses (28/32 source endpoints)
to official 78c04/10/14, closing four blockers; 311 remain. A sixth researched
7316 78c13 context has accepted split ownership and is not allocated. Explicit
per-set canonical IDs allow a shared source case to map 7694 to 4L and
4970/4980 to 14L without aliasing 72504. Strict subset progress gives 12
7699 ends verified 4L identity but leaves the mixed 7316/7699 case blocking.
Partial progress cannot override human answers or claim full-case closure.
Silver179 is unbridged, so Pearl Light Gray135 requires later appearance
correction. Inventory quantities count whole runs; source Parts, native Bones,
loose templates, accepted choices and all previous evidence stay intact.
All 34 manifests have exact coverage; 1 evidence-complete, 0 production-ready,
production_authorized=false. No human queue or production export. Next split
50746/54200 into exact inventory contexts and genuine proxies before closure.
See [evidence and executed verification](T084_RIBBED_HOSE_RESOLUTION.md).

## 2026-10-01 — T084 autonomous catalog/appearance-gate separation (unmerged)

18 examined families close 13/311 cases; 298 remain. Seven cases have explicit
physical identity/exact whole-family quantity with colour assignment kept at
an independent later appearance gate. Five unique whole-physical-family print
corrections require actual official patterns; blanks/wrong source prints are
not approved. One Blue6562/3749->43093 rule is a real friction-variant substitute,
not mold equivalence. Eight mixed cases gain strict-subset correspondence,
including 37 normal 50746/54200 placements; three older/source substitutions
stay open. Partial records cannot override human answers or close mixed cases.
Full budgets include all selected roots and reject extra accepted substitute
allocations. Frozen original/pattern caches preserve previous evidence.
After each wave, rebuild queue and 34 candidates; all source coverage PASS,
1 evidence-complete, 0 production-ready, production_authorized=false. All 57
answers/comments unchanged. Last two large substitute families yield no new
rule; next research is 7691 official construction correspondence, not broader
aliases. No production export, ownership guesses or new human queue.
See [full bounded evidence and verification](T084_AUTONOMOUS_RECONCILIATION_CLOSURE.md).

## 2026-10-01 — T084 whole factory constructions and target-scoped cascade (unmerged)

Instruction steps, exact factory inventory and complete native construction
signatures identify three 30584c01 pumps and four 57796 body/actuator pairs.
Do not classify 7691 pump bellows as alien 58846 hull corners or spend one
factory inventory slot per digital contributor. Retain original whole/partial
research records; append whole correspondence proof and close only when all
current target contributors are covered. This complements 37 earlier normal
cheese matches with two pump contributors, without a blanket alias.
Two native guide paths belong to the existing 52-ring Aero Tube run: append
contributors through an immutable allocation-extension record, still one tube.
No source/ownership/geometry mutation; all human choices retain authority.
46/298 cases close, 252 remain; all 34 exact coverage, 2 reconciliation-complete,
0 production-ready, production_authorized=false. Final mold/fit/appearance gates
stay separate. [Evidence, regressions and executed checks](T084_WHOLE_SUBSTITUTION_MAPPING.md).


## 2026-10-03 — T084 RR instruction contributor proofs (unmerged)

Whole digital cockpits/chassis, complete laser and drills are identified by
verified instructions, exact inventory slot, complete native signature and
existing target ownership. Nine known instances share four construction rules;
six printed-part subfamilies use 11 exact remaining colour budgets after all
composite consumption. Never alias individual Green contributors to molded
elements or infer a print solely from source colour. Every current-target
contributor must have evidence before its deduplicated case closes.

Keep earlier full/partial/whole proofs immutable; append per-contributor
instruction proofs when a mixed case maps to several official elements.
Two additive corner-member extensions consume their original quantity-one slot.
Two explicit page-locator errata preserve the original record and correct only
materialized installation metadata after full-resolution verification.
Validators reject overlapping allocations, duplicate members, ordinary/composite
double spending, changed proof IDs and human-decision replacement.
69/252 blockers close; 183 remain (123 researchable, 60 technical, zero human-only).
Two subsequent mixed tile/pin diagnoses produce no safe closure: stop this
bounded pass without blanket aliases. All 34 source coverage PASS; two
reconciliation-complete, zero production-ready, false authorization.
Geometry/appearance/pose/promotion remain later gates. No source, ownership,
canon, dependency or game asset change.
[Executed checks and evidence](T084_ROCK_RAIDERS_RECONCILIATION.md).


## 2026-10-03 — T084 functional pins and instruction-derived ownership (unmerged)

Distinguish non-friction 32556a/b from friction 6558. Eight installations have
instruction, inventory and native attachment evidence; remaining seven pin
placements cannot inherit correspondence from colour or inventory totals.
The two mixed pin cases stay open. No blanket mold or functional alias.
Four contained crystals inherit accepted vehicle ownership; the 4950 helmet
and held tile inherit the already included operator. Two unattached 7697 belt
reference copies are explicitly excluded only because previously proven fitted
runs consume both official inventory slots. Preserve every source Part and
original record; do not replace a human choice or infer ownership from distance.

Complete two-Part steering/turntable factory constructions consume one official
inventory slot per pair. Unique printed physical-family inventory budgets may
close identity correspondence, with actual print, colour, installation pose and
appearance kept at later gates; no exact print installation step is claimed.
Mixed and surplus tile families remain open. Last two follow-up passes yielded
one case and zero, satisfying the bounded low-yield stop condition.
15/183 blockers close; 168 remain (111 researchable, 57 technical, zero human).
All 34 coverage PASS; four reconciliation-complete, zero production-ready,
production_authorized=false. All 57 answers/comments and prior proofs preserved.
[Full evidence and executed checks](T084_PINS_OWNERSHIP_RESOLUTION.md).

## 2026-10-03 — T084 instruction-derived attachment scope (unmerged)

Use complete instruction sub-build/final-construction chains and exact named
native attachment contexts to inherit accepted scope, never nearest origins.
Nineteen of63 questions close with five bounded ownership rules. Eight known
7316 hose-core remnants inherit the exact accepted core exclusion; docking bay
and hose endpoints keep their separate existing decisions and split-scope gate.
Mounted capture payloads are equipment, not automatically free-standing crew.
Three exact vehicle-carried source30593 sled copies correspond to official
White58843 inventory using a separate digital-substitute rule; no mold alias,
no surplus-copy extrapolation, no final geometry approval. Two newly exposed
part cases close; no additional baseline part case is hidden by target scope.
149/168 blockers remain; 92 researchable,57 technical,zero human-only.
Two subsequent loose-hose/band allocation families give zero safe closure;
retain explicit missing path/copy evidence and stop this bounded pass.
All34 exact source coverage, four reconciliation-complete,zero production-ready,
false authorization; human57 and previous records preserved. No canon or game
change. [Evidence and verification](T084_ASSEMBLY_OWNERSHIP_INSTRUCTIONS.md).


### 2026-10-03 — T084 bounded part identity / digital substitutes

T084-only, unmerged: 11/105 part cases closed by 12 constrained rules.
Unique figure inventory and official assembly insets establish seven heads;
unique physical-family/print budgets establish 3298/3960 panels. Instruction
roles distinguish 7313 paired hinge vents from the single cockpit display
without relying on source colour or raw guessed candidates. Round 75535/62462
joiner equivalence uses alternate relationship, pinned 2L pin-hole geometry
and installation; unproved 7644 pair409/417 stays open. Engine step61 proves
four remaining functional 32556-to-6558 substitutes, distinct from mold policy.
All geometry, print orientation and fitting stay later gates. No new composite
proxy or owner reassignment. Two mixed slope/tile families give no safe complete
case closure; retain them researchable. 138 blockers (81 research/57 technical/
0 human), eight complete reconciliation candidates, none production-ready.
57 answers/18 comments, all sources and previous evidence preserved.
An obsolete permanent-partial test was corrected to verify both the historical
gap and closure only after new p41 evidence; partial-budget protection retained.
62 evidence tests,13 resolver tests, source audit and targeted assets PASS.
[Detailed evidence](T084_PART_IDENTITY_CLOSURE.md). No canon/game change.

## 2026-10-03 — Bounded context routing and existing T083 gate coverage

Keep permanent authority, canon, determinism, approval, Git and regression rules
in AGENTS.md. Route player-facing setup, Godot automation and completion details
to mandatory named sections of AGENT_WORKFLOW.md, preserving their original text.
PROJECT_STATE remains the sole current-status source; T084_CONTEXT_MAP only locates
records. Preserve the exact later local T084 state in a historical archive without
promoting its diagnostic evidence or copying unrelated implementation.

The unchanged `tools/verify.sh` already schedules `m85-t083-target-gate` for
`--targeted design-package` and full/milestone/M9, not references or integration.
A clean baseline `./tools/verify.sh --targeted workflow` failed two routing tests
because their expected sets predated that gate. Add the existing gate to those
sets and assert its BLOCKING_NOW label; retain exact-set assertions and all
other stages/classifications. This repairs stale test expectations, not acceptance
criteria or runtime routing. Evidence and preservation review:
[context cleanup](CONTEXT_CLEANUP_REVIEW.md).

## 2026-10-04 — Intermediate T084 checkpoint and content-preserving cleanup integration

Preserve unfinished recovery work in `b3c4a25df682b929f01fc5059eb100237fe199f0`, separately from
documentation cleanup `1e4827b`. Keep every newer technical entry and original
research record. Existing exact state archive matches the pre-integration bytes;
no duplicate snapshot is needed. Context routing now points to checkpointed tools,
while ignored/private inputs remain outside Git. Missing pinned-library files are
an explicit reproducibility limitation, not permission to weaken hash validation.
No modeling, research closure, production promotion or main merge occurs here.
[Scope and verification](T084_CHECKPOINT_INTEGRATION.md).


## 2026-10-12 — bounded7302 stylized walking presentation

Director authority: “надихнись АТ-СТ із зоряних війн, можеш порушити правила
фізики лега, або не порушуй, але зроби динамічний рух”. This explicitly supersedes
7302's source-axis presentation blocker; neither priorA norB is silently adopted.
Use finite two-foot world contacts with smooth alternate steps and analytical
alignment of the actual hip/ankle link, allowing axial span extension. Preserve
GLB bytes, operator assembly, simulation authority, all accepted presentations
and historical receipts. No new navigation/terrain/physics subsystem or gameplay
state. See [research and implementation](T087_7302_STYLIZED_WALK_2026-10-12.md).


## 2026-10-15 — T086 bounded modular construction and diagnostics

Authority: [explicit director instruction](../../Content/Presentation/t086-modular-engineering-authorization-2026-10-15.json).
For HQ, Service Bay and Settlement Station, instruction-grounded genuine-part
engineering supersedes instruction-only joint restrictions. Exact instructed
modules, derived structural repetition/repositioning and custom LEGO-compatible
connections are recorded per part. All real moulds retain native dimensions.
This authorizes three presentation candidates, not gameplay/canon, animation
acceptance, an external Tube route, new dependencies or normal-game integration.

- Fit is checked against actual unscaled accepted1195/4910/7302 GLB triangles,
  on the canonical off-centre production socket at x=-1world. Medium6x6 plan and
  the unaccepted4950 whole-scene height remain a clearly labelled envelope only.
- The station preserves the original27-part7317 control module; occupied side
  alcoves leave all four cardinal gates open. Small native30585 fittings are
  utility connections, never robot-sized Tube entrances. External23221 remains
  too narrow for7302 and separately SOURCE BLOCKED.
- M7 default outline remains unchanged. It saturates dense CAD surfaces at low
  angles; only the access diagnostic disables the screen outline, with explicit
  UI text. Geometry, unit scale and materials remain identical.
- An actual repeated station export exposed opposite indexed interior faces
  after strategic triangulation. The existing HQ cleanup is opt-in for this new
  station only. Both internal sides are culled before Mesh.validate, removing
  arbitrary normal choice. Two R6 exports are byte-identical; deep checks pass.
  Accepted assets and other exporter paths are unchanged.
- Two old functional regression tests now read the frozen failing source-only
  fixtures rather than assuming the current Bay/Station must forever fail.
  Failed-facet/version/acceptance guards remain intact; seven new regressions
  cover actual fit, canonical socket, native dimensions, contacts, Loader
  provenance, repeatability and readiness. No acceptance criteria were relaxed.

See [construction, exact versions and verification](T086_MODULAR_ENGINEERING_HANDOFF_2026-10-15.md).

## 2026-10-16 — T086 delegated native-part designer continuation

[Explicit authority](../../Content/Presentation/t086-designer-authorization-2026-10-16.json)
delegates layout/appearance judgement for recognizable genuine-part facilities.
The bounded batch redesigns Settlement and builds Solar Array, Crystal Vault
and Routing Laboratory. It changes no canon, gameplay, architecture, dependency
or accepted model, and infers no final appearance acceptance.

- Keep exact instructed modules, derived techniques and custom native joints
  distinct per part. New explicit recipes do not call the rejected generic
  facade generator. Preserve native mould dimensions and rigid transforms;
  archive each version with Blender/LDR/assembly and the matching recipe.
- Station replaces the tall mast/broad roof with four occupied glazed work
  modules and a narrow supported command bridge. Actual unscaled7302, on the
  canonical off-centre exit and both route orientations, determines clearance.
  No small service fitting is represented as a robot Tube entrance.
- Solar panels remain six flat rectangles, with genuine3937/3938 hinge axes
  and one physically connected upper rail per row. Static12degree presentation
  does not invent illumination/output or panel-tracking behavior.
- Vault uses complete native58827 girders; three meaningful crystal racks fill
  the enclosure. The normal-plate foundation is grounded explicitly. Crystal
  moulds and decorative stock do not change economic capacity or emit light.
- Laboratory uses a source7317 platform, native30134 stair and complete
  same-origin3403/3404 turntable. Eight real48092 quarter bricks form the large
  drum; three short throats demonstrate research rather than cargo routing.
- A global AABB cannot measure clutch depth on tilted plates. Preserve raw BVH
  contacts, repeat depth in an actual part frame, then classify only registered
  native hinge/axle/bearing interfaces using measured pivots/axes/origins.
  No general deep-contact exemption. Ground-connected AABB paths remain
  DIAGNOSTIC, not manufacturing or stud-clutch certification.
- A final native stud-row audit caught21 between-stud placements that triangle
  intersection checks could not reject. Correct two Station seam plates and
  nineteen Vault crystal/guard/clamp/tie placements;625 ordinary upright custom
  parts now pass the bounded native-lattice check. The earlier internal versions
  are retained and explicitly superseded as assembly-invalid, with regression
  coverage proving their failure. No human had accepted those versions.
- Existing deterministic opposed-interior-face cleanup is opt-in for these four
  new exports. All four independent rebuilds produce identical GLB/LDR/assembly/
  ink; accepted exporter paths/assets are not regenerated or changed.
- Historical R6 regression binds its immutable exact manifest. It must retain
  its old fit/rebuild assertions without asserting that every future authorized
  Station has the R6 hash. Separate current-version regressions preserve all
  failed-facet/stale-hash/readiness guards and current Worker-fit checks.

Four engineering gates,31 regressions, targeted assets, actual Metal rendering
and accepted-protection checks PASS. All four new exact versions still require
director appearance judgement. [Current handoff](T086_DESIGNER_CONTINUATION_2026-10-16.md).


## 2026-10-19 — T075 bounded RR command AI and shared building visibility

Authority: director continuation request (one RR bot, prepared map, ordinary M8
commands, no economy/combat rebalance) and explicit reply “Так, виправити однаково
для гравця й AI” to the reproduced HQ self-occlusion issue. The sole canon edit
clarifies that a currently visible occupied structure cell makes the entity
visible. Fog cells and blocking behind the structure are unchanged. Shared
EntityVisibility is used by knowledge, presentation/network snapshots, targeting
and network command validation. No binary protocol, save format or dependency change.

The initial bot is a small stateless priority profile at2Hz, with strategic opening,
economy and tactical-group decisions. Tick plus copied player knowledge determine
all commands. Normal CommandExecutionSystem, production/construction/combat/path
systems execute them. The match adapter additionally applies the existing server
command validator. Decisions have at most8 commands and6 placement previews;
failed/unavailable economy/site work is reconsidered at10-second intervals.
The existing pathfinder remains sole navigation authority. No coordinator/solver,
new balance, hidden enemy state, freebies or scripted battle result was added.
This matches the simple finite-state/priority approach, informed by primary
[Game Programming Patterns](https://gameprogrammingpatterns.com/state.html) and
[Godot's official FSM demo](https://github.com/godotengine/godot-demo-projects/tree/master/2d/finite_state_machine),
without importing either implementation or a package.

Replay uses the existing format. StateHasher includes pending command buffers;
preloading a complete tape cannot be compared to a live intermediate hash with
only one-tick input pending. The new harness keeps live boundary hashes separately,
replays input at the original boundaries for those comparisons, and verifies the
ordinary preloaded replay's final hash. Existing replay checkpoints/formats/tests
are unchanged. A mid-match snapshot can reconstruct the stateless bot directly.

A raw worker-removal regression exposed a stale primary-builder handle. The bot
checks actual owned construction assignments before adding an assistant, avoiding
repeated assistants and preserving the full canonical amount of builder work.
Full-roster AI, expansion/technology/faction planners, public skirmish integration,
full M8.5 art and M9 acceptance are outside this first bounded prototype.

The destroyed-army regression originally waited only60s after a loss, shorter
than the remaining serial queue plus a paid36s replacement. Its fixture now waits
three canonical production durations plus10s and retains the exact3-unit assertion.
This corrects test timing, not production timing or acceptance criteria.


T075 quality stop: both the original single-visible-deposit opening and the
subsequent two-deposit/least-assigned variant complete the legal match but expose
persistent Crew delivery stalls. Current worker7 retains full cargo and a movement
target for5136 stalled ticks. The no-idle-deadlock regression remains BLOCKING_NOW;
no third attempt or navigation subsystem expansion follows without explicit
scope approval. See T075_CREW_NAVIGATION_BLOCKER_2026-10-19.md. Final NUnit327/328
PASS; replay checks32 live boundaries and final hashDA9034DFE7CB9CD5 before the
navigation assertion fails. The whole integration profile is not PASS.

## 2026-10-19 — T075 director-authorized shared Crew navigation repair

The director explicitly authorized bounded root-cause investigation and changes
to existing movement/navigation after the above stop. Preserve the old RED case,
AI/map, canonical balance, collision rules and all acceptance history. No traffic
coordinator, scheduler, new planner or replacement pathfinder is introduced.

The original replay still hashesDA9034DFE7CB9CD5 under the pre-repair pipeline with
read-only instrumentation. A frozen end1425 snapshot proves a consumed coarse
waypoint is not exact arrival: worker9 remains0.53442 from its target and2.03440
from Ore, with no intent. Independently, LocalSeparation skips immediate/future
collision scoring for lower-priority neighbors; final safety cancels worker7's
selected step against9 (and9 against stationary miner10). Repath returns the
same valid route and cannot correct these local execution defects.

Retain exact final endpoint steering for nonempty corridors, including existing
formation staging endpoints; empty corridors remain stopped. Apply immediate
candidate collision safety regardless of priority. Right of way between movers
still governs anticipation, while stationary workers are anticipated as physical
obstacles. This aligns candidate choice with unchanged final collision safety;
terminal steering alone or immediate safety without stationary anticipation did
not repair the complete hauling cycle. Radii, compression duration, priorities,
rates, interaction distances, formats and stable14-candidate/24-neighbor bounds
stay unchanged. Diagnostic callbacks are optional, unhashed and never used by AI.

Original RED→GREEN tests preserve the exact snapshot and cargo accounting;
worker7 deposits8 once at1442 and resumes mining. Full NUnit334/334 passes,
including representative24, legal commands, economy/construction/production,
combat/navigation and replay. Additional2/3-worker receiver congestion and
closed→opened route tests pass. Two fresh actual matches and Godot produce
victory6372,34 legal commands/0 rejected, final hash444E2F86CAAAA590; all31 live
replay boundaries agree.100×3200 golden repeats agree at2927CEAE03C9E046.
See T075_CREW_NAVIGATION_REPAIR_2026-10-19.md for exact evidence, integration
receipt, preservation verification and the updated single playable launcher.
Director gameplay acceptance remains pending; no T086/M8.5/M9 closure follows.

## 2026-11-04 — T075 actual input and command UI gate

The director's inability to play supersedes the prior gameplay-ready claim.
AI/headless success and a rendered human HUD were insufficient evidence. Actual
macOS launch showed correctly enabled player0 controllers after Грати, but stale
polled pointer coordinates outside the viewport defeated selection and drove
edge pan. Move/Attack were disabled UI placeholders and production lacked visible
names/costs. Delivered viewport InputEvents are now the source for pointer and
selection gestures; existing controllers, canonical commands and SimCore remain.

The bounded client adds functional targeting/build/production controls and shared
ServerCommandValidator checks/feedback, including fog-aware placement. It fixes
marker scene lifecycle and duplicate Esc handling. Normal startup is human mode,
with explicit observer separation and Ukrainian help. HUD command captions are
opt-in for the actual client; accepted review/lab presentation assets stay frozen.

The actual-input test uses Godot GUI/event routing, never direct command/action
calls. Only its clock waits are accelerated; all human and AI commands execute
normally. Its unfocusable test window avoids mixing OS events with synthesized
gestures. Normal macOS focus and physical input are separately verified through
the exact launcher. New evidence includes paid construction/production, real
enemy HQ damage and replay C855F1EA6B15E114; pure AI remains444E2F86CAAAA590.
Full NUnit334/334 and integration19/19 pass. See the current T075 playable-client
handoff for exact traces, screenshots, preserved failed receipts and scope limits.
No gameplay, balance, canon, navigation architecture, data format or dependency
change. Director judgement remains pending; no full M8.5/M9 closure.

## 2026-11-04 — T075 normal-play movement reliability

Director preliminary play feedback approves the input/basic loop broadly but
leaves movement quality unresolved; no unconditional T075 acceptance. Actual UI
and authoritative traces isolate staging overshoot, stale neighbor predictions,
avoidance-side reversal, persistent idle compression, occupied rally endpoints,
and an HQ approach slot occupied by a visible enemy miner. Repair Phase09B in
place: intentional staging stop; one bounded14-candidate reconsideration after
safety; velocity-based avoidance continuity; bounded physical friendly yield;
reuse existing formation endpoint search for friendly occupancy/rally; stop
contact pursuit in legal range and reassign occupied known contact slots using
its existing16-slot mask. No new coordinator/pathfinder, speed/radius/clearance,
AI policy/map/economy/balance or replay-format change. Normal human victory is
reported separately from the passive-player AI smoke requirements.

Seven frozen/sourced movement regressions and original Worker7 PASS; full NUnit
341/341, integration19/19,100 identical golden runs, actual-input three-Loader
attack and native human victory replay verified. Dense six-worker no-progress
up to10.45s remains disclosed for director feel judgement; Stress60/M9 stays
separate. Evidence/limits: `T075_MOVEMENT_QUALITY_2026-11-04.md`.

## 2026-11-04 — T075 rejected point-movement research; trackpad/playground

The director rejects the movement design. RVO2/ORCA, DetourCrowd, OpenRA,
Godot4.7.1 avoidance/native macOS input source and 0 A.D. movement code were
inspected, including licenses and maintenance. No dependency or GPL code imported.
Native floating avoidance does not satisfy fixed-point authoritative replay.

Command-time compact destinations improved isolated click proximity, but failed
the existing representative24 physical arrival gate. Two materially different
local crowd experiments worsened the same frozen worker scenario. All candidate
movement changes were rejected and restored to task-start source bytes. No third
attempt, traffic subsystem or replacement is authorized. The focused
`T075_MOVEMENT_ARCHITECTURE_REVIEW_2026-11-04.md` requests a separately approved
isolated shared-point-arrival/local-avoidance comparison within preserved routing,
kinematics, command and replay constraints; it is not production approval.

Separate client work exposes primary-click M/G/A/E targeting, fractional native
pan/magnify/wheel handling, smoothed .12s zoom with default¼ sensitivity, keyboard/
UI zoom and GUI/focus/drag guards. The one existing launcher switches normal AI
match and TEST ONLY playground with6 Crew/3 Loaders, authored terrain, real
Ore/receiver/enemy HQ and restart. Normal opening, bot policy and economy stay.
Actual renderer/GUI/input/replay tests pass in both modes; physical native trackpad
gestures and director feel remain unverified. New requirement gates remain RED:
NUnit343/346 with all original341 passing, integration18/19 overall FAIL.
Restored100-repeat golden, snapshot/authority/replay and accepted-state protection
pass. No movement acceptance or milestone closure; after movement/trackpad review,
primary development returns to incomplete T086 and the graphics pipeline.

## 2026-12-02 — T075 isolated A/B investigation disposition

Director authorized exactly two isolated directions after the prior architecture
review. Shared-point arrival A retained existing separation; B added a bounded
Fix32 ORCA-informed velocity experiment. Neither was linked to normal projects.
51 same-input runs and27 warmed timing runs were executed; experimental
replays/snapshot continuations match on this ARM64 Mac. A passes full
representative24 but retains worker spinning and worsens arrival oscillation;
B fails Worker7/crowd, representative24 and terrain clearance. Reject B; do not
integrate A. No third attempt or persistent traffic subsystem. Normal movement
unchanged; normal343/346 NUnit and18/19 integration remain FAIL.
See [decision/evidence](T075_MOVEMENT_LAB_DECISION_2026-11-05.md).
Any next movement implementation needs focused architecture review. Movement
acceptance is absent; after that review, priority returns to incomplete T086.
