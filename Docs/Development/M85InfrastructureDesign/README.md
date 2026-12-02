# T085 — infrastructure design packages

31 canonical packages, following the existing T082 packet/contract/source and T083 registry/spec/review conventions. This folder owns only T085 proposals, not a replacement canon or source system.

Single Ukrainian workbench: `Builds/macOS/Review T085 Infrastructure.command`. It validates the complete batch before serving it. Read-only static page: [review](review.html). Full specs in `Specs/`, exact identities/evidence and proposals in [registry](registry.json), explanatory boards in `Boards/`.

No design accepted automatically; no production models or geometry authorization. Decisions/comments append to the versioned local journal under `Artifacts/T085-Design-Batch-2026-10-12/`. Browser persistence is confirmed by the server before navigation; journal can be exported from the review. Rebuilt packages never overwrite receipts.

Reference pictures keep their exact T082 roles/hashes. Technical diagrams are visibly NON-AUTHORITATIVE FOR APPEARANCE. ACCEPT covers the written design and reference interpretation, not unverified topology or finished motion. The later production gate still needs separate authorization and actual model/gameplay-camera acceptance.

Rebuild proposal documents: `python3 -B tools/generate-m85-t085-design-review.py`; validate generated-byte consistency without mutation: same with `--check`. Author only this proposal-owned package set. No T082, T083, source, runtime or accepted asset writer is invoked.
