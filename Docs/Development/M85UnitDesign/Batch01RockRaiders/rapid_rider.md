# 04 · Rapid Rider — T083 design proposal

**unit.rock_raiders.rapid_rider · Small · OFFICIAL-ADAPTED**

**Статус:** завершений дизайн-кандидат для режисерського огляду; не прийнятий дизайн і не модель. T082 прийнято як основу.

## Завершений вигляд

Зберегти прийнятий порівняльний вигляд: два довгі полози, окремі передні круглі елементи, бірюзова центральна носова вставка, задня відкрита вантажна чашка й дві поздовжні бічні силові труби. Жодного даху чи вертолітної кабіни.

![Rapid Rider](../../../../ArtSource/M85/T083/RapidRiderPassengerV1/passenger-proposal-v1.png)

НОВА АДАПТАЦІЯ: завершений пасажирський вигляд, чотири Crew у відкритій ніші 2×2. Не доказ фактичних посадкових зазорів; друк/шви растра не є виробничою текстурою.

![Офіційне завершене джерело 4920: базова вантажна форма. Камінь не входить до пасажирської конфігурації.](References/4920-page01.png)

Офіційне завершене джерело 4920: базова вантажна форма. Камінь не входить до пасажирської конфігурації.

## Пропорції та масштаб

Полози та кошик повторюють завершений 4920. Пасажири масштабу Crew, без мініатюризації заради місткості. Small — площа навігації, а не заборона джерельного виступу носів. Якщо чотири фігурки фізично не вміщуються, T084 має повернути конкретну колізію, не потай зменшити людей.

## Конструкція

Полози з’єднуються короткими поперечинами. Задній кошик опирається на них, а не висить на тонкому декоративному шлангу. Контейнер, керування й дві бокові труби лишаються окремими простими блоками.

## Запропонована адаптація

Пропозиція для наявного перевезення Crew: задній кошик служить відкритою пасажирською нішею; чотири місця у два ряди по два з низькою спільною лавою. Камінь із рекламного зображення не є постійним вантажем. Пасажирські пози й лава — адаптація, а не факт набору 4920. Корпус не розтягується; посадкові зазори мають бути доведені на моделях. Зовнішні циліндри не крутяться цілими; рух показують лише ефекти позаду них.

## Командна позначка

Пара міток на зовнішніх бортах заднього кошика, видимих навіть коли пасажири його заповнюють; носові лампи та бокові циліндри лишаються вихідних кольорів.

## Кольори й матеріали

Сірі полози й кошик, жовті короткі поперечини, бірюзова носова вставка, темні бокові циліндри. Не фарбувати корпус повністю у фракційну бірюзу; малі прозорі акценти зберігають роль.

## Ракурси

- Спереду: два розділені гострі полози; носовий розрив не закривати.
- Збоку: низькі сани та піднятий задній вантажний кошик, без високої рубки.
- Зверху: відкритий центр і прямокутний задній кошик між двома полозами.
- Ззаду: видно два бокові циліндри; це не гармати.

Це словесні вимоги до ракурсів завершеного дизайну, не заявка на наявність нових ортографічних зображень. Підтверджене покриття й прогалини джерел перелічені нижче.

## Стани

| Стан | Видимий результат |
|---|---|
| Порожній / рух | Кошик порожній, усі проходи відкриті; рівний низький рух, водяний слід лише над водою. |
| Посадка / чотири Crew | Зупинка, вхід через задній відкритий край, заповнення 2×2 за фактичними пасажирами; без каменя під ногами. Це не змінює кількість місць чи правила посадки. |
| Висадка | Пасажири залишають кошик через той самий край після дозволеної події; анімація не затримує появу юніта у симуляції. |
| Пошкодження / знищення | Нахил одного полоза й згасання сигналу; стан пасажирів визначає транспортна система. Два полози лишаються впізнаваними уламками. |

Усі рухи лише відображають стан симуляції. Немає нових команд, потужності, місткості чи таймінгів. Виробництво, brownout та окремий construction-progress стан не додаються юніту за аналогією з будівлею; поява/ремонт використовують чинні події.

## Геометрія, текстури й віддалення

- Геометрія: separate long hulls.
- Геометрія: open passenger gap.
- Геометрія: rear propulsion pair.

Close: зберігає джерельні головні деталі, кріплення й оператора. Combat: ті самі великі маси й контакти, менше дрібних швів/зубців. Strategic: зберігає форму основи, інструмента та стану; без мікродеталей. Числовий бюджет призначається після прийняття дизайну; перевірка реальною камерою й LOD — T084.

- `rr_heavy_frame_surface`: 2048x2048; Tangent-space normal plus linear roughness; body color remains a material parameter. Shared model-space field, 4 m repeat; no per-part phase reset. Half strength at Combat; disabled at Strategic in favor of master-material roughness.
- `rr_tool_wear`: 1024x1024; Linear wear mask, tangent-space normal and roughness variation; no baked highlights. Non-tiling trim/atlas regions aligned to the mechanical wear direction. Normal and fine mask removed at Strategic; Tool material and silhouette remain.
- `rr_hazard_and_service_decals`: 1024x1024; sRGB RGBA decal atlas; alpha is coverage, never shadowing. Atlas placement only; stripes may repeat along authored straight runs without stretching. Keep only broad hazard bands at Combat; remove text and micro-labels at Strategic.
- `rr_console_and_signal_atlas`: 512x512; sRGB color/alpha plus separate linear emission mask; transparent polymer is not automatically emissive. Non-tiling atlas with stable panel IDs. Replace screens with one bounded Signal or Lamp color block at Strategic.

