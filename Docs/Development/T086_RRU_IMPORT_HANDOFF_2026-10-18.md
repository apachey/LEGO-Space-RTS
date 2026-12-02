# T086 — actual RRU assemblies, isolated two-model review — 2026-10-18

Two complete Baraklava constructions now exist as editable native-part imports:
**Power Station** and **Ore Refinery**. Their architecture, colours, source part
placements and flexible paths are retained. No procedural building was designed.
Both are **PENDING_SOURCE_DERIVED_GEOMETRY**, unaccepted, static and isolated from
all distributable assets. This is a visual proof, not T086 completion.

The director supplied the ZIPs manually and moved them into the repository's
local source folder. This supersedes the earlier `LOCAL_NOT_FOUND` result for
current status; the [previous research handoff](T086_DONOR_QUALITY_HANDOFF_2026-10-18.md)
and its ledger remain intact as historical evidence. No restricted RRU download
was retried, no mirror was used, nothing was bought and no author was contacted.

## One review launcher and actual visual result

Open **[Review T086 RRU Buildings.command](../../Builds/macOS/Review%20T086%20RRU%20Buildings.command)**.
It starts the isolated Ukrainian Godot review with both models already prepared.
Select **Електростанція / Переробка руди**, then **24 / 44 / 72 кліт.** or
**Детально**. Mouse drag rotates; wheel zooms. **Донор / старий прототип** compares
the preserved experimental GLB at the same camera. Reference buttons show the
original game, original LEGO render and actual IO thumbnail separately.
Optional footprint and accepted Hover Scout overlays show native gameplay scale.

**Прийняти вигляд**, **Потрібна правка** and a comment record a human decision for
the exact GLB/runtime version, only when reviewing the new donor. They never grant
rights, replace game bindings or accept motion. Automation wrote no human verdict.
There is no separate exported `.app`; this launcher uses installed Godot4.7.1.

Actual Metal/Forward+ frames from this exact launcher are in
`Artifacts/T086-RRU-Import-2026-10-18/Renders/`: four angles,24/44/72, native without
outline, old prototype at the same camera and the full Ukrainian review window,
**20 PNGs total**. These are Godot renders, not Studio thumbnails or Blender renders.

Visual assessment after inspecting the source thumbnails, original references,
four-angle renders, M7/native comparisons and distance bands:

- **Power Station:** convincing tall industrial tower and compact green generator
  on a coherent shared base; original hazard prints, controls and lamps remain.
  The tower reads clearly at24 and44. At72 the tower/green-machine contrast remains,
  but detailed controls disappear. This is a substantially stronger exact-source
  candidate than the old low procedural machinery. The source2.4 author deliberately
  removed the problematic original hoses; the importer did not invent replacements.
- **Ore Refinery:** coherent receiving portal, tipping tray, linkage and original
  two flexible hoses. Its low, open silhouette matches an ore-processing facility
  better than the old custom line. At44 the receiving equipment remains apparent;
  at72 it becomes a small industrial silhouette and its function needs human review
  in gameplay context. No enlargement or fabricated conveyor was added to improve
  the score. M7 outlines are dense on studs in close view; the comparison toggle
  exposes the native geometry without changing the accepted M7 style.

Original LRR's crystal/ore economy is **not** imported. The canonical Power Station
continues to generate Energy without an invented fuel/crystal consumption mechanic.
These source appearances make no new gameplay promise.

## Verified archives, actual formats and authors

Originals remain in `Artifacts/T086-External-Sources/`, byte-identical:

| Original ZIP | Bytes | SHA256 | Actual contents |
|---|---:|---|---|
| `459618648_BaraklavasRockRaidersFiles2.4.zip` |31,448,185|`10be5aae35d0b7a1d29a018e16df3e39c0ef2fe80557aa996c81f9b16337dc15`|82 Studio IO;14 main building files,7 beta building files elsewhere, vehicle/upgrades/prototypes;10 PNG,4 JPG,2 PDF for vehicle prototypes,2 BLEND, README/patchnotes/palette.|
| `1.0.0_Complete_Rock_Raiders_Collection.zip` |13,571,872|`ebd68f09cfaaa0671b845326394810cdcad8ed00715bb538b9ef7dc43f0c2c79`|45 Studio IO;11 main building files, vehicles and tools including another Electric Fence. All45 IO contain embedded `model.ins`; no standalone PDF instructions.|

