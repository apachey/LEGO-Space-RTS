# T086 — чотири LEGO-споруди,2026-10-16

Поселенську станцію перероблено після зауваження «платформа з парасолькою».
Додатково побудовано Сонячну установку, Сховище кристалів та Лабораторію
маршрутизації. Власний огляд у справжньому Godot/Metal завершено. Чотири
інженерні кандидати готові до оцінки вигляду; нового директорського ACCEPT немає.

## Відкрити результат

[Єдиний launcher](../../Builds/macOS/Review%20T086%20Instruction%20Infrastructure.command)
одразу показує нову Поселенську станцію. Інші три споруди вибираються у списку
зверху. Миша обертає, колесо змінює масштаб, кнопки24/44/72 показують ігрові
відстані. На станції тест габаритів показує прийнятого Worker7302 зовні/всередині;
список поруч перемикає передній/задній і бічний проходи. Оцінюйте призначення,
композицію й вигляд у GEOMETRY. Усі чотири моделі статичні.

![Ті самі моделі й матеріали; екранний контур вимкнено лише для інженерного огляду](../../Artifacts/T086-Designer-Continuation-2026-10-16/final-native-grid.jpg)

## Visible construction and source fidelity

| Facility | Native parts | Result |
|---|---:|---|
| Settlement Station |452|Four glazed working pods carry a narrow command bridge. Faceted roofs, low equipment vents, receiving shelf, control workfaces and four open Worker approaches replace the giant slab/tall antenna. No housing rule.|
| Solar Array |154|Six flat rectangular panels in two rows, continuous foundations/upper rails,12 actual3937/3938 hinges, controller and service gap. Static12degree tilt; genuine tile cells, no official photovoltaic-print claim.|
| Crystal Vault |143|Complete native58827 girders, open reinforced cage, three protected crystal racks, actual30385 crystals, paired hinge clamps and front-left transfer tray. Decorative crystal count is not gameplay capacity.|
| Routing Laboratory |70|Raised7317 platform with actual30134 stair; large low drum made from eight native48092 quarter bricks and same-origin3403/3404 turntable; three demonstration throats. Research equipment, not a new transport station/network subsystem.|

The director explicitly delegated independent layout/appearance judgement in
[the current authority](../../Content/Presentation/t086-designer-authorization-2026-10-16.json).
First actual renders were rejected internally: blind Station boxes/roof hoops,
empty Vault gantry and tiny Laboratory drum. The final models were inspected in
all four ordinary M7 views, native225 views,24/44/72 bands and actual Worker poses.
The Station now reads as one occupied working compound around its dominant
four-way junction; the three other facilities have distinct functional equipment.

These are modular genuine-part MOCs, **not exact whole official sets**. Each part
retains mould, colour, native dimensions, rigid placement and separate evidence:
exact instructed module / derived technique / custom LEGO-compatible connection.
Editable Blender, assembly.json and LDraw LDR are retained. No primitive facade,
stretched post or invented mould. A physical brick specimen was not assembled;
this does not certify manufacturing tolerances.

- [Official7317 instructions](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4160159.pdf): actual control/deck/collar modules,4476 load paths and Tan/SandPurple vocabulary. The tall Station mast is explicitly replaced with a real short axle/small dish.
- [Official7315 instructions](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4130810.pdf): modular/articulated panel grammar. Spacecraft wings are not called a solar building; the accepted six-rectangle T082/T085 composition governs the field.
- [Official8964-2 instructions](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4562039.pdf),p14–18: real four-girder cage/load path. Storage racks and transfer equipment are explicitly custom constructions, not a copied drilling machine.
- Retained4990 source geometry proves identical origin/basis for3403/3404. Licensed native mould files, authors and dependency hashes are recorded in the catalogue and each LDRAW_ATTRIBUTION.md.

## Exact versions

See [machine-readable version/GLB register](../../Artifacts/T086-Designer-Continuation-2026-10-16/staged-BuildGridFinal.json).
Immutable geometry/source versions are archived under
`Artifacts/T086-Designer-Continuation-2026-10-16/Versions/`.

## Executed verification

All following gates are `BLOCKING_NOW` and PASS:

