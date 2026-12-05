# Автоматический сбор доказательств постраничного аудита

Не заменяет редактора, визуальный просмотр, официальный источник, production-метрики. Не добавляет новые ID и не удаляет действующие. Сборщик `tools/page_audit_evidence.py` использует Playwright и axe-core (open source). Запускается в read-only checkout через loopback HTTP; внешние запросы и POST запрещены, production/AEZA не затрагиваются. Не требуется локальная авторизация владельца при доступном CI.

## Запуск

На PR со сборщиком запускается отдельный workflow `.github/workflows/phantom-page-audit-evidence.yml`, пилот news.html. После слияния workflow можно запускать вручную с параметром page (только корневой HTML). Для следующего аудита выбрать конкретный SHA; при запуске на ветке документации проверить, что HTML и все ресурсы совпадают с проверяемым main. CI отчёт содержит actual checkout SHA и blob, версии браузеров, статус случаев. Без проверки SHA результаты не переносить.

Локально в отдельном checkout:

```sh
python -m pip install playwright==1.57.0
python -m playwright install chromium firefox webkit
npm install --prefix /tmp/phantom-audit-deps --ignore-scripts axe-core@4.10.3
python tools/page_audit_evidence.py --page news.html --expected-sha "$(git rev-parse HEAD)" --out /tmp/phantom-page-evidence --axe-js /tmp/phantom-audit-deps/node_modules/axe-core/axe.min.js
```

Windows: те же команды с путями и SHA в PowerShell; не менять оригинальный checkout. При отсутствии axe результат NOT_RUN, не PASS. Chromium fallback `--chromium-path` с указанием фактической версии. `--engines chromium` для быстрой проверки; полный межбраузерный сценарий требует трёх движков.

## Что собирается

Chromium: 375/768/1024/1440 × 2; Firefox и WebKit: 375/1440 × 2. Сохраняются viewport/full и раскрытая первая новость, rendered text, computed стили/геометрия и переносы заголовков, изображения, ссылки, дубли ID, pageerror/HTTP/локальные сетевые ошибки, состояние theme, фактическое раскрытие всех news details, клавиатура Enter и Escape, сохранение темы после перезагрузки. axe WCAG A/AA автоматически: нарушения, incomplete для ручной проверки, версия. Снимки доступны в CI artifact ZIP. Лабораторные PerformanceObserver LCP/CLS только для поддерживаемого движка, без эмуляции полевой сети, INP не измеряется; это диагностика, не CWV field p75. Отдельно проверять 320px/zoom/реальный Safari, клавиатурный маршрут и focus, ручной контраст/alt/визуал. Без просмотра скриншотов VIS-01 остаётся незавершённым. Не делать PASS из одного отсутствия axe violations.

Сборщик пишет JSON после каждого случая и краткие AUDIT_CASE/AUDIT_SUMMARY в лог. Exit 2 означает неполный запуск; наличие выявленных нарушений отражается в JSON, успешный запуск не равен качеству страницы. Не заменять результаты при повторном запуске на другом SHA. Отдельные production/analytics результаты при отсутствии доступа остаются BLOCKED/NOT_RUN. Benchmark внешних сайтов и официальные источники проверяются независимо (сборщик не обращается к внешним доменам). Lighthouse можно подключить позже только при необходимости и сопоставимой среде; ручные проверки не удалять из-за среды.

Ссылки на инструменты: https://playwright.dev/python/docs/screenshots ; https://playwright.dev/docs/accessibility-testing ; https://github.com/dequelabs/axe-core . Версии закреплены для воспроизводимости, не заявление о последних версиях.


CI runner закреплён на Ubuntu 24.04: первый run 47184839349 не дошёл до тестов, поскольку ubuntu-latest перешёл на 26.04, которую Playwright 1.57.0 не поддерживает. Не считать установочную ошибку дефектом сайта.

## Проверенный результат пилота

[Run 47185068151](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47185068151): 16/16 completed, 48 screenshots + report.json, archive 15763289772, [отчёт news.html](page-audits/news/2026-12-03-67db4c2.md). Получен и изучен ZIP через GitHub Actions artifact; JSON SHA-256 сверяется с AUDIT_SUMMARY, screenshot creation и actual visual review отдельно. Установочные ошибки runner и отказы инструментов не считать дефектами сайта. Одинаковые axe нарушения группировать по selector, theme и ширине, не суммировать повторные случаи как отдельные ошибки. `ERR_ABORTED` при смене темы/перезагрузке проверять отдельно: без привязки к фазе не объявлять битым ресурсом. Измерение размера ресурса относится к loopback, не production, CLS из суммы layout-shift – диагностическая величина, не session-window CWV. Для будущих страниц использовать тот же механизм; расширенные ручные/внешние проверки остаются отдельными. Артефакты имеют 14-дневное хранение, сохранять существенные цифры и локаторы в долговечном Markdown evidence ledger.


