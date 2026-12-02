# T087 systemic rework — director rejection / rework 2026-10-11

The exact v1 batch `e6c3fb13228005ca20f613c0ee1981be5621ecb3d77a1a172eec854380cefe6d`
was rejected as a systemic presentation failure. Technical PASS did not establish
acceptable motion. All13 decisions remain pending for a different presentation
version.4910's accepted source/version and T084 geometry decisions are unchanged.
The rejected catalog, code and bindings are preserved in
`Artifacts/T087-Rework/rejected-v1/`; previous review receipts remain untouched.

**Current outcome:12/13 ready;7302 BLOCKING_NOW / ARCHITECTURE REVIEW REQUIRED.**
The final independent source-axis audit below supersedes the earlier structural
PASS. The invalid7302 cycle is disabled; full batch completion is not claimed.

## Root causes, established before animation edits

- One number-switch formula supplied four nearly identical hover treatments;
  air/wheel/walker profiles had no sustained idle behavior. Tool inactivity
  meant complete stillness, not a mechanically supported idle state.
- Transition displacement was only0.018–0.025 times two blended parameters,
  almost imperceptible at gameplay scale. There was no shared explicit start/
  stop response, pitch inertia or settled turn envelope. Locomotion blend also
  mixed speed normalization with mechanical engagement.
- Lamp support was hardcoded to1195;5617 only had a shot pulse. No complete
  per-unit positive/negative physical-light map existed. Source-supported lenses,
  installed console ink and engine/weapon tips were omitted. Transparency is
  neither a lamp classification nor permission for emission.
-7694 had an unjustified +Z exception. Its accepted production staging already
  rigidly yaws the source to canonical -Z. Asset coordinate metadata for every
  model states -Z forward/+Y up. Tests repeated the same exception, so they
  tested implementation consistency rather than the independent contract.
-4940's half-sine crank raised feet but never compensated authoritative body
  travel during stance.7302 rotated an entire leg/foot assembly without
  separating actual upper link and independently planted foot.7311 had no leg binding at all.
  A rest AABB/nonempty-group test could not detect these failures.
- The review alternated short straight trips automatically; it supplied no
  isolated start/stop/turn controls, directional ground reference or explicit
  stance/transition evidence. Technical tests checked movement samples, not
  visual response and supporting contact conservation.

## Source-derived classes and mechanism boundaries

|Model|Class|Mechanical authority|
|---|---|---|
|1195|Propeller-driven free craft|T083 v3: axial tube stays fixed; actual4617b propeller is separately bound. Three named green lamps.|
|1277|Tool hover|T0831277: restrained saw feed/chain treatment, no whole-bar or pod-shell spinning.|
|4920|Twin-hull transport hover|T083: hulls and operator together; outer propulsion shells fixed.|
|4940|Parallel-link sliding-foot walker|T0834940 plus director's current sliding-support instruction. Actual three2460 parallel links per side,30194/30228 lower module and long ski feet.|
|5617|Free-air interceptor|T083: swept complete craft; existing bounded pulse on lateral tips, arches/pilot remain attached.|
|7300|Twin-runner hover|T083 corrected symmetric target; centered disk and paired runners, no invented rotor.|
|7301|Four-wheel ground vehicle|T083: travel-linked roll, grounded contacts, no radar articulation.|
|7302|Articulated biped|T083 short two-legged robot; actual30554a upper link and30383 foot joint; console is not a work arm.|
|7303|Pulse hover sled|T083/source spine and nose cluster; existing T082 bounded impulse contract is subordinate to unchanged geometry.|
|7311|Single articulated support / hop-glide|T083 independent one-leg mechanism and explicit director hop/glide adaptation; arms' function remains unresolved.|
|7691|Assembled carrier free craft|T083: complete carrier; no launch, separation, capacity or docking mechanics.|
|7694|Three-wheel Survey vehicle|T0837694 Survey appearance; accepted production source already faces -Z. No refit gameplay changes.|
|7695|Fixed-wing free craft|T0837695 only; integrated wing/canopy/operator, no Crystal Hawk blend.|

