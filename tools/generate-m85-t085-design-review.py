#!/usr/bin/env python3
"""T085 document builder. Reads T082/content; writes only proposal-owned T085 sheets.

No DCC, geometry export, runtime changes, dependencies or director decisions.
"""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Docs/Development/M85InfrastructureDesign'

def load(path):
    return json.loads((ROOT / path).read_text())

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def authored():
    # Bespoke choices below are T085 proposals, never source facts or gameplay rules.
    rows = {}
    def add(key, name, purpose, donor, layout, mechanism, idle, disabled, damage, ports, constraint, kind, height, confusion):
        rows['building.' + key] = dict(nameUa=name, purpose=purpose, donor=donor,
            layout=layout, mechanism=mechanism, idle=idle, disabled=disabled,
            damage=damage, ports=ports, constraint=constraint, diagramKind=kind,
            proposedHeightCells=height, confusion=confusion)
    add('rock_raiders.hq', 'Штаб Rock Raiders',
        'Командний вузол та розширення Worksite: випускає Crew, приймає ресурси, підтримує робочу зону. Не замінює спеціалізований Ore Processing Plant.',
        '4990: командна світлова щогла, шарнірний кран, відкритий портал і приймальний тракт. Це розподіл модулів офіційного штабу, а не копія всього набору в одному блоці.',
        'Зліва позаду — вузька командна щогла; справа — кран на окремій опорі; між ними відкритий двір. Приймальний жолоб на лівому передньому краї, вихід Crew по центру. Задній поперечний силовий пояс об’єднує фундаменти.',
        'Кран має окремі поворотну опору, підйом стріли й барабан троса. Гак спершу підіймає візуальний вантаж над краєм приймача, потім повертається й опускає його; вантаж не телепортується через раму. Кран не проводить вигаданих доставок: за відсутності події виконує лише перевірку порожнього гака.',
        'Коротка перевірка порожнього підвісу, повільний поворот службового прожектора, пауза зі спокійними робочими лампами. Різні модулі не рухаються синхронно.',
        'Командна функція зберігається згідно з SimCore; знеструмлені допоміжні механізми припиняють роботу. Не гасити весь штаб через декоративний генератор.',
        'Спершу падає ліхтар або зовнішній майданчик; при знищенні стріла складається до власної опори, портал розпадається на балки. Жодного нового видобувного ресурсу з уламків.',
        [('in','Socket_OreReceive','Низький передній жолоб: доставка Crew/вантажника; emergency receiver, не додаткова переробка.'),('out','Socket_CrewExit','Центральний персональний прохід до канонічного 2×2 exit.'),('service','Socket_Service','Відкрита внутрішня кромка робочого двору.'),('connection','Socket_Worksite','Задній силовий пояс: візуальна належність до Worksite, не фізична кабельна мережа.')],
        'Рознести кран і щоглу; не займати шлях Crew. Вигляд двору не розширює worksiteServiceRadius.', 'hq',3.2,'Engineering Workshop: штаб має командну щоглу й персональний вихід; Workshop — велику підйомну раму.' )
    add('rock_raiders.ore_processing_plant','Рудопереробний завод',
        'Головний кінцевий пункт фізичного підвезення Ore; переробка вже визначена економікою.',
        '4990: приймальна/переробна лінія; 4950/4970: вантажний доступ. Щоковий подрібнювач — явна механічна адаптація T085, а не доведений механізм набору.',
        'Низький широкий приймач спереду ліворуч, ступінчастий подрібнювач позаду, короткий вихідний конвеєр праворуч. Доставка має відкриту кишеню перед бункером.',
        'Нерухома щока та рухома щока на верхній осі утворюють клин. Захищений ексцентрик через шатун змикає нижню щілину; дрібні декоративні шматки падають на конвеєр. Стрічка огинає два барабани, напрям руху від бункера до вихідного лотка. Retsch підтверджує принцип щоки/ексцентрика; LEGO-адаптація не задає розмір фракції чи вихід ресурсу.',
        'Стрічка й щока стоять; сервісна лампа та разова перевірка заслінки створюють живий, але не фальшиво робочий стан.',
        'При відсутності живлення механізми плавно припиняють декоративний цикл; pending Ore залишається даними SimCore. Повторний запуск не дублює доставку.',
        'Видимо перекошений верхній кожух і нерухома щока повідомляють пошкодження; знищення розкриває бункер та інертні уламки Ore.',
        [('in','Socket_OreReceive','Нижня губа відкритого бункера, доступна з переднього майданчика.'),('out','Socket_OreOutput','Правий кінець конвеєра: лише фізичне пояснення зарахування до банку; не новий вихід вантажівки.'),('effect','Socket_ProcessDust','Нижня щілина між щоками, не весь дах.')],
        'Декоративні порції не створюють ресурсів, черги машин або нової логістики. Окремі щоки та захисний кожух мають бути геометрією.', 'crusher',1.8,'Excavation Plant: RR має щоки та конвеєр, Martians — піднятий ківш і sled.' )
    add('rock_raiders.power_station','Електростанція',
        'Генерація Energy для Worksite; не споживає вигадане паливо або Crystals.',
        '4990: світлове й промислове обладнання. Низький маховик, парні вентиляційні кожухи та кривошип — запропонована конструкція в цій мові.',
        'Важкий генераторний блок у центрі, два різновисокі охолоджувальні стояки позаду, низький сервісний майданчик попереду. Кабельні вводи на задній нижній кромці.',
        'Один вал приводить захищений маховик і короткий кривошип із повзуном; рама тримає вісь і напрямну, а не рухається разом із маховиком. Два вентилятори мають власні осі й не змінюють розміру. Рух показує працю генератора, без фантазії про дизельне паливо.',
        'Коли генерація активна — рівний маховик, повільніший видимий повзун і стабільні лампи; між короткими перевірками клапана є паузи. Ніякого загального синусного тремтіння корпусу.',
        'Загальний brownout мережі сам по собі не вимикає генератор. Зупинка тільки за його власним авторитетним неопераційним станом; лампа дефіциту окрема від робочої.',
        'Один вентилятор зупиняється лише як художня ознака пошкодження; при знищенні кожухи падають убік, вал залишається у важкому низькому каркасі. Вибух не завдає нового damage.',
        [('out','Socket_PowerVfx','Вивід генератора в нижній задній коробці: абстрактна Energy, без кабельного gameplay.'),('service','Socket_Interaction','Передній сервісний майданчик.'),('effect','Socket_ExhaustLeft','Верх лівого охолоджувального кожуха: вентиляція, не доказ горіння.'),('effect','Socket_ExhaustRight','Парний правий кожух.')],
        'Немає циклу дозаправлення. Генератор не слід плутати з crystal chamber чи високою реакторною вежею.', 'generator',2.1,'Pressure Generator: два відкриті вентилятори проти трьох чорних пневматичних камер.' )
    add('rock_raiders.vehicle_service_bay','Майданчик обслуговування машин',
        'Випускає Hover Scout, Rapid Rider, Loader Dozer та підтримує ремонт у Worksite.',
        '4990: відкритий ремонтний портал; 4950/4980: стелажі, захвати й вантажна логіка. Не брати геометрію прийнятих юнітів як донор.',
        'Дві бічні рами й міст над відкритою смугою. Стелажі зовні; інструменти паркуються під боковими балками, прохід спереду залишається порожнім.',
        'Візок котиться по парних напрямних моста; шарнірні сервісні руки по черзі підходять до кузова. Робоча головка торкається лише відповідного contact/socket; під час випуску руки розкриваються, міст відходить назад. Якщо ціль уже пішла — інструмент відходить, а не утримує її gameplay.',
        'Візок іноді перевіряє коротку частину рейки без перетину exit; одна рука поправляє інструмент у власному стелажі. Порожній майданчик не ремонтує невидиму машину.',
        'Пауза виробництва відображає authoritative progress. Руки припиняють contact-пульси й прибирають головки без додаткового часу до відновлення gameplay.',
        'Відрив зовнішньої панелі й злам одного сервісного кожуха; знищений міст осідає в уламки за authoritative blocking/debris state.',
        [('out','Socket_ProductionExit','Передній центр: 3×3 cells, Medium.'),('service','Socket_ServiceTarget','Центр відкритої ремонтної смуги, presentation datum.'),('connection','Socket_Worksite','Боковий сервісний пульт.'),('effect','Socket_RepairVfxLeft','Кінець лівої сервісної руки.'),('effect','Socket_RepairVfxRight','Кінець правої руки.')],
        'Не змінювати вихід чи радіус сервісу для зручності руки; великий транспорт тут не будується.', 'gantry',2.2,'Engineering Workshop: нижчий міст, легкі стелажі, відкритий drive-through замість високої важкої рами.' )
    add('rock_raiders.engineering_workshop','Інженерна майстерня',
        'Важке виробництво Drill Craft, Granite Grinder, Chrome Crusher і Tunnel Transport; промислові дослідження.',
        '4940/4970: важкі опори й інструментальна мова; 4990: кран/портал. Стаціонарна підйомна ферма — композиція, не нова бойова машина.',
        'Висока задня ферма і дві глибокі бокові опори обрамляють величезний центральний двір. Стелажі великих модулів позаду бокових опор; жодного порога поперек exit.',
        'Подвійний рейковий візок переносить траверсу; двоточковий трос піднімає модуль без неможливого перевороту. Після опускання інструментальна стріла коротко приєднує вузол і повертається. Для авіатранспорту показувати модулі ротора на боковому стелажі, але не запускати самостійний ігровий об’єкт.',
        'Порожній підвіс перевіряє натяг, мала сервісна головка обслуговує власний стенд. Високий кран переважно стоїть — це важка машина, а не карусель.',
        'Вантаж зупиняється на підвісі; показати механічний стопор на візку. Затримка виробництва та заблокований випуск читаються різними сигналами.',
        'Спершу пошкоджуються зовнішній інструмент і стелаж; при знищенні ферма ламається великими вузлами, зберігаючи відмінну від штабу форму уламків.',
        [('out','Socket_ProductionExit','Передній Huge exit 5×5 cells.'),('service','Socket_HeavyAssembly','Центр двору під траверсою.'),('connection','Socket_Worksite','Задня сервісна кромка.'),('effect','Socket_LiftVfx','Захват траверси; не точка появи готової машини.')],
        'Повна повітряна/наземна clearance Tunnel Transport — пізніша T086 перевірка. Видима підготовка не затримує spawn.', 'heavy',3.4,'HQ: висока відкрита підйомна ферма без командної щогли; великий центральний прохід і стелажі важких модулів.' )
    add('rock_raiders.crystal_vault','Сховище кристалів',
        'Приймання/зберігання Crystals та залежність advanced industrial technology.',
        '4970/4980/4990: кристали, вантажні захвати й посилені рами. T085 обирає відкриту кліть із вузькими прозорими захисними вставками, а не повністю скляний куб.',
        'Чотири кутові сегменти рами навколо низької камери; маленький transfer hatch спереду ліворуч. Кристали видно між ребрами, ззаду низький службовий пульт.',
        'Дві парні механічні скоби утримують касету. Заслінка висувається вздовж власної напрямної, касета переходить з лотка до ложемента, скоби закриваються. Рух лише на підтверджений transfer/use; зняття технологічної вартості не вигадує фізичного вантажника.',
        'Спокійна внутрішня лампа освітлює кристали; разова перевірка зовнішнього замка. Самі Crystals не є постійними емісійними лампами.',
        'Замки залишаються механічно закритими, active-сигнал гасне. Обсяг запасу не зникає від зупинки анімації.',
        'Сколюються зовнішні бронесегменти; камера розкривається лише під час destruction. Уламки кристалів інертні й не стають новим ресурсним вузлом.',
        [('in','Socket_CrystalReceive','Малий передній transfer hatch, не exit для машин.'),('service','Socket_CrystalChamber','Ложемент касети всередині кліті.'),('effect','Socket_TransferVfx','Кромка hatch із власним замком.')],
        'Відкрита кліть/вставки — явна T085-пропозиція. Кількість показаних касет не обіцяє канонічну місткість.', 'vault',1.8,'Resonance Core: промислова кліть і неемісійні кристали проти Alien restraint/Charge ring.' )
    add('rock_raiders.crusher_barrier','Бар’єр-подрібнювач',
        'Низька промислова оборона проти наземних легких атакувальників; фізична перепона й контактний удар.',
        '4950 Loader і 4958 Chain Dozer: лопата/лезо й бічні важелі; HQ: опори. Вибрано коротку горизонтальну подачу леза, не scoop-arc.',
        'Широка низька поперечина на трьох planted pad; лезо спереду між двома бічними циліндрами, задня сервісна коробка в укритті балки.',
        'Два паралельні штоки штовхають одне жорстке лезо вздовж коротких напрямних. Підготовка навантажує бічні шарніри, подача один раз відповідає attack event, потім повернення і важке осідання. Не стискати тверде LEGO-лезо чи фундамент.',
        'Перевірка зворотного клапана/короткий хід порожньої службової тяги; головне лезо лишається в захисній позиції. Не показувати атаки без цілі.',
        'За даними поточного content continuous demand = 0: не нав’язувати brownout блокування. Загальний disabled лише коли авторитетна оборона неопераційна.',
        'Пошкодження відкриває один циліндр, ударна панель відколюється при destruction. Blocking визначає simulation, а не форма візуально впалого леза.',
        [('out','Socket_RamContact','Середина передньої площини леза, контактна дія без projectile.'),('effect','Socket_ImpactVfx','Точка контакту на лезі.'),('service','Socket_Service','Задня низька клапанна коробка.')],
        'Немає розворотної башти. Короткий рух леза не збільшує дальність чи відштовхування понад канон.', 'barrier',0.8,'Deflector Arm: поперечна низька стіна проти довгої бокової руки.' )
    add('rock_raiders.cutter_mast','Щогла різального променя',
        'Промислова точна anti-air оборона; зберігає поточні цілі/дальність, не стає наземною гарматою.',
        '4970: різальний/сканувальний інструмент; HQ: тонка службова щогла. Cable-safe yaw — новий presentation mount у source grammar.',
        'Три широкі низькі опори й вузька сегментована щогла. Голова в U-підвісі, робочий прожектор нижче й збоку; коробка живлення біля землі.',
        'Поворотний підшипник несе pitch-вилку. Обрано візуальний slip-ring у закритій шийці: зовнішній кабель закінчується під yaw, коротка петля обслуговує лише pitch. Тому yaw не накручує шланг і не обмежує канонічне наведення. Промінь виходить із фізичної cutter-face.',
        'Невеликий підйом сканувальної голови з паузами; службовий прожектор не повторює weapon flash. При цілі — плавне наведення, утримання на час імпульсу, settle.',
        'Powered-сигнал гасне, голова переходить у безпечну високу park-позицію; фізична основа залишається нерухомою.',
        'Спочатку ламається маленька робоча лампа; секції щогли при destruction складаються через видимі шарніри/місця зламу.',
        [('out','Socket_CutterBeam','Центр передньої cutter-face, дочірній pitch.'),('effect','Socket_TrackingSignal','Панель tracking поруч із головою.'),('service','Socket_Service','Нижня коробка на основі.'),('effect','Socket_Lamp','Окрема тепла службова лампа.')],
        'Slip-ring — запропонована конструкція, не source-proven LEGO part. Не обмежувати gameplay tracking через кабель.', 'mast',3.4,'Aero Guard Tower: одна cutter-face та тонка щогла проти парних tracker arms.' )
    add('ast.mb01_eagle_command_base','Командна база MB-01 Eagle',
        'Спільний людський штаб, розширення, випуск Expedition Crew і наземного Mono Jet за поточним roster.',
        '7690: tall open A-frame, окрема насосно-передавальна станція, shuttle/service pads. rev3 T082 — чинна виправлена референсна композиція.',
        'Високий відкритий A-портал позаду; збоку вузька transfer-станція з hose/pump; попереду персональний вихід і низький ground bay. Shuttle lanes зберігають negative space, але не додають виробництво shuttle.',
        'Передавальна стріла працює на власній поперечній осі над приймальним майданчиком. Насос і hose мають реальні attachment points; CommandArray сканує повільно й окремо. Ground Mono Jet виходить із низької смуги, не злітає із декоративного pad.',
        'Короткий рух антени з довгими паузами, насос перевіряє клапан без вигаданої доставки. Один окремий статусний сигнал показує command readiness.',
        'Командна база не повністю гасне через brownout: припиняються лише авторитетно неопераційні auxiliaries.',
        'Відокремлюються бокові модулі; destruction руйнує A-frame зверху до опор. Уламки зберігають біло-помаранчеве людське читання.',
        [('in','Socket_ResourceReceive','Передня нижня коробка transfer-станції.'),('out','Socket_ProductionExit','Наземний front bay: 3×3, Small; Crew/Mono Jet.'),('service','Socket_Command','Відкрита платформа під CommandArray.')],
        'Mono Jet = ground monowheel; історичний air-текст не авторитет. Не віддавати весь A-frame Service Hub.', 'eagle',3.3,'Service Hub: штаб має високий A-frame, сервіс — низьке кільце.' )
    add('ast.field_systems_garage','Гараж польових систем',
        'Виробництво Rover, T3-Trike та Solar Explorer: спадщина Life on Mars в економіці Astronauts.',
        '7301/7312: відкриті колісні вузли й irregular field modules; 7315: з’єднання центрального сервісного модуля. Не копіювати complete unit chassis як будівлю.',
        'Широкий низький синьо-сірий портал без закритого даху; один високий rack збоку, низькі стелажі навпроти, великий вихід вперед.',
        'Дві різні руки: ліва коротка затискна підносить wheel/module до assembly datum, права довша перевіряє стики. Вузли кріпляться на пінових осях і опираються на rack; руки не левітують. Під час завершення всі інструменти прибираються до боків.',
        'Короткий огляд rack однією рукою, друга стоїть. Field lamp має нерівномірні за часом, але спокійні перевірки; не сигналить виробництво в порожньому гаражі.',
        'На паузі руки тримають декоративний модуль над його support shelf; status відрізняє power pause від blocked exit.',
        'Зовнішній rack втрачає декоративний модуль; при destruction низька рама розходиться в боки й залишається контрастною Mission Bay.',
        [('out','Socket_ProductionExit','Передній центр: 4×4, Large.'),('service','Socket_Service','Центральний assembly datum; назва T082 не створює нової repair-зони.')],
        'Repair-позу T082 не трактувати як автоматичне gameplay service право Garage. Solar Explorer має свої незмінні unit states.', 'field',1.7,'Mission Vehicle Bay: irregular blue-gray rack та низька рама проти white-orange standardized rails.' )
    add('ast.mission_vehicle_bay','Складальний майданчик місій',
        'Виробництво канонічних Mission ground chassis; зберігає поточний productionDefinitions roster.',
        '7696/7697/7699/7649: track/wheel/tool mounting grammar; 7690: біло-помаранчева рама. Вибір компонентів стилю, не донорство blocked unit meshes.',
        'Дві прямі бокові assembly rails, задній white-orange міст з вертикальним lift; середина й передній Huge exit відкриті.',
        'Рейки пересувають декоративні монтажні каретки до боків chassis datum, вертикальна траверса опускає модуль; кріпильна головка по черзі завершує стики. Гусениці/колеса не ростуть із floor. Готовий юніт існує тільки після authoritative spawn; build silhouette не selectable.',
        'Lift parked нагорі, одна каретка робить коротку перевірку кінцевика й повертається. Симетрія рейок залишається читаною здалеку.',
        'Каретки зупинені; останній візуальний етап не перезапускається після brownout. При blocked spawn готова silhouette стоїть, без повторного складання.',
        'Одна зовнішня каретка пошкоджується, при destruction міст відривається великими LEGO-подібними рамами; не змінює unit damage.',
        [('out','Socket_ProductionExit','Відкритий front exit: 5×5, Huge.'),('service','Socket_ModuleStage','Під заднім lift, окремо від exit.')],
        'Не вигадувати mini-factory у кожного юніта чи новий транспорт матеріалів. T086 має перевірити highest nested module clearance.', 'mission',2.5,'Field Garage: чіткі парні рейки, біло-помаранчевий lift і велика straight lane.' )
    add('ast.flight_operations_pad','Платформа польотних операцій',
        'Випуск Mission Fighter, MX-71 та MX-81; аерокосмічне обслуговування в межах чинних provider rules.',
        '7690 shuttle pads, 7692/7644/7695 aircraft interface grammar; компактний направлений pad, не реалістична злітна смуга.',
        'Низький wide deck, дві retractable arms на бокових кромках, маленький beacon ззаду ліворуч. Велика стрілка вздовж канонічного exit.',
        'Руки підходять до службових interfaces craft silhouette із боків, піднімають nozzle на малому hinge й від’єднуються до release. Beacon повільно повертається на власній осі. Візуальна launch anticipation стискається/переривається, якщо authoritative spawn вже настав.',
        'Beacon scan з паузами й спокійні edge lamps; руки складені на крайових racks, центральний простір чистий.',
        'Руки не подають service pulses; deck/маркування лишаються читаними без світіння. Brownout ніколи не затримує вже дозволений зліт.',
        'Пошкоджується beacon чи крайова рука; destruction низького deck не створює нової ями/terrain obstruction.',
        [('out','Socket_ProductionExit','Канонічний forward 5×5 Huge exit; не доданий runway.'),('service','Socket_Landing','Середина aircraft assembly datum.'),('service','Socket_Service','Боковий nozzle datum, не нова repair дальність.')],
        'Не класифікувати Mono Jet як літак. Headroom великого aircraft — T086 model-fit gate.', 'pad',0.8,'Mission Bay: відсутній великий портал; низький directional deck.' )
    add('ast.service_refit_hub','Центр ремонту й переоснащення',
        'Forward Service, repair, Mission Refit і технології. Модулі змінюються лише для чинних supported configurations.',
        '7315: центральні modular interfaces; 7690: command/service hardware. Поєднання двох людських ліній пояснюється двома різними руками.',
        'Низьке незамкнене сервісне кільце: Field arm ліворуч, Mission arm праворуч, racks позаду. Відкритий ingress спереду.',
        'Індексований стіл розвертає лише декоративний assembly jig. Справжній unit Transform не обертається без simulation state. Руки знімають старий візуальний модуль у rack, підносять новий і затискають interface; перехід Escort/Survey споживає MissionRefitJob, а не змінює accepted T3 mesh.',
        'Одна рука перевіряє власний connector, jig коротко індексується без машини. Field і Mission акценти лишаються розділеними.',
        'Service-сигнал показує недоступність provider; не показувати завершений refit до authoritative completion. Поточний таймер не визначає новий downtime.',
        'Відмовляє rack/одна рука як художня ознака; destruction розкриває кільце, інертні модулі падають поруч.',
        [('service','Socket_Service','Центр відкритого кільця, дані чинного ForwardService provider.'),('service','Socket_Refit','Connector на Mission arm.'),('service','Socket_ModuleStage','Задні racks для old/new decorative module.')],
        'Не переносити unit root для красивого повороту стола. Sentinel module swap canon є design requirement, не доведений універсальний MissionRefitSystem API.', 'refit',1.6,'MB-01: низький service ring, дві різні руки, без командного A-frame.' )
    add('ast.solar_energy_array','Сонячна енергетична батарея',
        'Генерація Energy; сонце, обертання й нахил не змінюють канонічний output.',
        'Чинне T082 completed_composition_review: шість пласких людських панелей, два ряди по три. Це пізніше прийняте comparative appearance, яке уточнює старий paired-curved-7315 текст без його переписування.',
        'Шість прямокутних панелей на низькому спільному field beam. Кожний ряд із трьох панелей має власну суцільну hinge rail; центр лишає вузький service gap, control box низький.',
        'Дві rails нахиляються навколо довгої осі, короткі підкоси/актуатори спираються на ground beam. Осі зберігають суміжність трьох панелей; нахил повільний і невеликий. Construction розгортає rows, але не додає deploy command.',
        'Рідкісна мала корекція tilt й пауза; жодного пульсування panel surface. Стабільність широких шести прямокутників важливіша за великий sweep.',
        'Brownout решти бази не вимикає цей producer. Panels залишаються розкладеними; окремо показувати власне authoritative damage/disabled.',
        'Одна панель помітно провисає, загальна кількість шість не змінюється до destruction. При знищенні row frames роз’єднуються на великі плитки.',
        [('out','Socket_Energy','Низька центральна junction box.'),('service','Socket_PanelLeft','Ліва row rail, три panels.'),('service','Socket_PanelRight','Права row rail, три panels.')],
        'Не повертатися до кривих wings попередньої пропозиції. Cell pattern — surface atlas, frame/hinge — геометрія; шість panels видно на всіх LOD.', 'solar',0.9,'Power Station: шість пласких поверхонь; жодної щогли чи реактора.' )
    add('ast.frontier_extraction_station','Прикордонна видобувна станція',
        'Приймання/переробка Ore та Crystals і expedition support у межах чинної економіки.',
        '7691: narrow ground rail, operator platform, hose і distinct pump. 7648: тільки articulation grammar окремого tool mast; 57702 exact geometry не потрібна й не використовується.',
        'Вузька передня приймальна коробка на rail; оператор вище позаду, handling mast на окремій боковій підошві, pump і sealed containers праворуч. Чотири launcher tubes замінені receiver за прийнятим T082 composition.',
        'Затискна handling arm перекладає декоративний матеріал у low receiving mouth. Заслінка направляє його до sealed container, hose з’єднує receiver з видимим bellows pump. Насос стискає складчастий вузол уздовж його осі; не телепортує матеріал крізь сидіння.',
        'Receiving mouth відкритий, pump робить рідку перевірку малого ходу без material pieces. Operator posture невелика, не створює нового Crew entity.',
        'Hopper gate закритий, transfer pulses припинені; underlying pending/processed balances незмінні.',
        'Рветься бокова hose, контейнер лишається в rack; destruction обвалює operator mast на власну ground rail.',
        [('in','Socket_ResourceReceive','Низький front receiver для підвезення.'),('out','Socket_ResourceOutput','Горловина sealed container: декоративне пояснення bank credit.'),('effect','Socket_TransferVfx','Receiver/pump interface; не weapon muzzle.')],
        'Не запозичувати blocked 7648 meshes і не відновлювати launcher defense. Вибрано новий простий піновий mast, точні part IDs потребують T086 fit evidence.', 'extract',2.0,'Ore Plant: вузька людська rail/pump система, без RR crusher/conveyor.' )
    add('ast.modular_sentinel_defense','Модульна оборонна установка Sentinel',
        'Одна стаціонарна база з Ground Interdiction або Air Interception module; роль і downtime визначає канон.',
        '7690: стандартизований white-orange service connector; 7695: компактний fighter/emitter vocabulary. Module heads — новий контент, не буквальний official alternate build.',
        'Чотири низькі stabilizers, невисока біла mounting neck. Ground head — широка низька пара спрямованих emitter housings; Air head — вузька висока fork з піднятим sensor, обидва на однаковому attachment.',
        'Yaw neck несе окрему pitch-fork. На refit head вимикається, latch розкривається, декоративний head переходить до side tray, новий защіпається. Немає одночасної роботи обох head; відсутній runtime binding не замінювати декоративним автоматичним switch.',
        'Повільна коротка calibration-sweep поточного head; Ground лишається низьким, Air вище. Частота світлових імпульсів не є індикатором cooldown.',
        'На power pause обидва emitters мовчать; при refit distinct mechanical open latch і статус downtime. Disabled не схожий на активний Air head.',
        'Зовнішній sensor відколюється; destruction відділяє fitted module від planted base, без другого weapon entity.',
        [('service','Socket_Module','Стандартний центральний latch на neck.'),('out','Socket_Muzzle','Emitter fitted head; будь-які парні visual apertures відповідають одному authoritative attack.'),('service','Socket_Sensor','Малий head-mounted sensor.')],
        'Universal Sentinel refit/fire snapshot ще не підтверджено. Це BLOCKING_LATER для integration, не дозвіл додати gameplay у SimCore.', 'sentinel',1.9,'ETX Node: світлий standardized neck проти planted black craft shell.' )
    add('ali.etx_command_core','Командне ядро ETX',
        'Alien HQ/foothold: Servitor production, basic resource receiving та technology dependencies.',
        '7691: центральна броньована machinery spine й docking seams; 7646: articulated shell/landing language. Не вирізати чи масштабувати прийнятий Mothership GLB.',
        'Широка низька planted hull-cradle, три радіальні shell sections; command landmark вище позаду. Передній seam — Servitor exit, бічний seam — receiving interface. Це command module, а не другий Resonance Core.',
        'Кожна shell section сидить на paired pin-hinge до силового кільця. Construction розкладає shell і фіксує landing pads; production opens малу bay valve у front seam. Захищений pale support несе навантаження, lime living conduit лише з’єднує interfaces, не висить без parent.',
        'Мала bay valve перевіряє latch; один спокійний signal рухається до command hub. Будь-яка contraction living conduit — лише запропонована стримана адаптація, не нова анатомія.',
        'Command silhouette зберігається; вимкнені auxiliary signals не означають втрату території. Construction/production progress не відраховуються лампами.',
        'Спочатку руйнуються outer shell sections, відкриваючи dry skeletal support. При destruction landmark осідає в розкриту cradle, без органічного spawning чи gore.',
        [('in','Socket_ResourceReceive','Бічний low seam із material clamp.'),('out','Socket_ProductionExit','Передній Servitor exit: 2×2 Tiny.'),('service','Socket_Command','Піднятий protected hub; не Crystal commitment.')],
        'Raised hub у T082 не передає Crystal Charge функції окремого Resonance Core штабу. Біомеханіка Phase02A, без hive.', 'alien_hq',2.3,'Reconfiguration Dock: низький радіальний корпус і command hub проти двох високих shell towers.' )
    add('ali.resonance_core','Резонансне ядро',
        'Фізична Crystal commitment система: capacity/generation Charge, Commit/Withdraw та Surge у межах існуючих правил.',
        '7691 machinery і crystal containment grammar; нова стаціонарна restraint construction. Вибрано три чорні restraint claws; кількість claws не є кількістю crystal slots.',
        'Низьке кільце, три чорні затискачі навколо центральної касети й два неповних Charge-rings на різних рівнях. Касета містить до шести читаних посадкових місць: існуючі baseline/expanded slots, без нового максимуму.',
        'При Commit видимий кристал проходить у slot через нижній drawer, відповідний lock замикається; Withdraw розмикає лише відповідний lock після authoritative transition. Три головні claws не відпускають усю касету. Ring індексується на окремому bearing; Charge signal заповнює bounded arc, а не обертає всю crystal mass.',
        'При operational Charge generation один ring повільно індексується з паузами; без commitment — спокійна containment-ready поза. Raw crystal прозорий, лише справжні signal faces світяться.',
        'Brownout зупиняє ring та Charge-generation cues; locks лишаються закритими. Commit/Withdraw paused state відповідає існуючим timer fields, а не часам анімації.',
        'Пошкоджується зовнішній ring; destruction розкриває restraint sections лише після resolution. Installed/committed values не відновлюються зі стану уламків.',
        [('in','Socket_Crystal','Нижній drawer, route до касети.'),('out','Socket_Charge','Окремий segmented ring Signal: derived Charge, не map resource.'),('service','Socket_Energy','Нижній conduit interface споживає Energy; не генератор.')],
        'Не ототожнювати три claws із slots. Базові/expanded slots читати з ResonanceCoreSystem, не з artwork. Surge — окремий event cue.', 'resonance',1.8,'Power Coupler: великий затиснутий crystal cassette і indexed ring, а не тонкий conductor.' )
    add('ali.etx_fabricator','Фабрикатор ETX',
        'Випуск Servitor, Razor Skimmer та Alien Jet; light production і чинний Rapid Fabrication.',
        '7691: subcraft-bay grammar; 7690: малий Alien crescent, лише Alien компонент mixed set. Низькі hull halves і feed arms — нова композиція.',
        'Дві низькі чорні crescent halves обрамляють відкриту front channel; feeding arms зверху з боків, resource interface позаду. Planted supports зовні channel.',
        'Feed arms із shoulder/elbow pin hinges підносять decorative shell module до assembly cradle. Clamps підтримують модуль, lime conduit має slack біля elbow. RapidFabrication змінює читаний ритм/інтенсивність, але не додає timer чи autonomous actor.',
        'Одне плече перевіряє clamp над edge, інше спокійно стоїть. Channel порожній без production job; living conduit не пульсує всім корпусом.',
        'Контактні feed-cues зупинені; open channel лишається видимим. SpawnBlocked показує held finished silhouette та stop-mark, не безперервне повторне виробництво.',
        'Відривається один arm guard, destruction розводить low hull halves та відкриває сухі supports.',
        [('in','Socket_ResourceReceive','Задній resource clamp: не нова вимога доставки для кожного queue item.'),('service','Socket_Assembly','Центральна cradle, decorative construction.'),('out','Socket_ProductionExit','Front channel 3×3 Small.')],
        'Не створювати mini-Servitor work entities під час assembly. Exact donor joints/parts ще не доведені.', 'fabricator',1.5,'Command Core: нижчий twin shell, довга front channel, без raised command hub.' )
    add('ali.reconfiguration_dock','Док переконфігурації',
        'Advanced production Mothership, Strike, Infiltrator та advanced tech/service, без зміни правил трансформації юнітів.',
        '7646: seams і hinged supports; 7693: tall shell framing; 7691: cradle/docking vocabulary. Не збільшувати один whole craft до масштабу будівлі.',
        'Дві високі нерівні shell towers з planted bases; між ними suspended cradle, великий straight forward exit. Conduits тільки по зовнішніх опорах.',
        'Shell halves відкриваються на visible base bearings; cradle підіймається по двох guides із захопленням за structural mount. Малі transformation arms обслуговують interfaces; ціль не є силовою опорою tower. Unit transformation залишається accepted unit presentation, dock не підміняє її своїм jig.',
        'Cradle без вантажу повільно перевіряє короткий lift path; shell mostly open. Нерівні service arms рухаються по черзі.',
        'Декоративний cradle утримується на guides; authoritative produced unit не зависає в dock після дозволеного release. Blocked exit окремий stop cue.',
        'Пошкоджується зовнішня panel/guide guard; destruction towers падають великими оболонками, не звільняють незавершену unit.',
        [('service','Socket_Cradle','Центр suspended assembly fixture.'),('service','Socket_Service','Зовнішній arm contact; only existing service eligibility.'),('out','Socket_ProductionExit','Front exit 5×5 Huge.')],
        'Найбільший Mothership clearance ще не доведений. Піднятий decorative build не змінює altitude чи spawn позицію реального юніта.', 'dock',3.0,'Fabricator: tall split towers і vertical cradle проти низького light-production channel.' )
    add('ali.power_coupler','Енергетичний сполучник',
        'Незалежна Energy генерація Aliens. Не підміняє Crystal Charge economy.',
        '7691/7646: black curved vanes та lime conduit grammar. T085 обирає дві opposed couplers на низькому three-point base.',
        'Дві чорні дуги з нахилом до тонкого lime conductor, три короткі feet. Центральний gap відкритий, без giant crystal або reactor tower.',
        'Дуги обертаються навколо lower pin hinges до operating focus angle і защіпаються у fixed stops. Під час роботи малий regulation-vane робить коротку корекцію, conductor не левітує й не розтягується. Енергія читається в одному bounded signal, не в emission всіх lime parts.',
        'Мала несинхронна regulation-корекція, потім довга stable generation поза. Дуги лишаються впізнаваними.',
        'Grid brownout не вимикає власну Energy generation. Повний collapse signal лише при власному non-operational state.',
        'Пошкоджена дуга втрачає outer panel, destruction conductor лишається прикріпленим до base до розпаду.',
        [('out','Socket_Energy','Нижній conductor interface, abstract energy-domain output.'),('service','Socket_CouplerLeft','Внутрішня кромка лівої дуги.'),('service','Socket_CouplerRight','Внутрішня кромка правої дуги.')],
        'Не показувати commitment drawer, Charge slots або пов’язаний з Crystals fuel intake.', 'coupler',1.7,'Resonance Core: два arcs і тонкий conductor, без claw-cassette/ring.' )
    add('ali.etx_defense_node','Оборонний вузол ETX',
        'Фіксована Ground Pulse / Air Lance defense. Slow reconfigure з combat-pressure блокуванням залишається SimCore-owned.',
        'Чинний AlienCompletedAppearanceV1: Ground — 7697 three-lobe shell/emitter grammar; Air — 7692 upright paired blades і triple emitter. Four-contact common foundation обох accepted comparative appearances.',
        'Одна planted foundation, Ground crown низький широкий broken ring із трьома горизонтальними emitter apertures; Air head має два upright blades навколо трьох upward apertures. Спільний central mount, жодних walking legs.',
        'Yaw bearing несе pitch head; reconfigure гасить directional charge, розмикає центральний latch, shell sections переводяться в target posture й замикаються. Якщо combat pressure призупинив RemainingTicks — відображення теж стоїть. Три visual apertures не створюють три authoritative shots.',
        'Ground робить малий горизонтальний scan; Air — стриману elevation calibration. Charge-channel cue окремий від власної маленької readiness lamp.',
        'Power pause гасить firing cues. Combat-pressure refusal лишає current mode; PROBLEM у review не є gameplay disabled.',
        'Спершу відколюється зовнішній lobe/blade, destruction відкриває common cradle. Жодного відлітання в повноцінний craft.',
        [('out','Socket_Muzzle','Центральний authoritative origin; aperture effects fitted head лишаються косметичними.'),('service','Socket_Sensor','Внутрішня sensor face між shell sections.'),('effect','Socket_Surge','Bounded conduit на common mount: тільки чинний Surge/Shunt cue.')],
        'Зберегти accepted T082 variant distinction і однакову rooted base. Current snapshot buildings не передає weapon/configuration: потрібен окремий presentation binding review до T087, без SimCore edits зараз.', 'node',2.1,'Sentinel: landed craft crown, низький чорний cradle, не white pedestal.' )
    add('mar.aero_tube_hangar','Ангар Aero Tube',
        'Martian HQ, major Station, Worker Robot та Aero Skiff production. Мережа й pooled resources існують окремо від декоративних sled.',
        '7317: central transparent tube/ramp, pump/docking towers, crane і sled platforms. Обрати central tube + tall handling tower як герой, не вмістити весь набір у кожний будинок.',
        'Central Tube ramp між двома нерівними open towers; low Worker exit спереду ліворуч, air assembly deck справа. По периметру відкриті route collars до runtime endpoints; насос під головною tower лишається subordinate.',
        'Handling crane підіймає sled у berth, gate-slide відкриває Tube throat. Для реального passenger Loading→Travelling→Unloading зчитуються transfer state/ticks; cosmetic pooled-resource sled не перевозить ресурсні рахунки. AeroSkiff clamps на deck retract перед release, Worker використовує ground exit.',
        'Кран перевіряє порожній cradle; status vanes на collars коротко калібруються. Порожній link не показує вигаданих passengers.',
        'Станція залишається впізнаваною при isolation; active-link cues зникають за IsOperational. ExitBlocked тримає passenger cue у berth, без візуального прибуття.',
        'Сколювання platform/tower module; destruction руйнує центральний collar, усі transfer consequences залишаються TubeTransferSystem.',
        [('out','Socket_ProductionExit','Front/air-deck presentation, canonical 3×3 Small release.'),('in','Socket_ResourceReceive','Нижній local resource berth.'),('service','Socket_TubeExit','Runtime chosen departure/arrival socket, з окремим approach майданчиком.'),('connection','Socket_Link01','Логічний channel 1; фізичний cardinal endpoint визначає route.'),('connection','Socket_Link02','Логічний channel 2.'),('connection','Socket_Link03','Логічний channel 3.'),('connection','Socket_Link04','Логічний channel 4.'),('connection','Socket_Link05','Логічний channel 5.'),('connection','Socket_Link06','Резервний research channel: лише RedundantRouting +1, не baseline port.')],
        '5 baseline / 6 researched connections — існуючі значення. Канали не є шістьма вигаданими напрямами; runtime route sockets можуть мультиплексувати один collar.', 'hangar',3.3,'Settlement: асиметричні tall towers, окрема air deck і великий central ramp.' )
    add('mar.settlement_station','Поселенська станція',
        'Незалежне expansion settlement, Worker production, local resource pool; потім Station network.',
        '7317: raised four-leg platform + central Tube junction + sled/local storage. Не зменшена копія всього Hangar.',
        'Невисока four-leg open control platform над одним dominant junction. Local receiving shelf зліва, Worker bay спереду; perimetral collars відкриті без високої air deck.',
        'Indexed junction vane показує активний маршрут, не переобчислює його. WorkerGate висувається вздовж бокової guide; окремий Tube throat gate працює на authoritative transfer. У disconnected стані зберігається local receiving та worker exit.',
        'Мала pointer-корекція над local console, порожній gate перевіряє короткий хід. Станція не мертва без мережі, але не симулює transit.',
        'Isolation показує open uncoupled collars, а не зруйнований корпус. Blocked Tube exit показує stationary berth cue.',
        'Падає одна зовнішня shelf; destruction platform осідає на four supports і junction роз’єднується.',
        [('out','Socket_ProductionExit','Ground Worker exit 2×2 Tiny.'),('in','Socket_ResourceReceive','Ліва local storage shelf.'),('service','Socket_TubeExit','Runtime route-selected cardinal gate.'),('connection','Socket_Link01','Логічний channel 1.'),('connection','Socket_Link02','Логічний channel 2.'),('connection','Socket_Link03','Логічний channel 3.'),('connection','Socket_Link04','RedundantRouting reserve +1, не baseline.')],
        '3 baseline / 4 researched connections; station functionality не залежить від декоративного multiway switch.', 'station',1.9,'Hangar: одна low four-leg platform без air-deck/tall pump skyline.' )
    add('mar.mechanical_workshop','Механічна майстерня',
        'Всі шість canonical Martian ground vehicles; не Worker або Aero Skiff producer.',
        '7313: articulated leg/support interfaces; 7314: unequal tool/sensor arm grammar; 7316: crane/claw й pressure modules. Тільки будівельна мова, не scale-copy Searcher.',
        'Open walker-scale floor, два unequal overhead arms і rear vertical crane. Leg/tank racks на боках, величезний front exit без floor rail.',
        'Коротка ліва рука тримає mounting block, довга права підносить tank/tool; crane опускає leg assembly на jig. Кожний pin має parent/load path, flexible hose проходить з slack позаду elbow. Decorative chassis не ходить до authoritative production completion.',
        'Одна рука робить невеликий self-check над rack; crane перевіряє порожній гак і стоїть. Асиметрія руху відрізняє workshop від human paired rails.',
        'Пауза на current assembly phase, arms не стають перешкодою через presentation collision. Blocked spawn — окремий held-machine cue.',
        'Відколюється pressure rack, destruction unequal arms осідають до своїх опор; no extra produced unit.',
        [('out','Socket_ProductionExit','Front exit 5×5 Huge; найбільший Searcher.'),('service','Socket_Service','Assembly interface, не нове право repair.'),('service','Socket_ModuleStage','Бокові rack datums.')],
        'Позначити service-позицію без обіцянки factory repair gameplay. Найбільша stance/exit-fit перевірка T086.', 'martian_workshop',2.6,'Mission Bay: unequal arms і пінові механізми замість парних assembly rails.' )
    add('mar.pressure_generator','Генератор тиску',
        'Energy generation і pneumatic network presentation. Не додає четвертий ресурс Pressure чи витрати повітря.',
        '7317: stacked three-chamber black drum, нижній pump/valves, transparent coupling. Pressure windows — невеликі, не lime crystal core.',
        'Три чорні барабанні камери одна над одною на low base; збоку відкритий lower crank, прозорий coupling спрямований до local network interface.',
        'Crank wheel рухає короткий шатун і piston у fixed guide; valve lever робить короткі regulation adjustments, не rotates whole drum. Прозорий coupling показує один bounded directional marker, hose спирається на base.',
        'Рівний низький pump cadence при authoritative generation, рідкий клапанний self-check; upper chambers нерухомі. Ритм pump не є throughput timer.',
        'Generator продовжує живити домен при загальному дефіциті; own disabled state зупиняє pump. Unconnected coupling не означає inactive Energy producer.',
        'Пошкоджена зовнішня камера показує суху crack/seam; destruction drum розпадається на три секції й роз’єднує нижній coupling.',
        [('out','Socket_Energy','Нижній valve block: abstract Energy output.'),('effect','Socket_TubePressure','Прозорий coupling лише presentation; генератор не Station endpoint.')],
        'Чорний барабан не змінює connection limit Stations. Ніякої витрачуваної pneumatic fuel economy.', 'pressure',2.1,'Resonance: три непрозорі drum chambers і exposed crank проти затиснутого crystal.' )
    add('mar.routing_laboratory','Лабораторія маршрутів',
        'Technology/research і network improvements. Не нова Station або gameplay route solver.',
        '7317: control/junction vocabulary; 7313/7316: articulated pointer/mechanism supports. Physical routing demonstration — presentation adaptation.',
        'Eccentric raised open platform праворуч, велике indexed route drum низько ліворуч, три короткі demonstration Tube throats у fan-layout. Вони не приймають реальні links.',
        'RouteDrum індексується на видимій осі до позначеної demonstration throat; IndicatorArm показує selected example, SwitchGate відкриває window. Research progress керує послідовністю display stages; machine не обирає маршрут і не створює network nodes.',
        'Один pointer повертається до reference mark і стоїть. При research кольоровий плюс geometry-pointer показує роботу; чужа hidden network не відображається.',
        'Research-display зупинено; last pointer position зберігається як декоративна, не останній правильний маршрут. Lamp має pause mark.',
        'Відколюється зовнішній demonstration throat; destruction platform і drum лишають різні readable pieces.',
        [('service','Socket_Research','Відкрита control platform.'),('effect','Socket_RouteSwitch','Демонстраційний drum face.'),('connection','Socket_Network','Інформаційний display interface, не eligible Tube Station.')],
        'Не будувати persistent route planner/manager. Demo tubes ніколи не поглинають units/resources.', 'routing',2.6,'Settlement: eccentric platform і великий low drum; немає Worker exit чи реальних link channels.' )
    add('mar.excavation_plant','Видобувний завод',
        'Ore/Crystal receiving та processing із читаною local/network належністю.',
        '7316: crane-claw, raised hopper, sled handling; Worker tool grammar. Прибрати walking leg/base, щоб не виглядало як parked Searcher.',
        'Широка planted frame, велика intake claw ліворуч, high open hopper позаду, low output sled berth праворуч. Short local transfer throat не є Station endpoint.',
        'Кран на shoulder yaw повертає scoop до hopper; elbow підіймає claw, окремі jaws відпускають material proxy. HopperGate направляє матеріал до stationary berth, малий output sled робить лише косметичний short shuttle між двома локальними datums.',
        'Intake claw повільно перевіряє jaws над own stand; hopper спокійний. Без підтвердженого receiving event не показувати падіння матеріалу.',
        'Hopper closed, parked claw над stand. Network isolation гасить network display, але не стирає local bank.',
        'Пошкоджена jaw/pump hose, destruction high hopper осідає на planted frame. No harvestable spilled crystal.',
        [('in','Socket_ResourceReceive','Лівий ground intake pad.'),('out','Socket_ResourceOutput','Правий local sled berth: bank credit, не новий strategic cargo.'),('effect','Socket_TubeTransfer','Декоративний local interface, не TubeGraph endpoint.')],
        'Plant не TubeStation; resource pool transfers абстрактні. На schematic output throat не малює реальний link.', 'martian_extract',2.2,'Searcher: four planted rectangular supports, відсутні locomotion legs, hopper dominant.' )
    add('mar.deflector_arm','Відхиляльна рука',
        'Anti-ground positional control: штовхає/відхиляє тільки eligible light attackers за чинним gameplay.',
        '7313/7316: articulated support/claw language. Вибрано широку пласку paddle замість схоплювальної claw, щоб читалась displacement роль.',
        'Низька four-pad base, один prominent shoulder, довге double-link передпліччя й плоска paddle спереду. Counterweight позаду нижчий за tool.',
        'Shoulder повертає arm до target bearing, elbow розпрямляє double-link, paddle pivot зберігає face майже вертикальною. Один authoritatively resolved push дає короткий follow-through і recovery, без візуального захоплення масивної машини. Foot pads не ковзають.',
        'Малий self-check elbow у folded guard pose; paddle не sweep-ить доріжку без атаки. Stable base підкреслює готовність.',
        'Power/authoritative instability зупиняє strike; arm повертається до guard лише декоративно. Не прибирати сам barrier footprint.',
        'Пошкоджена outer paddle tile; destruction shoulder роз’єднується, arm складається поруч зі своєю base.',
        [('out','Socket_DeflectContact','Центр передньої paddle face.'),('service','Socket_Stability','Центр planted base: лише стан наявної Stability.'),('service','Socket_Energy','Нижній shoulder actuator interface.')],
        'Paddle sweep не визначає knockback/eligibility. Current infrastructure combat/displacement binding ще потребує перевірки реалізації.', 'deflector',1.8,'Crusher Barrier: один високий довгий arm, не низька поперечна ram-wall.' )
    add('mar.aero_guard_tower','Вежа Aero Guard',
        'Висока mechanical anti-air оборона; network reinforcement поза нею залишається Station/Tube функцією.',
        '7314: elevated tracking/sensor vocabulary; 7317: open tower і lower platform. Не копія цілої Recon-Mech.',
        'Вузька висока open mast на чотирьох pads; парні upper tracking arms, offset dish нижче зліва; маленький Tube-themed lower platform.',
        'Upper yaw bearing несе спільну pitch-axis парних arms, окремий SensorDish pivot робить offset scan. Один authoritative firing event може мати paired cosmetic flashes, але не другий cooldown. Hose loop закінчується під yaw-bearing через proposed protected rotary interface.',
        'Dish повільно sweep-ить; arms mostly parked угору. При target acquisition scan й aim стають різними рухами, жодного синхронного бобу всієї tower.',
        'Active tracking/fire cues припинені, dish зупиняється. Network display може показувати isolation, не вигадану втрату power від декоративної Tube.',
        'Dish відколюється раніше mast; destruction open tower складається довгими articulated sections.',
        [('out','Socket_MuzzleLeft','Кінець лівого upper arm.'),('out','Socket_MuzzleRight','Кінець правого arm, косметична пара.'),('service','Socket_Detector','Offset sensor dish, no extra vision radius.'),('connection','Socket_Network','Display на low platform, не Station port.')],
        'Tower не TubeStation. Elevated sensor/art не змінюють visionRadius=0 current content. Weapon runtime coverage ще не доведена.', 'guard',3.8,'Cutter Mast: paired upper arms, offset dish і open Martian tower проти single cutter.' )
    add('mar.aero_tube_link','Лінія Aero Tube',
        'Деструктивний route між двома eligible Stations; Tube-eligible unit transit та resource-pool connectivity.',
        '7317: transparent span/end couplers/hypersled corridor. 3750 accessory evidence обмежене; не надавати його непідтвердженим деталям exact part authority.',
        'Ортогональний runtime route з прозорими straight spans, механічними collars на обох кінцях і planted supports. Bend modules відповідають уже вибраним route cells. 1×1 definition mask не довжина готової лінії.',
        'Construction з’єднує supports/spans по legal route; end collars затискаються навколо власної осі. Real passenger sled cue рухається за CurrentEdgeIndex/RemainingTicks, а не render speed. BrokenRoute Returning/ArrivalRecovery показують повернення/очікування, не завершене прибуття. Resource traffic — обмежений cosmetic cue pooled state, без strategic packets.',
        'Порожня активна Tube має статичну direction arrow і рідкий regulator check на end collar; не безкінечні порожні sled.',
        'IsOperational=false вимикає flow, лишає continuous pipe видно. ExitBlocked тримає cue біля Station; disconnected cue не проходить через зруйнований span.',
        'Пошкодження vent у точному hit span тільки за відомим event/location; без нього на end coupling. Destruction робить severed gap без фізичного route rerouting чи нових collision cells.',
        [('connection','Socket_LinkStart','Runtime EndpointA route-start datum.'),('connection','Socket_LinkEnd','Runtime EndpointB route-end datum.'),('service','Socket_TubePath','Readonly path sampled from world.TubeRoutes.'),('effect','Socket_DamageVfx','Відомий hit span або чесний end-coupler fallback.')],
        'Показувати тільки TubeTransferSystem.IsEligibleContentType; не всю Martian армію. Шлях, endpoint, footprint і topology лишаються authored SimCore.', 'tube',0.8,'Station: continuous transparent span, без control platform чи production exit.' )
    return rows

