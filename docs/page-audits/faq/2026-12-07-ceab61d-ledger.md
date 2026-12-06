# FAQ №39 — decision gate and individual evidence ledger — 07.12.2026
Pinned main ceab61d73400f4a363fcfb6defb7c06ba12a1c39, FAQ blob 6d779a86abb1710e12e76ff55f9d42e9c1fc3315. [Initial source map](2026-12-07-ceab61d-initial.md), [reverse mapping and baseline browser evidence](2026-12-07-ceab61d-content-browser.md). Checklist blob 4a0746d85c6e8557ec600a959c27bee579911592. This is a decision-stage ledger, not acceptance or all-PASS. Historical results preserved; latest evidence overrides earlier uncertain focus/map results.

## Additional evidence
[Run 47708068507](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47708068507): historical PDF artifact 16012650592 SHA256 bff7043794acd5199a7b6a379b7682fc6135726b72e5a08f7a92fe758fe21cdf. Four local PDFs exact historical SHA, text extraction 99/54/94/52 pages. Relevant screenshots reviewed. Cross install p23 internal .nwu; Cross user p22 formats NWU/WAV/MP3, p23 XLSX; admin p34 export privilege. Phantom4 installation p3 mic/radio line output; p4 PCM/G.711/GSM 6.10 and capacity (not universal). p3 OS Windows not below Win10 vs old FAQ version4.10 up to Win10 plus Server 2016/2019: report both sources with version qualification, do not infer Windows11 support. Old FAQ functions section explicitly AON on analog, digital/E1 number when conveyed in D-channel, compression quality and archive example; retain conditional context. Modern official ASR news https://mdis.ru/news/mtskrs-fantom-vashi-peregovory-teper-v-tekste/ confirms speech-to-text; https://mdis.ru/catalog/product/phantom-active/ confirms selective conditions and configurable device list, DECT in HiPath scope; https://mdis.ru/service/obuchenie/ training for users/admins; https://mdis.ru/service/kompleksnaya-modernizatsiya/ hardware replacement and updates, post-warranty service. Current original PDF full live comparison still unavailable; all four historical hashes verified. No complete all-pages visual reading claim.

Interaction artifact 16011682603 SHA256 e9921a6495d74063d234b71acce549351253a632f48474af5dd7388ec03ce2ee: 468/468 direct links, 84/84 categories, 12/12 search handoffs, no-JS native details PASS. Earlier 156 focus-visible fails after mouse clicks and 7 lazy decode failures were ambiguous. [Repeat 47708754871](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47708754871) artifact 16012960070 SHA256 18331c155d2c2021ceb0277d088b6468237d7dad3d4052da0d4147c3916d45d9, JSON SHA256 f926c0f5645919c42a1e38c8fa7b77d631c01376eb320de65cb7820d6b26fe4c: genuine Tab, Space/Enter, 39 questions ×12 contexts, 468 reachable/open/close, 454 full geometry/focus, 14 partial bottom Firefox focus (375 eavesdropping-device/subscriber-number/system-channel-status; 1440 software-generations/network-archive/version-documentation/price; both themes). Actual screenshot Firefox375 light confirms cut-off at viewport bottom. No absent focus ring, no blocked keyboard. All 12 actual map HTTP200, complete, decode true, natural 2980×1440, no pageerror. F39-09 is usability/focus geometry, not claim WCAG 2.4.11 entirely obscured. Fix only FAQ focus scroll, no shared changes.

## Benchmark (fresh public visuals, no facts about MDIS)
| Reference | Entry and navigation | Density / CTA / limitation | Application |
|---|---|---|---|
| https://www.yeastar.com/cloud-pbx-faq/ | single category navigation, question list directly after hero; mobile category dropdown | compact list, support portal after questions | keep one useful category index; keep in-page details |
| https://www.3cx.com/ordering/pricing/faq/ | commercial FAQ grouped, no redundant category list | compact text/disclosures, substantial marketing hero; cookie bar visible | use compact direct questions; no copy of hero or pricing |
| https://www.asctechnologies.com/de/loesungen/technologien/ | product-page FAQ section with single accordion list | clear dividers, arrow, no extra category block; lower cookie overlay | preserve native accordion, streamline intro |
| https://www.verint.com/interaction-recording/ | product marketing rather than standalone FAQ in captured region | missing image assets with scoped network; exclude from FAQ comparison | no changes based on it |
Run 47708068507 artifact 16012137303 SHA256 7b062d54029e51365573cd939690c770268c2eafdafec60d94c52f5789a80508, all 8 HTTP200 capture. ASC actual FAQ targeted artifact 16011688191 SHA256 12092ff437439d47de247a62655fc0a61f195156c25a371cc333b3cdf6803f63 desktop/mobile; heading visible, optional cookies not accepted, overlay limits lower portion. Three relevant viewed comparators, one excluded.

