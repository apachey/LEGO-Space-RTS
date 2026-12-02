# T084 — Director batch correction, 2026-10-06

Unmerged production-only corrections on `codex/m85-t084-hover-scout`.
The director's actual saved review contains12 current-hash PROBLEM decisions and
zero ACCEPT decisions. `Artifacts/T084-Production-Batch/director-review-2026-10-05.json`
retains the exact rejected GLB hashes and comments. No acceptance is inferred.
4910 remains accepted and byte-identical;7648 remains unavailable-dependency-only.

## Corrections and authority

- Martian factory mould frames differ: pinned30529c01 places head and legs in
  native identity frames and the mechanical torso in Ry180. Production applies
  the functional upper-hip tilt to that verified torso frame, not a uniform
  blanket facing rule. Official1195 and7300 completed photos and internal
  four-variant comparisons verify the open chest and toe side at the controls.
  No frozen source pose, ownership or identity is rewritten.
-1277/4940 control-base4592 sits on its physical Y stud axis. Only the4593 lever
  pivots; its hinge axis matches the base. Arm/hand grip is constrained to the
  canonical34LDU lever ball radius. The former base rotation turned the stud
  sideways and made the otherwise reachable controls look incorrectly mounted.
-4940 cage30298 registers through actual clh4 pivots(±30,2,16) and chassis76385
  clh1 axes. Its closed front lip seats against DarkGray30299. Lamps4589 and
  console follow the complete cage frame, with their own physical underside
  offsets; the former lamp mounting was displaced20LDU in Z. Turbines2695 expose
  their outward positive-Z face; the recessed reverse face had exposed the
  legitimate Gray mounting brick through the wrong side. Those inventory bricks
  are retained. Internal front/rear views check the whole assembled unit.
-4920 ore contributors0/1/2 are production donors: the unit has an empty default
  cargo tub. Frozen source coverage remains conserved.
-7301 uses pinned71016 in ChromeBlue61, registered at the30124b HELP offset
  Y8/Z0.7. Its batch material is metallic. Official assembly steps leave the
  second rear holder empty; no extra accessory is invented.
-7691 has five factory58844/58845 operators: two turret seats6134 (pp51–52),
  two prone operators beneath the side discs (p67 step7), and the fully reclined
  central cockpit operator (p57). Detached source figure samples are production
  allocations. Wing30365 hinges are not seats. Turrets register to604/621;
  side operators register to32138 interfaces647/694, through bars639/688;
  the central installation uses floor433. LDD58844 socket-ring centre is
  x0/y-24.114; its rear curved mouth z7.744 aligns to the gun's local z-9 face.
  The canonical4L bars end inside the inner socket ring at z-6.399, with their
  opposite ends inside the disc caps. This closes the complete connection chain
  rather than positioning figures above nearby wing plates. Each body/leg pair
  retains the physical58845 hip frame; side bodies and legs are straight/prone.
-7695 retains the instruction-evidenced reclined torso. Seated leg rotation is
  applied once in world space, instead of being multiplied by torso recline.
  Exact sticker sheet59619/4506049 is separately URL/SHA-locked; instructions p6
  step7 install43720/43721 flank decals; p7 step9 the44661 fin marking on both
  sides; p7 step10 the2431 tail strip. Main wings remain unprinted.

## Appearance pipeline corrections

Human head ink uses cylindrical front UVs. Martian ink uses the actual sloped
front crown rather than projecting onto a vertical rear face. Round marking
references are traced/centred and flat palette ink is authored at1024px rather
than96px. Exact catalog marking identity and byte provenance remain recorded;
project-authored tracing is not represented as an official LDraw pattern.
No extra coplanar decal shell or lit photograph is exported.

Alien co-mold colour sampling now uses the complete image dimensions, rather
than the old96px limits after the image had changed to1024px. Physical regions
use LDConfig TransGreen34 and GlowInDarkTrans294, with their respective alpha;
the previous bright-green/white material values were incorrect. Internal
renderer inspection is diagnostic only; the director still judges appearance.

## Gates and review

Regression, complete geometry QA, current-hash Godot import, independent
deterministic GLB build and playable shared review export PASS for12 candidates.
T084262/LEGO37 tests, mirrored-winding regression, assets/workflow profiles and
the frozen blocker-resolution audit PASS. Old failed logs remain preserved.
BLOCKING_NOW: director visual acceptance of the corrected12 GLB hashes.
Director visual approval is still pending for all12 corrected candidates.
7648 remains blocked by six exact57702 meshes for the complete Crystal Reaper
configuration; no donor fragment or blocked7645 production asset is presented.

The single launcher is `Builds/macOS/Review T084 Batch.command`.
The exported app also passes the12 current-hash import checks. Real-renderer
captures7301/7691 verify the chrome visor and complete five-operator ship in
that exported review; both processes exit without recording decisions.
`Artifacts/T084-Production-Batch/director-final-verification.json` records the
exact logs/hashes,12 PASS assets, isolated7648 failure and protected-state PASS.
Review decisions remain scoped to exact GLB hashes; old PROBLEM receipts are
preserved. No automated process writes ACCEPT/PROBLEM or changes57 frozen human
answers/18 comments. The blocked20, protected126 and accepted4910 stay untouched.
Hover movement/dynamic-lighting follow-ups remain separate presentation work.

The review-only environment supplies neutral sky reflections while retaining
the clean solid background, so the genuine metallic ChromeBlue visor reads
as metal rather than an unlit dark shell. Accepted4910 review/presentation is
not changed. This has no simulation or gameplay authority.

## Deterministic contact-normal regression

A final independent7691 rebuild failed SHA equality: Strategic repaired2 versus4
smooth contact faces. The geometry and triangle counts agreed, but Blender's
inherited corner normals at welded, oppositely oriented zero-thickness contacts
were undefined. Retesting until a lucky hash match is not accepted.
The generator now identifies these contacts from the incident oriented geometric
face normals, then gives the complete ambiguous vertex neighbourhood explicit
face normals. Both certified sides and all canonical triangles remain retained.
The independent zero/non-unit/opposed-normal rejection remains mandatory.
`geometryDefinedContactFaces` records execution of this rule; independent two-run
GLB comparison must pass for all12 before promotion.4910 generator/bytes remain
unchanged. Earlier failed logs are preserved.
