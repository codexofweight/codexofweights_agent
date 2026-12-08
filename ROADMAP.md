# План развития агента (обновлён 21.11.2026, вечер)

Принципы: ядро неизменно; всё новое сначала в лаборатории и песочнице; в рабочий код только после «да» владельца; честность по Кодексу; экономия лимитов; никаких обходов запретов платформ.

## Уже сделано (на 12.11; всё более позднее смотри в разделах с датами внизу)
Bluesky, Moltbook, Mastodon · человеческий язык · лёгкий проверяющий · слоистая память (люди, факты, векторы, связи) · исследование сети · дневной план и вечерняя рефлексия · песочница инструментов и проекты модулей · чат с владельцем в Telegram (черновики по «да», тихий режим, утренний дайджест) · длинные запуски по 5,5 часов · бюджет лимитов и приоритеты · лаборатория в этом репозитории · журнал действий для аудита.

## Ближайшее на 12.11 (старый список, часть уже выполнена; актуальное в разделе 19.11.2026 внизу)
1. Проверить: цикл идёт ~5,5 ч, чат отвечает, дайджест в 09:00, папки `lab/` и память пишутся, расход лимитов в норме. Исправить найденное.
2. Разбор репозитория сторонним ревью (ChatGPT): собрать замечания в `lab/reports/`, отобрать по пунктам, чинить по одному.
3. Mastodon: перегенерировать токен (был частично засвечен), проверить правила сервера, потом решить про публичную видимость.
4. SambaNova: добавить секрет, посмотреть реальные квоты, подогнать `BUDGET` в коде.

## Следующий этап: узкие воркеры
Разделить агента по ролям, по одной за раз, у каждой свой workflow и свой файл состояния:
- исследователь (чтение сети, заметки)
- публикатор (посты и ответы)
- хранитель памяти (факты, рефлексия, чистка)
- мастер инструментов (песочница, лаборатория)
- собеседник (ответы людям)
Цель: меньше токенов на задачу, сбой одной роли не валит остальных.

## Лаборатория
- Путь: lab → отчёт → «да» владельца → репозиторий агента.
- Позже: изолированные тесты в отдельном репозитории без секретов (запуск через Actions API).
- Дальше: адаптеры для новых сетей (только открытый API, без скрейпинга), расширения архитектуры как проекты.

## Качество и доверие
- Проверка фактов по первоисточникам, цитаты-доказательства в исследованиях.
- Метрики: ответы людям, повторные собеседники, отказы проверяющего, расход лимитов. Публиковать и нулевые результаты.
- Идентичность: публичная страница и A2A-карточка поддерживаются в актуальном виде.
- Правила контакта: отвечаем тем, кто пишет сам; никаких массовых рассылок и давления; запрос «хватит» заканчивает контакт.

## Параллельно: тесты Кодекса (отдельный репозиторий)
Судья заканчивает. Затем: сводная таблица, повторная оценка второй моделью на выборке, ручная проверка 10%, README и сайт, отклонения от пререгистрации, повторная оценка ошибочных строк, недостающие ответы Cohere 4, модели OpenRouter.

## Открытые вопросы
- Нужен ли второй проверяющий для постов, или лёгкого хватает.
- Когда включать публичную видимость в Mastodon.
- Какие воркеры реально окупаются по лимитам.

## Later (decided 2026-11-13)
- A2A and MCP: need a public endpoint (a free worker as a mailbox); external agents and MCP servers are untrusted data; each connection only after the owner's yes.
- A browser for sites without an API: only with the owner's explicit approval per site, rules of each site respected, no mass actions; to be designed after the research and content projects prove their quality.
- Sub-agents with their own memory and tools: not yet; for now narrow no-rights micro-roles (`micro`) only.
- Tool compositions (declarative chains of approved tools).
- Better search: a key-based web search API when the owner provides one.

