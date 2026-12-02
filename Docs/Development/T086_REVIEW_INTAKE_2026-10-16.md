# T086 — director review intake,2026-10-16

Five exact model versions have seven human GEOMETRY rows in the original shared
journal. Every assetVersion, GLB SHA256 and reviewVersion matches the current
review package. The raw journal is preserved byte-for-byte; no decision was
rewritten or generated on behalf of the director.

| Object | Human result | Current consequence |
|---|---|---|
| Vehicle Service Bay | Two ACCEPT rows; trailing empty COMMENT | Exact geometry `ed5e85e3…` /GLB `a50d6e65…` accepted. Duplicate rows retained; trailing COMMENT does not revoke ACCEPT. Animation and normal-game integration remain unapproved. |
| Rock Raiders HQ | PROBLEM: “а чи точно зроблено по набору?” | Remains unaccepted. Source answer below; no geometry change authorized or made by this intake. |
| Settlement Station | PROBLEM: “покращити дизайн” | Remains unaccepted. Record the requested improvement, then obtain a visual direction/reference before choosing a redesign. |
| Pressure Generator | COMMENT: “приймаю” | Explicit appearance approval recorded as a comment-derived visual decision. Factory bellows/inlet registration remains SOURCE BLOCKED. |
| Aero Tube Link | COMMENT: “приймаю” | Explicit appearance approval recorded. Native23221 passenger-fit failure remains SOURCE BLOCKED; no scale or Tube-rule change inferred. |

The two COMMENT approvals are genuine director statements, not formal ACCEPT
button receipts. Their exact type/text is retained. They do not certify the
missing physical/function evidence or authorize technical criteria to be waived.
No ANIMATION rows were submitted.

## HQ source answer

The current334-part HQ is an **adaptation based on4990**, rather than an exact
reconstruction of the complete official set:

- 257 parts preserve exact instructed tower/crane/gantry module placements;
- 1 source detail has an explicitly recorded derived relocation;
- 76 genuine parts form custom foundations, receiver, Crew work area and access.

The per-part `constructionEvidence` distinguishes all three classes. Counts and
the exact assembly SHA were rechecked. [Construction and official source pages](T086_MODULAR_ENGINEERING_HANDOFF_2026-10-15.md)
retain the proof; the original set instructions, source donor geometry and new
connecting structures are not presented as the same thing.

## Intake scope and evidence

[Version-bound review register](../../Content/Presentation/t086-director-review-2026-10-16.json)
stores all seven source receipts, hashes, duplicate lineage and scope per object.
The original journal stays at
`Artifacts/T086-Source-First-Wave-2026-10-14/director-review.jsonl`;
its exact snapshot is
`Artifacts/T086-Review-Intake-2026-10-16/director-review-original.jsonl`.
Prior current-state/source assessments are preserved under that intake's `Before/`
and [the archived PROJECT_STATE](Archive/PROJECT_STATE_2026-10-16_pre_review_intake.md).

Allowed work: review register, source assessment metadata, current state, this
handoff and an issue-status append. No model, recipe, renderer, review manifest,
functional gate, animation, canon, gameplay or dependency is modified.
The launcher already reads the original journal, so its GEOMETRY decisions remain
visible without changing the reviewed package or invalidating reviewVersion.

`BLOCKING_NOW` for a visual revision: settle the HQ source question and get the
director's desired Settlement appearance. `AGENTS.md` reserves design direction
to the director: “Implement approved design; do not independently redesign the game.”
The intake does not choose a new silhouette, reference set or layout.

`BLOCKING_LATER`: remaining appearance/function acceptance, applicable animation
and normal-game integration. `BLOCKING_NOW` for the two diagnostic models:
their existing pump-registration and passenger-clearance gates remain unchanged.

Verification PASS: `./tools/verify.sh --targeted workflow` (all3 stages), the
existing24 review/construction regressions, exact receipt/package/source-count
validation and read-only protected-file checks. Results live in the intake
artifact directory. Initial regressions had6 input failures because the pinned
`/private/tmp` LDraw tree had been cleared; no code or model regression was found.
Restored the same local archive SHA `d2a69586…` to its original temporary path,
with126/126 protected hashes matching and no differing file overwritten. The
unchanged24 tests then PASS. No download or new dependency installation.
No Blender/Godot visible launch, geometry export, full/integration suite or new
macOS build is needed for this documentation/receipt task; none is claimed.

Branch: `codex/m85-t084-hover-scout`, existing checkout. Earlier uncommitted work
is preserved; no new thread/worktree, commit, merge, stash, reset or clean.
Read-only remote main check matches `a6187e88632407a882f114e9ebb1e62f4cc83a19`;
the sandbox DNS failure was resolved by a read-only network check outside it.
Canon impact: NONE. This records human review, not milestone completion.
