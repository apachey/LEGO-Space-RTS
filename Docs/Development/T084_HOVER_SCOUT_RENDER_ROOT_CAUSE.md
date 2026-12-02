# T084 —4910 mirrored-limb rendering root cause

**Director2026-10-05: 4910 visual accepted. The mirror/winding/inverse-transpose normal fix is the reusable mandatory baseline. No repeat review unless regression changes the accepted appearance.**

2026-10-05, unmerged `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`.
The director rejected the previous correction: right leg and left hand artifacts
persisted. This record supersedes the earlier claim that seated frames/wrist-post
cleanup had resolved both. No visual acceptance is inferred from automated PASS.

## Reproduced cause

Both symptoms are one systemic bug in the project-owned CPU LDraw-to-surface
bake. Three.js LDrawLoader retains complete part meshes as scene nodes. The
renderer accounts for negative world determinant when drawing such a node;
our extractor baked its positions/normals into a new positive-frame mesh without
applying that determinant to triangle winding. This lost the reflection parity.
Pinned LDraw and Three.js bytes were correct and remain unchanged.

| Symptom | Exact source | Mirrored factory definition | Before winding/normals | Effect |
|---|---|---|---:|---|
| Right leg |4910:part:6,3816c |3817c underX=-1 |386/386 opposed | Exterior culled; internal hip/leg faces appeared as stripes/overlap. |
| Left hand appears through arm |4910:part:2 arm3819,part:4 hand3820 |3818 underX=-1; hand itself not mirrored |478/478 arm triangles opposed | Missing exterior arm occlusion exposed the otherwise seated wrist/hand. |

Before, both occupied the Blue primitive of `Body_Hero_ChassisPilot_<LOD>`; the
left hand occupied its Yellow primitive. All coordinates/source matrices were
baked once, with positive exported object frames. The new production GLB retains
`Body_Minifig_LegRight_<LOD>`, `Body_Minifig_ArmLeft_<LOD>` and
`Body_Minifig_HandLeft_<LOD>` explicitly, plus their opposite limbs. This allows
independent instance, material/surface and transform assertions without relying
on a single batched-body label.

## Diagnostic isolation and ruled-out causes

`tools/blender/diagnose_t084_minifigure.py` exports the exact staged components
as torso+hips+both legs (4nodes), and left arm+hand (2nodes). Neutral opaque,
back-face-culling/default-depth materials, cameras45/90/270degrees, no overlays.
Both before/after are rendered in Blender and imported/rendered in Godot. The
full canonical wrist is also tested after the fix. Evidence:
`Artifacts/T084-Production-Pilot/4910/winding-fix/isolation-{before,after,full-wrists}/`.

- The artifact exists in GLB before Godot. Before Godot import shows the386 leg
  faces opposed to the other limbs; after all match Godot's clockwise convention.
  Left arm similarly changes from478 reversed faces to478 correct faces.
- No simultaneous proxy+replacement/source shell: one mesh instance per actual
  limb perLOD; no hidden editable source collection exported. Six limb instances
  plus one static batch perLOD,21 total across3LODs, disjoint28-Part coverage.
- No repeated limb surface/material: each limb has one opaque surface. Source
  Blue/Yellow alpha1, default depth and back culling; no depth priority/offset,
  transparency workaround or disabling culling is used.
- Input pose rows match the preserved rejected input exactly. Triangle vertices
  match canonical source geometry within2.1241e-7world Float32 drift. No doubled
  transform, extra import scale, negative/singular exported basis, or changed pose.
- Factory mating overlap is intentional:13LDU wrist post seated in15LDU cuff,
  radius2.5 each; unchanged canonical seated hip/leg hinges. Internal coplanar
  mating faces exist, but were not the cause of missing exterior occlusion.
  Close has no exact duplicated triangles; two nominal internal mating duplicates
  created by Combat tessellation are still removed by the existing LOD cleanup.
- Pinned part mesh normals are outward. The CPU extractor is now required to
  preserve their parity. Godot converts glTF CCW indices to its own clockwise
  convention correctly; it does not introduce the defect or duplicate shells.

## Pipeline fix and regressions

`tools/t084_production_pilot/bake_surface.mjs` selects triangle corner order
[0,2,1] for negative world determinant and [0,1,2] otherwise; singular/nonfinite
frames are rejected. Normals use inverse-transpose normal matrix, then normalize.
Source geometry is checked for opposed winding before it can enter Blender.
No pinned library or loader implementation is patched.

The previous wrist-post trimming was not the root-cause fix. Both complete
canonical hand posts are now retained again. Only the already director-removed
binoculars remain suppressed. All14859 canonical triangles from the other28
source elements survive Close with their correct oriented winding; extra815
triangles are the previously evidenced project face ink. Pose, forward, lights,
marker/binocular removal, hover implementation and follow-ups are unchanged.

Regressions reject reflection without index correction, singular affine frames,
reversed leg/arm triangles, duplicate limb/source+replacement instances, missing
limbs, negative/singular GLB nodes and changed pose rows. Ordered canonical
triangle conservation now allows cyclic permutations only, so a reversed shell
cannot pass by matching an unordered vertex set. EachLOD has exactly2hands,
2legs and2arms, each unique, with28 disjoint displayed source contributors.
The isolated Godot tool is behind explicit `--t084-limb-diagnostic`; normal
review does not display it. `--t084-check-facing` checks imported clockwise
faces. `--t084-import-only` compares two independent production imports and
checks21nodes, determinants and all imported winding/normals.

## Verification and current review

| Executed gate | Result |
|---|---|
| Opaque Blender+Godot isolated before/after,3angles each | PASS diagnostic reproduction; after correctly occluded shells |
| Full canonical wrist opaque Godot import/render | PASS;478 arm/274 hand triangles correctly facing |
| Canonical geometry/pose audit | PASS;14859 oriented canonical triangles, full wrists,0 missing/degenerate/exact duplicate surfaces |
| T084 regression suite | PASS234/234 |
| LEGO evidence suite | PASS37/37 |
| Review session / protected baseline / blocker audit | PASS;57answers/18comments,126hashes,41sources and12853Parts unchanged;93blockers/14complete/globalfalse unchanged |
| Deterministic GLB rebuild | PASS byte-identical |
| Godot independent import determinism | PASS2parses; geometry SHA256D6E90217F53B427A4C58BB293D433E1EC76493FE35F51268D2BAD465B52D48EA |
| Targeted assets | PASS; warnings-as-errors build and Godot round trip |
| Fresh macOS review app export | PASS; compiled-content/M7/T081 smokes |
| Final clean M7 review and ordinary game captures | PASS;24/44/72,detail,rear,close side;actual imported limb checks |
| Previously fixed forward | PASS;+X5/+Z5 moving samples; code unchanged |
| Targeted workflow / diff hygiene | PASS |

CurrentLOD counts: Close15674, Combat14686, Strategic11862;7meshes/16surfaces
each, within the unchanged24k/22k/19k triangles and16surface ceilings. Root1,
.32world/stud, Small footprint and stable sockets/hierarchy are unchanged.
All logs/captures/rejected inputs are under the same `winding-fix/` folder.
Upstream verification was attempted; GitHub DNS unavailable, refs not assumed fresh.

Open `Builds/macOS/Review Hover Scout.command` from Finder. D enlarges the model;
Q/E orbit to inspect right leg and left wrist/arm. The normal single-model clean
review remains unchanged. Director visual acceptance remains **BLOCKING_NOW**.
Other13 models/batch production stay paused. Hovercraft motion feel remains
separateT087 follow-upT084-PILOT-F01 and is not this geometry acceptance blocker.