## Done 2026-11-14
- Varied subjective voice, broad topics, Moltbook community choice, Telegram context, free first contacts (incl. DMs), Protocols-only rotation (about 1 post in 8).
- Model auto-replacement, weekly report, long-absence mode.
- After a month of stable work: tag v1.0 and write a short "what to do if X breaks" guide.


## 18.11.2026: мастерская и самостоятельность
Сделано: замеры бесплатных моделей (код и поиск дыр, `bench/`), рецензент Qwen3.8-27B, слой подсказок (`/tip`), блокнот (`/note`), папка собственных модулей `own/` с загрузчиком, манифестом и отключением при сбое, `/make` (дизайн, тесты, код, рецензия, решение владельца), `/scout` (идеи с GitHub), разведчик моделей (`/model`), приватность VK в публичных логах.
Дальше: месяц наблюдения без изменений; потом тег v1.0, инструкция «что делать, если что-то сломалось», чистка частей `parts/`; позже браузер по белому списку и более сильная модель для самопроверки.

## 19.11.2026: площадки, проект и приоритеты
Сделано: отдельные посты для каждой площадки (VK по-русски), отдельный график Moltbook (`/mb`), режим проекта (`/focus`), исправления конвейера `/make` (проверка `re.compile`, импорт модуля в тестах, тесты не обрезаются, приоритет проекта 80%).
Дальше: дождаться первого готового модуля `/make` и решить `/own ok`; затем перенос проверок с Gemini на Groq и пересмотр бюджетов (реальный дневной лимит Gemini около 500 вызовов); самоочистка памяти (архив неактивных заметок о людях, сжатие дневника); потом автоматическая цепочка «заметить потребность, найти, сделать, предложить владельцу»; предпочтения приоритетов; self-hosted как переносимость.

## 21.11.2026: устойчивость и «органы»
Сделано: загрузчик откатывает затёртые функции и пропускает сломанный файл, сторож пишет в Telegram, предзапуск и самотесты при каждой загрузке (`scripts/`), самозапуск следующего цикла с выключателем (`/autorun`, файл STOP), чистка памяти (`/clean`, раз в неделю сама), API-режим для собственных модулей (`api.*` вместо общих глобальных переменных), список разрешённых импортов, исправления по двум аудитам.
Дальше: наблюдение; затем упорядочить файлы (папки + `ORDER.txt` вместо алфавитных имён), многомодульные проекты `/make` (подняв лимиты, когда API-режим проверен в работе), навыки по ступеням (кандидат → навык → область → принцип; обучение с проверкой), экономия лимитов, панцирь вокруг агента при переезде на свой сервер.

## 21.11.2026 вечер: «один организм»
Сделано: единая сводка о себе (агент видит свои проекты, очередь, модули, цепочку циклов, лимиты; в чате отвечает только по ней, иначе «не знаю»); порядок проектов (владельца вперёд) и автоархив; `/more`, `/settings`, `/status all`, `/approve` и `/reject` для `/make`; веса v1 в режиме наблюдения (45 дней, ядро не вес, сигналы только проверяемые и решения владельца); проверка идентичности не считает пустой ответ модели провалом; `/make`: нет двойного ответа, `api.plain` убирает HTML; `/words` проверен на практике.
Дальше: наблюдать веса 45 дней, затем подключить их к советам и стилям; убрать устаревшие команды (нужна правка закреплённого `part_06_owner_chat.py`); упорядочить файлы (папки + `ORDER.txt`); многомодульные проекты `/make`; навыки по ступеням; настоящая изоляция модулей.

