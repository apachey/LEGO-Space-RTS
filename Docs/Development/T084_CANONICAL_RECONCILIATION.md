# T084 — Canonical Part Reconciliation and Semantic Assembly Mapping

**Status: static diagnostic pass, not a production asset authorization.**
The original 41 LXF files, T083 targets, installed Stud.io library, MPDs, GLBs,
game assets and scale are unchanged.

## Evidence and repeatability

`tools/t084_reconcile_source.py` reads each original LXF through the existing
`lego_prepare.read_lxf` parser and compares it with a local snapshot of the
[Rebrickable bulk catalog](https://rebrickable.com/api/) (set inventory,
minifigure inventory, part, relationship and colour CSVs). It selects the
latest inventory version per official set and expands its minifigures. The
snapshot files and SHA-256 hashes are recorded under
`Artifacts/T084-Reconciliation/source-data/` and in the JSON output. This is
a maintained inventory of official sets, **not a LEGO factory certificate**;
BrickLink and official instructions remain useful for disputed variants. The
existing Stud.io `LDConfig.ldr` supplies the LDD material → LDraw colour-name
bridge. T083 `registry.json` supplies accepted production targets; its
sourceSet/sourceSets or named official reference must match the set.

Run from the repository root:

```sh
python3 tools/t084_reconcile_source.py \
  --manifest Artifacts/SourceModelAudit/lxfml_inventory.json \
  --csv-dir Artifacts/T084-Reconciliation/source-data \
  --ldconfig Artifacts/T084-Library-QA/overlay/LDConfig.ldr \
  --t083-registry Docs/Development/M85UnitDesign/registry.json \
  --output Artifacts/T084-Reconciliation/reconciliation.json
```

The full result has one record for every source Part: original design ID,
material, decoration, Brick refID and LDD position; inventory-supported
canonical ID or explicit unresolved reason; reversible proxy-cluster ID;
semantic assembly; T083 production target or exclusion/scope reason. The
smaller `summary.json` and `review-queue.json` sit beside it. The queue groups
identical identity questions across sets instead of creating one human task per
placement. It is a review queue, not a list of proven errors.

## Static pass results

| Measure | Result |
| --- | ---: |
| Original sets / source Parts | 41 / 12,853 |
| Automatically classified identity class | 10,531 Parts |
| Inventory-supported exact/logical identity | 8,317 Parts |
| Unresolved source identity | 2,322 Parts |
| Source Parts with some identity review | 4,536 Parts, deduplicated to 589 cases |
| Cases needing a human variant/proxy choice now | 123 identity cases |
| Cases needing more catalog/source research first | 466 identity cases |
| Semantic assembly candidates | 314, including 91 character groups |
| Sets needing a human T083 assembly-boundary decision | 21 |
| Reversible proxy clusters | 114: 84 inventory-supported figure torso/leg clusters, 18 figure clusters with multiple canonical candidates, 12 Aero Tube spatial candidates |
| Single-part proxy candidates | 89 source placements; none silently substituted |
| Source-only or still unmapped groups | 577 grouped design/material cases; none automatically discarded |
| Exact same-design/colour/transform duplicate groups | 0 |

The 84 supported figure torso/leg clusters are *one canonical inventory part
per several LXF Parts*. They retain every original Part ID and never copy all
subparts literally into a hypothetical production part list. The 12 Aero Tube
clusters cover all 585 source `4185` placements in 7317/7690/7691. The
official inventories contain 6/4/1 Aero Tube elements; spatial clustering
finds 6/5/1 close-spaced chains respectively. The 7690 count conflict, tube
lengths/endpoints and physical mold remain review items. No tube substitution
is approved.

Same-number lettered mold candidates are accepted as **logical identity**
when exactly one colour-and-quantity-supported inventory row exists. This does
not certify the chosen geometry or print. The independent T084 geometry checks
still apply. Rebrickable and [BrickLink's 7310 inventory](https://www.bricklink.com/catalogItemInv.asp?S=7310-1&bt=2&sortAsc=A&sortBy=0&viewCodes=Y)
both list the open-stud `3942c` cone; the earlier diagnostic `3942b` geometry
is not silently approved. The existing [source geometry audit](T084_SOURCE_GEOMETRY_AUDIT.md)
already records this distinction and the corrected diagnostic candidate.

## Five controls

| Set | Source Parts | Semantic candidates | Reversible clusters | Scope result |
| --- | ---: | ---: | ---: | --- |
| 4910 | 48 | 3 | 2 | Figure, Hover Scout, separate equipment. T083 describes the seated operator, so the figure links to the target as a separate assembly; its source pose is not authority. |
| 7310 | 39 | 2 | 2 | Figure separated from the monowheel vehicle; `3942c` inventory-supported, physical variant and prints still need review. |
| 4970 | 333 | 2 | 2 | Figure separated from Chrome Crusher; the vehicle is a T083 source-scope candidate. |
| 7646 | 350 | 8 | 4 | Three figures and several craft/equipment groups; T083's transforming craft needs a reviewed multi-component boundary. |
| 7317 | 1,591 | 16 | 6 | Five Martians, several buildings/craft candidates and six Aero Tube proxy candidates remain separate; no game-building target is inferred. |

The 4910 equipment group is left outside the automatic Hover Scout scope;
T083 mentions a separate rear tool rack, so its exact production membership
requires source-image review. Similarly, 7646 and 7317 cannot be reduced to
their largest connected component. Character classification uses figure part
families and nearby body elements; equipment and craft size labels are
**candidates** until instructions establish boundaries. T083 is read-only.

## Limits and next review

- Rebrickable part relationships distinguish print (`P`), mold (`M`) and
  alternate (`A`) candidates. A same numeric design stem can support a logical
  part candidate; it never proves a physical mold. Colour is checked against
  the source material bridge and inventory quantity. Ambiguous or unmatched
  rows remain in the queue.
- Inventory deltas are not a verdict: sticker sheets, alternate packaging,
  minifigure assemblies, flexible geometry and fan-authored source staging may
  use different counts. The report does not delete any source element.
- Semantic grouping starts from LXF Rigid/Joint components but peels out
  characters. Large non-character groups remain candidates. A figure's
  proximity or pilot pose never merges it with a vehicle.
- The 589 identity cases split into **123 current human variant/proxy choices**
  and **466 catalog/source evidence gaps** for further technical research.
  Another **21 set-level assembly-boundary decisions** need human review.
  These are review routes, not 589 confirmed mistakes or 4,536 individual
  approvals. Some research cases may later require a human decision. Existing
  print, physical-variant, flex and geometry gates still apply.
