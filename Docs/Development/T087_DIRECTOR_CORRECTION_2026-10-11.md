# T087 correction — director feedback 2026-10-11

Latest diagnostic presentation: `52ddc85ab43c65f6ff9d3981ee23db95c330c2abfac0e4a178f00e665144e881`; recorded MVID `ed81e7c1-0f98-4fb3-84d3-5d8d2c913e3e`; binding SHA `44e01b1d9ba25937d67f187f6013d53bee99db68b3879100741df99e9053ef9f`.

11 PROBLEM receipts / 9 units, 2026-10-11 15:35:30–15:40:48 UTC (18:35–18:40 Kyiv). PROBLEM worked with acceptance disabled. Original journal bytes and every timestamp are preserved in `Artifacts/T087-Correction-2026-10-11/director-review-original.jsonl`. V1 records from 2026-10-07 remain historical; their ACCEPT is not reused.

## Exact latest words (all records retained in feedback JSON)

- 1277:unit.rock_raiders.drill_craft (2026-10-11T15:36:13.9711990Z): «механіку не видно»
- 4940:unit.rock_raiders.granite_grinder (2026-10-11T15:37:22.0341250Z): «неправильний рух ногами»
- 5617:unit.aliens.alien_jet (2026-10-11T15:38:04.6015830Z): «імпульс повинен бути в передніх зелених конусах, то зброя, а не лампи»
- 7302:unit.martians.worker_robot (2026-10-11T15:38:37.0847150Z): «ноги статичні»
- 7303:unit.martians.jet_scooter (2026-10-11T15:38:50.4149780Z): «імпульсу нема»
- 7311:unit.martians.red_planet_cruiser (2026-10-11T15:39:25.0419480Z): «кроки-стрибки повинні бути вищими і довшими, імпульс відсутній»
- 7691:unit.aliens.alien_mothership (2026-10-11T15:39:44.3086800Z): «сепаруй лампи від механіки»
- 7694:unit.astronauts.t3_trike (2026-10-11T15:40:24.5511540Z): «сепаруй лампи від зброї. Зверху зброя, на підборідді — лампи»
- 7695:unit.astronauts.mission_fighter (2026-10-11T15:40:48.5135840Z): «ламп нема, тільки зброя тут»

1195 / 4920 / 7300 / 7301 have no saved comment for this diagnostic version. No comments are invented for them.

## Shared causes and bounded corrections

- Lamps and weapon emitters shared a forced comparison switch. Lamp ON masked shot changes; OFF suppressed firing. Explicit lamp/weapon roles now separate both materials and local lights. Physical emitters respond to existing T065 recoil in every lamp mode. 7694 upper cones and7695 cone are weapons per director; chin lamps only for7694; no7695 lamps. 7691 control lamps remain separate from existing weapon tips.
-1277: active feed was only2°, chain modulation12%; combined movement button failed to explain that tools need explicit operation preview. Real saw feed is6.5°, stronger edge-chain contrast, dedicated tool control and settled-tool captures. No elongated-bar spin or pod animation.
-4940: source2460 parts are fixed Tile2x2withPin, not sagittal links. Six actual32065 cross-beams were left static. Source beam holes and foot pins are vertical (+Y), with endpoints ±.96 across X. Now six beams rotate about source +Y holes; tiles stay rigid on each complete ski; beam endpoint/pin contacts remain exact at all LODs. Alternating support/slide follows legal travel; no generic body bob or humanoid gait. The prior X-rotation endpoint test encoded a fictional linkage and is replaced by independent physical-axis/installed-pin assertions; stance tolerance is retained.
-7311: old1.25 travel-cycle /.30 lift was too short/low. Profile now3.2 travel-cycle /.95 lift, existing single X-axis support articulation, planted interval then glide, and body reaction to existing recoil. Arm-tip function remains unresolved in T083 and is not silently assigned a weapon role.
-Review: no durable draft/reload or visible save receipt. Append-only exact-build journal now saves drafts after typing/navigation/exit, flushes and verifies read-back, restores only matching build+binding version, and confirms save. PROBLEM remains available in7302 diagnostics; ACCEPT is per ready candidate. Automation tests only private temporary journals, never director receipts.

##7302 — ARCHITECTURE REVIEW REQUIRED

The same accepted source30554a/clh3 hip axes are longitudinal ±Z; each link can sweep only the transverse X/Y plane. A planted fore/aft walk cannot be supported by these locking hinges. No new evidence supports a third fore/aft gait. Existing failed attempts and source evidence remain intact.7302 is excluded from acceptance carousel. A separate static diagnostic within the same review shows the source model and allows comments. Two unimplemented, geometry-compatible motion concepts require director selection: (A) lateral support transfer with deliberate forward ski-slide; (B) paired short hops from transverse articulation. These are motion-design choices, not proven/accepted gaits or simulation changes. No option is applied.

## Gates

BLOCKING_NOW: actual binding/contact/light/forward/render/protected checks for the12 ready models. BLOCKING_NOW only for7302: approved compatible motion design. BLOCKING_LATER: director acceptance of each exact correction version. Diagnostic references are not acceptance candidates.