The full entry lists, sizes and hashes are in
`Artifacts/T086-RRU-Import-2026-10-18/Evidence/archive-directory-inventory.json`.
All127 IO payloads were read with CRC validation and contain assembled type1
placement data. There are **no standalone LXF/MPD/LDR files in either ZIP**; the IO
containers contain `model.ldr` and alternate model versions with nested MPD-style
sections, not merely inventories. Their legacy Studio format wrapper was decoded
locally with its fixed format key. No website credential, account or access bypass
was involved. External BLENDs were never loaded or executed.

Safe copies and decoded data are under the task's `Quarantine/` directory. Paths
were constrained, sizes bounded, and originals preserved. The inventory resolves
parent transforms, filename spaces, inherited colours and nested hose/submodel
sections. All33 infrastructure records have resolved coordinate assemblies and
locally available root moulds. **Only the selected two** received a full transitive
native geometry bake/export; the other31 records are not certified production models.

Counts below are **Studio physical parts / resolved native mould instances**.
Hose sections increase the second count; neither count rates architectural quality.

| Main building | Baraklava2.4 | Thomkok1.0.0 |
|---|---:|---:|
|Barrier|7 /7|—|
|Canteen|80 /296|—|
|Docks|92 /92|110 /110|
|Electric Fence|18 /18|18 /18, in Tools rather than Buildings|
|Geological Center|61 /61|49 /49|
|Hover Scout Outpost|17 /17|—|
|Mining Laser|56 /56|Level1:26 /26; Level2:38 /38|
|Ore Refinery|87 /195|86 /194|
|Power Station|170 /224|234 /414|
|Super Teleport|70 /286|68 /284|
|Support Station|60 /60|80 /80|
|Teleport Pad|25 /133|21 /129|
|Tool Store|65 /173|62 /170|
|Upgrade Station|67 /89|92 /114|

Seven additional actual beta building files outside `Buildings/`:

| Archive folder / file | Parts / native instances | Actual attribution / assessment |
|---|---:|---|
|Baraklava's Prototypes / TeleportPad|15 /123|Simon Eriksson; early complete teleport assembly.|
|Baraklava's Prototypes / ToolStation|76 /76|Simon Eriksson; compact complete tool/teleport equipment, not a whole workshop.|
|Brian's Beta and Prototypes / Beta HQ|462 /601|Brian Roney; recognizable open4990 worksite with crane and receiving/service areas.|
|Brian's Beta and Prototypes / Full Beta HQ|736 /875|Brian Roney; larger complete open worksite/base arrangement.|
|Brian's Beta and Prototypes / Beta_TeleportPad|21 /129|Root has no author header; archive contributor attribution only; internal native subpart headers are not assembly authorship.|
|Brian's Beta and Prototypes / Beta_ToolStation|76 /76|Model header Simon Eriksson, despite the containing contributor folder.|
|Brian's Beta and Prototypes / Canteen|76 /76|Brian Roney; two coordinated appliance assemblies, not a complete canonical housing/workshop building.|

Thus the relevant corpus is **25 main building IO +7 beta building IO +1 separate
fence tool IO**. Some small entries are complete devices/modules rather than full
facilities. Main and supplemental contact sheets and every decoded source header
are retained; folder names alone were not treated as proof of authorship or fit.

## Rights: independent of technical import