## Расширенный сбор (schema 2)

`page_audit_checks.py` – вспомогательный модуль того же сборщика, не второй независимый скилл. Проверяет все корневые HTML: точные дубли мета, входящие и исходящие href; для выбранной страницы инвентаризирует все ссылки из DOM, проверяет существование локальных целей и якорей (статические или ограниченный браузерный probe динамического ID). Внешние URL только перечисляются; не считать их работоспособными без отдельной проверки. Корневой каталог шире canonical реестра, охват явно указан. Не обходить авторизацию и не следовать произвольным внешним адресам.

В каждом режиме собираются кандидаты типографики по DOM с временным раскрытием всех main details и восстановлением состояния: обычный пробел после коротких слов, длинное тире, число/единица, конечная точка в заголовке/кнопке, скрытый br со склейкой слов. Это не автоматический корректор; исключения, цитаты, имена, NBSP и контекст проверяет редактор. Никаких замен в HTML. Tab/Shift+Tab trace в 375/1440 Chromium обеих тем, Space для details, geometry/center hit – подсказка для ручного осмотра фокуса, не доказательство всей WCAG. Дополнительные 6 режимов: 320px, эквивалент 200% zoom через половинный CSS viewport, root-font 200% surrogate (rem only), обе темы; два последних не объявлять настоящим browser zoom. Для канонической shared consultation формы – пустые/невалидные/валидные synthetic inputs, точечная замена единственного mailto assignment в памяти только специального тестового context, перехват готового черновика без внешнего клиента. Это не проверка фактической отправки или OS mail handler; иные формы требуют adapter. Никаких POST, внешних запросов или реальных данных.

Unit test: `python -m unittest discover -s tools -p test_page_audit_checks.py -v`. JSON schema 2 содержит inventory, rendered_links, typography, keyboard, edge_modes, form_probe, лог AUDIT_EXTRA. Записывается фаза отмены сетевого запроса. Для REG/SEO/A11Y использовать конкретные результаты; не автоматически переводить целые ID в PASS, если часть методов ещё не выполнена. Lighthouse/полевая скорость и внешний визуальный benchmark остаются отдельными задачами, не вводить внешний сетевой доступ в read-only тестовый контур. 


### Автономный выбор следующей страницы через GitHub

`.github/phantom-page-audit-request.json` (schema 1, поле page – корневой HTML) – параметр PR workflow. При отсутствии ручного input выбирается page из него. Для аудита другой страницы изменить только этот файл в отдельной audit-ветке/PR от актуального main, вместе с фиксацией целевого SHA в отчёте. Это запускает workflow без необходимости иметь недоступный некоторым GitHub-коннекторам API dispatch. Ручной workflow_dispatch по-прежнему может переопределять page. Проверять, что выбранная страница и assets идентичны проверяемому main, по diff и SHA. Не менять main или HTML ради запуска. Инструмент проверяет actual checkout SHA; request не даёт разрешения публиковать. Базовые performance и screenshots снимаются до временного раскрытия details и probe переходов; иначе диагностическое изменение DOM могло бы исказить метрики.


Проверенный schema 2: [run 47190331450](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47190331450), 16/16 + 6 edge captures, 54 PNG, JSON сверенного SHA-256 `2c0779f6d79ac804628dcca60040a751b4fcfd161d0c2f8f0c6c9c6a19690f08`, 61 HTML inventory, 56 local unique rendered targets без missing, synthetic form PASS. Выявлен F17 (320px → document 346px, обрезано shared menu). Первый number-unit regexp не распознавал кириллицу через ASCII boundary: исправлен Unicode boundary, проверены 8 JavaScript fixtures, добавлен browser regression test; не использовать отсутствие regex matches как PASS. Первое schema 2 performance измерение не использовать для baseline из-за порядка временного раскрытия; порядок исправлен в 76404c9. Более поздние изменения тестировать отдельно. См. индивидуальный отчёт §11.


## Lighthouse и внешний визуальный benchmark