## Bounded implementation contract

Reusable response primitives consume legal movement/state and existing T065
travel/tool/recoil. Class-specific pose primitives have finite unit profiles:
hover equilibrium, air attitude, planted wheels, parallel-link sliding support,
articulated link/flat foot, and single-leg compression/glide. They never move
SimCore entities or select targets/commands. No IK framework, gait planner,
physics authority, new dependency or persistent coordination subsystem.

Bindings conserve accepted triangles and materials across all three LODs.
Lamp children of a moving foot follow that actual foot. Source part IDs, colours,
positive emission roles, excluded materials, state and local-light range are
explicit in each binding's Profile.Lights. Console emission applies only to
existing coloured display ink; canopy/operator/hose transparency stays unchanged.
7311 arm tips remain nonemissive because T083 leaves their function open;7301
has no physical lamp and receives none. Weapon/engine tips do not become generic
headlights. Per-unit details and executed results follow in the rework handoff.

Allowed edits: T087 view/profiles/bindings/checks/shared review/helpers/catalog,
client-only manager routing if needed, this audit/handoff and PROJECT_STATE.
Protected:4910 presentation,14 GLBs, all original LXF, T083/SimCore/canon,
reconciliation,7648, blocked manifests and all previous review history.
Verification: targeted core plus explicitly requested T084/LEGO/T087, source/
export Godot runtime, all LODs, transition/forward/light/mechanical contacts and
strict new-task/historical protected seals. Technical gates BLOCKING_NOW;
new human presentation acceptance BLOCKING_LATER only after the full batch.


## Earlier structural outcome — superseded by final physical-axis audit

The full13-model source/export matrix is13/13 at24/44/72. Both physical parallel
ski mechanisms and independently articulated robot links conserve straight
support, keep attachments exact and avoid ground penetration across all LODs.
Tiny7302 angles initially collapsed through quaternion-to-Euler editing; direct
quaternion basis preserves the real link motion. The original contact tolerance
is retained. Local lamp lights were additionally detached from LOD0 visibility
and follow the actual active binding at every distance; no duplicate lights.

The original14GLBs/41LXF/4,627-file historical seal and new-task seal PASS.
Rejected-v1 copies are independently checked against the task's initial hashes.
317NUnit /345T084 /37LEGO and unchanged4910 source/export regression PASS.
Current version remains PENDING; rendered motion quality requires a director
verdict on this new complete batch, not reuse of old technical passes.

Headless automation uses normal test paths. Materially required real-Metal
captures use background macOS launch plus an unfocusable minimized main window
and an always-rendering offscreen viewport. The review camera offsets the subject
away from controls while preserving gameplay magnification and geometry.

Final physical-axis audit caught1195's asymmetric propeller AABB center/assumed
axis.4617b's documented peghole is local Z; its exact source row maps that axis
to accepted Godot +Y, not +Z. The hub comes from source installation translation,
not mesh bounds. The finite group records that axis explicitly. Regression checks
the independently read source row plus stationary hub/invariant axle at all LODs.
The corrected source/export/renderer checks replace the earlier1195 evidence;
other twelve profiles and all accepted geometry remain unchanged.


## Final independent mechanical-axis audit supersedes structural PASS

ARCHITECTURE REVIEW REQUIRED / BLOCKING_NOW:7302 is NOT presentation-ready.
The previous endpoint/stance tests passed but did not verify source hinge-axis
fidelity. Actual30554a/clh3 click-lock axes are local X, mapped by source20/25
rows to longitudinal Godot Z. A fore/aft planted-foot cycle needs rotation outside
that plane; AlignLink's shortest arc is not permission for a spherical hip.
v1 whole-leg motion and v2 fixed-link motion are two distinct invalid approaches.
No third gait is attempted. The unsupported cycle is disabled; source meshes,
console ink, forward and all protected geometry stay intact. Other12 are ready.
Current human batch ACCEPT is disabled; all13 decisions stay PENDING.