- [Baraklava2.4 collection](https://rockraidersunited.com/files/digital_models/ldraw/complete-lrr-model-collection-24-r480/).
  Selected IO root headers identify **Simon Eriksson**; README identifies Baraklava
  as assembler of original LRR designs with some JimboJeffers instruction references.
  The [author's public topic](https://rockraidersunited.com/topic/8616-complete-lrr-model-collection-in-studioldraw-format/)
  permits credited non-commercial projects. This supports the bounded private review;
  **commercial/shippable derivatives and underlying franchise rights remain unresolved**.
- [Thomkok23 collection](https://rockraidersunited.com/files/digital_models/ldraw/100-complete-rock-raiders-ingame-models-collection-r479/).
  Actual headers identify **Thom Kok**. No explicit redistribution/derivative grant
  was found in the supplied archive or accessible page. **PERMISSION_REQUIRED**;
  no Thomkok model was imported into a rendered asset.
- Brian Roney contributions need their own permission; do not silently extend
  Baraklava's statement to every contributor. No Brian model was imported.
- README has separate restrictive wording for the custom louver BLEND. Neither
  external BLEND was used. All selected geometry uses native LDraw moulds, with
  individual author/licence/hash records for285 dependency files; this does not
  license the fan assembly. Printed native mould geometry/material regions were
  preserved, without invented decals or imported screenshots as game textures.
- [Original LRR game/manual references](https://www.rockraidersarchive.com/rock-raiders-buildings/)
  are comparison-only images in quarantine, not distributable game art.

`source-rights.json` records these scopes. All donor CAD, derived BLEND/LDR/GLB,
images and isolated Godot project stay under `Artifacts/T086-RRU-Import-2026-10-18/`.
No file was promoted to `ArtSource/M85`, `GodotClient`, Content or a game export.

## Canonical31 matching and unresolved-art backlog

The current machine-readable table is
`Artifacts/T086-RRU-Import-2026-10-18/building-source-match.json`, retaining every
stableId, exact footprint/exit and previous sidecar/socket hash. Strategies follow
the director's order: A exact intended reconstruction; B matching complete donor;
C minimal valid adaptation; D a few instructed modules; E defer. An E row never
authorizes new architecture. RRU's unrelated objects are not added to the roster.

| Canonical building | Result | Actual design assessment / next source need |
|---|---|---|
|Rock Raiders HQ|E / B lead|Actual Brian Beta HQ/Full Beta HQ discovered; large open worksite, contributor rights and Crew/receiver/fit unverified. Deferred outside this two-model proof.|
|Ore Processing Plant|**A · PENDING_SOURCE_DERIVED_GEOMETRY**|Baraklava OreRefinery imported whole; coherent portal/tray/hoses.|
|Power Station|**A · PENDING_SOURCE_DERIVED_GEOMETRY**|Baraklava PowerStation imported whole; tower/generator strongly recognizable.|
|Vehicle Service Bay|**FINAL_ACCEPTED_GEOMETRY**|Exact accepted `ed5e85e3…` /GLB `a50d6e65…` unchanged.|
|Engineering Workshop|E / B lead|Actual Upgrade Stations are exposed cranes/hoists, not a complete heavy production hall with required exit.|
|Crystal Vault|E|Tool Store is exposed tools/crystals; Geological Center is a scanner. Neither supplies a whole protected vault.|
|Crusher Barrier|E|Source Barrier/Electric Fence do not provide the canonical physical crusher.|
|Cutter Mast|E / B lead|Actual Mining Lasers are horizontal turret/column constructions; articulated mast/function envelope not established.|
|MB-01 Eagle Command Base|**FINAL_ACCEPTED_GEOMETRY**|Exact connection-v2 unchanged.|
|Field Systems Garage|E|No whole matching LoM garage in these RR archives; retain temporary geometry.|
|Mission Vehicle Bay|E|No complete white/orange assembly hall with canonical large exit verified.|
|Flight Operations Pad|E / previous B lead|Earlier Galactica public MPD lead remains unverified; RR teleport pads are different architecture/function.|
|Service & Refit Hub|E|RR Docks is a compact cargo/water receiving bay, not the complete mission refit facility.|
|Solar Energy Array|E|No complete solar field donor in these archives.|
|Frontier Extraction Station|E / previous C lead|RR processing machinery is not a complete matching Mars Mission extraction station. Existing7691 lead/blockers retained.|
|Modular Sentinel Defense|E|RR turret does not establish white/orange interchangeable Sentinel architecture.|
|ETX Command Core|E|No matching complete landed ETX command construction.|
|Resonance Core|E|RR generator/crystals are not alien containment architecture. Existing technical restraint blocker retained.|
|ETX Fabricator|E|No complete low alien production dock/forward channel.|
|Reconfiguration Dock|E|No matching split-shell alien transformation dock.|
|Power Coupler|E|No complete opposed ETX coupler.|
|ETX Defense Node|E|No matching grounded alien reconfiguration node.|
|Aero Tube Hangar|E / previous C lead|Native7317 remains a lead with protected passage/pulley blockers. RR Docks cannot replace the Tube/Worker architecture.|
|Settlement Station|E|Support Station is a compact RR air-support building; Canteen is equipment, neither a complete LoM settlement.|
|Mechanical Workshop|E|Upgrade crane is not a coherent workshop for articulated LoM walkers.|
|Pressure Generator|E / previous C lead|Appearance comment retained; native pump registration witness still absent. RR generator does not solve it.|
|Routing Laboratory|E|No matching complete Tube switching laboratory.|
|Excavation Plant|E / previous D lead|RR refinery is reserved for the matching RR plant; new LoM architecture would still be necessary.|
|Deflector Arm|E / previous C lead|RR upgrade crane is not the canonical LoM deflector mechanism/base.|
|Aero Guard Tower|E|RR gun mast cannot become a matching LoM tracking tower by recolouring alone.|
|Aero Tube Link|E / previous C lead|Appearance comment retained;23221/accepted7302 passage mismatch unchanged.|

Support Station is genuinely assembled and worth retaining as a source, but no
separate Support Station exists in the canonical31. Super Teleport, Tool Store,
Canteen and Docks also do not justify inventing new canonical buildings.
Neither higher parts count nor matching faction by itself qualifies them.

## Import fidelity, scale and verification

The existing T084 world-matrix approach and T086 real-part Blender exporter were
reused. Only placement data from the selected source was supplied; existing
architectural generators were not invoked. The bounded loader supports actual
MPD sections/names and colour inheritance. Material-region separation preserves
native printed parts. Four missing native palette names/codes were added to the
existing exporter; existing materials retain their previous defaults.

Every source instance has traceable native mould, colour, row, hierarchy, original
position/basis and one common rigid centring/grounding datum. No piece was resized,
recoloured, deleted or rearranged. BFC/mirror winding and normal handling use the
established pipeline. Flexible sections retain the author's original path; physical
manufacturing/contact certification for all donor joints is **not claimed**.

| Imported canonical ID | Studio / native / render fragments | Native world size W×D×H | Canonical footprint | Exact GLB SHA256 |
|---|---:|---|---|---|
|`building.rock_raiders.power_station`|170 /224 /262|7.680×5.085×6.988|5×5 cells,10×10world|`19f271ab5df415de0443829f96ddbc4be131cf182967924919f514f86276c61f`|
|`building.rock_raiders.ore_processing_plant`|87 /195 /214|5.192×8.000×4.096|6×6 cells,12×12world|`4a846647acc4180cc0a7997e59b6cb56d1507c59879aded4436e0fb55fd27d0c`|

Both fit unchanged masks at native0.32world/stud, root scale1. Shared rigid grounding
is the only adaptation. Render fragments are printed-mould material partitions,
not additional LEGO pieces. BLEND remains editable per native source instance;
the exported LDR uses original native mould IDs, not cache fragment IDs.

Executed checks and evidence under the task's `Evidence/`:

- `python3 -B tools/t086_sourcing/rru_validate.py` — source/import fidelity,
  archive hashes/CRC, full selected native closure, exact repeated GLB/LDR/assembly,
  geometry/LOD/winding/normals/bounds, review versions, all31 contracts and current
  protected-state gates. `import-validation.json` is the executed result.
- `./tools/verify.sh --targeted assets` — **PASS**, all6 `BLOCKING_NOW` stages:
  static/source, restore, .NET warnings-as-errors build, Godot C# build, T081 Blender
  contract and imported Godot round trip. Exact summary:
  `Artifacts/Verification/20261017T230413Z-targeted-assets-summary.txt`.
- `python3 -B -m unittest tools.Validation.test_t086_source_first_import tools.Validation.test_t086_functional_quality tools.Validation.test_t086_examples_launcher`
  — **17 tests PASS**; meaningful existing source/functional/launcher regressions.
- Two independent Blender exports through `rru_export.py -- <Build or Repeat>`:
  **byte-identical GLB, native LDR and assembly data**. Full BLEND binary identity
  is not required; each source file is editable and saved successfully.
- The exact launcher `--audit` — **PASS**,2 models,3 LODs, all bands, old comparison,
  no human journal changes. `--capture` — actual **Metal/Forward+**,20 frames.
  `./tools/doctor.sh` —46 PASS,1 WARN,0 FAIL; existing environment evidence only.

The final protection result checks accepted Eagle/Bay,14 T084 GLBs,14 T087 sources/
receipts/export DLL/journal,41 original LXF,126 mould pins,2783 historical
reconciliation files and566 older review/version/journal files. All existing
task-baseline files except the three explicitly allowed edits remain byte-identical.
Those edits are PROJECT_STATE, append-only T084_ISSUES and the small native palette
extension in `real_part_export.py`. No prior source report/ledger was rewritten.
The earlier legacy helper's3 generated NuGet-cache mismatch remains historical;
it was not concealed by editing that helper or accepted baseline.

`BLOCKING_NOW`: source/technical/protection/review-readiness checks for this isolated
proof. `BLOCKING_LATER`: human final appearance, shipping/derivative rights,
operational mechanism/state/socket mapping, normal-game integration and M8.5 exit.
`DIAGNOSTIC`: source author's original compromises, close M7 stud density, lack of
physical manufacturing certification and72-cell functional readability. No gate
is reclassified as human acceptance by automation.

## Keep gameplay independent of final geometry

Current status axes: **2 FINAL_ACCEPTED_GEOMETRY**, **2 PENDING_SOURCE_DERIVED_GEOMETRY**,
**27 ART_REPLACEMENT_REQUIRED without an imported candidate**; all31 normal-game
bindings remain **TEMPORARY_GAMEPLAY_ASSET**. The two pending entries still require
final art resolution. Appearance comments for Pressure/Tube remain exactly as
recorded and do not waive their technical blockers.

The existing building BoxMesh path in `UnitViewManager` remains unchanged. For a
later separately approved geometry swap, resolve by unchanged stableId/ContentType;
retain EntityId, owner, health, construction/production/research queues, resource
state, saves/replay/network and event contracts. Canonical footprints, exits,
clearance/reservations and Tube topology remain simulation-owned. Never parent
a native GLB below the placeholder's non-uniform scale. Apply the presentation
root/forward/ground contract without changing authoritative dimensions.

The old sidecar socket arrays/consumers are preserved. These imports provide only
basic neutral selection/health/interaction/audio anchors. Full source-specific
operational sockets, legal state/event readout and mechanism separation need a
bounded integration task; no old procedural mechanism/animation claim applies to
the new donor. Construction/progress/health/power/damage/visibility and required
states/LODs must be checked together before replacing normal-game presentation.
Swap presentation beneath the live entity; do not respawn or reconstruct its state.

Recommended next gameplay milestone remains a **separately bounded T075 Basic AI
prototype**: one RR bot, a prepared small internal match and existing legal M8
commands using temporary geometry. Review that scope/architecture before
implementation; no AI, balance, simulation or navigation changes were made here.
This does not waive M8.5 artwork or M9 acceptance. No29-building production batch.

Current worktree/branch remain `/Users/pavlosidash/Developer/Lego-Space-RTS`,
`codex/m85-t084-hover-scout`, HEAD `7bfc8fb`, dirty with pre-existing work preserved.
Accepted base remains4858c32. Read-only remote-main verification returned
`a6187e88632407a882f114e9ebb1e62f4cc83a19`, matching the configured local ref.
No commit, merge, stash, reset or clean. Canon impact: **NONE**.