Allowed edits: finite T087 source/profile/bindings/checks/review, dedicated correction validation/test launcher script, review catalog, this handoff and PROJECT_STATE. No SimCore/T083/canon/GLB/LXF/reconciliation edits.

Independent7302 source-pin composition also recovers actual hips ±.800000 /Y.804548 and ankles ±1.252548 /Y.352000 (Z.763936), true link length.640000. The30383 ankle primitive confirms the same longitudinal Z axis; installed lower pin error is below0.000001. Earlier rig pivots used approximate bounds-derived locations as well as an unsupported fore/aft axis. `Artifacts/T087-Correction-2026-10-11/7302-actual-dof.json` records the exact source composition. No motion is added by this evidence.

The review camera previously followed current body height, masking vertical motion; it now follows only legal travel and uses a fixed vertical datum. Final framing keeps the large7691 visible without changing24/44/72 magnification; controls/comments occupy the left region. Earlier cropped images remain in the correction framing-diagnostic directory.

Independent7311 pin audit found a second old rig error: correct X axis but approximate Y1.818 pivot, above the actual upper hinge. Source30387/clh1 composition yields local(50,10,0), a coaxial pair centred at(-.0002575,1.4102384,.2865089). The right moving pin has an accepted-source rest offset of.000002318 from fixed30554a lower pin. The new source assertion initially estimated a.000002 tolerance; measured source precision proves that estimate invalid, so its tolerance is.000003. Existing runtime contact tolerance remains.00002. SupportLeg now rotates at that actual hinge; runtime checks fixed/moving pin contact at every LOD and presentation state. Existing hop/glide design and static geometry are preserved. Exact evidence: `Artifacts/T087-Correction-2026-10-11/7311-actual-hinge.json`.

Final independent pixel comparison exposed stale offscreen captures: minimizing the native window sometimes suppresses GPU draws despite SubViewport.Always. Current transform metadata could accompany old pixels. Those images are retained under `pre-hinge-render` / `stale-minimized-render`; earlier render-result claims are superseded and cannot prove animation quality. Automated capture now forces transform updates, GPU synchronization and a fresh viewport draw before each saved image; this capture-only path leaves normal human review unchanged. Final render evidence must additionally show real pixel changes, weapon peaks/recovery and lamp-mode independence. No runtime-state-only assertion is substituted for renderer validation.

## Review handoff

Correction source version: `818a97a3186cb1240066271f23a8afbcba0313c669fe430279865c732bb2646d`. Exact source SHA map and exported DLL SHA are in `Content/Presentation/t087-batch-review.json`; saved decisions additionally carry actual MVID, binding SHA, accepted GLB SHA, UTC and exact comment. All13 decisions remain PENDING; only12 READY entries are acceptance candidates.4910 is accepted and excluded.7302 has a separate diagnostic button, disabled ACCEPT and working PROBLEM.

One Ukrainian launcher: `Builds/macOS/Review T087 Accepted Batch.command`. I=idle; M=start/moving; S=stop/settle; T=turn; A=idle→moving→stop; Space=tool or existing shot; L=physical lamps only; Z/X/C=24/44/72; Q/E=rotate. Comments autosave as DRAFT; PROBLEM records the explicit decision, even when ACCEPT is disabled. No launcher is opened automatically.7302 options are illustrated in `Artifacts/T087-Correction-2026-10-11/7302-motion-options.html`: A=lateral support transfer plus explicit forward glide; B=paired short hops. Neither is implemented or accepted.

Executed bounded checks: macOS Godot4.7.1 .NET build/import/export and normal smoke paths; source/export T087 at24/44/72 for12/12; separate7302 actual3LOD quarantine PASS and expected readiness exit2; temporary-journal append/draft/read-back/version tests; accepted4910 source/export pilot24/44/72. Relevant existing regressions:317 NUnit,345 T084,37 LEGO, all PASS. Strict original13-model readiness is still blocked by7302, not reported PASS. Fresh final Metal render records and RGB pixel comparisons are under `render-validated` / `render-result.json` / `validate_render.py`; stale intermediate captures remain diagnostic evidence. Frame pairs before movement independently verify idle life.

Protection compares task-start hashes plus the4627-file historical seal: all14 accepted GLBs,41 source LXF,accepted4910 presentation,SimCore,T083,canon,bounds/selection/footprints,reconciliation57 answers/18 comments/126 library hashes,7648,19 blocked manifests and previous review history remain unchanged. No geometry rebuild, commit, merge, stash, reset or clean.

Final renderer gate executed PASS:12 models ×3 LOD bands,612 screenshots,576 synchronized actual-geometry/state records,36 independent idle/start/turn pixel comparisons and15 physical weapon-tip pixel checks. Every band exits0 with12/12; emitted weapon tips recover to0 and remain responsive with lamps OFF or ON. Contact sheets for24/44/72 and the separate static7302 diagnostic were visually inspected. The original director journal remains byte-identical; no automated receipt is added to it.