- `./tools/verify.sh --targeted assets`: static validation, pinned .NET restore, Release solution build, Godot C# Debug build, T081 Blender/GLB contract and Godot imported round trip. Initial sandbox restore stalled without output and was terminated; the same profile passed outside its network restrictions. No new dependency.
- `python3 -m unittest tools/Validation/test_t086_modular_engineering.py tools/Validation/test_t086_designer_continuation.py tools/Validation/test_t086_source_first_import.py tools/Validation/test_t086_functional_quality.py tools/Validation/test_t086_examples_launcher.py` —31 tests PASS.
- `python3 tools/Validation/validate_t086_designer_continuation.py`:31 exact identities/canonical footprints/exits, four deep GLB/LOD/normal/winding/duplicate/degenerate checks, native source closure, unchanged other27 review entries and protected bytes.
- Blender `audit_designer.py -- BuildGridFinal`:0 buried/outside/duplicate/nonrigid parts;0 unclassified deep contacts. Actual accepted7302 triangles pass14 poses on canonical x=-1world front/rear axis and90degree side routes.
- Independent `export.py -- .../RebuildGridFinal ... --designer`: byte-identical GLB, LDR, assembly and project-surface-ink for each of the four models.
- `Builds/macOS/Review T086 Instruction Infrastructure.command --audit`: fresh exact launcher,9 geometries, correct ACCEPT gates, static poses, separate version/aspect comments and unchanged human journal.
- Actual Metal/Forward+ `--capture-designer`:37 images,16 ordinary angles,12 zoom bands,4 native views and5 Worker views. Repeated through the exact launcher after enabling the final engineering candidates.
- Current accepted-protection helper:1276 task-baseline files,14 accepted T084 GLBs,14 T087 presentations/sources and exported DLL,41 LXF,126 mould pins,57 answers/18 comments and2783 historical reconciliation/library files unchanged.

`DIAGNOSTIC`:148 tilted-panel global AABB overlaps are repeated in a native part
frame, where they have ordinary plate/tile clutch depth.12 real hinge pairs have
matching factory pivots/axes. Other native mechanical interfaces have separate
registration evidence; there is no blanket intersection exemption. All819 parts
have a ground-connected AABB contact candidate path; this assists support review
and does not prove every stud clutch or hollow-body tolerance.

Native-clutch correction: two Station ties and nineteen Vault crystal/guard/clamp/tie placements were between native stud rows.625 ordinary upright custom parts now pass a separate lattice check. The earlier internal BuildFinal/ReviewFinal versions are superseded for assembly validity and retained as regression failures; see stud-grid-correction.json. The transfer tray also now fully overlaps the two-stud feed opening.

Actual defects fixed: Station jamb/lintel overlapping courses; Laboratory
bearing heights; base-tie/platform-foot overlap; index marker inside the enlarged
drum. Raw contact evidence remains. Historical R6 regression now reads its frozen
exact R6 manifest: old triangle/rebuild receipts cannot certify a newly authorized
Station. New regressions bind the current live geometry. Criteria are preserved.

## Limits, preservation and handoff

`BLOCKING_LATER`: director appearance acceptance, applicable animation/state
coverage, remaining facilities and normal-game integration. External23221 Tube
completion remains `BLOCKING_NOW`: native bore≈.96world cannot carry accepted7302
width4.105. No shrinking, stretching or fake transit. Laboratory throats do not
claim passenger/cargo transit.

Accepted M7 outline is unchanged. It saturates dense CAD edges at low angles;
native engineering views disable only that composite, using identical geometry
and materials. No defects are hidden through interpolation, VFX or animation.

Exact accepted Eagle/Bay and every older geometry/receipt remain protected.
The previous Station PROBLEM stays bound to its old version. Pump/Tube appearance
comments do not clear their technical blockers. No human journal is synthesized.
Current review:31 identities,9 geometries,6 complete engineering candidates plus
accepted Eagle,12 SOURCE BLOCKED,12 not reconstructed.2 geometry approvals total;
24 facilities remain unfinished. Full T086/T087/M8.5 is open.

Files changed, grouped: native recipes/contact diagnostics/staging; exporter
option; shared review manifest/gates/capture; same launcher; source assessments,
PROJECT_STATE, issue status/technical decisions; regressions and this handoff.
Current candidate GLBs do not replace production ArtSource/game assets.

Build: no new exported .app; the existing single review launcher uses installed
Godot4.7.1 .NET and was tested from a fresh start. Full/integration/milestone suite
was not run for this isolated presentation batch; targeted assets was executed.
Canon impact **NONE**; SimCore, gameplay, balance, camera and dependencies unchanged.

Branch/worktree: `codex/m85-t084-hover-scout`, existing checkout, HEAD7bfc8fb.
Older uncommitted work is preserved. Remote main was read-verified as a6187e8,
matching local origin/main. No new chat/worktree, commit, PR, merge, stash, reset
or clean. The user performs final integration.

Evidence directory: `Artifacts/T086-Designer-Continuation-2026-10-16/` contains
Before snapshots, immutable Versions, BuildGridFinal/RebuildGridFinal, engineering-qa,
visual-self-review, validation-final, current-protected-validation,
deterministic-final, support-path-diagnostic, renderer captures and logs.
