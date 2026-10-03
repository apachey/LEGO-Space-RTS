# T084 human review workbench (unmerged diagnostic work)

This local workbench consumes the existing 41-source reconciliation, enrichment,
inventory snapshot, packed MPDs, T083 references, and diagnostic captures. It does
not change source LXF, T083, game assets, geometry, or production authorization.
Its newer priority layer is documented in
[T084 queue reduction](T084_HUMAN_REVIEW_QUEUE_REDUCTION.md); the counts below
describe the original unfiltered workbench baseline.
The director rejected that interface. The current Ukrainian one-question UI
and verification are documented in [UX revision](T084_HUMAN_REVIEW_WORKBENCH_UX.md);
human UX acceptance remains pending. The subsequent [input-integrity fixes](T084_HUMAN_REVIEW_INPUT_FIXES.md) add independent comment saving and flag three earlier left/right answers for clarification.

## Run

From the repository root:

```sh
python3 tools/t084_review_workbench.py
python3 tools/t084_reduce_review_queue.py
node Artifacts/T084-Reconciliation/workbench/server.mjs
```

Open `http://127.0.0.1:8784/` locally. The server binds to loopback only.
Review decisions are saved atomically in
`Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json`; rebuilding
the queue does not overwrite them. To apply those decisions to **candidate**
manifests only:

```sh
python3 tools/t084_reduce_review_queue.py
python3 tools/t084_review_workbench.py --rebuild
```

The output is `reviewed-production-manifest-candidates.json`, always marked
`NOT_AUTHORIZED`. Comments are optional; a button-generated explanation supplies
the existing evidence-note field when no comment is entered. No UI choice
approves an asset for production. Comment edits also save without a new choice;
unanswered comments do not create decisions. Refresh old browser tabs after
installing the updated write protocol.

## Evidence and remaining review

- The previous pass left 446 grouped research cases. The pinned inventory
  supports the logical numeric ID in 126 of them, but their quantity/scope
  discrepancy remains. **Zero new cases are fully closed** by this pass: an
  inventory entry alone does not prove an LXF placement's mold, print, pose,
  substitute status, or production membership.
- The workbench shows 415 deduplicated part/proxy decisions affecting current
  T083 source-derived targets, after removing 32 placements previously marked
  `PASS_LOGICAL_IDENTITY`. Another 154 grouped cases have no current T083
  source-derived target and remain in research data, outside the immediate UI.
- It shows 141 unresolved semantic assemblies across 19 sets. Seventeen sets
  have source-ref-exact packed-MPD isolation, so a reviewer can compare the
  complete capture, one assembly alone, and its accepted T083 target. Sets
  7313 and 7699 lack complete packed MPDs; their assembly choices remain open
  with that missing visual evidence explicitly shown.
- The part comparison displays the **Lxf2ldr-selected LDraw file**, not a
  verified original LXF mesh. When source and candidate resolve to the same
  LDraw file, the UI flags the lack of independent shape evidence. Inventory
  counts, candidate IDs, source set, and instruction/inventory links are retained
  in collapsed technical details. This view must not be treated as mold proof.
- Existing factory composite conclusions remain in the enrichment data and
  are omitted from the open decision list. New ambiguous proxy identities
  stay open; no visual similarity was turned into an automatic replacement.

`research-outcomes.json` records each of the 446 cases and the limited new
inventory evidence. `isolation-map.json` pins every displayed assembly to the
SHA-256 of its packed MPD and exact source-Part provenance. If a packed MPD
changes, the server refuses to display its stale isolation until the workbench
data is rebuilt. The UI uses the already installed Three.js/LDrawLoader and
does not generate GLB or production models.

## Verification

`python3 tools/t084_review_workbench.py` and `--rebuild` completed; the latter
reported 34 candidate manifests, zero persisted decisions, and authorization
false. The browser loaded an isolated 7644 assembly with 642 source Parts and
displayed its T083 target. Source and candidate LDraw previews loaded on the
part tab. Temporary assembly/part save calls were restored to an empty
override file after verifying persistence and candidate rebuild behavior.

Human judgement is still needed for the displayed decisions. The workbench
reduces repeated research and provides reversible choices; it does not claim
that the remaining evidence is sufficient for automatic production manifests.