Тот же workflow теперь имеет независимые jobs evidence, lighthouse, benchmark. Сборщик Lighthouse 13.6.0 запускает 3 mobile + 3 desktop Chrome прогона в свежем профиле, только local loopback; внешний сетевой доступ блокируется локальным proxy, формы не отправляются. Симулированная сеть и CPU, сохраняются LHR JSON, настройки, версия, LCP/CLS/TBT/FCP/Speed Index/bytes, медианы. TBT не INP, localhost не production и не field p75. Не переносить SEO/noindex score preview в production. Отдельно проверять одинаковые условия при регрессии. Если один запуск не завершён, не считать профиль полностью измеренным.

В request-файле benchmark – 3–5 релевантных публичных страниц с id, url, host, why и ограниченным asset_hosts. Для news: ASC Technologies, Motorola Solutions, Genetec; для каждой другой страницы подобрать собственные аналоги по её назначению. Ручной page override без соответствующего manifest даёт NOT_RUN, не reuse старых примеров. Отдельный анонимный browser context для каждого desktop/mobile, только публичные HTTPS GET/HEAD, запрет WebSocket/POST/downloads, никаких логинов или принятия необязательных cookies; допускается только единственная видимая кнопка с точным однозначным текстом Reject all / Decline all / Only necessary cookies, со снимком до и после, внешние unrelated hosts блокируются. Сохраняются дата/версия/URL/status, три последовательных viewport и full screenshot при разумной длине. HTTP error/challenge → BLOCKED; CAPTURED лишь означает наличие снимка. Проверить cookie overlay, недогруженные ресурсы и реально просмотреть снимки; заменить недоступный референс на релевантный публичный вариант, не обходить блокировку. Не копировать дизайн или факты конкурентов. Артефакты и выводы сохранять раздельно, 14 дней хранения. Не отправлять данные МДИС внешним сайтам. 


Первый benchmark run 47192464597: все шесть режимов захвачены (23 JPEG, checksum ab54dc0eefff4b9cabbf5598f77981e8b558055b64f0538d0d1ab926c3f572a4), но ручной просмотр обнаружил перекрытие ASC cookie-баннером, а Genetec – Unauthorized overlay и мобильный document 643px. Это не дефекты МДИС и не полноценные эталоны дизайна. Доработан сборщик: безопасное отклонение необязательных cookies строго по видимой однозначной кнопке, фиксация до/после; Unauthorized/доступ отдельно BLOCKED, flags для overflow/consent. В request Genetec заменён на Verint и Axis, 4 кандидата; минимум три пригодных аналога определяется только после просмотра. Внешние ограничения не обходить. Motorola частично доступен: отключённые сторонние скрипты поиска/consent могут влиять на вид, карточки пригодны как референс.


### Проверка полного контура

[Run 47192464597](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47192464597) и [run 47193203418](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47193203418): все три jobs SUCCESS; Lighthouse 6/6 каждый, mobile median 98/100, desktop 100/100, 5 627 769 B загрузки, F14 подтверждён. Повтор benchmark 8/8 captured, 33 JPEG; после реального просмотра три пригодных примера ASC, Motorola, Verint, Axis частичный, Genetec исключён. ASC overlay исчез после Reject all несмотря на автоматический флаг; Axis Only necessary не соответствовал строгому regexp, не обходить и не засчитывать неполноценный снимок. Motorola search/consent scripts блокированы, оценивать только видимое. Оба модульных теста PASS, 16/16 evidence. Подробные результаты и ограничения в [news audit §12](page-audits/news/2026-12-03-67db4c2.md). Сборщик достаточен для использования на следующих страницах; новые проверки не добавлять без измеримой необходимости. Для нового page request указать соответствующие референсы и SHA, затем получить и изучить артефакты всех трёх jobs.

## Дополнение 06.12.2026 – дизайн-проектирование и проверка сценариев
Применять [PHANTOM_DESIGN_METHOD.md](PHANTOM_DESIGN_METHOD.md) к существующим ID. Benchmark request остаётся schema 1 и 3–5 подходящих публичных страниц на запуск: минимум три пригодных B2B-аналога; дополнительные примеры конкретных цифровых приёмов включать в пределах лимита либо отдельным запросом с доказательствами, если полезны. Не менять runner/schema ради документации. Результат CAPTURED не считается визуальным PASS. Сценарные тесты page-owned компонентов дополняют сборщик, не заменяют его: реальный клик и результат, отдельные проверки offline/online, независимые результаты всех объектов, проверка motion за полный цикл и reduced motion; при video chapter click требовать продвижение content clock без второго Play, если это согласованная функция. Сохранять evidence на конкретном SHA, не смешивать owner acceptance с независимым просмотром/production. Пример [PR #145](https://github.com/Mixerland1/phantom-product-audit/pull/145), [приёмка новостей](page-audits/news/NEWS_NTV_EXTENSION_HANDOFF_CURRENT.md).