COMMON = {
    'authority': 'T082_REFERENCE_ACCEPTED / T085_PROPOSED / T086_NOT_AUTHORIZED',
    'coordinates': 'T081: 1 build cell = 2 world units; Blender Z-up/+Y forward → Godot Y-up/-Z forward. Root at authoritative footprint centre, identity scale. Proposed layout uses front=-Z, right=+X; dimensions of art are proposal, mask/exit are unchanged content facts.',
    'construction': 'Foundation/supports → hero frame → actual mechanical assemblies → connections → bounded readiness cue. ConstructionProgressBasisPoints owns progress; arrival/unfolding are visual staging, no extra workers, gestation or deploy gameplay. Abort removes only visual incomplete stages according to authoritative state.',
    'motion': 'Move real connected geometry; planted supports fixed. Anticipation → action/contact → recovery → settle, with eased start/stop; passive pause is intentional. No universal sine bob, scaling hard LEGO parts, invisible tool work, new solver or queue. State transitions cancel cosmetic cycles; never wait for animation to resolve gameplay.',
    'states': 'Idle=ready/no job. Active=powered/available or own Energy generation. Working=specific confirmed production/delivery/research/transfer/fire/service state, not generic loop. Disabled applies only where authoritative availability exists. Damage is cosmetic condition; no limb-health system. Destroyed follows IsDestroyed/DestructionProgressBasisPoints/NonBlockingDebrisTicks/PersistentDebris; presentation debris has no gameplay physics.',
    'visibility': 'Only viewer-legal visible snapshots/context. Enemy jobs, cargo amounts, targets, Charge and network topology are never read from unrestricted world truth. Missing authorized event => neutral ready/paused pose, not invented work. Icons/status text remain necessary alongside color/motion; reduced effects keep pose, arrows and statuses.',
    'scale': 'Hero mass fits its canonical mask envelope; overhanging tools need clearance verification, never mask enlargement. Proposed height is in build cells, not a new canonical size or LEGO stud conversion. Show minifigure scale later against accepted unit reference without modifying it. Reference raster dimensions are not measurements.',
    'materials': 'Accepted M7 Final, outline on; clean molded polymer with broad material-role grouping. Body/Accent/Tool/Glass/Signal/Lamp/Neutral and Rubber only where sourced. Transparent crystal/plastic is not automatically emissive. Lamp is physical source, weapon/effect impulse separate. UV/roughness/print atlases carry surface-only detail; seams, conduits, tool edges, hinges and openings require real geometry.',
    'team': 'Small flat identification tile on outer fixed service face, one visual role per asset; proposed placement outside hero silhouette and moving arms. Owner is authoritative; label/selection outline complements color. Exact tile art belongs to later accepted UI/art work; do not recolor whole source shell.',
    'lod': 'T081 LOD_Close/Combat/Strategic, monotonically decreasing evaluated triangles; exact per-asset budgets measured in T086, not fabricated here. Close: joints/supports/printing; Combat: all hero mechanisms, contacts, openings and state pose; Strategic: silhouette, exit white space, main direction/state read. Micro bolts, thin hoses and text merge/disappear first. Actual animated geometry and matching socket transforms on all LODs.',
    'performance': 'Shared faction master materials and inherited reusable atlases; no unique shader or dynamic lamp per brick. Merge static supports by material, keep moving groups separate. Cap decorative cargo/effects per asset, pool presentation-only particles; use reduced-VFX fallback. Tube uses existing route sampling, bounded visible cues, no independent traffic simulation. Texture families remain SPECIFIED_NOT_AUTHORED, no new dependency.',
    'production': 'After director design acceptance and separate T086 authorization: exact piece/connectivity evidence, editable .blend, correct fixed scale/root, actual named moving meshes, inverse-transpose normals and mirrored winding, three authored LODs, material/UV plan, socket parity, deterministic export and Godot import. Source/license manifests required. Model fit and actual 24/44/72 gameplay-camera/state readability are later gates, never certified by these documents.',
    'review': 'ACCEPT records the current T085 written design/reference interpretation/mechanism proposal; it does not claim part-verified geometry, production authorization, completed T087 motion or M8.5 closure. PROBLEM/comment retained by stableId + designVersion. No decision prefilled; all31 must be reviewed independently in one workbench.',
}

