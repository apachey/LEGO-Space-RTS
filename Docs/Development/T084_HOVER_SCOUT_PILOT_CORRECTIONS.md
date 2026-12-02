# T084 —4910 rejected-pilot corrections

**Superseded after another director rejection.** Current exact rendering cause and
correction: [T084_HOVER_SCOUT_RENDER_ROOT_CAUSE](T084_HOVER_SCOUT_RENDER_ROOT_CAUSE.md).
The wrist-post trimming and former technical claims below are historical; current
pipeline preserves full wrists and correct reflected triangle winding.

2026-10-05, unmerged `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`.
Director rejected the preceding pilot. This bounded correction changes only4910
presentation/geometry and its verification. All other13 geometry-ready manifests
remain paused; blocked manifests/global production_authorized=false are unchanged.
No commit, batch export, canon/gameplay/SimCore/source or reconciliation change.
GitHub upstream verification was attempted but DNS was unavailable.

## Director blockers and result

| Item | Disposition | Evidence |
|---|---|---|
| Floating blue marker | Corrected; visual acceptance pending | TeamTile geometry/material absent in everyLOD. Team changes preserve all LEGO colours. Clean review has one model and normal selection ring. |
| Pilot pose/binoculars | Corrected; visual acceptance pending | Both legs seated, head/helmet forward, both physical hand grips at their control end balls. Sourcepart28 binoculars suppressed only in presentation; original/reconciliation preserved. |
| Leg/wrist artifacts | Corrected; visual acceptance pending | Modern legs use common canonical hip origin and90degree hinge; source half-LDU lateral offsets removed. Both wrist origins/axes meet canonical cuff sockets. Fully buried13LDU hand posts (48triangles each) omitted from runtime to eliminate coincident socket walls; hidden originals complete. Exact internal coincident triangles after LOD assembly removed; no depth/shader masking. |
| Gameplay heading | Corrected; visual acceptance pending | Only4910 maps Angle16 to Godot yaw=-90-simulationDegrees. Four cardinal basis checks and actual normal-UnitViewManager movement along+X/+Z. Simulation/path/camera/footprint unchanged. |

Factory frame evidence uses pinned3818/3819 shoulder HELP,3818s01 cuff entrance
and15LDU cylindrical bore,3820 grip/post,3815b/3816c/3817c hip frames and4592/4593
hinge/34LDU end-ball centres. Both hands and controls are registered together,
not independently offset until visually plausible. Hip cylinder touches the
existing3048b45degree rear slope; no seat or new design is invented. Visor retains
its calibrated modern2447b relative frame while the head's source yaw is removed.

The source ledger retains29 vehicle Parts and19 excluded station Parts;28vehicle
Parts are displayed. The exact official logical identities/colours are unchanged.
All14763 remaining canonical Close triangles are conserved one-to-one within
2.1241e-7world Float32 drift; the only omitted canonical surfaces are the explicit
removed binoculars and96 completely buried wrist-post triangles. Jet ink remains
project-authored from the existing evidenced reference, awaiting visual acceptance.
Reserved scanner pivot names remain stable but intentionally empty/motionless;
removed tool geometry is forbidden. Signal sockets are fixed on the vehicle.

| LOD | Triangles | Meshes/surfaces |
|---|---:|---:|
| Close |15578|1/10|
| Combat |14590|1/10|
| Strategic |11785|1/10|

Root scale1, .32world/stud, Godot+Y up/-Z forward, stable ground-centre origin,
Small footprint, selection/health and all six named sockets are preserved.
EveryLOD rejects degenerate/nonfinite/duplicate geometry and invalid normals;
maximum vertex departure remains<=.008world. Independent GLB rebuild byte-identical.
The rejected pilot is retained in `Artifacts/T084-Production-Pilot/4910/corrections/rejected-pilot/`.

## Follow-ups, outside this correction

- **T084-PILOT-F01 — BLOCKING_LATER/T087:** Hovercraft movement feel needs a
  separately scoped presentation/animation pass and director acceptance. Current
  motion/hover implementation is preserved; no physics or gameplay redesign.
- **T084-PILOT-F02 — BLOCKING_LATER/T087:** Physical green front/orange rear lamps
  are already included. Dynamic light/emission and related VFX are outside this
  geometry acceptance; no lamp was omitted from the reconstruction.
- **BLOCKING_NOW:** Director visual acceptance of this corrected4910. Other13
  remain paused, no production acceptance is inferred from automated PASS.

## Verification and simple review

| Executed gate | Result |
|---|---|
| T084 regression suite | PASS230/230 |
| LEGO evidence suite | PASS37/37 |
| Existing review session | PASS; answers/comments byte-identical |
| Pilot canonical mesh/pose/provenance audit | PASS;14763 canonical exterior/input triangles preserved,0 degenerate/duplicate/missing expected surfaces |
| Independent Blender rebuild | PASS; byte-identical GLB |
| Dependency clusters/protected baseline audit | PASS;126 hashes,57answers/18comments,41sources,12853Parts unchanged |
| Blocker-resolution audit | PASS;93 unchanged blockers,14/34 complete, all global/blocked authorization false |
| Targeted assets | PASS; fresh import/compiled geometry and strict contracts |
| Targeted core | PASS;317NUnit tests, content/replay/simulation+Godot smoke |
| Targeted workflow | PASS |
| macOS exported build | PASS; compiled-content/M7/T081 smokes |
| Actual moving heading in final exported app | PASS;5 settled movement samples+X and5+Z, forward/motion dot>=.99 |
| Godot captures | PASS; clean24/44/72,detail/rear/side and ordinary game |

The first verification invocation exposed an int/uint mismatch in the new smoke;
it was fixed and the final builds/profiles passed. No acceptance criterion was
relaxed. Sidecar/GLB before the director rejection remain archived for comparison.

Evidence/logs/captures: `Artifacts/T084-Production-Pilot/4910/corrections/`.
The tests now require a neutral pilot, seated leg/wrist/control frames, absent
marker/binoculars, exact remaining canonical surfaces, and no geometry on retired
pivots. The former test requiring a mesh on the removed binocular pivot was
replaced by a missing-body regression, because the director explicitly removed
that accessory. Mesh budgets, scale, source conservation and quality stay strict.

Open `Builds/macOS/Review Hover Scout.command` (fresh exported app, no editor).
Q/E orbit; D detail; Z/X/C distances. Inspect the pilot forward, both control grips,
legs/wrists and absence of floating objects. Esc opens the prepared game with4910
already selected: right-click nearby ground to inspect its heading during motion.
Response needed: looks correct, or a specific visible problem. This is not batch
or final production authorization.
