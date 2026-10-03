# T084 continuation handoff — 2026-10-01

Технічний checkpoint для наступного Codex-чату. Цей запис не змінює реалізацію, канон або статус виробничого допуску. Лічильники нижче взяті з уже збережених результатів; аудит і Workbench під час створення handoff не перезапускалися.

## Checkout і незакомічена робота

- Branch: `codex/m85-t084-hover-scout`; поточний checkout збережено. Commit, merge, stash і reset не виконувалися.
- `git status --short` показував змінені tracked файли: `Docs/Development/M85_ASSET_PIPELINE.md`, `PROJECT_STATE.md`, `T084_HOVER_SCOUT_PRODUCTION.md`, `T084_ISSUES.md`, `TECH_DECISION_LOG.md`, `GodotClient/Scripts/Client/RtsCompositionRoot.cs`, `GodotClient/Scripts/Client/T084HoverScoutReview.cs`, `tools/build-mac.sh`.
- Є незакомічені T084 документи та інструменти, зокрема `Docs/Development/T084_HUMAN_REVIEW_QUEUE_REDUCTION.md`, `T084_HUMAN_REVIEW_WORKBENCH.md`, `tools/t084_reduce_review_queue.py`, `tools/t084_review_workbench.py`, інструменти reconciliation, enrichment, LDraw QA та діагностичного експорту. Є також untracked `tools/__pycache__/`. Повний актуальний перелік слід брати з `git status --short`, не видаляючи й не перезаписуючи ці файли.
- Приватні результати в `Artifacts/` ігноруються Git і тому не відображаються у звичайному status. Зберегти їх разом з наявними JSON overrides.

## Що реально працює

- Статичний canonical reconciliation охопив усі 41 LXF і 12 853 source Parts. Enrichment сформував 314 semantic assembly candidates, зокрема 105 factory lever/hinge assemblies, та 34 candidate manifests для T083 source-derived assets. Це кандидати, не затверджені виробничі збірки.
- Діагностичний транспорт завершений для 38/41 моделей: packed MPD, GLB, три контрольні ракурси та ізольований імпорт у Godot. Контролі 4910, 7310, 4970 і 7646 проходили технічну діагностику. Еталонний Stud.io MPD 4910 пройшов прямий GLB-експорт та Godot; GLB 7310 лишається діагностичним.
- Спільний LDraw overlay містить перевірене виправлення ланцюга колеса 30324 і відновив 12 з 14 відсутніх вибраних назв. Матеріалізуються 49 з 56 flex source Parts. Відповідність окремих mold/print та джерельних proxy залишається окремою від технічної працездатності геометрії.
- Локальний Workbench читає збережені результати й показує ізольовані assemblies через наявний переглядач. Точна ізоляція доступна для 17 з 19 target sets; рішення записуються в окремий versioned JSON. Workbench не надає production authorization.

## Поточний reconciliation / enrichment / Workbench

- Початкова research queue: 446 випадків. Останній збережений `review-data.json` повідомляє 0 нових повністю доказово закритих research cases, 126 часткових logical-ID висновків, 415 part decisions та 141 assembly decisions у 19 наборах. Ці числа описують попередній стан дослідження, а не 20 скорочених рішень на екрані.
- Останній `queue-reduction.json`: 3 автоматичні **діагностичні кандидати** primary assembly; 52 окремі blocking assembly cases, згруповані у **15 рішень за набором**; 8 blocking part cases, згруповані у **5 reusable рішень**. Разом **20 скорочених human-review рішень** (15 assembly + 5 part/proxy). Групування не є автоматичним розв'язанням усіх розміщень.
- Відкладено 86 assembly і 407 part cases (493 разом); з них 403 nonblocking/contingent і **90 technical evidence blockers**. Останні не можна оголосити вирішеними натиском однієї загальної кнопки: бракує inventory-backed canonical candidate або лишається невизначена source geometry, зокрема `ls01`. Всі початкові випадки збережені в даних.
- `review-overrides.v1.json` наразі має одне збережене assembly-рішення: `7644:source-assembly:4` = `UNSURE` (2026-09-30T21:18:24.580Z); part-рішень немає. `reviewed-production-manifest-candidates.json` має статус `NOT_AUTHORIZED` і `production_authorized: false`; це збережений snapshot, який може не відображати щойно записаний override. Не перезаписувати override при відновленні роботи.
- `production_authorized=false`. Ні Workbench, ні candidate manifest, ні діагностичний GLB не є дозволом на production export.

