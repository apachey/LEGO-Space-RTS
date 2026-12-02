# T084 — 7644 joiner allocation and ranked continuation

2026-10-04. Unmerged evidence work on `codex/m85-t084-hover-scout`, HEAD
`7bfc8fb`. This closes correspondence only. No production model, geometry,
pose, appearance, game behavior or director decision is approved.

## Outcome

Five of the frozen 128 blockers close: `identity:0177`, `identity:0237`,
`identity:0369`, `identity:0460`, `identity:0161`. Remaining: **123 = 79 part
+ 44 ownership**, plus 49 contingent. Routing: **73 researchable / 50 technical
/ 0 human-only**. Deferred resolutions: **321/493**. All 34 manifests were
rebuilt after each evidence group; **9/34 reconciliation-complete**, **0/34
production-ready**. Neither 7644 nor another model becomes newly complete.
`production_authorized=false` throughout.

The 57 logical answers (52 assembly answers and five reusable questions stored
as eight part records) and 18 comments remain byte-identical. All 126 restored
library files remain hash-identical. Exact included/excluded source partitions
are unchanged: 12,853 Parts in 41 original LXF models.

## 7644 / 62462 — exact slots

Official booklet 2, **printed p42, main step 62, substep 6**, installs two White
62462 on the two pins of the DarkBluishGray 47973 cover hinge; Black 2780 pins
enter their opposite ends. **p43** mounts the resulting cockpit cover between
the rear vertical 15L Black 32278 beams. The cover is identified by the ordered
3002 / 45705 / 40902 / Orange 3022 / 43712 / 3021 construction, rather than
by nearby geometry. Substep 5 adds the hinge and stickers.

| Source contributor | Official instruction slot | Explicit source connection chain |
|---|---|---|
| `7644:part:409` (White 75535) | p42 / 62 / sub6, 47973 pin at hinge-local x=2 studs | joint230 → 47973 part408; opposite end joint232 → Black2780 part416; joint223 → Black32278 part407, hole13 zero-based |
| `7644:part:417` (White 75535) | p42 / 62 / sub6, 47973 pin at hinge-local x=0 studs | joint229 → 47973 part408; opposite end joint233 → Black2780 part418; joint234 → Black32278 part440, hole13 zero-based |

Both source joiners have the expected hinge-local position `(x, .8, 0)` in
native units, identical relative orientation, and parallel world-X pin axes.
Each has a separate explicit pin/hinge/beam chain; measured joint residuals
are below .00002 native units. These measurements identify the two
installations, not a production tolerance.

Inventory allocation is one shared budget of **six White 62462**. The four
previous engine assignments (`382/385/391/396`, p41 main61 repeated engine
construction) are preserved verbatim. The two new contributors consume only
the two remaining slots. A complete source-family guard and competing composite
check reject extra joiners or double allocation. No blanket 75535 alias.

Correspondence: `HISTORICAL_MODERN_LOGICAL_PIN_JOINER` →62462. Original Parts
remain. Official slotted shell, exact keyed surface orientation, final seating,
fit and appearance remain **OPEN / BLOCKING_LATER** in the assignment corrections.

## Continuation group: Alien Commander upper limbs

Official **7645 booklet1 p4** and **7646 p4** show the unique Alien Commander:
62723pat0001 torso/head and four TransGreen 62724 limbs. Two are upper limbs,
two are lower limbs. The source upper limbs are articulated **98313 + 48729**
composites, not extra 53989 arms or individual inventory 48729 clips.

| Set | Source arm + hand | Explicit shoulder / wrist joints | Official allocation |
|---|---|---|---|
| 7645 | 5+7; 6+8 | 2/5; 3/6, attached to torso proxy4 | two distinct upper62724 slots |
| 7646 | 342+346; 343+347 | 285/288; 286/289, attached to torso proxy340 | two distinct upper62724 slots |

Each pair has the same verified local wrist frame and explicit matching joint
axes; the two shoulder stations are separated by three studs. There is exactly
one articulated Commander torso and two such source arms in each set. Accepted
ownership puts each arm/hand pair in its existing target. Frozen expanded figure
inventories contain exactly four62724 and one62723pat0001 per Commander.

Allocate **one complete62724 per source arm+hand**, two per set; reserve the
other two inventory slots for still-unproven lower limbs. No entire-figure or
lower-limb closure is claimed. In7645 the eight actual53989 rotary-head uses
remain separate; clip inventory counts are not spent by these composites.
Cases0237/0369/0460 close as `CONFIRMED_DIGITAL_COMPOSITE_PROXY` →62724.
Official connector frames, molded claws, fit/pose and marbled appearance remain
BLOCKING_LATER; digital hinges do not certify official replacement geometry.

## Continuation group: seven 7699 ball sockets

`identity:0161`: seven Black60176 source sockets correspond to the complete
seven-slot Black32174 inventory, with no competing allocation.

- Source197: explicit ball joint72 with50923 part198 and the cannon rigid.
  **Booklet1 p42, main14/sub2**, shows32174 under54271 cannon and its installation
  onto50923. Native197 and198 share the ball centre. The known bad converted
  placement of197 is not used as world-position evidence.
- Source409/422/487/507/530/545: paired32476 suspension ball limbs
  406/421/495/517/539/554. **Booklet2 p20/sub8 (4x), p23/sub8 (2x)** show32174
  clipping onto32476 and holding the vertical suspension axle. All six match
  the same pinned ball/socket construction frame, not nearest-part selection.