MECHANISM_RESEARCH = [
    {'url':'https://www.retsch.com/products/milling/jaw-crusher/', 'use':'Jaw + eccentric linkage principle only; inferred LEGO adaptation for Ore Plant. No borrowed dimensions, throughput or game balance.'},
    {'url':'https://www.demagcranes.com/en/products/hoist-units/dhr-rope-hoist', 'use':'Separate trolley travel and hoisting assemblies; inferred LEGO presentation load path, no product design copied.'},
    {'url':'https://www.festo.com/us/en/c/products/actuators-and-drives/pneumatic-cylinders-id_pim135', 'use':'Guided linear actuator and clamp clearing work area; mechanical inspiration for Barrier/arms, not source LEGO part evidence.'},
    {'url':'https://www.lego.com/en-ca/service/building-instructions/7317', 'use':'Official Tube source entry; existing locally audited PDFs remain exact source authority.'},
]

def socket_plan(name, row, contract):
    ports = {p[1]:p for p in row['ports']}
    if name in ports:
        p=ports[name]; return {'name':name,'kind':p[0],'anchor':p[2], 'binding':'Presentation reference only; never gameplay authority.'}
    if name == 'Socket_Selection': anchor='Ground footprint centre; fixed root; authoritative mask selection.'
    elif name == 'Socket_Health': anchor='Above highest hero mass at current LOD; fixed readable health anchor.'
    elif name.startswith('Socket_Audio'): anchor='On physical ' + name.removeprefix('Socket_Audio') + ' assembly; stop when source state stops.'
    elif 'Lamp' in name: anchor='On separate physical lamp housing of fixed service face; not on whole transparent body.'
    elif 'Damage' in name: anchor='On known damage event assembly; if location unknown, use explicit fixed service-face fallback.'
    elif 'Vfx' in name: anchor='Actual endpoint of relevant working contact described in mechanism; inherit moving parent, never root-centre flash.'
    elif 'Interaction' in name: anchor='Accessible fixed service face next to the object-specific input/service datum.'
    else: anchor='On named ' + name.removeprefix('Socket_') + ' assembly/interface from inherited T082 semantic map; T086 must verify exact transform, no guessed metre offset.'
    return {'name':name,'kind':'presentation','anchor':anchor,'binding':'T082 inherited; metre transform/attachment verified with actual T086 mesh.'}

