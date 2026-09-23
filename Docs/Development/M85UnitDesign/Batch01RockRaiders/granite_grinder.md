# 06 · Granite Grinder — T083 design proposal

**unit.rock_raiders.granite_grinder · Medium · OFFICIAL-ADAPTED**

**Статус:** завершений дизайн-кандидат для режисерського огляду; не прийнятий дизайн і не модель. T082 прийнято як основу.

## Завершений вигляд

Завершений 4940: дві довгі стопи-лижі несуть високий поперечний міст і відкриту кабіну; спереду далеко виступає хромований бур, позаду лишається колісний/обладнаний модуль противаги. Не гуманоїдна голова на тулубі, а бурова машина над двома опорами.

![Granite Grinder](References/4940-page01.png)

Офіційний завершений набір LEGO — джерело зовнішності; не новий ігровий рендер.

## Пропорції та масштаб

Висота посадки й розмір кабіни — як у завершеного 4940 з тією самою мініфігуркою. Стопи довгі й широкі; не збільшувати ноги для ефектного меха. Medium зберігається; бур може виступати за опорну область.

## Конструкція

Дві жорсткі стопи, короткі вертикальні опори, поперечна несуча перемичка, окремий поздовжній модуль бур/кабіна/противага. Ноги не витягуються телескопічно до нової висоти. Технологічний стик верхнього модуля залишається видимим, але не означає окремий юніт.

## Запропонована адаптація

Пропозиція руху: короткий крок по черзі з малим підйомом стопи та перенесенням маси через поперечний міст; верхня кабіна лишається майже горизонтальною. На контакті обидві стопи стоять, бур обертається, наростання навантаження читається як дрібна вібрація й осідання. Це інтерпретація нерухомої іграшкової конструкції, не доведена інструкцією хода.

## Командна позначка

Верхні зовнішні панелі над стопами: дві невеликі однакові мітки, які лишають видимою вихідну жовту-чорну смугу.

## Кольори й матеріали

Світло-сірі опори, коричнева клітка кабіни, бірюзові вставки, жовті смуги й прозорі акценти. Хромовий бур — найбільш блискуча деталь; не робити всю машину металевою.

## Ракурси

- Спереду: дві розділені стопи, проміжок під кабіною і бур, що виходить уперед.
- Збоку: довгий бур урівноважений короткою задньою масою, без довгих людських стегон.
- Зверху: вузький поздовжній модуль лежить поперек двох опор.
- Ззаду: зберігається круглий колісний/службовий вузол, а не гладка стінка.

Це словесні вимоги до ракурсів завершеного дизайну, не заявка на наявність нових ортографічних зображень. Підтверджене покриття й прогалини джерел перелічені нижче.

## Стани

| Стан | Видимий результат |
|---|---|
| Спокій / хода | Дві стопи стоять; під час ходи одна відривається ненадовго, інша не ковзає. |
| Буріння / атака | Дві стопи фіксуються, бур підходить до контакту й обертається; навантаження наростає за авторитетним станом. |
| Переривання | Відхід бура й припинення вібрації перед наступним кроком; без збереження візуальної готовності після втрати цілі. |
| Пошкодження / знищення | Міст трохи перекошений, бурова машина осідає між стопами; вони не перетворюються на незалежні машини. |

Усі рухи лише відображають стан симуляції. Немає нових команд, потужності, місткості чи таймінгів. Виробництво, brownout та окремий construction-progress стан не додаються юніту за аналогією з будівлею; поява/ремонт використовують чинні події.

## Геометрія, текстури й віддалення

- Геометрія: paired ski feet.
- Геометрія: bridge gap.
- Геометрія: long drill boom.
- Геометрія: rear counterweight.

Close: зберігає джерельні головні деталі, кріплення й оператора. Combat: ті самі великі маси й контакти, менше дрібних швів/зубців. Strategic: зберігає форму основи, інструмента та стану; без мікродеталей. Числовий бюджет призначається після прийняття дизайну; перевірка реальною камерою й LOD — T084.

- `rr_heavy_frame_surface`: 2048x2048; Tangent-space normal plus linear roughness; body color remains a material parameter. Shared model-space field, 4 m repeat; no per-part phase reset. Half strength at Combat; disabled at Strategic in favor of master-material roughness.
- `rr_tool_wear`: 1024x1024; Linear wear mask, tangent-space normal and roughness variation; no baked highlights. Non-tiling trim/atlas regions aligned to the mechanical wear direction. Normal and fine mask removed at Strategic; Tool material and silhouette remain.
- `rr_hazard_and_service_decals`: 1024x1024; sRGB RGBA decal atlas; alpha is coverage, never shadowing. Atlas placement only; stripes may repeat along authored straight runs without stretching. Keep only broad hazard bands at Combat; remove text and micro-labels at Strategic.
- `rr_console_and_signal_atlas`: 512x512; sRGB color/alpha plus separate linear emission mask; transparent polymer is not automatically emissive. Non-tiling atlas with stable panel IDs. Replace screens with one bounded Signal or Lamp color block at Strategic.