## Proposed fixes (owner approval required)
| ID | Scope / action | Acceptance |
|---|---|---|
| F39-01 | .intro light contrast 4.47:1; slightly darken local muted intro text | >=4.5:1 measured, light/dark |
| F39-02 | #faq-signal-types: list DECT, microphone and radio line signal, qualify by interfaces | old general source + scoped manual |
| F39-03 | #faq-selection-criteria: restore specialization, sector experience, total turnkey cost, warranty/support/trial terms as selection criteria, not commercial promises | existing technical criteria and links retained |
| F39-04 | #faq-operating-systems: explicitly distinguish archive 2.3, Windows 4.10 listed Win10/Server2016/2019 in old FAQ, document conflict; confirm specific release/config, no Win11 inference | source/edition trace; owner review wording |
| F39-05 | #faq-subscriber-number: AON analog, digital/E1 number if signalling transmits it; do not make universal | preserve current qualifier |
| F39-06 | #faq-storage-format and #faq-export-audio: Cross5.5.2 internal NWU, export NWU/WAV/MP3 per rights; #faq-export-list per privilege | document pages 23/22/34, correct storage vs export |
| F39-07 | restore compression/quality answer using Phantom4 manual PCM/G.711/GSM6.10; no modern Cross codec/quality promise; prefer new FAQ question if owner approves; update counts/index and regression as integrator if add question | source scope, all 39 old anchors kept, count and index synchronized |
| F39-08 | simplify repetitive subtitle/lead and #categories duplicate list; retain all seven links in hero index and direct support CTA; preserve approved art/animation | mobile first category closer, no loss of routes, owner visual decision |
| F39-09 | local keyboard focus scroll when summary partially outside viewport; no focus stealing, no pointer forced scroll, no shared changes | 468/468 genuine Tab visibility and existing deep links, no regression |
| F39-10 | user-facing wording/D1: replace editorial 'опубликованы', 'отдельно подтверждён', 'не следует автоматически переносить на новый' with direct scoped answers; correct actual short-word spacing, update stale aria-label 'база вопросов' if retained; preserve technical/legal limitations | complete D1 and typography review after patch |
No code change authorized yet. F39-08/07 design/content expansion requires explicit owner consent, no redesign. No old free terms, universal compatibility/guarantee, legal certainty. Remaining release metadata (OG/favicon), SEO redirect/canonical and analytics separated, not unsolicited production changes.