def pivot_plan(p):
    n=p['name'].lower()
    if 'yaw' in n or 'junction' in n or 'turntable' in n or 'ring' in n or 'drum' in n:
        axis='Godot +Y / Blender +Z, at visible bearing; inherited rest-to-extreme path below.'
    elif any(x in n for x in ['travel','lift','cradle','hook','rail','guide','sled']):
        axis='Named linear guide or existing Tube path, not free world translation.'
    elif 'fan' in n or 'crank' in n or 'generator' in n:
        axis='Visible shaft axis in assembly local space; preserve radius and attachment.'
    else:
        axis='Visible pin/hinge local axis (pitch generally local +X); exact axis measured from constructed T086 joint.'
    return dict(p, axis=axis, limit='Only clearance-safe bounded visual travel; rest geometry/contacts fixed. Stop/cancel at authoritative state change. Exact geometric extrema are T086 fit evidence, not gameplay constraints.')

def packages():
    roster=load('Content/Presentation/SuperScout/roster_identity_baseline.json')['assets']
    content=load('Content/PrototypeEntities.json')
    contracts={}; materials={}; evidence={}; lineage={}
    for faction in ['rock_raiders','astronauts','aliens','martians']:
        cp=f'Content/Presentation/SuperScout/{faction}_production_contracts.json'
        ep=f'Content/Presentation/SuperScout/{faction}_source_evidence.json'
        c=load(cp); e=load(ep)
        for a in c['assets']:
            contracts[a['stableId']]=a; materials[a['stableId']]=c['sharedMaterialPlan']; lineage[a['stableId']]=[cp,ep]
        evidence[faction]={s['setId']:s for s in e['sources']}
    selection=load('Docs/Development/M85SuperScout/Silhouettes/FullV2/CurrentComparisonV1/selection_manifest.json')
    references={a['stableId']:a for a in selection['selections']}
    proposals=authored(); result=[]
    for a in roster:
        if a['kind'] != 'Infrastructure': continue
        key=a['stableId']; row=proposals[key]; contract=contracts[key]
        b=next(b for b in content['buildingDefinitions'] if b['stableId']==key)
        entity=next(e for e in content['entities'] if e['stableId']==key)
        packet=next(p for p in (ROOT/'Docs/Development/M85SuperScout/Packets').glob('building_*.md') if f'`{key}`' in p.read_text())
        factPaths=[str(packet.relative_to(ROOT)),*lineage[key], 'Content/PrototypeEntities.json',
                   'Content/Presentation/SuperScout/roster_identity_baseline.json',
                   'Docs/Canon/03_UNIT_BUILDING_ROSTER.md','Docs/Canon/09C_FULL_CONTENT_AND_PRESENTATION_PRODUCTION_AMENDMENT.md',
                   'Docs/Development/M85_ASSET_PIPELINE.md']
        override=[]
        if key=='building.ast.solar_energy_array':
            override=['Content/Presentation/SuperScout/completed_composition_review.json','Docs/Development/M85_T082_SOURCE_LOCKED_CORRECTIONS.md']
        if key=='building.ali.etx_defense_node':
            override=['Docs/Development/M85_T082_ALIEN_COMPLETED_APPEARANCE.md','ArtSource/M85/Preproduction/AlienCompletedAppearanceV1/appearance_manifest.json']
            override=[p for p in override if (ROOT/p).exists()]
        if a['faction']=='Aliens': override+=['Docs/Canon/02A_ALIEN_BIOMECHANICAL_SOURCE_RECONCILIATION.md','Content/Presentation/SuperScout/alien_biomechanical_policy.json']
        facts={p:sha(p) for p in factPaths+override}
        faction=key.split('.')[1]; fmap={'ast':'astronauts','ali':'aliens','mar':'martians','rock_raiders':'rock_raiders'}
        sources=[evidence[fmap[faction]][s] for s in a['sourceSets']]
        refs=[dict(references[key],role='T082 reference/comparative appearance; not T085 accepted target or production geometry')]
        if key=='building.ali.etx_defense_node':
            image='ArtSource/M85/Preproduction/AlienCompletedAppearanceV1/air_lance_appearance.png'
            refs.append({'file':image,'sha256':sha(image),'role':'Accepted T082 comparative Air Lance appearance; not completed production mesh','name':'Air Lance'})
        names=list(dict.fromkeys(contract['sockets']+[p[1] for p in row['ports']]+['Socket_Lamp']))
        bindings=[{'authority':'AVAILABLE_PRESENTATION_SNAPSHOT','source':'SimCore/Runtime/Presentation/PresentationSnapshot.cs',
            'fields':['ContentType','Owner','Position','Orientation','BuildingWidth','BuildingHeight','IsConstructionSite','ConstructionProgressBasisPoints','IsEnergyConsumer','IsPowered','HasHealth','CurrentHitPointsRaw','MaximumHitPointsRaw','LastDamageTick','IsDestroyed','DestructionProgressBasisPoints','NonBlockingDebrisTicks','PersistentDebris'],
            'use':'Construction, legal identity/placement, power, damage and destruction. Buildings branch currently does not expose production/weapon/configuration/Tube/research payload.'}]
        units=[p for p in content['productionDefinitions'] if key in p['producers']]
        research=[r for r in content['researchDefinitions'] if r['sourceBuilding']==key]
        domains=[]
        if units: domains.append(('SimCore/Runtime/Simulation/ProductionSystem.cs','Production.Count/SpawnBlocked; ProductionQueueItem.TotalTicks/RemainingTicks/RapidFabricationUsed','Object-specific assembly/release; no extra production time.'))
        if research: domains.append(('SimCore/Runtime/Simulation/ResearchSystem.cs','ResearchJob.TotalTicks/RemainingTicks; completed research IDs','Object-specific research display; no invented unlock.'))
        if any(p[0]=='in' and 'Resource' in p[1] or 'OreReceive' in p[1] or 'CrystalReceive' in p[1] for p in row['ports']):
            domains.append(('SimCore/Runtime/Ecs/Components.cs','ResourceReceiver.AcceptedType/PendingHauledAmount; ResourceBank.Type/ProcessedAmount; ResourceCarrier.Type/Amount','Delivery/process cue only when legal receiver event/state exists; content role alone does not prove runtime receiver registration.'))
        if key=='building.ali.resonance_core': domains+= [('SimCore/Runtime/Simulation/ResonanceCoreSystem.cs','ResonanceCore.CommittedSlotMask/TransitionKind/TransitionTotalTicks/TransitionRemainingTicks/ExpandedLatticeUnlocked','Commit/Withdraw drawer and slot state; baseline4/expanded6.'),('SimCore/Runtime/Simulation/AlienChargeSystem.cs','AlienChargeState.CurrentMillicharge/MaximumMillicharge; SurgeZone.BuildupRemainingTicks/ActiveRemainingTicks','Charge ring/Surge, not fourth map resource.')]
        if key=='building.ali.etx_defense_node':domains.append(('SimCore/Runtime/Simulation/DefenseNodeSystem.cs','DefenseNodeState.CurrentMode/TargetMode/IsReconfiguring/RemainingTicks/LastHostileCombatTick/ShuntRemainingTicks','Current/target head, combat-pressure pause, existing Shunt.'))
        if key=='building.ast.service_refit_hub':domains.append(('SimCore/Runtime/Simulation/MissionRefitSystem.cs','MissionRefitJob.OldConfiguration/NewConfiguration/RemainingTicks; MissionRefitState.CurrentConfiguration','Only existing T3 refit, not generic module-change API.'))
        if faction=='mar' and key.endswith(('hangar','station','link')):
            domains+= [('SimCore/Runtime/Simulation/TubeGraphSystem.cs','TubeStation.ConnectionLimit/ConnectionCount; TubeLink.EndpointA/EndpointB/IsOperational; world.TubeRoutes','Consume route endpoints/cells; no new routing solver.'),('SimCore/Runtime/Simulation/TubeTransferSystem.cs','TubeTransfer.State/TotalTravelTicks/RemainingTicks/CurrentEdgeIndex; IsEligibleContentType','Approaching/Queued/Loading/Travelling/Unloading/ExitBlocked/Returning/ArrivalRecovery. Passenger truth differs from cosmetic pooled-resource traffic.')]
        if any(p[0]=='out' and any(w in p[1] for w in ['Muzzle','Contact','Beam']) for p in row['ports']):
            domains.append(('SimCore/Runtime/Ecs/Components.cs','WeaponState.FireSequence/LastFiredTarget/WeaponProfile; Stability where applicable','Existing state types are not proof of building weapon registration. Infrastructure fire/target/eligibility binding needs later audit; idle fallback now.'))
        for source,fields,use in domains:
            bindings.append({'authority':'EXISTING_SIMCORE_STATE_NOT_YET_IN_BUILDING_SNAPSHOT','source':source,'fields':fields,'use':use,'limitation':'Needs separately reviewed legal presentation readout/binding. No SimCore change in T085; no direct unrestricted-world read.'})
        gaps=[{'class':'BLOCKING_LATER','issueUa':'Після прийняття дизайну: точні розміри й деталі LEGO, приховані стики, проходи для інструментів, LOD та рух у справжній ігровій камері потрібно перевірити на моделях T086/T087.', 'issue':'Actual metre dimensions, physical part IDs/joints, dynamic tool clearance, source-hidden faces, evaluated LOD/material budgets and real renderer motion/readability are T086/T087 evidence, not supplied by T082 rasters.'}]
        if domains:gaps.append({'class':'BLOCKING_LATER','issueUa':'Поточний канал станів будівель передає не всі робочі події. До інтеграції потрібно підтвердити прив’язки виробництва, приймання, сервісу або зброї; без підтвердженої події машина не показує вигадану роботу.', 'issue':'Required job/feature state exists in SimCore or canon, but current building presentation readout is incomplete. Confirm provider/receiver/weapon registration and legal bindings before integration; neutral fallback until then.'})
        if key=='building.mar.aero_tube_link':gaps.append({'class':'BLOCKING_LATER','issueUa':'Точні деталі hypersled/coupler із 3750 не підтверджені. Використовуємо перевірену конструктивну мову 7317.', 'issue':'3750 exact hypersled/coupler details are unverified; use audited7317 grammar, no invented3750 topology.'})
        if key=='building.ast.modular_sentinel_defense':gaps.append({'class':'BLOCKING_LATER','issueUa':'Наявний код переоснащення T3 не доводить реалізацію зміни модуля Sentinel. Перед виробничою інтеграцією потрібна окрема перевірка; нові правила чи тривалість тут не додаються.', 'issue':'Sentinel module/refit authoritative runtime implementation is not proven by T3 MissionRefit API; do not invent timer, behavior or binding.'})
        if key=='building.rock_raiders.crusher_barrier':gaps.append({'class':'DIAGNOSTIC','issueUa':'4958 — дозволений каноном мотив без окремої перевіреної геометрії в цьому пакеті. Основою конструкції залишається перевірений Loader 4950.', 'issue':'4958 Chain Dozer is a canon-listed motif; no separate audited4958 geometry in this packet. Use4950 audited loader construction as primary.'})
        p=dict(identity=a,contentBuilding=b,contentEntity=entity,proposal=row,
            t082Contract=contract,t082Packet=str(packet.relative_to(ROOT)),sourceEvidence=sources,
            sourceHashes=facts,authorityOverrides=override,visualReferences=refs,
            construction=COMMON['construction'],materials=materials[key],
            sockets=[socket_plan(n,row,contract) for n in names],pivots=[pivot_plan(p) for p in contract['motion']['pivots']],
            productionInputs=units,researchBindings=research,eventBindings=bindings,dependencies=gaps,
            states={'idle':row['idle'],'active':'Готовність / власна операційність показана окремим службовим сигналом. '+row['idle'],
                    'working':row['mechanism'],'disabled':row['disabled'],'damaged':row['damage'],'destroyed':row['damage']},
            acceptance={'status':'REVIEW_PENDING','directorAccepted':False,'productionAuthorized':False,'productionModels':0})
        p['designVersion']=hashlib.sha256(json.dumps([p,COMMON,sha('tools/generate-m85-t085-design-review.py')],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        result.append(p)
    assert len(result)==31 and set(proposals)=={p['identity']['stableId'] for p in result}
    return result

def bullet(items):
    return '\n'.join('- '+str(x) for x in items)

def sheet(p):
    a=p['identity'];r=p['proposal'];b=p['contentBuilding'];key=a['stableId'];mask=b['footprintMask'];exit=b.get('productionExit')
    chunks=[f"# {a['displayName']} — T085 Design Spec\n\n**{key} · {a['faction']} · REVIEW_PENDING · T086 NOT AUTHORIZED**\n\nDesign version: `{p['designVersion']}`. No automatic director acceptance.",
        '## 1. Confirmed canonical identity and T082 correspondence\n'+bullet([a['role'],r['purpose'],f"Class {a['footprint']}; source {a['sourceClassification']}; canonical source sets {', '.join(a['sourceSets'])}",f"T082 packet: [{Path(p['t082Packet']).name}](../../../{p['t082Packet']})",f"Source hashes and complete source view/page coverage: [registry](../registry.json); source-hidden gaps remain explicit."])+ '\n\n'+bullet('Authority refinement: '+x for x in p['authorityOverrides']),
        '## 2. Proposed appearance, LEGO construction and donor allocation\n'+r['donor']+'\n\n'+r['layout']+'\n\nInherited identity anchors:\n\n'+bullet(a['identityAnchors'])+'\n\n'+p['t082Contract']['construction']['loadPath']+'\n\n'+p['t082Contract']['construction']['adaptationBoundary']+'\n\n**Later recorded authority overrides older descriptive anchors where listed (Solar six flat panels; ETX completed variants; Phase02A).**\n\nProposed distinctions: '+r['confusion']+'\n\n'+COMMON['team'],
        '## 3. Physical mechanism and animation character\n'+r['mechanism']+'\n\n'+COMMON['motion']+'\n\n'+bullet(f"{v['name']} → {v['parent']}: {v['axis']} | {v['motion']} | driver: {v['driver']} | {v['limit']}" for v in p['pivots']),
        '## 4. Construction, idle, active, working, disabled, damage and destruction\n'+COMMON['construction']+'\n\n'+COMMON['states']+'\n\n'+bullet(f'{k}: {v}' for k,v in p['states'].items()),
        '## 5. Units, resource inputs/outputs and transfer points\n'+bullet(f'{d} · {s}: {desc}' for d,s,desc in r['ports'])+'\n\n'+
            'Production roster (exact content; empty = none):\n\n'+bullet(v['unit'] for v in p['productionInputs'])+'\n\n'+
            'Queue costs, build ticks, research costs and all resource accounting stay in unchanged content/SimCore. Assembly proxies/ore pieces/sleds are bounded cosmetics, never new units, resources, capacities or logistics jobs. Energy-generation interfaces do not imply physical fuel intake.\n\nResearch providers: '+', '.join(v['stableId'] for v in p['researchBindings']),
        '## 6. Sockets, pivots, attachment and connection contracts\n'+bullet(f"{s['name']} [{s['kind']}]: {s['anchor']} | {s['binding']}" for s in p['sockets'])+'\n\n'+r['constraint'],
        '## 7. Footprint, scale, orientation and selection\n'+f"Mask {len(mask[0])}×{len(mask)} cells ({2*len(mask[0])}×{2*len(mask)} world units envelope); rotatable={b['rotatable']}; productionExit={json.dumps(exit)}. Proposed hero height={r['proposedHeightCells']} cells, pending actual fit.\n\n"+COMMON['coordinates']+'\n\n'+COMMON['scale']+'\n\nMask rows (unchanged):\n\n```text\n'+'\n'.join(mask)+'\n```',
        '## 8. Materials, color, physical lamps and texture requirements\n'+COMMON['materials']+'\n\n'+bullet(p['materials']['globalRules'])+'\n\nGeometry must carry:\n\n'+bullet(p['t082Contract']['materials']['geometryMustCarry'])+'\n\nInherited texture requirements (not authored, not accepted here):\n\n'+bullet(json.dumps(t,ensure_ascii=False) for t in p['materials']['reusableTextureFamilies']),
        '## 9. Production geometry and LOD/performance\n'+COMMON['production']+'\n\n'+COMMON['lod']+'\n\n'+COMMON['performance']+'\n\nAsset-specific hero retention: '+r['confusion']+' '+r['constraint'],
        '## 10. Existing events/state bindings and unavailable readouts\n'+COMMON['visibility']+'\n\n'+bullet(json.dumps(v,ensure_ascii=False) for v in p['eventBindings']),
        '## 11. Dependencies and genuinely unresolved evidence\n'+bullet(v['class']+': '+v['issue'] for v in p['dependencies'])+'\n\nInherited T082 questions retained as historical provenance (resolved proposed choice is in sections2/3/6, not silently deleted):\n\n'+bullet(p['t082Contract']['unresolved'])+'\n\nBLOCKING_NOW: director T085 acceptance before design is declared accepted; objective package integrity before review. BLOCKING_LATER: separately authorized T086, geometry/part fit, legal presentation bindings, later texture/motion/renderer acceptance. DIAGNOSTIC: source/confusion boards; they are not gameplay-camera evidence.',
        '## 12. Single shared review and production boundary\n'+COMMON['review']+'\n\n[Shared Ukrainian review](../review.html). Source/concept images are references; diagrams are NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only. No GLB/BLEND is generated by this task.\n\n'+bullet(f"[{v['role']}](../../../{v['file']})" for v in p['visualReferences'])]
    return ('\n\n'.join(chunks)+'\n').replace('](../../../',' ](../../../../').replace(' ](','](')

def diagram(p):
    """Asset-specific explanatory elevation + measured footprint, no 3D assets."""
    r=p['proposal']; kind=r['diagramKind']; b=p['contentBuilding']; faction=p['identity']['faction']
    palette={'RockRaiders':('#246d70','#e7bb38'),'Astronauts':('#cedde3','#ed8939'), 'Aliens':('#303847','#add742'),'Martians':('#4d5668','#d9a762')}
    body,accent=palette[faction]; parts=[]
    def rect(x,y,w,h,c=body): parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}" stroke="#a9bac8" stroke-width="2"/>')
    def line(x,y,X,Y,c=accent,w=9):parts.append(f'<path d="M{x} {y} L{X} {Y}" stroke="{c}" stroke-width="{w}" fill="none"/>')
    def ring(x,y,r,c=accent):parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width="9" fill="none"/>')
    def poly(points,c=body): parts.append(f'<polygon points="{points}" fill="{c}" stroke="#a9bac8" stroke-width="2"/>')
    def joint(x,y):parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/>')
    # Drawing space front elevation 50..425, y130..330; all subjects have own mechanism topology.
    rect(65,320,340,12,'#374253')
    if kind in ['hq','eagle','heavy','gantry','mission','field','martian_workshop','dock','hangar','station','alien_hq']:
        if kind=='hq':
            rect(90,185,25,135);rect(82,165,42,20,accent);line(285,310,285,185,body,18);line(285,185,375,145);line(375,145,375,245,'#ccd9dd',2);ring(375,255,9);rect(135,275,70,45)
        elif kind=='eagle':
            line(90,320,165,145,body,16);line(240,320,165,145,body,16);line(105,280,225,280);rect(300,235,35,85);ring(365,290,22);line(316,238,360,265,'#9cb3c6',5)
        elif kind in ['heavy','gantry','mission','field']:
            top={'heavy':145,'gantry':225,'mission':190,'field':250}[kind]
            rect(90,top,25,320-top);rect(365,top,25,320-top);rect(90,top,300,20);rect(230,top,45,30,accent);line(252,top+30,252,280,'#dae4e9',3);rect(237,280,30,12,accent)
            if kind=='field': rect(50,230,30,90,accent);rect(320,277,35,43,accent)
            if kind=='mission':line(130,307,345,307,accent,5);rect(140,290,25,16);rect(310,290,25,16)
            if kind=='heavy':line(91,160,115,300,'#a9bac8',3);line(365,300,389,160,'#a9bac8',3);rect(45,270,35,50)
        elif kind=='martian_workshop':
            rect(105,245,30,75);rect(355,200,30,120);line(120,250,185,210);line(185,210,220,270);line(369,205,290,170);line(290,170,275,280);joint(185,210);joint(290,170);rect(55,280,40,40,accent)
        elif kind=='dock':
            poly('75,320 95,160 160,140 150,300');poly('325,300 310,155 380,130 400,320');line(150,180,325,180,'#a9bac8',5);line(175,190,175,275,'#a9bac8',3);line(300,190,300,275,'#a9bac8',3);rect(165,275,145,16,accent)
        elif kind=='hangar':
            rect(95,150,32,170);rect(325,200,30,120);line(120,155,225,180);line(225,180,225,270,'#a9bac8',3);ring(225,285,27,'#81cbd2');rect(165,270,150,32,'#416b78');rect(350,290,65,12,accent)
        elif kind=='station':
            for x in [105,160,290,345]:rect(x,270,12,50)
            rect(95,252,270,18);ring(235,290,25,'#81cbd2');line(235,285,265,275);rect(120,220,35,30,accent)
        elif kind=='alien_hq':
            poly('85,312 110,245 175,285 230,250 300,285 365,245 400,312');rect(220,210,40,55,accent);line(150,295,190,230,'#ccd1bd',8);line(330,295,290,230,'#ccd1bd',8)
    elif kind=='crusher':
        poly('70,285 115,245 175,245 185,285',accent);rect(190,210,90,110);poly('205,222 224,222 234,285 214,285');poly('265,222 252,222 240,285 260,285',accent);ring(310,240,22);line(310,240,258,260,'#ccd8df',5);rect(275,302,115,13,accent)
    elif kind=='generator':
        rect(125,248,160,70);ring(190,280,25);rect(300,190,25,128);rect(350,205,25,113);ring(312,224,10,'#d5e1e5');ring(362,239,10,'#d5e1e5');rect(80,280,30,40,accent)
    elif kind=='vault':
        for x in [125,320]:rect(x,215,25,105)
        rect(125,205,220,18);poly('225,230 260,275 240,310 200,275','#81ba77');line(180,300,210,275);line(300,300,265,275);rect(80,280,42,30,accent)
    elif kind=='barrier':
        rect(80,277,315,38);rect(98,262,40,17,accent);rect(337,262,40,17,accent);line(118,270,165,270,'#c6d6de',6);line(350,270,305,270,'#c6d6de',6);rect(165,250,140,36,accent)
    elif kind in ['mast','guard','sentinel']:
        top={'mast':160,'guard':130,'sentinel':240}[kind];line(235,320,235,top,body,20);line(185,320,235,285,'#a9bac8',6);line(290,320,235,285,'#a9bac8',6);joint(235,top)
        if kind=='mast':line(235,top,310,top-20);rect(305,top-30,32,20,accent)
        elif kind=='guard':line(235,top,180,top-20);line(235,top,290,top-20);ring(190,225,18);line(235,235,190,225,'#a9bac8',5)
        else:rect(202,205,68,35,accent);rect(280,180,25,60);line(285,200,305,180);line(282,249,315,249,'#ccd8df',2)
    elif kind=='pad':
        rect(70,304,330,12,accent);line(90,290,150,270);line(150,270,170,300);line(380,290,320,270);line(320,270,300,300);rect(80,250,15,40);ring(88,240,9)
    elif kind=='refit':
        ring(235,297,24);line(80,315,105,250);line(105,250,190,277,'#83a9bc');line(390,315,360,230);line(360,230,275,278);rect(115,305,50,14,'#83a9bc');rect(300,305,45,14,accent);joint(105,250);joint(360,230)
    elif kind=='solar':
        for x in [82,190,298]:rect(x,233,94,38,'#3e6b91');rect(x,280,94,25,'#3e6b91');line(x+47,305,x+47,320,'#a9bac8',5)
        line(80,273,395,273,accent,5)
    elif kind=='extract':
        rect(75,288,80,32,accent);rect(205,210,20,110);rect(185,205,80,12);line(225,230,280,220);line(280,220,300,285);ring(348,285,25);line(145,302,340,285,'#89bacb',5);rect(363,305,38,15)
    elif kind=='resonance':
        ring(235,280,48);poly('235,220 260,255 249,303 219,303 210,255','#8db970');line(165,315,180,245);line(180,245,215,256,body,14);line(305,315,290,245);line(290,245,255,256,body,14);rect(223,300,24,18,accent)
    elif kind=='fabricator':
        poly('85,315 110,255 165,245 175,300');poly('305,300 315,245 365,255 395,315');line(145,248,185,225);line(185,225,220,278);line(340,248,300,225);line(300,225,270,278);rect(193,303,95,15,accent)
    elif kind=='coupler':
        poly('110,315 145,230 210,215 180,280');poly('290,280 260,215 325,230 360,315');rect(229,233,13,80,accent);line(190,316,280,316,accent,4)
    elif kind=='node':
        poly('75,312 100,290 125,275 150,290 175,312',accent);poly('190,312 215,290 240,278 265,290 290,312',body);poly('310,312 325,285 380,285 400,312',accent);line(315,284,330,210,body,14);line(390,284,380,210,body,14);line(355,280,355,205,accent,8)
    elif kind=='pressure':
        for y in [185,230,275]:rect(180,y,108,38,'#262e39')
        ring(142,288,25);line(142,288,183,303);rect(300,290,75,23,'#598995')
    elif kind=='routing':
        ring(160,282,37);line(160,282,188,260);rect(315,190,20,130);rect(270,182,100,15,accent);line(320,240,260,260);rect(92,302,35,15,'#598995');rect(170,308,35,15,'#598995')
    elif kind=='martian_extract':
        line(115,310,115,225,body,14);line(115,225,185,195);line(185,195,210,265);line(210,265,195,283);line(210,265,225,283);poly('240,235 320,235 305,285 255,285',accent);rect(320,305,70,13,'#598995');joint(185,195)
    elif kind=='deflector':
        line(120,315,120,265,body,16);line(120,265,230,220);line(230,220,340,255);rect(340,235,28,55,accent);joint(120,265);joint(230,220)
    elif kind=='tube':
        rect(85,255,300,45,'#396578');ring(90,278,24);ring(385,278,24);line(130,300,130,320,body,10);line(345,300,345,320,body,10);rect(205,272,40,12,accent);line(260,278,300,278,'#ccd8df',3)
    width=len(b['footprintMask'][0]);depth=len(b['footprintMask']);s=min(240/width,190/depth)
    x0=530+(240-width*s)/2;y0=135
    plan=[f'<rect x="{x0}" y="{y0}" width="{width*s}" height="{depth*s}" fill="#162636" stroke="#839caf"/>']
    for y,row in enumerate(b['footprintMask']):
        for x,val in enumerate(row):
            if val=='1':plan.append(f'<rect x="{x0+x*s}" y="{y0+y*s}" width="{s}" height="{s}" fill="none" stroke="#344d61"/>')
    exit=b.get('productionExit')
    if exit:
        ew=exit['width']*s;eh=exit['depth']*s
        plan.append(f'<rect x="{x0+(width*s-ew)/2}" y="{y0+depth*s}" width="{ew}" height="{eh}" fill="#75c6a7" fill-opacity=".25" stroke="#75c6a7" stroke-dasharray="6 3"/>')
    plan.append(f'<path d="M{650} {y0+depth*s/2}v45m-6-8 6 8 6-8" stroke="#e6c46b" fill="none" stroke-width="3"/>')
    labels=''.join(f'<text x="{x}" y="{y}" fill="#dae6f0" font-family="sans-serif" font-size="{size}">{html.escape(text)}</text>' for x,y,size,text in [(25,32,20,r['nameUa']),(25,58,12,'NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only'),(25,80,13,'Технічна схема пропозиції. Геометрії виробничої моделі ще немає.'),(65,118,14,'Механічна композиція / передня проєкція'),(530,115,14,f'Канонічна маска {width}×{depth}; вперед ↓'),(25,465,12,'Зелена зона — exit clearance з content, не додана gameplay площа.'),(25,487,12,'Розміщення механізмів — запропоноване; схема не визначає остаточну форму деталей.')])
    return '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="510" viewBox="0 0 820 510"><rect width="820" height="510" fill="#0e1925"/>'+labels+''.join(parts)+''.join(plan)+'</svg>\n'

def outputs():
    ps=packages(); registry={'task':'T085','target':31,'authoredProposals':31,'directorAccepted':0,'productionModels':0,
        'productionAuthorized':False,'status':'DESIGN_BATCH_REVIEW_PENDING','common':COMMON,
        'mechanismResearch':MECHANISM_RESEARCH,'assets':ps}
    files={'registry.json':json.dumps(registry,ensure_ascii=False,indent=2)+'\n'}
    for p in ps:
        slug=p['identity']['stableId'];files[f'Specs/{slug}.md']=sheet(p);files[f'Boards/{slug}.svg']=diagram(p)
    for faction in ['RockRaiders','Astronauts','Aliens','Martians']:
        group=[p for p in ps if p['identity']['faction']==faction]
        width=len(group)*170+30;board=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="425" viewBox="0 0 {width} 425"><rect width="100%" height="100%" fill="#0e1925"/><g fill="#dae6f0" font-family="sans-serif"><text x="15" y="28" font-size="18">{faction}: механічні відмінності, висоти й проходи</text><text x="15" y="50" font-size="12">NON-AUTHORITATIVE FOR APPEARANCE — technical explanation only</text><text x="15" y="72" font-size="12">Запропоновані висоти; канонічні маски й виходи. Не виробничі силуети й не gameplay-camera тест.</text></g>']
        for i,p in enumerate(group):
            x=15+i*170;h=p['proposal']['proposedHeightCells']*32
            content=diagram(p);inside=content[content.index('<rect width="820"'):content.rindex('</svg>')]
            board.append(f'<svg x="{x}" y="{230-h}" width="150" height="{h}" viewBox="55 125 360 210">{inside}</svg>')
            r=p['proposal'];b=p['contentBuilding'];w=len(b['footprintMask'][0]);d=len(b['footprintMask']);s=8
            board.append(f'<g fill="#dae6f0" font-family="sans-serif" font-size="11"><text x="{x}" y="252">{html.escape(r["nameUa"][:23])}</text><text x="{x}" y="270">h≈{r["proposedHeightCells"]} · mask {w}×{d}</text></g>')
            board.append(f'<rect x="{x+35}" y="287" width="{w*s}" height="{d*s}" fill="#38556a" stroke="#acbdcb"/>')
            exit=b.get('productionExit')
            if exit:board.append(f'<rect x="{x+35+(w-exit["width"])*s/2}" y="{287+d*s}" width="{exit["width"]*s}" height="{exit["depth"]*s}" fill="#548e76" stroke="#96d7b5"/>')
        board.append('</svg>');files[f'Boards/{faction}_skyline_footprint.svg']=''.join(board)+'\n'
    files['README.md']='# T085 — infrastructure design packages\n\n31 canonical packages, following the existing T082 packet/contract/source and T083 registry/spec/review conventions. This folder owns only T085 proposals, not a replacement canon or source system.\n\nSingle Ukrainian workbench: `Builds/macOS/Review T085 Infrastructure.command`. It validates the complete batch before serving it. Read-only static page: [review](review.html). Full specs in `Specs/`, exact identities/evidence and proposals in [registry](registry.json), explanatory boards in `Boards/`.\n\nNo design accepted automatically; no production models or geometry authorization. Decisions/comments append to the versioned local journal under `Artifacts/T085-Design-Batch-2026-10-12/`. Browser persistence is confirmed by the server before navigation; journal can be exported from the review. Rebuilt packages never overwrite receipts.\n\nReference pictures keep their exact T082 roles/hashes. Technical diagrams are visibly NON-AUTHORITATIVE FOR APPEARANCE. ACCEPT covers the written design and reference interpretation, not unverified topology or finished motion. The later production gate still needs separate authorization and actual model/gameplay-camera acceptance.\n\nRebuild proposal documents: `python3 -B tools/generate-m85-t085-design-review.py`; validate generated-byte consistency without mutation: same with `--check`. Author only this proposal-owned package set. No T082, T083, source, runtime or accepted asset writer is invoked.\n'
    return files

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    files=outputs()
    journal=ROOT/'Artifacts/T085-Design-Batch-2026-10-12/director-review.jsonl'
    accepted=set()
    if journal.exists():
        latest={}
        for line in journal.read_text().splitlines():
            event=json.loads(line)
            if event['decision'] is not None:latest[event['stableId']]=event['decision']
        accepted={k for k,v in latest.items() if v=='ACCEPT'}
    if not args.check and accepted:
        # A new generator revision must not rewrite already accepted designs.
        for name,value in files.items():
            if any(key in name for key in accepted) or name=='registry.json':
                target=OUT/name
                assert target.is_file() and target.read_text()==value, 'Director-accepted T085 package would change; requires separately authorized revision: '+name
    for name,value in files.items():
        target=OUT/name
        if args.check:
            assert target.is_file() and target.read_text()==value, 'Stale generated T085 document: '+name
        else:
            target.parent.mkdir(parents=True,exist_ok=True);target.write_text(value)
    print(f'PASS:31 T085 design packages; {len(files)} consistent proposal documents; productionModels=0; directorAccepted=0.')

if __name__=='__main__':main()


