# T084 independent audit — living issue status

Technical follow-up to [the full independent Claude report](T084_CLAUDE_AUDIT.md).
The report is preserved unchanged as evidence; its recommendations are not canon
or automatic authorization. Consult both files for every subsequent T084 model;
update this table after each completed model. No additional unit is authorized
by this first-model implementation.

Last model: Hover Scout candidate, 2026-09-27; **not director-accepted**.

| Finding | Status | Gate / evidence / next owner |
|---|---|---|
| Pivots do not move actual geometry | **вирішено — пілот** | BLOCKING_NOW: both logical pivots parent actual scanner geometry in all 3 LODs; imported transformed-vertex check. Historical T081 fixture unchanged. |
| LEGO colours erased by team / hover recolour | **вирішено — пілот** | BLOCKING_NOW: authored nine colour slots, M7 shader instances; only flat tile slots change. Runtime isolation assertion across both owners. |
| GLB has no ordinary game binding | **вирішено — пілот** | BLOCKING_NOW: stable ContentId binding in UnitViewManager; viewProfile/content bytes/SimCore untouched; normal-game selected + health smoke. |
| Pivot/socket names disagree | **вирішено — Hover Scout** | BLOCKING_NOW: sidecar maps logical pivot to each LOD node; exact sockets bind health and survey origin; scanner sockets follow the active LOD pivot. Wheel/drill roster migration deferred. |
| Fixture-only validation / unchecked dimensions | **вирішено — Hover Scout** | BLOCKING_NOW: independent sidecar-driven validator checks hierarchy, conservative transformed bounds, import, budgets and hashes; original fixture stays green. General roster migration deferred. |
| Source-faithful modelling method | **перевіряється** | BLOCKING_NOW director visual judgement: compare native geometry with official step 7. No authenticated part-library reconstruction is claimed. |
| Scale against Crew | **перевіряється** | BLOCKING_NOW director judgement: .32 world units/stud; pilot roughly 1.52 high, compared with existing 1.45 Crew proxy. No universal roster scale rule is inferred. |
| Mesh/draw overhead and LOD switching | **вирішено — пілот; перевіряється — бойове приймання** | 12 meshes/surfaces per active LOD, zoom hysteresis, reducing 9768/3306/1646 triangles. DIAGNOSTIC 45-model rendering measured; full canonical 45-unit battle is BLOCKING_LATER. |
| Blender export version not locked | **вирішено — пілот** | BLOCKING_NOW: generator requires Blender 4.4.0, build 05377985c527 recorded; independent regeneration byte-identical. Upgrade requires explicit asset revalidation. |
| Dangerous Godot suffix conversion | **вирішено — пілот** | BLOCKING_NOW: importer disables node-type suffix conversion; validator rejects reserved suffixes. |
| M7 review versus ordinary-game look/camera | **відкладено — загальна міграція** | Review uses shared M7 Earth 14h lighting/material/post/outline and exact 24/44/72 camera geometry. Ordinary game retains existing presentation. No whole-game visual rewrite in this task. |
| UV atlases / emission masks / reusable texture families | **відкладено** | BLOCKING_LATER: T083 explicitly defers new textures to separate review. Pilot face/torso print is project-authored geometric interpretation. No new atlas dependency. |
| Roster authorization gaps / team-marker conflicts | **відкладено** | BLOCKING_LATER before affected unit; registry/design spec and director decision prevail over audit suggestions. No global marker rule added. |
| Expedition Crew evidence, Razor Skimmer LDraw prerequisite | **відкладено** | BLOCKING_LATER before affected unit. No library or software installed. |
| Adapted/generated targets, hidden-source evidence | **відкладено** | BLOCKING_LATER per affected unit; pilot underside remains openly unverified. |
| Variants / refit snapshot format | **відкладено** | BLOCKING_LATER: needs separately approved scope/format decision. |
| External target mirrors and hashes | **відкладено** | BLOCKING_LATER per affected unit. Existing local Hover Scout source manifest is retained. |
| Shared LEGO/minifigure library | **відкладено** | Pilot generator is contained; do not turn it into a new asset-management subsystem. |
| Production-specific damage/wreck animation, portraits/audio | **відкладено — T087/T089/T091** | Existing event/destruction paths remain; first model is not full M8.5 closure. No new animation-driven gameplay. |

## Workflow harness — 2026-10-03 documentation branch

The pre-existing profile-routing mismatch is corrected in `codex/context-cleanup`:
the test now includes the already scheduled T083 target gate for design-package
and full profiles, and asserts its BLOCKING_NOW label. No gate is removed or
rerouted. [Cleanup evidence](CONTEXT_CLEANUP_REVIEW.md) records the baseline
failure and verification. This branch contains no model fix or acceptance;
retain newer local T084 issue records when integrating the documentation patch.
