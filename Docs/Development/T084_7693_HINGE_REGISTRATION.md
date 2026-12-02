# T084 — 7693 physical hinge registration

2026-10-06, current `codex/m85-t084-hover-scout`, HEAD `7bfc8fb`.
Focused evidence only for `identity:0490` and `identity:0555`.
No production geometry, source edits, broad research or additional authorization.

## Result

Both cases close as **CONFIRMED_DIGITAL_COMPOSITE_PROXY**:
source parts 38 (`30552`) and 39 (Black `32062`) together represent **one Black
`41532` factory hinge**. They do not represent two interchangeable logical parts.
The sole official Red `32062` remains reserved for source part 31 on the opposite
crane/drill end. One inventory slot is allocated once to two contributors.

The additive cascade closes exactly these two cases: **90 → 88 blockers**,
technical **6 → 4**, flex **10 → 10**; exhausted 48, external 26, human-only 0.
Reconciliation-complete / geometry-work-ready remains **15/34**; no newly ready
manifest. `7693:unit.aliens.etx_alien_strike` still has cases `identity:0219` and
`identity:0476`. Accepted human ownership and target labels are retained verbatim;
identifying the source crane does not reinterpret the director's segmentation.

## Actual mechanical cut

| Interface | Physical witness |
|---|---|
| Fixed chassis | Source rigid 2; parts 15/16 are stacked `3176` circular-hole plates. The pinned bore is local `[0,Y,-30]`, radius 6 LDU, Y=0…8 per plate; the combined depth is 16 LDU. |
| Digital connector | Rigid 10 contains exactly `30552` + Black `32062`, with boundary joints 9/13. The axle crosses the two circular host holes; its cross profile does not turn those holes into keyed axle sockets. |
| Moving boom | Removing joint 13 isolates exactly rigids 9/7/8, parts 30…37. `30388` part 37 double-finger pivot is local `[-70,10,0]`, axis local Z. Its actual pivot meets the source hinge pivot within 0.002 LDU. |
| `6636` part 36 | Tile underside sits on the `30388` six-stud top, local `[0,-8,0]`; it is not a bearing or independent pivot host. |
| Canonical connector | `41532` single-finger pivot is local `[0,0,-20]`, axis X. Its `confric.dat` insertion axis is +Z; the radius-8 collar's front stop face is Z=12, and tip is Z=30. |
| Distal axle | Source Red `32062` part 31, in moving rigid 7, remains the separate official axle in `30553`/White `32013` drill-end construction. It is never consumed by the factory-hinge allocation. |

Native transforms are independently re-parsed from the SHA-verified original LXF
and compared with the preserved snapshot. The converted LDraw placements retain
the original LDD-to-LDraw datum offsets; native origins are not substituted for
part-local LDraw origins.

Studio's first hinge records independently agree with the geometric pivot
centres: `30552` Z=-10, `41532` Z=-20, `30388` opposite single finger X=70/Y=10.
Only those fixed-size records are interpreted and cross-checked against DAT
geometry; no undocumented later connectivity records receive guessed semantics.
All relevant pinned DAT/subfile/primitive dependencies and Studio bytes are hashed.

## Why 50 versus 20 was misleading

The previous canonical 20 LDU calculation compared the **clh3 reference origin**
at Z=-10 with the **confric reference origin** at Z=10. Neither pair was equivalent
to both raw source joint anchors.

`clh3.dat` has its real opposed-cap hinge pivot another 10 LDU behind its own
origin. The source joint 13 is that physical hinge pivot, while source joint 9
is the far **axle tip**, not the plate entry or a collar seating point.
Correct like-for-like canonical pivot-to-pin-tip span is **50 LDU**, matching
the source 50 LDU span. This disproves the earlier claimed 30 LDU incompatibility.

That does **not** mean the raw LXF is a zero-error drop-in replacement. Source
axle 39 has no axial collar stop. Its pivot-to-host-entry distance is 30 LDU;
canonical pivot-to-front-stop distance is **32 LDU**. The physical host entry
plane and hinge axis determine a unique canonical registration, with an
analytically derived approximately `[0,-2,0]` LDraw-world correction to the entire
moving crane cut, preserving every internal joint, tile, axle and drill relation.
Using the old origin would embed the radius-8 collar into the radius-6 bore.
This is a real proxy seating difference, not a visual nudge or relaxed tolerance.

The canonical pin's effective insertion beyond its collar is 18 LDU: it crosses
the 16 LDU two-plate stack and extends 2 LDU beyond it. Reflection, scaling,
friction/axle equivalence and joint-anchor fitting are not used to obtain this result.
The source bearing geometry and official build sequence prove the factory slot;
final production pose, shell clearance and appearance remain separate.

## Official assembly order

Existing official LEGO 7693 PDF, printed p8/main10 then p9/main11, establishes the
two `3176` host plates and sole Black `41532` insertion into the circular hole.
Printed p13/sub1 builds Black `30388` + White `6636`; sub2 attaches the factory arm
at one end and `30553` at the other. Sub3 installs the separate Red axle and White
axle connector at the drill end. P14/sub4–5 completes that end and its decoration;
p15/main14 installs the completed crane. The record uses the named connection
interfaces and assembly order, not proximity or inventory quantity alone.

Cached PDF and inspected pages have exact hashes in the evidence. Documentary
origin: `https://www.lego.com/en-us/service/building-instructions/7693`.
Pinned LDraw attribution/license headers remain unchanged. No new dependency,
network geometry download, software installation or untraceable CAD is used.

## Current overlay and gates

`Artifacts/T084-7693-Hinge-Registration-2026-10-06/hinge-evidence.json` stores the
two-case proof, complete source cut, canonical connection frames and all hashes.
Its `reconciliation-snapshot/` is an additive successor to the technical/flex
overlay. Frozen inputs, old decisions, graphs and manifests remain unchanged.

**BLOCKING_LATER — PRODUCTION_HINGE_HOST_FIT_7693_41532:** use the collar-derived
whole-cut registration in separately authorized production work; validate exact
shell clearance, final articulated pose, material and appearance. Source proxy
frames are retained. No production or gameplay motion is approved here.

The existing resolver, allocation validators, queue reducer and all 34 manifests
are rebuilt in the new isolated snapshot. Off-scope case records, all other
manifests, included/excluded ownership, 12,853 source Parts and provenance must
remain exact. The current dependency graph removes only the two proved cases;
`identity:0164` / `61680` remains open and unchanged.

Executed: **331/331 T084 PASS**, **37/37 LEGO PASS**, targeted workflow **PASS**.
The fresh-process/alternate-hash-seed cascade and all 34 derived manifests are
byte-identical; exact source coverage and the **4601-file protection audit PASS**.
Verification receipts are in `final-verification.json`, with independent physical
remeasurement and nine hinge/allocation regression tests. All 14 accepted GLBs, review history,
57 answers, 18 comments, 126 baseline hashes, 41 LXF, canon, T083, SimCore, 7648
and blocked production assets are preserved. No commit/merge/stash/reset/clean.
