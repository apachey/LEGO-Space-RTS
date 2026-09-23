# T083 — unit visual design packages

**Started:** 2026-09-23, from director-accepted T082 reference foundation at
`633542a` (`codex/m85-t082`). Work branch: `codex/m85-t083`; not merged.

**Current delivery:** Batch 01, eight Rock Raiders design proposals. None has
T083 director acceptance yet. The other 27 packages are queued, not authored;
this is not completion of the 35-unit task. T084 has not started.

Open [the visual review](Batch01RockRaiders/review.html), then the linked
individual source/construction/state/material sheets. The HTML is a local,
self-contained review layout with relative image links; it does not upload
anything or change acceptance status. Serve the repository root when opening
it in a browser that restricts local files.

## Batch sequence

| Batch | Scope | Count | Current status |
|---|---|---:|---|
| 01 | Rock Raiders: people, small equipment, heavy machines and transport | 8 | Authored proposals; director review pending |
| 02 | Astronauts: Field and Mission lineage, shared unit families | 13 | Queued; no design approval inferred |
| 03 | Aliens: source-grounded biomechanical craft and worker adaptation | 6 | Queued; preserve Alien Jet and Mothership exact director references |
| 04 | Martians: pneumatic mechanisms, walkers and open vehicles | 8 | Queued; 1195/3750 remain explicit evidence gaps |

`registry.json` lists all 35 exact T082 unit identities and prevents the eight
proposals from being confused with 35 finished or accepted designs. Faction
batches are reviewable together; there is no per-unit request for permission to
continue routine authoring.

## Authority and limits

- T082 is accepted research, not production geometry or 66 final designs.
  Its old historical HOLD language is not the current task status.
- Completed official sets define source shape and toy-scale construction.
  Archival hosting of 1277 and 4930 is labelled separately from LEGO-hosted PDFs.
- Accepted T082 correction/comparative pictures remain exact references,
  with their old bytes and statuses untouched. They are not promoted to T083
  approvals; generated surface detail is not source evidence.
- New T083 proposals explicitly select presentation treatments, including
  identity tiles, omitted unknown printing, conservative mechanism motion,
  contact effects and state silhouettes. Proposed choices await design review.
- New images are restricted to three real appearance gaps in this batch:
  Loader Dozer's Cutter Package, Rapid Rider with four Crew, and Tunnel
  Transport carrying Chrome Crusher. Prompts and original/selected revisions
  are retained in `ArtSource/M85/T083/`; an illustration does not prove fit.
- No new gameplay follows from a LEGO source module. No command, unit count,
  transport rule, weapon, research cost, timing, footprint or runtime binding
  changes here.
- T083 source/raster inspection does not require a model or gameplay camera.
  Source gaps that do not change the chosen exterior remain labelled; actual
  mechanical fit, camera and LOD review are T084/T087 obligations.

## Review gates

- **BLOCKING_NOW:** director acceptance of each T083 design before that asset
  can proceed to T084. This does not prohibit independent design authoring of
  the remaining roster.
- **BLOCKING_LATER:** model dimensions, hidden joints, load clearances, all
  required LODs and gameplay-camera readability in T084; final animation in
  T087. No such test is represented as already passed.
- **DIAGNOSTIC:** adjacent-unit confusion checks and reference comparisons.
  The accepted T082 three-scale diagnostic is not repeated.

The first batch's new substantive choices are the compact single-disc Cutter,
open 2×2 Crew passenger well and lower heavy-cargo suspension. The other five
proposals deliberately preserve the completed source designs. Acceptance can
be recorded by stable ID or by this complete batch, with corrections named in
ordinary visual terms.

## Reproduction and verification

Authoritative inputs for this review artifact:

- `Batch01RockRaiders/design_proposals.json`: asset-specific authored choices;
- `Batch01RockRaiders/References/source_manifest.json`: full, unmodified
  source-page rasters and exact archival photo, URLs, dates and SHA-256 hashes;
- `Batch01RockRaiders/appearance_manifest.json`: exact image roles, selected
  concept revisions, limitations and generation provenance;
- existing T082 roster/contracts/packets, consumed read-only.

Run `python3 tools/generate-m85-t083-design-review.py` to regenerate the
review documents; `--check` verifies exact regeneration, the 35/8 roster
boundary, source membership, image hashes and unapproved status. It uses only
the Python standard library and does not call image generation or networking.
The layout may frame a completed model region from a full source page; the
whole original raster remains one click away. A viewport crop is not new art.

## First-batch source refinements

These are local T083 refinements of research suggestions, not a rerun of T082:

- Drill Craft 1277 has elongated saw bars; the old `saw discs` wording must
  not make the entire bar rotate as a wheel. The proposed tooth-chain motion
  retains the accepted long twin-saw outline. Existing socket names remain
  planning references; no runtime binding is modified here.
- Rapid Rider 4920 has an open raised cargo tub, not a raised canopy. Its
  external cylinder housings do not rotate as complete solid objects.
- Crew uses the five distinct 4930 figures; a generic compulsory helmet and
  backpack cannot override their accepted source-specific appearance.
- Chrome Crusher retains the source's asymmetry. The pictured upper work
  beam does not add a second ranged weapon to the contact-drill gameplay.

These refinements are explicit in each proposed sheet. The accepted T082
research corpus and source ledgers are preserved unchanged.
