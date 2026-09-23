# 07 · Chrome Crusher — T083 design proposal

**unit.rock_raiders.chrome_crusher · Large · OFFICIAL-ADAPTED**

**Статус:** завершений дизайн-кандидат для режисерського огляду; не прийнятий дизайн і не модель. T082 прийнято як основу.

## Завершений вигляд

Довга відкрита машина 4970 на чотирьох величезних колесах: передня коричнева клітка кабіни, асиметричний винесений бур із видимим силовим зв’язком, велика центральна машинна маса й піднята задня робоча балка. Зберігаємо нерівномірний силует, не центрований танковий корпус.

![Chrome Crusher](References/4970-page01.png)

Офіційний завершений набір LEGO — джерело зовнішності; не новий ігровий рендер.

## Пропорції та масштаб

Кабіна того самого сімейства й масштабу оператора, що у Dozer/Grinder. Машина довша й масивніша завдяки рамі та колесам, не завдяки збільшеній людині. Large — незмінна авторитетна площа. Масштабовані самі шини й винесений бур не приховують чотириколісну схему.

## Конструкція

Чотири незалежно читані колісні вузли з’єднані довгою рамою. Кабіна й бур кріпляться до своїх опор. Привід бура простежується до центрального силового блоку; верхня балка має реальний видимий поворотний/підйомний вузол.

## Запропонована адаптація

Пропозиція: бойову функцію читаємо через наявний контактний бур; рекламний промінь верхньої балки не створює ще одну зброю. Балка працює як світло/службовий вузол у цьому пакеті. Невідомі задні кабелі прокладені одним стриманим маршрутом по внутрішньому борту, не новою мережею дрібних труб.

## Командна позначка

Плоскі зовнішні боки центрального силового блоку над задньою парою коліс. Верхня службова балка має невелику дублювальну мітку на нерухомій основі, не на лампі.

## Кольори й матеріали

Велика світло-сіра рама і чорні колеса/кабелі; коричнева кабіна, бірюзові горизонтальні вставки, жовті небезпечні кромки. Хром — на бурі. Печатні решітки не замінюють отвори й не стають світловими панелями.

## Ракурси

- Спереду: окремо читаються кабіна й винесений убік від її осі бур; не вирівнювати їх в один симетричний ніс.
- Збоку: довгий відкритий міст над двома великими колесами, зверху окрема робоча балка.
- Зверху: силові шланги й відкритий вантажний/службовий простір, без суцільної бронекришки.
- Ззаду: вантажний доступ лишається відкритим; шланги не перетинають прохід.

Це словесні вимоги до ракурсів завершеного дизайну, не заявка на наявність нових ортографічних зображень. Підтверджене покриття й прогалини джерел перелічені нижче.

## Стани

| Стан | Видимий результат |
|---|---|
| Спокій / рух | Малі коливання приводу, видиме обертання чотирьох коліс; важка інерція без ковзання танка. |
| Контактна атака | Корпус осідає до інструмента, бур обертається на джерельній осі; контактні ефекти тільки біля наконечника. |
| Службове світло | Верхня балка спрямовує наявне робоче світло; жодного нового снаряда чи лазерної атаки. |
| Пошкодження / знищення | Гасне другорядна лампа, вібрує привід; після загибелі відділяються бур, балка й колесо, оголюючи довгу раму. |

Усі рухи лише відображають стан симуляції. Немає нових команд, потужності, місткості чи таймінгів. Виробництво, brownout та окремий construction-progress стан не додаються юніту за аналогією з будівлею; поява/ремонт використовують чинні події.

## Геометрія, текстури й віддалення

- Геометрія: open forked chassis.
- Геометрія: four huge wheels.
- Геометрія: drill motor path and helix.
- Геометрія: raised beam and cargo deck.

Close: зберігає джерельні головні деталі, кріплення й оператора. Combat: ті самі великі маси й контакти, менше дрібних швів/зубців. Strategic: зберігає форму основи, інструмента та стану; без мікродеталей. Числовий бюджет призначається після прийняття дизайну; перевірка реальною камерою й LOD — T084.

- `rr_heavy_frame_surface`: 2048x2048; Tangent-space normal plus linear roughness; body color remains a material parameter. Shared model-space field, 4 m repeat; no per-part phase reset. Half strength at Combat; disabled at Strategic in favor of master-material roughness.
- `rr_tool_wear`: 1024x1024; Linear wear mask, tangent-space normal and roughness variation; no baked highlights. Non-tiling trim/atlas regions aligned to the mechanical wear direction. Normal and fine mask removed at Strategic; Tool material and silhouette remain.
- `rr_hazard_and_service_decals`: 1024x1024; sRGB RGBA decal atlas; alpha is coverage, never shadowing. Atlas placement only; stripes may repeat along authored straight runs without stretching. Keep only broad hazard bands at Combat; remove text and micro-labels at Strategic.
- `rr_console_and_signal_atlas`: 512x512; sRGB color/alpha plus separate linear emission mask; transparent polymer is not automatically emissive. Non-tiling atlas with stable panel IDs. Replace screens with one bounded Signal or Lamp color block at Strategic.