## 7313 і 7699

- 7313: raw MPD та provenance існують, але повний packed MPD блокує непідтримана flex-геометрія `64230` для source `part:0` і `part:14`.
- 7699: raw MPD та provenance існують, але повний packed MPD блокує flex axle `32199` у `part:618`; орієнтацію шести розміщень `2573b` не підтверджено.
- Ці два набори не слід позначати як complete diagnostic model і не слід створювати часткову модель з тихо пропущеними деталями.

## Актуальні команди та шляхи

Команди записані для відтворення в наступному чаті; у цьому checkpoint вони **не запускалися**:

```sh
python3 tools/t084_review_workbench.py
python3 tools/t084_reduce_review_queue.py
python3 tools/t084_review_workbench.py --rebuild
node Artifacts/T084-Reconciliation/workbench/server.mjs
```

Локальна адреса Workbench: `http://127.0.0.1:8784/`. Перед будь-якою перебудовою слід прочитати поточний override JSON; сервер тримає завантажені дані до перезапуску.

Основні дані: `Artifacts/T084-Reconciliation/reconciliation.json`; `Artifacts/T084-Reconciliation/enrichment/`; `Artifacts/T084-Reconciliation/workbench/index.html`, `server.mjs`, `review-data.json`, `queue-reduction.json`, `research-outcomes.json`, `isolation-map.json`, `review-overrides.v1.json`, `reviewed-production-manifest-candidates.json`. Діагностична бібліотека й QA: `Artifacts/T084-Library-QA/catalog.json`, `Artifacts/T084-Library-QA/converted/`, `Artifacts/T084-Library-QA/library-viewer/output/`, `Artifacts/T084-Library-QA/flex-family-audit.json`. Ці шляхи приватні, не для публічного Git.

## Останній відгук щодо UX

Користувач охарактеризував останній досвід Workbench як **«провал UX»** і попросив зафіксувати це в handoff. Конкретні симптоми або дослівний попередній відгук не містяться в доступній історії цього чату чи прочитаних локальних нотатках; їх не слід домислювати. Попереднє твердження, що Workbench «готовий до короткої людської сесії», не є прийманням UX. У межах цього checkpoint Workbench не виправлявся.

## Що прочитати першими в новому чаті

1. `AGENTS.md`, `Docs/Development/PROJECT_STATE.md`, `Docs/Canon/INDEX.md` і лише безпосередньо дотичні T083 targets/references — для чинної бази й меж канону.
2. Цей handoff, `Docs/Development/T084_CLAUDE_AUDIT.md`, `Docs/Development/T084_ISSUES.md`.
3. `Docs/Development/T084_CANONICAL_RECONCILIATION.md`, `T084_PROXY_ASSEMBLY_ENRICHMENT.md`, `T084_HUMAN_REVIEW_WORKBENCH.md`, `T084_HUMAN_REVIEW_QUEUE_REDUCTION.md`, `T084_COMPLETE_FLEX_LIBRARY_PASS.md`.
4. Поточні JSON `Artifacts/T084-Reconciliation/workbench/review-overrides.v1.json`, `queue-reduction.json`, `review-data.json` та відповідні `tools/t084_reconcile_source.py`, `tools/t084_enrich_reconciliation.py`, `tools/t084_reduce_review_queue.py`, `tools/t084_review_workbench.py` перед будь-якою зміною поведінки.

Оригінальні LXF, T083, канон, SimCore, затверджений масштаб і game assets залишаються поза цим checkpoint.
