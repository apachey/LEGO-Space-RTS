# T084 human review queue reduction (unmerged diagnostic work)

The counts below describe the **initial pre-review queue**. The director has
completed all 57 individual questions; see [applied review and current
remainder](T084_APPLIED_HUMAN_REVIEW.md) for the current state.

The first workbench exposed 415 grouped part cases and 141 unresolved semantic
assemblies. This pass prioritizes decisions for current T083 source-derived
targets while preserving every original case and every user override. It does
not authorize production geometry, source identity, mold, print, or model use.

## Reproduce

```sh
python3 tools/t084_review_workbench.py
python3 tools/t084_reduce_review_queue.py
python3 tools/t084_review_workbench.py --rebuild
node Artifacts/T084-Reconciliation/workbench/server.mjs
```

The workbench opens at `http://127.0.0.1:8784/`. Its short-session screen
contains up to three substantial assemblies from each of five sets with
complete isolated previews plus all five actionable reusable part signatures.
Other current decisions and deferred technical cases are separate tabs. After saving overrides, rerun the
reduction script and `--rebuild`, then restart the local server to refresh its
loaded queue. `review-overrides.v1.json` is never overwritten by queue builds.

## Evidence-limited decisions

Three primary source assemblies are classified as **diagnostic production-unit
candidates**: 7312 `source-assembly:0` (91 Parts), 7313 `source-assembly:0`
(199), and 7314 `source-assembly:0` (198). Each has one `SOURCE_LOCKED` T083
target, a local T083 evidence record linking official LEGO instructions, one
substantial nonfigure source assembly containing at least 95% of that set's
unresolved nonfigure Parts, only one/two-Part detached leftovers, and a total
source count within 15% of the pinned official inventory. These conditions
are applied only to the three evidence-pinned T083 targets; a future set cannot
be silently classified by size alone. For example 4950 fails the inventory-ratio
check. The leftover small assemblies remain unresolved. Official instruction
pages: [7312](https://www.lego.com/en-us/service/building-instructions/7312),
[7313](https://www.lego.com/en-us/service/building-instructions/7313),
[7314](https://www.lego.com/en-us/service/building-instructions/7314).
The 7313 geometry remains blocked; this semantic classification does not
invent its flexible geometry.

Packed MPD recovery was checked for 7313 and 7699. Their raw converter MPDs
and provenance exist, but 7313 still contains unsupported 8.5L `64230`
flex source Parts `part:0` and `part:14`, while 7699 has an unsupported
`32199` flexible axle `part:618` plus six
`2573b` placements whose corrected orientation has not been established.
The existing materializer's family rules cannot produce complete verified
geometry for those inputs. Packing a placeholder or dropping them would
mislabel a partial model as complete, so **neither full packed MPD was
created**. The blockers and source files are retained; 4990 was untouched.

Part cases are deferred when they have no placement in a currently evidenced
target assembly, concern only a print choice for this semantic pass, use the
same selected LDraw file as the modern-mold candidate, or have an official
numeric ID with a remaining quantity/scope discrepancy. Deferred is not PASS:
prints, physical mold suffixes, and quantity anomalies still require their
respective later checks before production authorization. The queue recalculates
target relevance from saved human assembly overrides on the next reduction
run. Reusable part groups share category, source design ID, selected LDraw
geometry, and candidate IDs. A source-artifact decision is restricted to one
set; a composite decision requires an existing evidenced proxy cluster and
cannot be propagated blindly across signatures.
Cases without inventory-backed candidate geometry or with multiple unresolved
source geometries (`ls01` flex) are **technical evidence blockers**, not human
questions. They stay visible in the deferred tab and must be researched before
production, rather than asking the user to guess from one LDraw rendering.

## Current counts and verification

| Queue | Count |
|---|---:|
| Evidenced primary assembly candidates | 3 |
| Open substantial assembly decisions | 52 across 15 set groups |
| Actionable part/proxy cases | 8 in 5 reusable groups |
| Grouped human decisions still blocking this stage | 20 (15 set groups + 5 part groups) |
| Deferred assembly cases | 86 |
| Deferred part cases | 407 |
| Deferred nonblocking or contingent cases | 403 |
| Deferred technical evidence blockers | 90 |
| Total deferred cases retained in machine data | 493 |

`queue-reduction.json` contains every decision, reason, input SHA-256, and
deferred status. `--rebuild` applies the three evidenced assembly candidates
only to separate candidate manifests: 7312 includes 91, 7313 includes 199,
7314 includes 198 source Parts. The other 31 manifests are unchanged; all 34
retain exact source coverage and `production_authorized: false`. The browser
loaded the reduced assembly and part tabs with T083 target and existing LDraw
previews. The 20 grouped human choices are suitable for a focused review
session, but the 90 technical evidence blockers still prevent production
authorization even after those choices are saved.