Усі текстури тут SPECIFIED_NOT_AUTHORED. Схвалені M7 матеріали залишаються основою; фотографії джерел і generated-концепти не є ігровими текстурами. Нові маски/декалі — майбутня робота проєкту з окремим оглядом. Не переносити текстурою отвори, опорні вузли або тіні.

## Механіка, точки прив’язки, LOD

[Іменовані опори та точки T082](../../M85SuperScout/Packets/unit_rock_raiders_chrome_crusher.md#f-state-and-animation-contract) — початкова схема, з такими уточненнями T083:

Four wheel pivots at their own axles. DrillSpin follows the source off-centre drill, not the vehicle midline. ToolBeam keeps its visible mount. Cargo socket stays inside the open service deck; no new ranged-weapon muzzle.

Existing socket inventory: `Socket_Selection`, `Socket_Health`, `Socket_DrillContact`, `Socket_DrillDust`, `Socket_DrillSparks`, `Socket_LampWork`, `Socket_Cargo`, `Socket_AudioEngine`, `Socket_AudioDrill`. No runtime binding is changed by this document. Exact clearance and animation arcs remain T084/T087 verification, not a request for a pre-model camera gate.

## Підтверджене, адаптоване, невідоме


| Source | Primary evidence | Inventory / archival check | Confidence | Intended use |
|---|---|---|---|---|
| 4970 — The Chrome Crusher | [LEGO instructions](https://www.lego.com/en-us/service/building-instructions/4970)<br>[official PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4129264.pdf) | [inventory](https://www.bricklink.com/catalogItemInv.asp?S=4970-1) | PRIMARY_VERIFIED | heavy wheeled drill, light and cargo machinery |

### Source audit [RockRaiders:4970]

- Evidence state: `OFFICIAL_PDF_VISUALLY_AUDITED`
- Evidence links: [official instruction PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4129264.pdf)
- Construction map:
  - Evidence pages 2-11: Long forked chassis and independently built front control side modules.
  - Evidence pages 12-26: Motor block, raised frame, cockpit cage, cargo deck and flexible power/tool routing.
  - Evidence pages 27-33: Overhead tool/light beam, drill subassembly, wheel/light modules and final machine assembly.
  - Evidence pages 34-36: Drill motor operation/safety evidence and final mechanism instructions.
- View/mechanism coverage: front=VERIFIED p1 and p29-34; rear=PARTIAL p21-26; leftRight=VERIFIED p2-34 construction sequence; top=VERIFIED p2-33; threeQuarter=VERIFIED p1 and p29-33; undersideInterior=VERIFIED p2-20 chassis and motor build; mechanism=VERIFIED p27-36 drill drive, wheel modules and movable tool/light assembly
- Verified findings:
  - The vehicle is a long open industrial chassis wrapped around motor, cargo and tool systems rather than a solid armored hull.
  - The powered drill projects far beyond the front cage and is mechanically connected to the internal motor.
  - Four huge wheels are separate side modules; the raised work-light/tool beam forms a second skyline above the drill.
- Remaining evidence gaps:
  - A strict orthogonal rear photograph remains desirable for final cargo and cable clearance.

Any `PARTIAL` or `MISSING` view remains an explicit gap. One flattering three-quarter image is never sufficient.

**Source-decomposition rule:** A source set is a container of models, figures, equipment and detachable modules, not an automatic one-to-one unit mapping. Any composed design must disclose its exact donor components, adaptation and rejected alternatives before director approval.


- [4970-page01.png](References/4970-page01.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4129264.pdf)
- [4970-page33.png](References/4970-page33.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4129264.pdf)

**Невідоме / межа доказу:** Точні задні зазори кабелю/вантажу й рух підвіски перевіряються в T084/T087. Реальна полірувальна текстура хрому та команда мітки потребують матеріального огляду моделі, не зміни цієї композиції.

The T082 source packet remains immutable research history; current proposal decisions above supersede only its explicitly identified design/motion suggestions. Source facts not reviewed here retain their stated confidence. No generated image proves hidden attachment geometry.

## Рішення режисера

Прийняти джерельну асиметрію 4970 й відкритий промисловий корпус; верхня балка не додає бойової системи.

**BLOCKING_NOW:** прийняття цього дизайн-кандидата перед його T084. **BLOCKING_LATER:** реальна геометрія, зазори, матеріали, камера/LOD і прив’язка анімації. **DIAGNOSTIC:** порівняння з сусідніми юнітами; не повторювати прийнятий T082 blind review без конкретного дефекту.