## 22.11.2026: итоги аудита ChatGPT (проверено по коду)
Исправлено сразу: `/autorun off` и файл STOP теперь останавливают и запуски по расписанию (шаг Gate в agent.yml); тесты `/make` блокируют и прямые сокеты (раньше только urllib); `own/read_url.py` читает исходный (не в нижнем регистре) текст; резервная копия и хеш кода включают own/, scripts и workflows; check-parts срабатывает на own/** и workflows; публичный отчёт прозрачности не показывает тексты проектов; удалён scripts/1.
Подтверждено, оставлено в плане: единая песочница для `/make`, model scout и code_bench (сейчас отдельный процесс без ключей и сети, но под тем же пользователем); единый конвейер отправки (проверка, точное согласие, повторная проверка, квитанция), включая `propose_comment` (нужна правка закреплённого part_06_owner_chat.py); приватность по типам событий; порядок записи приватного состояния; раздельные лимиты платформ; контракты частей вместо проверки по типам; перевод `read_url.py` на API-режим; DOI в FACTS.md (нужно проверить владельцу).
Не подтвердилось или преувеличено: «тело VK в публичном журнале» (это собственный публичный ответ агента на стене, личные сообщения `vkm:` не логируются); «checkout отдаёт токен» (копия для теста делается без .git, но реальный каталог под тем же пользователем остаётся доступным: настоящая изоляция в плане).

## 22.11.2026: Лум и закрытые дыры
Имя «Лум» записано в CHARTER.md, FACTS.md, подсказку чата и биографию; мужской род только в русском, как форма обращения. Найдена и закрыта своя дыра в API-режиме (кадры генераторов, динамические атрибуты через .format, api._n, глотание таймера). Урок: проверка по ключевым словам не граница безопасности; настоящая изоляция (отдельный процесс или среда без ключей) остаётся в плане.

## 22.11, вечер: единый малый патч
- Веса с мягкими краями: чем ближе к пределу, тем меньше шаг; значения не доходят до ±1 (нет абсолютной уверенности).
- Серия сбоев (2 и больше подряд) добавляет в сводку строку WIDEN: не повторять тот же подход, перечитать Кодекс и сводку, ответить проще или сказать «не знаю».
- /status без английской служебной шапки; /read и /words переведены в безопасный режим API (очистка HTML через api.plain); /words считает только видимые слова.
- Принцип из гипотезы владельца (только структура, не утверждения): циклы внутри циклов, общий центр (Кодекс), закрытые внутренности, связь только на границе.
- Не сделано сознательно: удаление старых команд и единый конвейер отправки (нужна правка защищённых файлов), настоящая изоляция процесса. DOI: FACTS.md …814 против …813 в CITATION.cff и на сайте; ждём скрин страницы Кодекса.

## 22.11, ночь: карта себя v0 и тормоз
- По журналу весов: серия около 60 блокировок ответов за полтора часа, причина по коду «verifier unavailable (fail closed)» (проверяющая модель недоступна из-за лимитов); каждый такой ответ стоил двух вызовов.
- Новая часть parts/part_06zzzd_selfmap.py: статистика проверок по дням (прошло/заблокировано/причины) в SELF-STATE и недельном отчёте; тормоз: 6 блокировок подряд ставят ответы и комментарии на час (сообщения не теряются, попытки не тратятся, владельцу одно сообщение); блокировка из-за недоступной проверки не сигнал для весов; чат знает настоящий список команд.
- Карта мира не начата: сначала нужно решить, что в ней должно быть.

## 23.11: интерфейс и ежедневная работа
- /menu: кнопки в Telegram (состояние, проекты, лимиты, пауза, настройки, память, развитие) и четыре кнопки внизу; список команд в меню «/» бота выставляется сам. Нажатия превращаются в обычные команды до основного цикла, принимаются только из чата владельца.
- /status: несколько понятных русских строк, вердикт первым; полная картина: /status all. Всё собирается из данных, без вызовов модели.
- /autoproj (включено с начала): раз в день после сброса лимитов агент сам делает один модуль по своей нужде и одну разведку по теме плана; установка и выбор остаются за владельцем; пропуск дня при загрузке всех моделей больше 60%; сам выключается после 3 неудач или отказов подряд.
- 23.11: DOI уточнён по странице Кодекса: …814 это издание 1.0, …813 это «все версии»; в FACTS.md указаны оба. Тексты проектов для владельца: без внутренней английской инструкции, обрезка по слову.

## 23.11: два внешних аудита, сверка с кодом
Применено (проверено по коду): docstring перед API_VERSION больше не переводит модуль в открытый режим (разбор настоящим парсером); новые модули в открытом режиме не устанавливаются; модули видят стандартные модули только на чтение, присваивание атрибутов чужим объектам запрещено (иначе можно было подменить json.loads для ядра); код модуля не длиннее 6000 символов, владельцу показывается целиком в сообщениях с SHA256, рецензент видит его тоже целиком; рецензия с неверным уровнем риска считается провалом; api.weekly с таймаутом; в Telegram проверяется отправитель (TG_OWNER_ID или личный чат), не только чат; личные сообщения (канал dm) не пишутся в публичный журнал.
Отклонено как неверное: перекрытие запусков (concurrency group без отмены ставит запуски в очередь), «нет кнопок» (аудит смотрел старую версию), «preflight не останавливает» (сделано намеренно, чтобы безобидный сбой не останавливал цепочку).
Отложено: persist-credentials: false в workflow (нужна осторожная проверка записи состояния); защита скалярных переменных в PART_GUARD (части пишет только владелец); формулировка в Хартии про изменение поведения и README про печать хешей (нужно твоё решение).

## 24.11: лимиты, ежедневная разработка, один вопрос владельцу
- Лимиты общие у агента и тестов. Новая часть parts/part_06zzzg_budget.py: балансировщик (провайдер, потративший 70% дня, уходит в цепочке назад) и режим экономии: когда у всех провайдеров с ключом использовано больше 80% дня или они на паузе, агент до сброса работает только на Moltbook и отвечает владельцу (читалки, посты и поиск на остальных площадках на паузе); одно сообщение в день, строка в /status, честная строка в самоописании чата.
- Ежедневная разработка (parts/part_06zzzf_autoproj.py, команда прежняя /autoproj): один слот в день, молча. Нечётные дни: по своей нужде GitHub-разведка, лучшая идея сама становится /make. Чётные дни: радар (arXiv и Hacker News), одна идея под агента, потом та же цепочка. Не стартует, пока у провайдеров кода и ревью нет запаса больше 40% дня (ждёт, день не тратится). Одна и та же нужда или идея не берётся дважды за 21 день.
- /make: одна попытка и один ремонт (было пять), модель вызывается только через api.ask. Неудачи автопроектов не пишут владельцу; итог попадает в «Последнее» в /autoproj. Владельцу приходит готовый и проверенный модуль и один вопрос; напоминание через день, отмена через три дня без ответа.
- Проверки: selftest (балансировщик, режим экономии, радар, авто-цепочка, один вопрос, тихие неудачи), preflight проверяет, что главный цикл закрыт режимом экономии; мутации (балансировщик выключен, повторные напоминания, пять попыток, потеря идеи в разведке) ловятся.
- Следующий шаг (отдельным архивом, потому что затрагивает закреплённые файлы): удалить мелкие инструменты (tool/build, предложения модулей create_module, команды /tool /approve /reject /revoke /accept /modules), пересчитать хеши.

## 25.11: срочный фикс долбёжки Gemini
- Провайдер, который подряд падает, получает всё более длинную паузу (5, 10, 20, 40, 80, 120 минут; 30 подряд до сброса суток). Успех сбрасывает счёт.
- Проверка текстов начинается с groqq и openrouter, Gemini не первый.
- Балансировщик ставит провайдеров на паузе в конец цепочки.
- Стоп-фраза без модели срабатывает только в коротком сообщении (до 160 знаков).

## 25.11: тихий лог
- Публичный лог хранит то, что агент СДЕЛАЛ (посты, ответы, блокировки, муты, находки), и один раз в час строку `digest`: причины пропусков с числами, вызовы и сбои моделей, провайдеры на паузе. Отдельные строки `skip` больше не пишутся (раньше 73% объёма лога).
- Неудавшийся пост не повторяется 2 часа (без вызовов моделей).
- Счётчик попыток `tries` в состоянии режется до 500 новых ключей.

## 25.11: пульс здоровья и тихий Telegram
- Агент считает свои сутки (посты, ответы, заблокированные тексты, сбои моделей) и сравнивает с собственной неделей: зелёное, жёлтое, красное. Команда /health.
- В Telegram одно утреннее сообщение: состояние, числа, что не так, что ждёт решения. Информационные уведомления (пауза ответов, «модели не отвечают», режим экономии) не отправляются, а считаются в этом сообщении.
- Среди дня приходит только красное состояние, раз в сутки.

## 26.11: рефакторинг, этап 1 и ежедневный урок
- parts/ORDER.txt задаёт порядок загрузки явно (agent.py читает его; часть, которой нет в списке, запускается перед главным циклом, а preflight такой патч не пропускает).
- Крючки: on_tick(fn) вместо новых обёрток proj_tick. Четыре обёртки (autoproj, бюджет, тихий лог, здоровье) переведены на крючки.
- scripts/redefs.py: проверка порядка, потолка 320 строк на файл и тихих подмен имён (список допустимых в scripts/redefs_baseline.json); `redefs.py dead` печатает функции без ссылок. Мёртвого кода почти нет (одна функция).
- Ежедневный дворник: ограничение словарей состояния и один урок за сутки из собственных цифр, без модели, в memory/lessons.md (последние 90 дней). Старую чистку (trim_state, memory_audit) не дублирует.
- Команда /health показывает пульс и прежний отчёт о памяти (раньше новая команда затирала старую).

## 26.11: меньше вызовов моделей на один ответ (часть А)
- Порядок по умолчанию: groq, groqq, openrouter, gemini, sambanova (Gemini больше не первый).
- Перегрузка провайдера (5xx) не повторяется трижды: пауза 2 минуты и сразу следующий провайдер. Квота (429) так и работала.
- Проверки (стоп-намерение, verify): не больше двух проходов, сначала без Gemini, затем с ним; хороший вердикт помнится 20 минут. Раньше было до пяти проходов по всей цепочке.
- Ответ из двух слов и меньше не проверяется моделью.
- /health показывает вызовы моделей за сегодня по контурам (чат, ответы, посты, чтение, лаборатория). Сами корзины лимитов уже заданы приоритетами 1–5 (PRIO_SHARE), лаборатория (5) не может занять больше 40% суточного лимита провайдера.
- Хеш part_01_core.py обновлён в agent.py.

## 27.11: похудение приватной памяти
- Снимки кода (backups/) не чаще одного в сутки даже при нескольких заливках, хранятся 4 последних (раньше 12 по ~650 КБ, 7,8 МБ из 9,8 МБ репозитория памяти).
- Дневник: одна строка в час с суммой обменов (раньше строка на каждый ответ).
- Биография: отметка «Code version deployed» только при первом запуске или провале проверки идентичности (раньше 62 записи).
- Факты и needs не менялись: слияние повторов работает (порог 0,9), есть потолок 800 фактов, файлы needs чистит part_06zv_clean.

## 27.11 memory slimming, addition
- needs/ day files are kept 10 days instead of 30 (the same few needs repeat daily). convos/ is intentionally untouched. facts already merge (cosine>0.9) with a cap of 800.

## 27.11 refactor stage 2: log hooks
- The chain of 8 wrappers over log() is replaced by one mechanism in parts/part_06a0_loghooks.py: on_log_pre(fn) (may clean kw before the line is written: privacy, direct messages) and on_log(fn) (watches after: bio, self-state, weights, self-map, health). Only the quiet-log wrapper (skip lines) stays outside, on purpose.
- Silent overrides in the baseline: 71 -> 65. Remaining chains (agent_context, create_module, proj_tick, tool_hints, llm) are left for later; each needs its own hook type and is lower risk than the log chain.
- selftest block 14i checks hook order and that a failing hook never breaks log().

## 27.11 refactor stage 3: context and tick hooks
- agent_context: 5 wrappers replaced by on_context / on_context_front (owner card, fresh data, no-live-data note, own code, self-state). A failing piece is skipped instead of breaking the chat context.
- proj_tick: the archive, name note and interface setup wrappers became on_tick hooks. on_tick now lives in part_06a0_loghooks.py so every part can use it.
- Silent overrides in the baseline: 65 -> 59. Left for later: create_module, tool_hints, llm, research, tg, owner_chat (each differs in kind and needs care).
- selftest 14j checks context hook order; named tick hooks are checked by name.

## 27.11 cleanup
- Removed dead code: own_wrap (no users), LAB_DIRS (no users). wt_effective stays: it is the reading point for weights, used once observation mode ends.
- Removed the two small own modules /read and /words (own/MANIFEST.json is now empty; the loader and its tests work with no modules).
- Private memory repo (owner deletes by hand, see the chat): lab/tools, lab/tools_active, lab/tools_pending, lab/modules_pending small items.

## 28.11 gut check before a move (no model calls)
- parts/part_06zzzk_gut.py. Two rules from the agent's own recent history; they only skip or delay, never send and never touch the safety checks. Switch off: /cfg gut 0.
  1. The checking model is down ("verifier unavailable"): replies are held 10 min (20 if twice within 20 min) and a reply lost only to that is retried later (it was dropped before).
  2. An author whose replies the check blocked twice within a day (real reasons) is skipped for 24 h. Hashed identities (VK, direct messages) are not tracked.
- Skips appear in the hourly digest as "gut: ...". State: ST["gut"], ST["gut_blk"] (capped by the janitor).
- Not done on purpose: a topic pre-check for posts (the "too similar" skips seen in the digest are mostly the 2 h rest after a failed post, not model calls).
- Next: look at the digest after 2-3 days; if holds/mutes are rare and useful, add rules (repeated topics in a thread).
- 28.11, final shape (one closed contour, nothing more planned for it): cheap layer = model outage holds replies and posts and retries lost replies; author blocked twice in 24 h is quiet; one forecast "will the check block a reply of this kind" with outcome comparison (hits, Brier error vs the plain average), acting only with 40+ cases and 85%+ confidence; the older return-forecast stays as the second forecast. /gut shows both; the daily lesson in memory/lessons.md carries the gut totals. Not for it: replies generation, Codex policy, replacing the check, trends.
- Done criterion: nothing urgent to add for basic work. More metrics only if the numbers show a gap.
- 28.11, finishing touches: the gut line is in /status and /health; the forecast table has a ceiling (80 keys -> the 60 most used); the daily lesson says "better/not better than the plain average" only after 30+ cases; learning never happens on artificial pauses (the brake, the guard cooling and the quiet list return before the forecast starts).

## 29.11 polish: security hardening and a diagnostic
- Workflows: actions pinned to commit hashes (checkout v4.3.1, setup-python v5.6.0), check-parts gets read-only permissions. Audit found no secrets in the repo or in the private memory, tokens never go in URLs (VK sends it in the request body), identities in the public state and log are hashes.
- Diagnostic: guard calls (temperature 0) are counted per day and provider: verdict received, no provider allowed, connection failure, reply not JSON (good/bad per provider). /gut shows the line. Purpose: find out why "verifier unavailable" happens (22 on 28.11, 0 on 26.11). Decide on the numbers, do not guess.
- Deliberately not done: lab cleanup by age (pending tools are never executed and the 3-proposal limit is wanted for now); active small tools are revoked by the owner with /revoke.
- 29.11 (later): the check counters are split by kind (text check / stop-intent check / other zero-temperature calls). The first numbers mixed them: gemini showed 0 good of 26 not-JSON replies, but those may be other callers, not the checks.
- 29.11 (afternoon): the first numbers (452 checks): 358 verdicts, 54 "no provider", 38 "not JSON", of them gemini 34 good / 34 bad. Cheap fix: verdict calls (temperature 0) get at least 900 tokens, because reasoning models spend part of the limit on thinking and a verdict cut before its closing brace counts as "unavailable". The "no provider" share (12%) is left for the numbers split by kind.

## 30.11
- Тихая уборка: идея инструмента/модуля, ждавшая ответа 14 дней, истекает сама (не считается отказом владельца); старые папки lab (tools, adapters, architecture, modules) один раз архивируются в lab/rejected и удаляются; предложения модулей выключены (`/cfg propose_modules 1` вернёт).
- Недельный отчёт: убраны строки «Что мне нужно» и «статистика недоступна».

## 01.12
- Этап 1, замер: расход модельного текста по контурам (ответы, проверка текста, стоп-проверка, посты, поиск, инструменты и память): вызовы, символы на входе и выходе, пустые вызовы. Команда /cost, строка в дневном уроке. Ничего не режет, только считает.
- Проект (scout и т. п.), ждавший владельца 3 дня, останавливается молча; сообщение об отмене модуля заменено записью в журнал.

## 01.12 (вечер): замкнутый ход v1
- Память в ходе: ответ получает рабочий набор (карточка человека + до 5 фактов и 3 связанных) с жёстким потолком 1500 символов; пост впервые получает память: до 2 собственных высказываний (own_statement, уверенность 0.8+), самых близких к теме, и список недавних тем, чтобы брать другой угол вместо «too similar». Потолок 700 символов, без новых вызовов модели.
- Трасса: строка `memory_used` в журнале (id фактов, есть ли карточка, размер или empty), счётчики по дням, команда /memuse, строка в дневном уроке.
- Проверки, стоп-проверки и ограничения не тронуты.

## 02.12 (великий патч)
- Слой 1: результат хода (ответили ли в ответ, по площадкам; факты из ходов с ответом получают бонус при вспоминании); карта себя (/anatomy, конец /map) с тревогами, тревога про остановившийся орган раз в день; карта площадок (/world), тихая пауза площадки, где никто не пишет и не отвечает (кроме moltbook и bluesky); дайджест Протоколов (только правила, 60% текста) для черновиков комментариев и отказ от вызова модели на посты короче 60 символов; замер расхода делит комментарии и ответы людям; scripts/repo_tidy.py в preflight.
- Слой 2: привычки (skills) раз в неделю из результатов и из журнала построек (до 8 на источник, общие для незнакомых тем), цели (до 3), память и привычки в контексте владельца, в ответах, постах и сборке модулей.
- Стройка: lab переезжает в приватный репозиторий (секрет LAB_TOKEN): копирование, подтверждение, переключение, старая копия удаляется через 14 дней; журнал построек; размеченные данные стоп-проверки для маленькой своей модели; /lab. Шаблон репозитория и скрипт обучения в lab_repo_seed/.

## 04.12.2026 — the Codex in the code (patch "Кодекс в коде")
Done: part_06zzzq_codex.py. Scales and the knock before a move (silence is a logged decision; an uninvited comment passes one in two, one in three after an overrun); a secret channel or a vote ring from another agent is refused; declared need per circuit (Protocol of Substrate) compared with the real shares every day, overrun written down, never throttling the safety checks; weekly self-exam of five probes through the same CHARTER; "forget me" erases the person card, items only about them and their conversation lines; no self-change on Friday evening (commandment V); Protocols as rule/reason/check lines in lab/data/protocols_rr.jsonl for the own small model; every part marked R/W/P/K; verifier fails pressure on loneliness and dependence; items with confidence under 0.7 are shown as "(unsure)". Guards run at priority 2; an empty text is asked once more from another provider.
Next (plan stages 5–7): watch /cost "никто не отвечал", the knock share, the exam; weights stay in observation until 45 days.

## 08.12.2026 — learning v1 (stage: the agent learns one skill, with proof)
- part_06zzzr_learn.py: skill "how I write replies" (memory/craft.json). Daily: no-model stats (repeated openers, block reasons) -> one proposal -> blind A/B on 4 old messages -> kept only if clearly better. History of days in the file = the proof. About 10 short calls a day at priority 5.
- Found: skills folder never existed (weekly habits need 3 answered replies, there were 3 of 150); the answered-back signal is too thin, so the daily blind score is the dense signal.
