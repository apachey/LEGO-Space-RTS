# T084 — final three-model correction

Exactly4940/7303/7695. Director third-review receipts accept5617/7302/7311/7691 in addition to1195/1277/4920/7300/7301. Those nine and4910 are read-only visual baselines.7648 stays isolated; blocked20/source/reconciliation/gameplay are unchanged. Corrected hashes require director acceptance.

## Physical registration evidence

###4940

The second-review cage pivot was correct, but its mating30299 used the wrong attachment plane. The30299 exterior bottom is y32; its inside stud plane is y24. The prior origin(-60,-204,-20) placed its floor eightLDU below the operator/console and rear ledger; aligning a cage to that incorrect shell could not restore the whole construction.

Official4940 p15 step9 establishes the parent chassis. Native30299 underside(0,32,-30) seats on3700 top(0,0,0), yielding approximately(-60,-196,-20). Two independent witnesses agree: rear underside(0,24,80) seats on3032 top;3008 bottom seats on30299 rear top(0,0,30). The unchanged console bottom now seats on inside y24. No driver/control compensation.

Both76385/30345/clh1 actual pin axes(10,-14,0) match30298/clh4 local bearings(±30,2,20). Closed30298 underside(0,64,-150) now matches30299 front rim(0,-24,-120), rather than an exterior-bottom guess. Cage rotation remains physically derived from both axes and the rim; no camera correction.

Side grilles/round lamps inherit30299 stud sockets(±90,-16,z10/30/-10), matching native tile undersides y8. Rear grilles56/57 previously floated8LDU above3747a; p20 step18 installs them directly on its y0 stud plane. Their undersides now meet that plane. Independent3710/3023 beam-mounted cones/logo retain their proper physical frames (p20/22 steps19/21).

Four4070-mounted round lamps no longer use the source .2965LDU displacement: each6141 underside meets4070's exact side mounting plane(0,10,-6). Drill72040 mouth y160 now seats on6249's2LDU pin collar, centre y=-154, with18LDU pin insertion. P22 step21 confirms this mount. Full canonical geometry is retained.

###7303

Official foldout step7 installs an upright Martian on the first free stud row behind30236. Source figure was detached; the previous production placement put foot sockets between platform rows and leaned the torso to compensate for a bad control parent chain.30530 foot sockets are(±10,0,0).3034 local row x=-50 gives world x10/30,z50,y=-8. Hip clip y=-40 and30529c01 neck/torso offsets give one upright upper factory frame; the face-print pipeline and texture bytes are unchanged.

Step6's control has an explicit independent mount:30236 bar(0,10,-20) ->6019/clip3 bore(0,2,-20);6019 stud0 ->2516 underside socket0 with reversed mould Y/Z facing;2516 inverted stud(0,16,-10) ->3070 underside8. The previous quarter-turn/tool offset did not align that socket. Physical rotation about the existing bar yields63.232°; the second mathematical reach solution is outside the installed quadrant shown in step6. Arms meet the canonical2516 shaft using30377's measured clip centre; shoulder/hand distances are exact. Fixed scooter chassis is byte-identical. Only the supporting control subassembly is re-registered because its attachment was demonstrably wrong.

###7695

Only43720/43721 rear z40 printed faces change. UV horizontal coordinate becomes1-U; V, physical mesh, normals, material/texture bytes, operator pose and all fin/tail/other decoration UVs are unchanged. No LEGO geometry is mirrored.

## Scope, protection and verification

`tools/t084_production_batch/review3.py` is a finite production-only registration command; `sticker_ink_review3.py` changes only those two sticker UVs. Each affected child records its canonical parent, physical connection points, parent world row, local frame and resulting world row in `Artifacts/T084-Production-Batch/review3/*/correction-proof.json`. Physical DAT/PDF sources and implementation bytes are hashed in production inputs. Frozen records are untouched.

410 pre-task accepted/7648 files are sealed in `review3/accepted-and-7648-protection.json`; earlier receipt snapshots stay intact. Existing parity/inverse-transpose/normals exporter remains unchanged. Only three assets may rebuild or stage; nine locked models are read-only import regressions. The existing launcher exposes **Повторна перевірка: 3 моделі**; accepted9/4910/7648 never enter its carousel.

Internal4940 front/rear/left/right/top/cockpit/chin renders and7303 installation angles are diagnostic only. Production geometry QA, independent deterministic rebuild, real Godot import, normals/mirror/bounds,279 T084 tests and37 LEGO tests pass. Final package/protection results are recorded separately in `Artifacts/T084-Production-Batch/review3/final-verification.json`; technical PASS does not create ACCEPT.

Rebuild only when this targeted registration changes: run `review3.py`, then `build.py --build-only --sets 4940,7303,7695`, scoped geometry QA, `build.py --review-only --import-candidates`, real Godot import/smoke, `finalize.py --godot-log <log>`, and macOS build/package smoke. Broad restaging/accepted builds are rejected.
