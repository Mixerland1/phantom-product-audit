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
