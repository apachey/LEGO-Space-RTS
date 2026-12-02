# T075 — рішення за порівнянням baseline / A / B

**Не інтегрувати жоден експеримент.** A краще відповідає спільній точці та
проходить representative24, але додає коливання й не виправляє робітників.
B зменшує деякі розвороти ціною блокувань, втрати доставки та порушення прохідності.
Дослідження зупинено після двох дозволених архітектур. Рух не прийнятий.

## Межа, джерела та реалізація

Директор дозволив ізольоване дослідження після
[попереднього review](T075_MOVEMENT_ARCHITECTURE_REVIEW_2026-11-04.md).
До редагування зафіксовано1369 existing sources; дозволено новий
`tools/MovementLab`, цей звіт, PROJECT_STATE і технічний запис.
Гілка `codex/m85-t084-hover-scout`, база `7bfc8fb`; accepted upstream перевірено
через GitHub API: `4858c324011d6018a2d0eb537a50bb1552b43f11`.
Lab лінкує незмінені SimCore sources та генерує власний overlay SimulationSystems.
Жоден normal project його не використовує; normal navigation не редагували.

| Прочитаний implementation | Практична придатність |
|---|---|
| [RVO2 Agent.cc, pinned6b4eb00](https://github.com/snape/RVO2/blob/6b4eb00a93a9f3abf723235ff006d6aad3e2f212/src/Agent.cc), Apache-2.0 | ORCA обмежує швидкості; не визначає групове прибуття, global route або завершення Gather/Attack. Геометрію адаптовано в B до Fix32; ліцензія й атрибуція включені. Native float та гарантії RVO2 не перенесені автоматично. |
| [DetourObstacleAvoidance.cpp, pinned9f4ce64](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourCrowd/Source/DetourObstacleAvoidance.cpp), zlib | Вивчено preferred/current velocity, сторону обходу та time-to-impact penalties. Повний Crowd додає native float/navmesh/state; його не підключали. |

[Попередній source review](T075_POINT_MOVEMENT_2026-11-04.md) зберігає також
Godot, OpenRA та0 A.D., ліцензії й maintenance evidence. GPL-код не копіювався;
залежностей не встановлено.

**A:** ordinary Move передає всім одну точку; немає row slots/staging.
Anchor зберігає намір, Target — локальну фізичну ціль. Близький законний Crew
залишається на місці. Поточні відомі нерухомі сусіди, справжні радіуси,
terrain clearance та swept straight path обмежують локальних кандидатів.
Пріоритет — близькість до точки, потім довжина переходу; ще придатна ціль
зберігається. HPA/A*, persistent corridors, specialized orders і separation чинні.

**B:** та сама arrival policy плюс Q16.16 ORCA-подібні півплощини, горизонт1с,
20Гц, до24 сусідів зі stable distance/ID ordering. Heavy має пріоритет;
рухомий бере відповідальність перед нерухомим; симетричні зустрічі мають малий
детермінований правий ухил. Враховано canonical speed/acceleration, executable
step, радіуси, terrain/corridor. Обмежено перевіряються preferred/zero,
проєкції, перетини й24 fallback-напрями; infeasible sets реєструються.
Чинний final collision safety працює після вибору. Це не гарантує сумісність
усіх velocity/braking constraints із фактичним виконанням.

Нового manager/scheduler, прихованого per-agent state чи serialized fields немає.
Arrival бачить friendly/visible occupancy; приховані вороги не використовуються
для вибору цілей. Безпосередній фізичний контакт залишається реальним.
`shared-intent-proof.json` записує однакові Target/Anchor після CommandExecution,
до arrival. Це доказ спільного наміру, не доказ якості прибуття.

## Однакові прогони та виміри

**51 прогін:17 сценаріїв ×3**, однакові snapshot/command SHA в кожному порівнянні.
Алгоритми не підлаштовувалися після першої таблиці. Первісний `single` мав
нерухомих сусідів на шляху; його збережено й додано справді вільний `single-open`.
Початкову1000-tick атаку збережено та додано4000-tick перевірку знищення HQ.

Дистанція/шлях — build cells. `d` = середня/max дистанція від останньої точки,
`L` = сумарний шлях, `R` = розвороти понад90° між ненульовими кроками у тій самій
worker task. Індивідуальні результати, practical direct lower bounds,
restarts/stalls/clearance: [CSV](../../Artifacts/T075-MovementLab-2026-11-05/comparison.csv)
і [всі raw traces/метрики](../../Artifacts/T075-MovementLab-2026-11-05/Comparison/).

| Сценарій | Baseline | A | B |
|---|---|---|---|
| Один Crew, вільний шлях; lower bound8,062 | d0,365; L7,696 | d0,014; L8,047 | d0,018; L8,044 |
| Шість Crew | d1,162/1,792; L34,73; R0 | d0,923/1,639; L40,43; R46 | d0,678/1,135; L37,39; R5 |
| Повторний retarget | L57,50; R9; завершені | L73,67; R116; завершені | L141,53; R76;2 незавершені |
| Crew уже поруч: його шлях | 0,010 | 0 | 0; інший Crew зависає |
| Зайнята точка: шлях прибульця | 7,43 | 5,84 | 5,73 |
| Дві групи навхрест | L52,60; R0 | L64,65; R10 | L58,77; R4 |
| Пізній Loader після шести Crew | L43,71; завершені | L48,80; завершені | L45,35; завершені |
| Dense harvest,1800ticks | 272 Ore; L149,17; R360 | ті самі272/L149,17/R360 | 144 Ore; L17,43; R28; один worker не доставляє нічого |
| Stationary congestion | 710ticks stall; не завершено | завершено, але за3,689 від точки | 720ticks stall; руху немає |
| representative24, перша фаза | L2111,57; R140; усі завершені | L2009,97; R370; усі завершені | L1771,60; R57; №19/20 зависають |
| Три Loaders / перешкоди | L58,78; R0 | L58,19; R0 | L63,10; R4 |
| Worker7,600ticks; шість workers | 80 Ore; R21 | 80 Ore; R21 | 48 Ore; R8;3 активні рухи зависають |
| Contact corner / occupied | 66/154 атак | 66/157 атак | 66/151 атак |
| Три Loaders знищують HQ | tick2765 | tick2765 | tick2766 |

Короткий шлях B у congestion означає бездіяльність, не ефективність.
У `single` із сусідами B помилково завершує за3,793 від точки.
У шести Crew restarts після ≥3 нерухомих ticks:2/1/0; рух після завершення:
0/0,167/0. При retarget A додає0,850 settled travel. Це diagnostic counters;
кожна фізична зупинка не є штучним staging.

## Representative24, workers та регресії

Незмінені24 NUnit tests: **baseline21/24, A22/24, B17/24**.
[TRX](../../Artifacts/T075-MovementLab-2026-11-05/NUnit/).
A проходить frozen Worker7/contact/crowd і **всі фази** representative24;
провалює компактність шести Crew та старий тест, який прямо вимагає row waiting.
Цей semantic conflict не приховано: старий тест не змінено й не вимкнено.
B додатково провалює single, завершення close-group, Worker7, dense delivery,
розтиснення stopped workers і representative24.

Оригінальний пізній **Large №14** завершує першу фазу наtick2404/2411/2329;
дистанції5,114/5,494/3,734; шлях110,109/109,164/106,473.
A не повторив старий deadlock №14, але має20 змін його фізичної цілі та13 розворотів.
B залишає Large№19/Huge№20 за92/93,982 клітинки з4835/4845ticks локального застою
до незмінного deadline5001.

У A Crew№4 має22 зміни цілі. Після зупинки сусідів змінюється допустимість
кандидатів; перевірка короткого прямого шляху не доводить кращу доступність через
обхід або доступ усіх майбутніх прибульців. У harvest arrival не підміняє interaction
order, тому чинні360 розворотів залишилися. B має1186 infeasible sets у harvest
та8164 у representative24. Worker7 доставляє початкові8 Ore, але не відновлює збір.
Це встановлені обмеження, а не виправлені проблеми. Третьої архітектури не було.

## Коректність, timing та візуальне порівняння

- Replay **51/51**, midpoint snapshot continuation **51/51**, visual replay
  **51/51** збігаються в записаному lab mode на macOS ARM64/.NET10. Інші платформи
  не перевірено. Формати незмінні, але production не може відтворити lab algorithm
  без його assembly/config; production compatibility не заявляється.
- Нижче чинного мінімуму85% friendly/100% enemy —0 pair-ticks. Повної nominal
  separation це не доводить. У representative24 compression pair-ticks після30:
  190/378/10517. **B має4817 terrain-clearance violations**, baseline/A —0.
- У закритих harvest/Worker7 ресурсні підсумки точні. Stock diagnostic без ledger
  lifecycle непридатний для завершеного будівництва/знищеного банку:
  contact-occupied має однакову зміну125, знищений HQ —500 у всіх варіантах.
  Сирі counters збережено; це не оголошено новою movement regression чи загальним
  accounting PASS. Незмінені normal economy tests проходять.
- [Warmed benchmark](../../Artifacts/T075-MovementLab-2026-11-05/benchmark.json):
  27 hash-checked runs,3 rounds із ротацією порядку. Representative24 median mean
  tick **0,327/0,379/0,430ms**, median p95 **0,546/0,761/0,692ms**.
  Максимуми129/182/192ms перевищують50ms навіть у baseline: production budget
  не сертифіковано. Це same-machine diagnostic, не cross-platform/M9 acceptance.

[Godot відео,30с](../../Artifacts/T075-MovementLab-2026-11-05/movement-comparison.mp4):
720 кадрів, installed4.7.1/OpenGL/Apple M3 Pro, six/late/mixed/cross/receiver,
три синхронні колонки. Канонічні collision discs, без LEGO-анімації;7–32× speed.
[HTML](../../Artifacts/T075-MovementLab-2026-11-05/comparison.html) має14 сцен,
1× playback/slider/фізичні цілі; samples кожні5ticks, повні traces —20Гц.
HTML browser automation не перевірено: CUA заблокувала `file://`, обхід не
застосовувався. Перший renderer capture завис при occlusion; force_draw дозаписав
лише відсутні кадри. Це технічне зображення, не director acceptance.

## Рішення, integration scope та normal game

**Відхилити B. Не інтегрувати A.** Семантика A — найсильніша досліджена основа,
але вона не задовольняє компактність, стабільність і worker quality.
Доведеного bounded production solution тут немає.
**ARCHITECTURE REVIEW REQUIRED** перед наступною спробою: вузько визначити
interface shared intent → фізично доступна arrival region → order completion,
із доступом пізніх великих тіл та мінімальним yielding без churn.
Persistent traffic manager/scheduler/новий state не дозволені й не реалізовані.
Можливий майбутній integration scope — ordinary Move arrival та його stop/nav
regressions. HPA/A*, corridors,20Гц/Fix32, canonical radii/speeds, Heavy,
Gather/Attack accounting і replay locked. Конкретний production patch не схвалено;
ризики доступності, кінематики та serialization мають бути розв'язані до інтеграції.

Повторно виконано **normal NUnit343/346; integration18/19, FAIL**:
[штатний summary](../../Artifacts/Verification/20261104T235019Z-integration-core-summary.txt).
Пройшли Godot/content/headless, asset/source guards, ENet authority,
snapshot/reconnect/replay, HUD/default visual. Три movement requirements RED.
Normal movement, canon, AI, formats, controls та launcher не редагувалися.
Protection перевірив1369 existing sources (лише2 дозволені docs змінені),49874
frozen review files,14 T084/14 T087,41 оригінальний LXF, прийнятий export та review
history. **INCOMPLETE_EXTERNAL_PINS:** усі126 mould pins посилаються на вже
відсутній зовнішній `/private/tmp/t084-ldraw-official-2026-08/` cache; їх не вдалося
повторно перевірити. Файлів не видаляли й не підміняли; це не PASS.

Один launcher **Builds/macOS/Play T075 AI Match.command** зберігає normal AI match
та **Полігон руху — ТЕСТ**:6 Crew/3 Loaders, перешкоди, Ore/receiver/enemy HQ,
restart, trackpad-first controls і¼ zoom sensitivity. Нового game export немає.
Фізичні MacBook gestures не тестувалися.

`BLOCKING_NOW`: physical legality, representative24/frozen regressions,
потрібна семантика/якість для рекомендації. `DIAGNOSTIC`: traces/метрики/timing.
`BLOCKING_LATER`: integration review, physical hardware, Stress60/M9 і повна
графічна acceptance. Після закриття movement/trackpad review пріоритет повертається
до **суттєво незавершених T086 infrastructure та graphics pipeline**.
T075 — bounded prototype; жодного milestone acceptance.

Відтворення: `python3 tools/MovementLab/prepare.py`; Release build Harness/Tests;
`Harness.dll OUTPUT all all`; `T075_LAB_MODE=Baseline|A|B dotnet test
 tools/MovementLab/Tests/LabTests.csproj -c Release --no-build --no-restore`;
`Harness.dll --visuals OUTPUT`; `Harness.dll --benchmark OUTPUT`;
`python3 tools/MovementLab/analyze.py`; `python3 tools/MovementLab/protect.py`.
Inputs, hashes і всі логи: `Artifacts/T075-MovementLab-2026-11-05/`.