## Individual checklist
| Check ID | Criterion | Status | Evidence / reason |
|---|---|---|---|
| PRE-01 | Актуальный main, HTML и зависимости CSS/JS/assets/правила | PASS | Pinned actual main ceab61d, FAQ and dependency blobs in initial report; main rechecked today. |
| PRE-02 | Пара old URL(s) → HTML → preview, тип страницы, статус реестра | PASS | Registry row №39 in initial; four old FAQ sources consolidated, preview URL and HTML verified. |
| PRE-03 | История PR, исходные промпты, решения владельца и открытые ветки | PASS | Prompt36, PR24/28/82/165/168–172/176 and cancelled 167, evidence-only 179/180. |
| PRE-04 | Полнота источников требований, локальные оригиналы №22–24 | BLOCKED | Normative excerpts and checklist read; actual Windows originals not reopened; relevant earlier coverage reusable but full source coverage not demonstrated. |
| PRE-05 | Приоритет, применимость и исключения | PASS | Owner decisions title, shared navigation, hero and deep anchors retained; no blanket product claims from other vendors. |
| SRC-01 | Только mdis.ru и официальные документы | PASS | Product claims checked against official mdis.ru pages and previously imported official manuals only; benchmark not fact source. |
| SRC-02 | Все значимые разделы, пагинация и раскрытия | PASS | Four old FAQ pages, 29 questions, 39 current, inventory and initial task map. |
| SRC-03 | Официальные документы и схемы | BLOCKED | Four historical PDFs extracted (99+54+94+52 pages); relevant rendered pages inspected, not complete visual/content review; live user PDF inaccessible. |
| SRC-04 | Недоступность, противоречия и исключения | PASS | Windows wording conflict and provenance recorded, no expanded compatibility guarantee; original user PDF not claimed missing. |
| MIG-01 | Двусторонняя матрица | FAIL | 29→39 and reverse 39 rows in initial/content-browser; omissions F39-02/03/05/06/07. Atomic verification of some model claims still pending. |
| MIG-02 | Назначение, сценарии, функции, состав, числа и ограничения | FAIL | DECT/mic/radio, AON/D-channel, compression, NWU and supplier criteria omitted; see findings. |
| MIG-03 | Перенос на другую страницу | PASS | 59 local rendered links exist; 84/84 category links and 468/468 direct answers, 12 search handoffs. |
| MIG-04 | История, новости, даты, публикации, клиенты, сертификаты и вложения | N/A | Not news/certificate archive; FAQ old commercial/technical facts assessed in MIG-02/FACT-03. |
| MIG-05 | Медиа и официальные внешние ссылки, оставленные по решению №46 | PASS | No downloadable media within FAQ; links to support and related local routes intact; map after-scroll decode. |
| FACT-01 | Характеристики, версии, модели, единицы, совместимость и условия тестов | FAIL | NWU actual storage and export not stated, old Windows detail qualified; F39-04/06/07. |
| FACT-02 | Нет самовольной коррекции или новых функций/каналов из частичных данных | PASS | Existing answers avoid universal line counts/compatibility; scope-specific claims checked against documents, unresolved detailed claims tracked SRC-03/FACT-04. |
| FACT-03 | Исторические заявления не выданы за текущие | PASS | No reinstatement of free integration/delivery/trial, universal warranty, ancient legal ruling or old OS as universal current. |
| FACT-04 | Согласованность фактов на связанных страницах | BLOCKED | ASR, Active, modernization and training sources matched; all linked product-page atomic comparisons not completed. |
| FACT-05 | Phantom Pro уровня 5: исключение 24.11.2026 | N/A | No numeric Pro5 slot/channel claim in FAQ; link only. |
| FACT-06 | Phantom ULTRA: 32 и 36 линий в разных контекстах | N/A | No Ultra line-capacity number in FAQ; link only. |
| EDIT-01 | Задача каждого блока и предложения | FAIL | B0 category tasks relevant; repeated hero and category block, F39-08. |
| EDIT-02 | Смысловые и лексические повторы | FAIL | Same seven anchors repeated, plus three quick CTA; F39-08. |
| EDIT-03 | Канцелярит, псевдопреимущества, служебные комментарии | FAIL | D1 wording 'опубликованы', 'отдельно подтверждён', 'не следует автоматически переносить на новый' internal verification voice; F39-10; dynamic shared scope reviewed only partially. |
| EDIT-04 | Понятность и техническая терминология | FAIL | Storage answer mainly export, overly generic signal/number answers; F39-02/05/06. |
| EDIT-05 | Шаблонные обороты ИИ, неподтверждённые абсолюты и обещания | FAIL | Unhelpful generic qualifiers and editorial reporting phrases F39-10; keep justified version/rights limitations. |
| TXT-01 | Орфография | PASS | All 39 visible answer texts read; no confirmed spelling error in reviewed text. |
| TXT-02 | Грамматика, согласование, управление | PASS | All 39 answer texts read; no specific agreement error established. |
| TXT-03 | Пунктуация связного текста | PASS | Reviewed answers and headings; no specific punctuation error established. |
| TXT-04 | е/ё | PASS | No meaning-altering е/ё error found; no separate project normalization rule. |
| TXT-05 | Висячие предлоги и союзы | FAIL | Actual ordinary space in 'при необходимости' in legal answer; F39-10; verify remaining candidates manually. |
| TXT-06 | Тире, дефис, минус и диапазоны | NOT_RUN | Full codepoint-level scan for hyphens/dashes not completed. |
| TXT-07 | Конечные точки | PASS | Question marks meaningful; no confirmed inappropriate final periods in reviewed headings/CTAs. |
| TXT-08 | Кавычки | PASS | MЦКРС «Фантом» quoted in titles, no confirmed quotation-mark error in reviewed text. |
| TXT-09 | Числа, единицы и даты | NOT_RUN | Full number/unit typography check incl shared components pending. |
| TXT-10 | Технические IP-термины | NOT_RUN | IP terminology exact codepoint/spacing check pending. |
| TXT-11 | Названия и регистр моделей, ПО, брендов | PASS | Version labels 2.3/4.10/5.x, Phantom Cross and Astra Linux present; F39-04 content separate. |
| TXT-12 | Аббревиатуры | FAIL | AОН/DECT omissions and ASR expansion should be meaningful in relevant context; F39-02/05/10. |
| TXT-13 | Единообразие списков, подписей, таблиц и форм | PASS | Consistent 39 accordion heading/answer/status/link pattern; no mixed document labels. |
| TXT-14 | Жёсткие переносы и неделимые цепочки | PASS | 16 cases and edge 320 no horizontal overflow; actual focus clipping separate. |
| TXT-15 | Динамические тексты и все состояния | NOT_RUN | All conditional shared labels/animation states D1 not fully reviewed. |
| IA-01 | Роль типа страницы | FAIL | FAQ tasks aligned to support, excessive duplicate navigation F39-08. |
| IA-02 | Порядок секций отвечает задачам | FAIL | First category y=1768 at 375×812, repeated introductory block F39-08. |
| IA-03 | Навигация и маршруты | PASS | 468/468 deep, 84/84 category, 12/12 search, no missing local destinations. |
| IA-04 | Новости: единая хронологическая лента | N/A | Not news. |
| IA-05 | Поддержка и каталог | PASS | Support hub search and FAQ groups connected; F39-08 proposal keeps routes. |
| UX-01 | Понятность первого экрана | FAIL | Title clear; repeated subtitle/lead and CTA/index/category paths F39-08. |
| UX-02 | Инженер, закупщик, руководитель и действующий клиент | FAIL | Supplier criteria omitted; engineering omissions F39-02–07. |
| UX-03 | Сканирование, поиск, сравнение, чтение таблиц и схем | FAIL | First answer displaced by redundant index; preserve 7 topic groups and native accordion F39-08. |
| UX-04 | Навигация и интерактивные состояния | FAIL | Firefox 14 partial focus scenarios F39-09; all anchors and clicks functional. |
| CTA-01 | Осмысленный следующий шаг | PASS | Category actions and relevant support links, no commercial consultation injection. |
| CTA-02 | Названия кнопок и ожидаемый результат | PASS | Visible topic anchors and support/sales mailto names appropriate; actual mail transport not tested. |
| CTA-03 | Доказательства доверия | PASS | Version-specific manuals/product routes; no fake ratings or evidence badges. |
| CTA-04 | Формы и ошибки | N/A | FAQ has mailto, not a local input form; support form separate accepted №05. |
| RULE-01 | Полный перечень актуальных решений | BLOCKED | Known relevant decisions identified; full exhaustive current rule crosswalk not complete. |
| RULE-02 | Нет отката согласованных решений | PASS | Accepted hero, title, 39 deep anchors, shared assets unchanged. |
| RULE-03 | Владение файлами | PASS | Audit-only docs/workflows, no site changes. |
| RULE-04 | Owner approval, реестр, candidate PR и main | PASS | No new approval or registry mutation; №39 not accepted, main pinned. |
| RULE-05 | Безопасные границы | PASS | Read-only loopback/official GET; no external submits, no production. |
| DESIGN-01 | Ширины контейнеров, max-width, сетка, внешние поля и внутренние отступы | PASS | All 16 widths and two 320 cases fit; visual sheets reviewed, no clipping of normal layout. |
| DESIGN-02 | Высота hero и стабильное положение полосы | FAIL | Mobile hero + repeated category nav delays first answer; F39-08 (proposal, preserve approved art). |
| DESIGN-03 | H1, отрасль и подзаголовок; продукт – точное имя | PASS | One H1 «Частые вопросы», owner title per PR165. |
| DESIGN-04 | Hero v6: белая поверхность, мягкий голубой/слабый розовый оттенок | PASS | Approved FAQ art and light/dark palette retained, viewed sheets. |
| DESIGN-05 | Типографика hero | PASS | Hero readable at four widths; repeated wording separate. |
| DESIGN-06 | Красная черта | PASS | Red underline H1 present in CSS and visual snapshots. |
| DESIGN-07 | Полоса ключевых фактов | N/A | FAQ has category index not product KPI strip. |
| DESIGN-08 | Карточки: одинаковое фактическое число строк заголовка | N/A | Accordion list not parallel content cards. |
| DESIGN-09 | Равные карточки без выдуманного контента | PASS | No invented filler to balance FAQ list; 39 existing answers. |
| DESIGN-10 | Правая hero-панель | PASS | Right FAQ index useful on desktop; duplicated lower index F39-08. |
| DESIGN-11 | Общая шапка | PASS | Shared header present and 16 browser theme/menu cases work. |
| DESIGN-12 | Логотип и контролы | PASS | Accepted shared F03 fix in №05 unchanged; 320 no overflow. |
| DESIGN-13 | Dropdown, sticky, текущий пункт | PASS | Menu/Escape and section highlighting tested; 84 categories and direct anchor positions. |
| DESIGN-14 | Контекстная лента после hero | PASS | Sticky support strip and anchor clearance confirmed for 468/468 direct, 84/84 category. |
| DESIGN-15 | Главная | N/A | Not homepage. |
| DESIGN-16 | Подвал, карта, логотипы | PASS | 12/12 actual map HTTP200/natural dimensions/decode; footer screenshots checked. |
| DESIGN-17 | Плашка согласования | PASS | No legacy approval banner in main; DEV preview marker not content. |
| DESIGN-18 | Темы, цвет, контраст, фокус, системное предпочтение | FAIL | .intro 4.47:1 light, Firefox focus F39-01/09. |
| DESIGN-19 | Кэш-версии и общие стили | PASS | Cache versions matched accepted shared patch, 99 roots unchanged. |
| DESIGN-20 | Структура полосы ключевых фактов hero | N/A | No KPI/fact strip on FAQ. |
| VIS-01 | Реальный визуальный просмотр восьми режимов | PASS | 8 Chromium viewport/full snapshots, both 320 and sampled opened answer/footers viewed; motion separate. |
| VIS-02 | Иерархия, композиция, баланс пространства | FAIL | Mobile y1768 first category and duplication F39-08. |
| VIS-03 | Читаемость технического контента, плотность и сканирование | FAIL | Generic answers, omitted specific information and excessive navigation F39-02–08. |
| VIS-04 | Современные приёмы с доказанной полезностью | PASS | Native details and exact anchors appropriate, no redesign required. |
| VIS-05 | Анимация и эффекты | NOT_RUN | Accepted art remains; full animation cycle actual visual check for FAQ not rerun here. |
| VIS-06 | Единая профессиональная идентичность | PASS | Existing identity/art/styles preserved, screenshots compared. |
| BENCH-01 | Минимум три релевантные страницы разных ведущих B2B-компаний на полном аудите | PASS | Yeastar cloud FAQ, 3CX pricing FAQ, ASC Call Monitoring FAQ viewed desktop/mobile; cookie overlays limit 3CX/ASC lower portion. Verint not used as FAQ comparator. |
| BENCH-02 | Сравнение по одинаковым критериям | PASS | Compared direct answer access, groups, density, next action; see benchmark table. |
| BENCH-03 | Применимость | PASS | Only simplify duplicate nav and preserve readable accordion, no competitor product facts/design copy. |
| BENCH-04 | Актуальность референсов | PASS | Fresh HTTP200 captures run 47708068507 and 47708754871; visible cookie limitations. |
| BENCH-05 | Нет внешних фактов о МДИС | PASS | No external product claims used. |
| MEDIA-01 | Инвентарь img/picture/SVG/background/JS и загрузок | PASS | Pinned FAQ SVG/hero WebP/shared map/logos and JS in inventory and screenshots. |
| MEDIA-02 | Фото оборудования и схемы достоверны | N/A | Decorative abstract hero, not equipment photo/scheme. |
| MEDIA-03 | Новость: отдельный сюжет в едином стиле | N/A | Not news. |
| MEDIA-04 | Кадрирование, читаемость, разрешение | PASS | Approved hero reviewed at four widths and 320, no clipping identified. |
| MEDIA-05 | Alt и семантика | BLOCKED | Decorative SVG aria-hidden and focusable=false; shared axe incomplete aria-prohibited-attr remains manual. |
| MEDIA-06 | Вес, форматы, lazy loading, размеры и srcset | PASS | 219 KB initial lab transfer, shared map lazy 12/12 actual decode, original art preserved. |
| MEDIA-07 | Права, подписи, происхождение | BLOCKED | Approved design assets exist; production rights not independently established. |
| MEDIA-08 | Документы, видео, оригиналы | N/A | No downloadable PDF/video embedded in FAQ; official manuals as factual evidence SRC-03. |
| SEO-01 | Брендовый приоритет A1–A3 перед общими ключами | PASS | Title includes МЦКРС «Фантом» and МДИС; support intent. |
| SEO-02 | Интент и основной/сопутствующие кластеры | PASS | FAQ question intent across versions, archive, install, commercial; no invented frequency. |
| SEO-03 | Уникальный title | PASS | 99 roots no exact duplicate title; correct title. |
| SEO-04 | Уникальный description | PASS | 99 roots no exact duplicate description. |
| SEO-05 | H1 и H2–H6 | PASS | One H1 and section H2, 39 native summary elements. |
| SEO-06 | Естественные ключи, варианты написания | FAIL | Useful specific terms missing from answers F39-02/05/06/07. |
| SEO-07 | Внутренние ссылки, анкоры | PASS | 59 local targets exist, 17 inbound records, 39 indexed direct answers. |
| SEO-08 | Каннибализация и дубли | PASS | No exact meta duplicates; support hub routes to distinct FAQ intent; measured search cannibalization not available. |
| SEO-09 | SEO-паспорт, официальная терминология, производитель | BLOCKED | Retrospective metadata matches intent; original pre-layout passport not verified. |
| SEO-10 | Изображения и медиа для поиска | PASS | Decorative hero not misleading, image indexing not a primary FAQ intent. |
| SEO-11 | Schema.org | PASS | No invented schema, FAQ rich result not promised; eligibility and schema decision separate. |
| SEO-12 | Open Graph, favicon, метаданные ссылок | FAIL | Missing OG/favicon in page HTML; release gate, not preview redesign. |
| SEO-13 | Сохранность старых URL включая новости и документы | BLOCKED | Four old URLs → unified FAQ proposal; production redirect mapping not approved/tested. |
| SEO-14 | Canonical, robots, sitemap и indexability | PASS | Preview noindex,nofollow preserved; production canonical/sitemap separate. |
| SEO-15 | Доступность роботам и JS | PASS | All answers in static HTML, no JS required for native details; no claim of actual indexation. |
| SEO-16 | Актуальные рекомендации Google/Яндекс | NOT_RUN | Current official Google/Yandex guidance full review not rerun on FAQ. |
| SEO-17 | Baseline и контрольные запросы | BLOCKED | No GSC/Yandex baseline access; no invented numbers. |
| SEO-18 | Цели и контроль | BLOCKED | Production monitoring schedule per project, actual measurements unavailable. |
| SEO-19 | Согласованность бренда в материалах | PASS | Consistent title/brand labels and terminology. |
| SEO-20 | SEO release и аналитика – отдельные гейты | BLOCKED | Release canonical, analytics, OG, redirect QA pending. |
| SEO-21 | Обязательный SEO-паспорт до вёрстки | BLOCKED | Historical prompt36 known; pre-layout SEO passport not located; retrospective not equivalent. |
| AISEO-01 | Проверяемый оригинальный экспертный контент | FAIL | Generic/partial answers reduce source-specific usefulness F39-02–07/10. |
| AISEO-02 | Извлекаемая структура и ссылки | PASS | 39 stable anchors, static answers, relevant links. |
| AISEO-03 | Нет искусственных GEO/AEO-хаков | PASS | No artificial keyword stuffing, fabricated citations or GEO promise found. |
| AISEO-04 | Измерения видимости только при доступе | BLOCKED | No measured AI visibility access. |
| A11Y-01 | Восемь режимов и крайние ширины | PASS | 16 browser cases plus 320 light/dark, opened scenarios in 12 contexts. |
| A11Y-02 | Нет горизонтального overflow и перекрытий | FAIL | No horizontal overflow; Firefox keyboard focus partly below viewport, F39-09. |
| A11Y-03 | Контраст текста и нетекстовых элементов | FAIL | .intro 4.47:1 light; manual incomplete colors pending. |
| A11Y-04 | Клавиатура и видимый/неперекрытый фокус | FAIL | 468 reachable/operable, 454 full focus geometry, 14 Firefox partial, F39-09. |
| A11Y-05 | Семантика, доступные имена и alt | BLOCKED | Native details/summary, skip and semantic nav; shared axe incomplete and actual AT unverified. |
| A11Y-06 | Размер целей и touch | BLOCKED | Shared 24px fix verified №05; all expanded answer links not individually measured for target-size exceptions. |
| A11Y-07 | Масштаб, интервалы, reduced motion и медиа | BLOCKED | 320 and 200% root/viewport surrogate fit; real zoom, text spacing full and screenreader not verified. |
| A11Y-08 | Автоматическая и ручная проверка | FAIL | Axe .intro contrast plus manual Firefox focus; incomplete manual checks remain. |
| PERF-01 | Mobile/desktop лабораторные измерения | PASS | 3+3 Lighthouse 13.6 lab; artifact 16011825892. |
| PERF-02 | LCP, CLS и интерактивность | PASS | Mobile 1973.65 ms LCP, CLS .00564; desktop 504.64ms, CLS0; TBT0; no field INP. |
| PERF-03 | Сетевой вес, изображения, шрифты, JS/CSS | PASS | 218681 initial transfer, map excluded then decoded 12/12. |
| PERF-04 | Нет скачков и тяжёлого первого экрана | PASS | No lab blocking spike, no visible horizontal overflow; accepted hero retained. |
| PERF-05 | Регресс производительности | NOT_RUN | Post-fix comparable Lighthouse not run; baseline collected. |
| TECH-01 | HTML, JS, ссылки, якоря, загрузки | PASS | 16 HTTP200, no duplicate IDs/pageerror; 59 local links; map 12/12; obsolete theme logo abort distinguished. |
| TECH-02 | Интерактивные состояния и формы | PASS | All 468 deep links, 84 categories, 12 search, native no-JS; 468 real keyboard open/close; focus finding separate. |
| TECH-03 | Chromium QA | PASS | 8 fresh Chromium, historical full 456/456 exact code tree after docs-only merge. |
| TECH-04 | Firefox и WebKit | FAIL | Firefox 14 partial focus; WebKit passes tested keyboard; engine not real iOS. |
| TECH-05 | Безопасность ссылок и ресурсов | PASS | Read-only GET/HEAD guard, local targets and no real submissions; two external URLs not confirmed. |
| TECH-06 | Конфиденциальность, cookies, формы, аналитика | PASS | No FAQ input form, mailto not sent; production consent/analytics separate. |
| TECH-07 | Статический миграционный регресс | PASS | Previously verified 2472 refs 0 errors on identical code tree, docs-only main thereafter. |
| TECH-08 | Защита preview и отсутствие побочных эффектов | PASS | Preview noindex,nofollow; no deploy or shared edit. |
| REG-01 | Все требования имеют индивидуальные вердикты | BLOCKED | 148 individual rows; blockers and NOT_RUN explicitly retained, not full audit completion. |
| REG-02 | Исправления сопоставлены по стабильным ID | NOT_RUN | No fixes approved/applied yet. |
| REG-03 | Регресс зависимостей и сценариев | NOT_RUN | No post-fix regression yet. |
| REG-04 | Условия приёмки | BLOCKED | Open findings and remaining checks; owner decision needed. |
| REG-05 | Остановиться при достижении качества | NOT_RUN | Do not advance №47 until №39 accepted. |
Totals {"PASS":80,"BLOCKED":18,"FAIL":28,"N/A":12,"NOT_RUN":10}; 148 unique. All unresolved statuses retained. Remaining full atomic cross-page source reading, actual zoom/AT, full motion visual cycle, exhaustive typography/D1 and SEO guidance, original pre-layout passport and release/analytics not claimed closed. Findings may be agreed now; final acceptance only after fixes and documented remaining limitations. №47 not started. No site code, main, registry, server or production modified.