Усі текстури тут SPECIFIED_NOT_AUTHORED. Схвалені M7 матеріали залишаються основою; фотографії джерел і generated-концепти не є ігровими текстурами. Нові маски/декалі — майбутня робота проєкту з окремим оглядом. Не переносити текстурою отвори, опорні вузли або тіні.

## Механіка, точки прив’язки, LOD

[Іменовані опори та точки T082](../../M85SuperScout/Packets/unit_rock_raiders_granite_grinder.md#f-state-and-animation-contract) — початкова схема, з такими уточненнями T083:

LegLeft/Right preserve rigid ski-foot contacts; DrillSpin sits on the drill axis, DrillFeed supplies only short source-bounded feed. FootLeft/Right below ski soles. Health above cage, never attached to the moving drill tip.

Existing socket inventory: `Socket_Selection`, `Socket_Health`, `Socket_FootLeft`, `Socket_FootRight`, `Socket_DrillContact`, `Socket_DrillDust`, `Socket_DrillSparks`, `Socket_AudioDrill`. No runtime binding is changed by this document. Exact clearance and animation arcs remain T084/T087 verification, not a request for a pre-model camera gate.

## Підтверджене, адаптоване, невідоме


| Source | Primary evidence | Inventory / archival check | Confidence | Intended use |
|---|---|---|---|---|
| 4940 — Granite Grinder | [LEGO instructions](https://www.lego.com/en-us/service/building-instructions/4940)<br>[official PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128317.pdf) | [inventory](https://www.bricklink.com/catalogItemInv.asp?S=4940-1) | PRIMARY_VERIFIED | drill walker construction and articulation |

### Source audit [RockRaiders:4940]

- Evidence state: `OFFICIAL_PDF_VISUALLY_AUDITED`
- Evidence links: [official instruction PDF 1](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128317.pdf)
- Construction map:
  - Evidence pages 2-12: Two mirrored ski-foot/leg modules and their shared upper bridge are assembled independently.
  - Evidence pages 13-22: Long central drill craft body, cockpit cage, rear wheel/tool mass and drill boom are built as a separate module.
  - Evidence pages 23-24: Upper drill module is mounted across the paired leg modules; final operator-scale three-quarter view.
- View/mechanism coverage: front=PARTIAL p1 and p24; rear=PARTIAL p18-22; leftRight=VERIFIED p13-24 construction rotation; top=VERIFIED p13-23; threeQuarter=VERIFIED p1 and p23-24; undersideInterior=VERIFIED p2-16 staged subassemblies; mechanism=PARTIAL p23 module connection; gait and drill motion not demonstrated
- Verified findings:
  - The recognizable walker is a bridge between two mirrored planted foot modules, not a wheeled chassis with decorative legs.
  - The drill/cockpit body is a removable longitudinal module carried above the feet.
  - The long drill is structurally balanced by rear wheel/equipment mass and a high open cage.
- Remaining evidence gaps:
  - The manual proves modular construction but not a walking gait; leg articulation and contact phases remain an explicit adaptation decision.

Any `PARTIAL` or `MISSING` view remains an explicit gap. One flattering three-quarter image is never sufficient.

**Source-decomposition rule:** A source set is a container of models, figures, equipment and detachable modules, not an automatic one-to-one unit mapping. Any composed design must disclose its exact donor components, adaptation and rejected alternatives before director approval.


- [4940-page01.png](References/4940-page01.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128317.pdf)
- [4940-page24.png](References/4940-page24.png) — [OFFICIAL_INSTRUCTION_PAGE](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/4128317.pdf)

**Невідоме / межа доказу:** Інструкція не доводить ходьбу. Амплітуда й перевірка контакту стоп належать T084/T087; T083 визначає стриманий характер кроку. Не потрібен ігровий блок-аут для схвалення цього зовнішнього дизайну.

The T082 source packet remains immutable research history; current proposal decisions above supersede only its explicitly identified design/motion suggestions. Source facts not reviewed here retain their stated confidence. No generated image proves hidden attachment geometry.

## Рішення режисера

Прийняти прямий зовнішній вигляд 4940 зі стриманою короткокроковою ходою; без гуманоїдних пропорцій.

**BLOCKING_NOW:** прийняття цього дизайн-кандидата перед його T084. **BLOCKING_LATER:** реальна геометрія, зазори, матеріали, камера/LOD і прив’язка анімації. **DIAGNOSTIC:** порівняння з сусідніми юнітами; не повторювати прийнятий T082 blind review без конкретного дефекту.
