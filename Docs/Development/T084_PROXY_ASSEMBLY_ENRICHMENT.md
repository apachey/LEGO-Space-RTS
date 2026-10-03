# T084 — proxy and semantic assembly evidence pass

**Status: diagnostic reconciliation candidate; no production authorization.**
This pass consumes the existing 41-set reconciliation and LDraw QA catalog. It
does not reconvert LXF, regenerate geometry, export GLB, alter T083 or modify
game assets.

## Reproduce

From the repository root:

```sh
python3 tools/t084_enrich_reconciliation.py \
  --reconciliation Artifacts/T084-Reconciliation/reconciliation.json \
  --review-queue Artifacts/T084-Reconciliation/review-queue.json \
  --csv-dir Artifacts/T084-Reconciliation/source-data \
  --ldconfig Artifacts/T084-Library-QA/overlay/LDConfig.ldr \
  --geometry-catalog Artifacts/T084-Library-QA/catalog.json \
  --official-7646-pdf Artifacts/T084-Reconciliation/source-data/7646-official-instructions.pdf \
  --official-7647-pdf ArtSource/M85/T083/MX41SwitchFighterV1/References/7647-official-instructions.pdf \
  --output Artifacts/T084-Reconciliation/enrichment
```

`enrichment.json` keeps one provenance record per source Part, proxy evidence,
the existing LDraw file/dependency fingerprint and each assembly decision.
`decision-review-queue.json` contains direct identity/assembly choices still
needing evidence; they are not all proven to require a human. The 466
catalog/source research cases stay in a separate machine research queue.
`production-manifest-candidates.json` is the index, and
`production-manifests/` contains one JSON candidate per accepted T083
source-derived target; every source Part is either included or has an explicit
pending or exclusion reason. These files grant no permission to export or use
a production model. Input SHA-256 values are in the JSON. The files are under ignored local
artifacts so private source-derived records stay out of public Git.

## Results

The pass covers **41 sets and 12,853 source Parts**, including the 4910,
7310, 4970, 7646 and 7317 controls. It confirms **105 factory assemblies**:
41 levers (`4592` base + `4593` yellow/black lever, mapped to
`298c01`/`298c02`) and 64 hinges (`2429` + `2430`, mapped to `73983`). Each
pair shares an LXF Brick; source colour matches a set inventory row and
the number of pairs equals that row's missing quantity. The
[official LDraw 73983 file](https://library.ldraw.org/parts/26273) references
the exact two hinge subparts, and
[BrickLink](https://www.bricklink.com/v2/catalog/catalogitem.page?P=2429c01)
lists `73983` as an assembly alias. These are factory multi-part catalog
elements, **not fan-authored obsolete-part proxies**. Their 210 source Part
IDs remain reversible under the canonical assembly ID.
The [BrickLink component description](https://www.bricklink.com/v2/catalog/catalogitem.page?id=10929)
and pinned Rebrickable names support that classification.

There are **zero confirmed non-minifigure fan composite substitutions**.
Twelve Aero Tube `4185` segment chains remain proxy candidates. The official
inventory contains 6/4/1 `23221` tubes in 7317/7690/7691, while the source
spatial groups number 6/5/1. The 7690 quantity conflict alone prevents a
general replacement rule. Another 21 mixed-design spatial leads reduce to
**10 reusable signatures** in `summary.json`; they have only proximity,
inventory-shortfall and name-overlap signals. LDraw QA supplies each source
file's dependency fingerprint and *direct local* polygon bounds, but not a
transformed closure solid or connection points. None has enough evidence for
AUTO-ACCEPT. An acceptable score requires an unambiguous official inventory
shortfall, compatible colours and quantities, verified physical bounds and
connectors, and an official instruction placement matching the source cluster.

There are **89 alternate-relationship single-Part substitute candidates**,
but **zero confirmed wrong substitutions**. A Rebrickable `A` relationship
does not prove shape equivalence. Decorated variants retain their print gate.
The enriched per-Part catalog marks 256 placements as decoration candidates;
none receives automatic print approval.
The prior inventory-supported `M` relationship yields **51 acceptable modern
logical-mold placements**; their physical geometry/print approval remains a
separate T084 gate. No modern mold is penalized merely because it is newer.

All **466 research-route identity signatures** were rechecked against the
pinned catalog and existing LDraw placement audit: 134 exact-ID colour or
quantity deltas, 169 known catalog parts without set match, 101 renderable
LDraw mappings without catalog identity, 32 same-number mold candidates, 12
decoration candidates, seven alternate relationships and 11 with neither a
catalog ID nor a confirmed LDraw mapping. **Twenty signatures are resolved by
the factory-assembly rules; 446 remain research cases.** The remaining
classifications reduce the search space; they are **not** canonical identity
decisions. One high-impact
example is LXF `30499` in 4990: 158 placements map to LDraw `3684a.dat`, but
the set inventory does not confirm that identity. It stays REVIEW_REQUIRED.

The existing **21 multi-build boundary reviews** now have two evidenced
resolutions:

- **4910**: official instructions and T083 distinguish the Hover Scout on
  page 1 from the separate worksite station on page 2. The 11-Part figure
  remains separate from the 18-Part Scout, giving the known 29-Part target
  scope; the 19-Part station is excluded from that vehicle manifest.
- **4920**: T083 explicitly retains the source cargo. The separate three-Part
  boulder/crystal (`30293`, `30294`, `30385`) is
  `EQUIPMENT_INCLUDED_WITH_UNIT` alongside the 33-Part Rapid Rider. The
  operator stays `PILOT_OR_CREW`.

Two more sets have an **evidenced major-craft split, with smaller elements still
open**. The official [7646 instruction cover](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4534848.pdf)
shows a black/lime ETX ship and a distinct white/orange human walker. Their
191- and 113-Part LXF components have the corresponding palettes; the ETX
component is the accepted T083 source target, while the walker is a separate
official machine with no target in this manifest. The local official PDF is
SHA-pinned in `enrichment.json`. The existing [7647 official PDF](../../ArtSource/M85/T083/MX41SwitchFighterV1/References/7647-official-instructions.pdf)
likewise shows the white/orange MX-41 and a separate black/lime alien craft;
the matching source components contain 170 and 59 Parts. Both covers support
the split, but detached props/gems and crew attachment still need evidence.

The other **19** complete boundaries remain unresolved, including those
detached elements in 7646/7647 and 7317's hangar craft. Component size alone
does not establish the game unit. The 123 pre-existing direct variant/proxy
identity cases remain open; the 466 research-route cases are held for further
machine/source work rather than handed to a human as 466 separate choices.
Thus **142 direct decision cases remain open** (123 identity + 19 boundaries),
but a true human-only count is not yet established. Further automated research
may resolve some; other cases may emerge after research. Only 2,214 Parts have
an evidence-supported semantic role; 10,639
retain explicit `REVIEW_REQUIRED` rather than a guessed production target.

## Acceptance and limits

The 34 source-derived manifest files are reversible
**candidates**. They cannot be used to build production manifests without
manual assembly/source review for unresolved boundaries and identities. The
next evidence pass should compare the 12 Aero Tube paths with official
instruction placements and evaluate the highest-fan-out catalog mismatches
before asking for individual visual decisions. Official instruction pages for
[4910](https://www.lego.com/en-us/service/building-instructions/4910),
[7317](https://www.lego.com/en-gb/service/building-instructions/7317) and
[7646](https://www.lego.com/en-gb/service/building-instructions/7646) are
recorded as evidence sources, not as automatic authorizations.