Усі текстури тут SPECIFIED_NOT_AUTHORED. Схвалені M7 матеріали залишаються основою; фотографії джерел і generated-концепти не є ігровими текстурами. Нові маски/декалі — майбутня робота проєкту з окремим оглядом. Не переносити текстурою отвори, опорні вузли або тіні.

## Механіка, точки прив’язки, LOD

[Іменовані опори та точки T082](../../M85SuperScout/Packets/unit_rock_raiders_rapid_rider.md#f-state-and-animation-contract) — початкова схема, з такими уточненнями T083:

External propulsion cylinder housings stay fixed; existing Pivot_PropulsionLeft/Right must not rotate those entire shells. Passenger entry/exit at rear rim; four local occupancy anchors in the tub, no additional authoritative seats.

Existing socket inventory: `Socket_Selection`, `Socket_Health`, `Socket_PassengerEntry`, `Socket_PassengerExit`, `Socket_Cargo`, `Socket_PropulsionVfxLeft`, `Socket_PropulsionVfxRight`, `Socket_AudioDrive`. No runtime binding is changed by this document. Exact clearance and animation arcs remain T084/T087 verification, not a request for a pre-model camera gate.

## Підтверджене, адаптоване, невідоме


| Source | Primary evidence | Inventory / archival check | Confidence | Intended use |
|---|---|---|---|---|
| 4920 — Rapid Rider | [LEGO instructions](https://www.lego.com/en-us/service/building-instructions/4920)<br>[official PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128168.pdf) | [inventory](https://www.bricklink.com/catalogItemInv.asp?S=4920-1) | PRIMARY_VERIFIED | twin-hull transport and propulsion |

### Source audit [RockRaiders:4920]

- Evidence state: `OFFICIAL_PDF_VISUALLY_AUDITED`
- Evidence links: [official instruction PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128168.pdf)
- Construction map:
  - Evidence pages 1-2: Complete twin-hull Rapid Rider build, central deck, raised canopy/bridge, rear drive equipment and carried rock load.
- View/mechanism coverage: front=PARTIAL p1 cover and p2 final; rear=PARTIAL p2 steps 10-14; leftRight=PARTIAL p1-2 construction sequence; top=VERIFIED p1-2; threeQuarter=VERIFIED p1 cover and p2 final; undersideInterior=PARTIAL p1 steps 1-4 expose hull foundations; mechanism=PARTIAL p2 rear propulsion and cargo placement; no movement sequence
- Verified findings:
  - Two long parallel hulls remain separate around a narrow central deck.
  - The open load/passenger zone is structural negative space and must not be roofed over.
  - Rear propulsion and carried cargo are visually subordinate to the twin-hull plan.
- Remaining evidence gaps:
  - Acquire a clean orthogonal rear view before final propulsion placement.
  - Amphibious hover behavior is canonical adaptation and is not demonstrated by the static manual.

Any `PARTIAL` or `MISSING` view remains an explicit gap. One flattering three-quarter image is never sufficient.

**Source-decomposition rule:** A source set is a container of models, figures, equipment and detachable modules, not an automatic one-to-one unit mapping. Any composed design must disclose its exact donor components, adaptation and rejected alternatives before director approval.


- [4920-page01.png](References/4920-page01.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128168.pdf)
- [4920-page02.png](References/4920-page02.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128168.pdf)

**Уточнення джерела в T083:** У ранньому тексті згадувалась raised canopy/bridge; завершений 4920 та прийняте виправлене зображення не мають такого даху. Піднята маса тут — відкрита вантажна чашка.

**Невідоме / межа доказу:** Завершений пасажирський вигляд показує чотири Crew і відкриту нішу 2×2. Точна посадка, задній вхід та відповідність масштабу перспективного растра ще не доведені. При моделюванні не можна зменшувати людей чи збільшувати корпус без нового огляду.

The T082 source packet remains immutable research history; current proposal decisions above supersede only its explicitly identified design/motion suggestions. Source facts not reviewed here retain their stated confidence. No generated image proves hidden attachment geometry.

## Рішення режисера

Прийняти або скоригувати показаний пасажирський вигляд: чотири Crew у відкритому задньому кошику зі збереженням форми двох полозів. Це прийняття зовнішності, не перевірка посадкових зазорів.

**BLOCKING_NOW:** прийняття цього дизайн-кандидата перед його T084. **BLOCKING_LATER:** реальна геометрія, зазори, матеріали, камера/LOD і прив’язка анімації. **DIAGNOSTIC:** порівняння з сусідніми юнітами; не повторювати прийнятий T082 blind review без конкретного дефекту.
