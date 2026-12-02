# T086 — connection correction / geometry audit, 2026-10-13

Director feedback: “там насос заїхав в будівлю; перевір також в інших місцях нелегальну геометрію”. This is bounded repair authorization for the otherwise successful Astronaut Base. It does not accept a geometry version, change canon or authorize rebuilding the other 28.

## Visible correction

- Pump: all five native pump moulds moved as one rigid module, rotated180° into clear rear-left ground space. Its internal construction is unchanged.
- Restored four real30585b hose joiners from official7690 book2 pp23–30; removed solid CAD proxy housing occupying their bores. Ground terminals no longer use an incorrectly oriented58947 as a hose mouth.
- Three flex routes terminate along native openings. The pump feeds the upper-left front mouth; upper-left/right rear mouths feed their respective ground joiners. Right ground port is outside the central three-cell deployment approach.
- Removed overlapping added ground ties and shifted the worker lane forward to clear the instructed base feet. Corrected9 tiles from top datum.4 to.8 over plate top.4; corrected2 round lamp plates from top1.6 to2.0 over brick top1.6, with2 missing native2×2 foundation plates added.
- Additional dish: vertical stud seating on an exposed41539 deck patch; removed invented35° tilt. The dish is stationary because its added stack has no documented moving hinge/drive. Status lights remain separate. No new SimCore events or gameplay changes.

## Source and lineage

Official instructions: [LEGO7690 book1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4523177.pdf), pp47–49 pump and hose-end handling; [book2](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4523179.pdf), pp23–30 transfer/hose connections. Native30585b top datum0, mounting floor-3.6stud, bore centre-1.6stud, front mouth-2.5stud and rear+.5stud on localY. These are source-native geometry datums, not outer-bounds guesses. All four connections use these openings.

The old successful519-part geometry and original Examples presentation remain byte-identical. This466-part corrected candidate has a separate GLB filename and assetVersion. Retained gantry pieces preserve exact moulds, colours, matrices and source positions; deleted proxy housing references are listed in `connection-repair.json`. No formal ACCEPT has been generated. Exact-version editable source is archived under `Artifacts/T086-Eagle-Connection-Audit-2026-10-13/Versions/cf0a1ada511fe81c104461f8b7caf57f3c053f509cfadbd9edfcf76306f2ff64/`; scratch Build/Rebuild paths are not the sole history witness. This is an adapted construction, not an exact inventory-certified official reconstruction.

## Audit of all31 existing candidates

Actual canonical part triangles were transformed from saved placements and tested pairwise using BVH. All31 source assemblies were read without regeneration. Triangle contacts are **diagnostic**, not illegal-geometry counts: studs, underside clutch, pins/axles and folded flex sections require source-specific classification. A complete part wholly inside another is not excluded by a surface-crossing-only test. The malformed first internal hidden-object-world-cache diagnostic is retained explicitly as invalid; the valid audit uses placement matrices directly.

The detailed camera adds15% framing margin to include all detached ground fittings; exact24/44/72 bands are unchanged.

No duplicated whole-part placements were found. **68 parts across15 old candidates extend below ground.** These are concrete placement findings; the affected candidates remain unapproved experiments. This batch does not fix or certify them. Older Ore/Core pilots also retain the already documented jaw-shaft / latch-spacing physical blockers and incomplete instruction evidence.

| Canonical object | Parts | Parts below ground | Triangle contact pairs — diagnostic | Current status |
|---|---:|---:|---:|---|
| `building.ali.etx_command_core` — Командне ядро ETX | 338 | 0 | 995 | Old unapproved experiment |
| `building.ali.etx_defense_node` — Оборонний вузол ETX | 40 | 0 | 69 | Old unapproved experiment |
| `building.ali.etx_fabricator` — Фабрикатор ETX | 323 | 0 | 804 | Old unapproved experiment |
| `building.ali.power_coupler` — Енергетичний сполучник | 100 | 0 | 279 | Old unapproved experiment |
| `building.ali.reconfiguration_dock` — Док переконфігурації | 435 | 0 | 1551 | Old unapproved experiment |
| `building.ali.resonance_core` — Резонансне ядро | 287 | 0 | 635 | Rejected pilot, blocked |
| `building.ast.field_systems_garage` — Гараж польових систем | 325 | 6 | 680 | Old unapproved experiment |
| `building.ast.flight_operations_pad` — Платформа польотних операцій | 258 | 8 | 398 | Old unapproved experiment |
| `building.ast.frontier_extraction_station` — Прикордонна видобувна станція | 216 | 0 | 361 | Old unapproved experiment |
| `building.ast.mb01_eagle_command_base` — Командна база MB-01 Eagle | 466 | 0 | 358 | New bounded repair |
| `building.ast.mission_vehicle_bay` — Складальний майданчик місій | 331 | 3 | 583 | Old unapproved experiment |
| `building.ast.modular_sentinel_defense` — Модульна оборонна установка Sentinel | 21 | 0 | 23 | Old unapproved experiment |
| `building.ast.service_refit_hub` — Центр ремонту й переоснащення | 276 | 3 | 429 | Old unapproved experiment |
| `building.ast.solar_energy_array` — Сонячна енергетична батарея | 226 | 6 | 413 | Old unapproved experiment |
| `building.mar.aero_guard_tower` — Вежа Aero Guard | 47 | 0 | 121 | Old unapproved experiment |
| `building.mar.aero_tube_hangar` — Ангар Aero Tube | 445 | 1 | 803 | Old unapproved experiment |
| `building.mar.aero_tube_link` — Лінія Aero Tube | 75 | 4 | 200 | Old unapproved experiment |
| `building.mar.deflector_arm` — Відхиляльна рука | 80 | 0 | 214 | Old unapproved experiment |
| `building.mar.excavation_plant` — Видобувний завод | 274 | 2 | 573 | Old unapproved experiment |
| `building.mar.mechanical_workshop` — Механічна майстерня | 329 | 10 | 640 | Old unapproved experiment |
| `building.mar.pressure_generator` — Генератор тиску | 153 | 2 | 391 | Old unapproved experiment |
| `building.mar.routing_laboratory` — Лабораторія маршрутів | 323 | 7 | 586 | Old unapproved experiment |
| `building.mar.settlement_station` — Поселенська станція | 264 | 1 | 443 | Old unapproved experiment |
| `building.rock_raiders.crusher_barrier` — Бар’єр-подрібнювач | 68 | 0 | 190 | Old unapproved experiment |
| `building.rock_raiders.crystal_vault` — Сховище кристалів | 146 | 0 | 268 | Old unapproved experiment |
| `building.rock_raiders.cutter_mast` — Щогла різального променя | 53 | 0 | 120 | Old unapproved experiment |
| `building.rock_raiders.engineering_workshop` — Інженерна майстерня | 378 | 7 | 737 | Old unapproved experiment |
| `building.rock_raiders.hq` — Штаб Rock Raiders | 428 | 1 | 698 | Old unapproved experiment |
| `building.rock_raiders.ore_processing_plant` — Рудопереробний завод | 208 | 0 | 448 | Rejected pilot, blocked |
| `building.rock_raiders.power_station` — Електростанція | 170 | 0 | 300 | Old unapproved experiment |
| `building.rock_raiders.vehicle_service_bay` — Майданчик обслуговування машин | 350 | 7 | 710 | Old unapproved experiment |