Native suspension sphere-frame residuals are below .0001 native units;
existing converter rounding residuals are below .003 LDU. These are diagnostic
measurements only. The angled60176 and round32174 have different socket/shell
datums; **replacement transforms must not be reused unchanged**. Final axle
seating, pose, fit and appearance remain OPEN/BLOCKING_LATER.

## Two subsequent investigations without safe closure

After0161 closed, two individual installation investigations were performed:

1. **0195 /7692**: exact source pin frames relative to Black32018 parts97/122
   and Dark3700 part91, plus joints37/39/41, were compared with p4/main1 rover
   and p55 main-ship construction. All three Gray source pins attach to the
   altered main-body rigid at consecutive stations; official Gray32556a are
   installed in the White rover brick. Need one exact station-level allocation
   map distinguishing those Gray installations from Black6558 uses. Count3 and
   the two already-proven7697 contributors do not resolve this mismatch.
2. **0115 /4980**: individual rigid66/90 construction signatures, not just the
   full-family quantity, were compared with p15 steps1–4, p18–20 cabin supports,
   p23 joining sequence and p28 rover/sub3,6. Native335 is on30303/clips;
   381/382 are opposing slopes on3001. Need a bijection from the four official
   Gray3039pr9956 slots to the native mixed18-member slope family, separately
   reserving the two Green3039pr9957 slots and twelve plain slopes. Broad rigid
   membership/material cannot identify the print at each station. Existing
  4940/4970 assignments remain untouched.

Neither failed allocation is labelled merely “geometry missing”. The private
negative journal records construction signatures, exact evidence hashes and
the missing installation map. Stop condition: two consecutive investigations
after the last closure produce no safe closure. No new human question.

## Provenance and reproducibility

Existing official PDF bytes were read and rendered locally. No new software,
library version, external script or fan geometry was installed or adopted.

| Official source | SHA-256 of retained PDF bytes |
|---|---|
| [7644 booklet2](https://www.lego.com/en-us/service/building-instructions/7644) | `8489535ac98a4233b7a9ce143591b3759e44b0745b6a5cbc72dd4c5cdcff7572` |
| [7645 booklet1](https://www.lego.com/en-us/service/building-instructions/7645) | `1b8452dfec80a9be23d2bc2e78bbb8194dbb085789fb1d25aad8cf8c8fda3c4b` |
| [7646](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4534848.pdf) | `15aba2ed35ddc960572d1c1b79ecedb81fb5e8d6a549ffbdfb47f75d4a6487d0` |
| [7699 booklet1](https://www.lego.com/en-us/service/building-instructions/7699) | `9061c140e52fac2cbafbfc0c0097f249fec6db218b73ce12e887f7fa8b0407a1` |
| [7699 booklet2](https://www.lego.com/en-us/service/building-instructions/7699) | `bb2ab56379230e4fae43e1ec5fbd10a0972e6e7fbb872d1a780bd6f749a763f7` |

Private evidence is in `Artifacts/T084-Reconciliation/workbench/joiner-allocation-pass/`:
frozen128 baseline; after-joiner and after-arms snapshots; three evidence JSON
files; rendered pages; negative journal; closure audit; final integrity and logs.
Each rule records exact LXF, inventory CSV, QA, PDF, rendered-page and relevant
pinned mesh hashes. Cached evidence fails closed when inputs/bytes differ.
No source expected hash or verification criterion was changed.

Builders: `tools/t084_joiner_slot_evidence.py`,
`tools/t084_commander_arm_evidence.py`, `tools/t084_socket_family_evidence.py`.
The existing resolver consumes these bounded records. Queue reduction and
`t084_review_workbench.py --rebuild` preserve all candidates and source Parts.
This regenerates diagnostic artifacts; it creates no human-review session.

## Verification and review result

- `python3 -m unittest discover -s tools/Validation -p 'test_t084_*.py'`:
  **156 PASS**, including15 new construction/axis/slot/budget regressions.
- `python3 -m unittest discover -s tools/Validation -p 'test_lego_*.py'`:
  **37 PASS**.
- `node tools/Validation/test_t084_review_session.mjs`: **PASS**.
- `python3 tools/Validation/audit_t084_blocker_resolution.py --source-root
  /Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models --baseline-folder
  joiner-allocation-pass --expected-baseline 128`: **PASS** after each rule group.
- `python3 tools/Validation/audit_t084_joiner_allocations.py`: **PASS**. Audits
  all51 baseline technical cases: one closes (0460),50 retain actual pending
  identity/allocation contributors; no additional mesh-only identity blocker.
  Verifies126 pinned files,618 private source fingerprints,237 QA JSON hashes,
  human bytes/counts, unchanged34 source partitions and all existing later gates.
- `./tools/verify.sh --targeted assets`: **6/6 stages PASS**.
- `./tools/verify.sh --targeted workflow`: **3/3 stages PASS**.
- Final diff whitespace review: **PASS**.

Environment-only attempts are retained: sandbox T084 suite could not bind its
localhost UX fixture (144 executed, one setup error); full permitted-host rerun
passed156. Sandbox assets restore stalled and was terminated; permitted-host
rerun passed all six stages. Initial new joiner-test lookup used a missing `id`
on an older extension; corrected to optional lookup, with all15 regressions
passing. No production acceptance or expected source hash was relaxed.

Upstream freshness: `git ls-remote origin refs/heads/main` failed DNS resolving
github.com, so refs were not assumed fresh. Accepted base4858c32 and task HEAD
were inspected locally. No commit, merge, reset, stash or clean. Canon impact:
NONE. Build: verification builds only; no distribution/production export.
Manual playtest/review: none requested. Protected source LXF, canon, T083,
SimCore, gameplay, scale and original game assets remain unchanged.