## Verification profile and limits

**BLOCKING_NOW:** director defect reproduced; no pump/gantry, hose/gantry or cross-route triangle contacts in repaired candidate; no below-ground or duplicate parts; canonical8×8 mask and3×3 exit preserved; no low receiving modules in the central deployment approach; source mould dependency hashes; retained gantry transforms; normals/winding/degenerate/duplicate triangles; three real-part LODs; deterministicGLB/LDR/assembly rebuild; Godot import, all sockets, disabled/static state and hash-scoped separate GEOMETRY/ANIMATION comments; protected accepted state.

**DIAGNOSTIC:** pre-existing CAD gantry contacts, near corrugated flex-section folds, end-collar contact pairs, and all31 contact counts. They are not silently called physically legal. Flex centreline lengths are adapted to the footprint, not certified exact uncut23221 lengths; precise native flex-end/length correspondence remains a production fidelity limitation.

**BLOCKING_LATER before production:** source-based physical classification of retained CAD joints and flex-end/length geometry, director acceptance against this exact repaired version, plus the existing reviewed presentation binding path. No normal-game infrastructure integration. Source-blocked Ore/Core and the remaining28 require the prior instruction-method visual gate before rebuilding.

## Review and protection

ONE launcher: `Builds/macOS/Review T085-T086 Three Rebuilt Buildings.command`. Ukrainian UI, orbit/zoom,24/44/72, reference/source images, separate GEOMETRY/ANIMATION decisions and versioned persistent comments. The repaired Base is the only available model; blocked pilots remain excluded. Original journals remain unchanged. Artifact output and any future human receipts use the new connection-audit folder, preserving the former review directory.

Automated results are in `Artifacts/T086-Eagle-Connection-Audit-2026-10-13/`. Required existing profile: `./tools/verify.sh --targeted assets`; launcher/T085 regression suites: `PYTHONPATH=tools/Validation python3 -m unittest tools.Validation.test_t086_examples_launcher tools.Validation.test_t085_design_batch`. New physical regression: `python3 tools/Validation/validate_t086_eagle_connections.py`. Results must be read from executed reports; this document is not a PASS substitute.

Original frozen-current instruction-validator was not rewritten: its exact-old-activeGLB expectation belongs to the previous preserve-only task. Latest director correction is checked by a new additive lineage/connection gate while the original geometry and all instruction/source research remain protected. Existing historic native-engine-export hash limitations remain as recorded in the instruction-based handoff; no exported production app was rebuilt.

Branch/worktree: existing `codex/m85-t084-hover-scout`; all prior uncommitted work retained. No commit, merge, stash, reset or clean. No canon, balancing, SimCore, T082/T083, accepted T084/T087, LXF, reconciliation or normal-game infrastructure asset changes.

The required assets verification profile regenerated exactly three ignored NuGet restore metadata files under `SimCore/obj/`: `LegoSpaceRTS.SimCore.csproj.nuget.dgspec.json`, `project.nuget.cache`, and `project.assets.json`. Their original/current hashes are recorded as authorized derived-file changes. This is not a claim that the entire old all-file snapshot is byte-identical. SimCore source, project/dependency versions, accepted GLBs/presentation sources and exported accepted presentation DLL remain under strict hash checks.

Executed final results: bounded repair gate PASS;20 pump/gantry contact pairs reproduced in the original,0 after repair;0 hose/gantry and0 cross-route contacts.466 parts,385703/262075/126235 triangles across Close/Combat/Strategic. DeterministicGLB/LDR/assembly/surface-ink rebuild PASS. Godot4.7.1 Metal Forward+ produced8 views, inspected by the agent; geometry, static/disabled state and separate comment audit PASS. Existing assets profile PASS with0 blocking/diagnostic failures;18 launcher/T085 tests PASS. Accepted-state protection:14T084 GLBs,14T087 presentations/sources/exported DLL,41LXF,126 recovered mould hashes,2783 historical reconciliation/library files,57answers/18comments PASS. Current snapshot has exactly2 authorized active review-file changes plus3 explicitly recorded generated NuGet metadata changes; all remaining protected files match.
