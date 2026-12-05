# Реестр иллюстраций новостей МДИС

Канонический источник: [news-image-registry.json](news-image-registry.json). Список публикаций/путей: [news-redesign-manifest.json](news-redesign-manifest.json). Правила генерации: [phantom-news-image-creator](../../../.agents/skills/phantom-news-image-creator/SKILL.md). Старт: [промпт новой сессии](../../../prompts/NEWS_IMAGE_CREATOR.md).

## Схема 1

Одна запись items на news_id (anchor manifest). N31 не отдельная запись. Порядок задаётся sequence из manifest. Пустой реестр означает отсутствие зафиксированных выбранных концепций, а не доказательство отсутствия изображений в чужих чатах; при восстановлении проверить ветку и прежние утверждённые изображения. Нельзя считать предварительные scene из manifest уже использованными.

Поля записи: news_id, sequence, title, source_urls, expected_asset, status, rounds[], selected (round_id, number, idea_id, fingerprint), generations[], approved_asset, similarity_review, updated_at. Каждый раунд: round_id, created_at, source_evidence, exactly five ideas (id, number, title, concept, fingerprint, logos_planned, differentiation, risk). Отпечаток: scene_type, environment, main_subject, secondary_subjects, metaphor, composition, camera_angle, shot_scale, lighting, palette, logo_placement, logo_entities, visual_formula. История не перезаписывается при коррекциях; изменения в generations (id, prompt_summary, fingerprint_actual_or_intended, result_locator_if_verified, review, logos, created_at). Для логотипов: entity, official_page_url, asset_url, verified_at, version, extraction_method, placement_method, accuracy_status, rights_status, omission_reason. Для принятого файла: path, git_blob_sha, sha256_if_available, width, height, byte_size, format, alt, derivative_paths, owner_acceptance. Неизвестное поле null, не выдумывать.

Статусы:
- ideas_offered – раунд пяти идей сохранён, выбора нет;
- selected – номер зафиксирован, генерация ещё не подтверждена;
- generated – результат действительно создан, ожидается принятие/коррекция;
- approved_pending_asset – владелец принял, но реальный файл в GitHub не подтверждён;
- approved – принято владельцем и проверено наличие корректного файла в ветке;
- deferred – владелец отложил, история сохраняется.
Не использовать approved для концепции, заготовки или отсутствующего файла. Переходы: ideas_offered → selected → generated → approved_pending_asset → approved (или generated → approved при подтверждённом файле); коррекция возвращает к selected/generated той же новости с сохранением прежних генераций. Deferred не стирает отпечаток. Не переходить самовольно к другой новости.

Перед выдачей пяти вариантов – read registry + manifest; после выбора – записать selected; после генерации – записать подтверждённый результат, если доступен; после принятия – проверить actual asset, обновить статус. Если инструмент генерации заканчивает ответ до записи результата, восстановить на следующем ходе из реально доступного результата, не придумывая его. Записывать через ожидаемый head SHA рабочей ветки; при конфликте перечитать, объединить, не force-push. Сводную таблицу ниже обновлять из JSON, а не наоборот.

## Текущая очередь

33 материала, 34 исходных URL. Принято владельцем 16/33; подтверждённых в GitHub мастеров 0/33. Предварительные сюжеты manifest не являются выбранными идеями.

| № | ID | Файл | Статус |
| --- | --- | --- | --- |
| 1 | `news-asr` | `assets/news/asr.webp` | approved_pending_asset |
| 2 | `news-minprom` | `assets/news/minprom.webp` | approved_pending_asset |
| 3 | `news-aviaton` | `assets/news/aviaton.webp` | approved_pending_asset |
| 4 | `news-cross` | `assets/news/cross.webp` | approved_pending_asset |
| 5 | `news-goodwin-eltex` | `assets/news/goodwin-eltex.webp` | approved_pending_asset |
| 6 | `news-siprec-protei` | `assets/news/siprec-protei.webp` | approved_pending_asset |
| 7 | `news-monitoring` | `assets/news/monitoring.webp` | approved_pending_asset |
| 8 | `news-eltex-phones` | `assets/news/eltex-phones.webp` | approved_pending_asset |
| 9 | `news-voip-trial` | `assets/news/voip-trial.webp` | approved_pending_asset |
| 10 | `news-rosseti-northwest` | `assets/news/rosseti-northwest.webp` | approved_pending_asset |
| 11 | `news-rosseti-inspection` | `assets/news/rosseti-inspection.webp` | approved_pending_asset |
| 12 | `news-novovoronezh-npp` | `assets/news/novovoronezh-npp.webp` | approved_pending_asset |
| 13 | `news-rostov-npp-supply` | `assets/news/rostov-npp-supply.webp` | approved_pending_asset |
| 14 | `news-rosneft-vankor` | `assets/news/rosneft-vankor.webp` | approved_pending_asset |
| 15 | `news-phantom-52` | `assets/news/phantom-52.webp` | approved_pending_asset |
| 16 | `news-rostov-cross-2023` | `assets/news/rostov-cross-2023.webp` | approved_pending_asset |
| 17 | `news-kursk-npp2` | `assets/news/kursk-npp2.webp` | generated |
| 18 | `news-phantom-cross-astra` | `assets/news/phantom-cross-astra.webp` | not_started |
| 19 | `news-radioelectronic-registry` | `assets/news/radioelectronic-registry.webp` | not_started |
| 20 | `news-production-confirmation` | `assets/news/production-confirmation.webp` | not_started |
| 21 | `news-phantom-astra-development` | `assets/news/phantom-astra-development.webp` | not_started |
| 22 | `news-dgk-training` | `assets/news/dgk-training.webp` | not_started |
| 23 | `news-rosseti-recommendation` | `assets/news/rosseti-recommendation.webp` | not_started |
| 24 | `news-rzd-project` | `assets/news/rzd-project.webp` | not_started |
| 25 | `news-ntv-digital-freedom` | `assets/news/ntv-digital-freedom.webp` | not_started |
| 26 | `news-ntv-internet-future` | `assets/news/ntv-internet-future.webp` | not_started |
| 27 | `news-yarovaya-2018` | `assets/news/yarovaya-2018.webp` | not_started |
| 28 | `news-software-registry` | `assets/news/software-registry.webp` | not_started |
| 29 | `news-selective-upgrade` | `assets/news/selective-upgrade.webp` | not_started |
| 30 | `news-rosseti-east-training` | `assets/news/rosseti-east-training.webp` | not_started |
| 31 | `news-leningrad-npp2` | `assets/news/leningrad-npp2.webp` | not_started |
| 32 | `news-kudankulam-spares` | `assets/news/kudankulam-spares.webp` | not_started |
| 33 | `news-mosenergo-history` | `assets/news/mosenergo-history.webp` | not_started |

## Проверка целостности

Уникальный news_id; принадлежность manifest; 5 уникальных номеров 1–5 в каждом раунде; selected ссылается на существующую идею; approved требует owner_acceptance и подтверждённый blob, размер и путь; ни одной записи без истории, если она когда-либо генерировалась. Проверять отсутствие дублей файлов между новостями и сходство выбранных отпечатков. Отдельно проверять фактические изображения при их наличии. Реестр не меняет фактический статус страницы, не публикуется на AEZA.

## Проверка логотипов – уточнение владельца 04.12.2026

Для подтверждения начертания достаточно официального сайта производителя либо двух независимых интернет-источников с одинаковым знаком соответствующей компании/продукта. Фиксировать ссылки и визуальное совпадение (`LOGO_REFERENCE_VERIFIED`), отдельно проверять знак в кадре (`LOGO_QA_PASS`). Отсутствие скачанного файла (`ASSET_ACCESS_BLOCKED`) не означает неподлинность; SVG и хеш не обязательны для визуального подтверждения. Не проводить рутинную юридическую экспертизу каждого логотипа, не утверждать невыданные права. Исторические записи и шесть утверждённых изображений не менять автоматически. Правило стоп после первого видимого изображения сохраняется.

## Референс логотипа владельца

Исходный SVG МДИС: [mdis-owner.svg](../../../assets/news/_references/mdis-owner.svg). Растровый оригинал `logo.webp` указан в JSON по идентификатору файла и SHA-256; в GitHub пока не загружен. ASR принят владельцем, WebP 1600×900 подготовлен локально; ожидает фактической загрузки. Отвергнутые изображения не добавлять в assets.

Официальный исходник Phantom, предоставленный владельцем 04.12.2026: [phantom-owner.svg](../../../assets/news/_references/phantom-owner.svg). Использовать приоритетно; оригинальный SVG проверен по Git blob SHA. Для N04 владелец отдельно разрешил номер 5.5.0; Astra Linux пока требует оригинального знака.

## Контрольная точка 04.12.2026

Сессия завершена. [Handoff и карта файлов](NEWS_IMAGE_HANDOFF_2026-12-04.md): 5/33 приняты, 0/33 бинарных мастеров подтверждены в GitHub. Архив из пяти утверждённых мастеров и четырёх исходников логотипов создан и проверен; в GitHub не загружен. Историческая контрольная точка выше сохраняется. В продолжении сессии N06 `news-siprec-protei` принят именно приложенный владельцем кадр до ретуши; мастер 1600×900 подготовлен, ожидает передачи. Точность обоих знаков и права не подтверждены. Актуальный итог: 6/33 приняты, 0/33 мастеров в GitHub. Скилл исправлен: preflight исходников до генерации, стоп после первого видимого кадра, запрет самовольной коррекции и неизменность явно принятого кадра; визуальная приёмка отдельно от QA/прав. N07 `news-monitoring`: вариант №3 принят владельцем без изменений, условный сервер без логотипа; мастер WebP подготовлен. Актуальный итог: 7/33 приняты, 0/33 мастеров в GitHub. N08 `news-eltex-phones`: получены фото, первый показанный вариант принят, мастер подготовлен без ретуши. Знак Phantom в кадре отличается от исходника. Актуальный итог: 8/33 приняты, 0/33 мастеров в GitHub. N09 `news-voip-trial`: выбран №1, g01 показан; владелец запросил правильный знак Phantom и звуковую волну на фоне. Коррекция g03: настоящий Phantom и волна. По следующему запросу владельца g04: добавлено реальное фото Phantom Pro уровня 6 из assets/products/phantom-pro-level-6.jpg, Git blob проверен; композиция сохранена. Ожидается приёмка g04.

## Закрытие сессии 02 – 04.12.2026

[Актуальный handoff](NEWS_IMAGE_HANDOFF_2026-12-04_SESSION_02.md). N09 принят именно g07 (не g04); визуальная приёмка, точность исходных пикселей логотипа и сервера не подтверждена. 9/33 приняты, 24 остаются, 0/33 бинарных мастеров в GitHub. Архив второй сессии содержит четыре проверенных мастера N06–N09. Следующая N10 `news-rosseti-northwest`.


## N10 – принятие и усиление правил логотипов

04.12.2026: принят g02, 10/33. Подлинный Phantom наложен непосредственно из SVG; остальные пиксели сохранены при коррекции. Знак Россети не подтверждён как прямое наложение. Мастер 1600×900 подготовлен, бинарная передача отложена. По прямому указанию владельца добавлен обязательный технический шлюз §4.0 скилла для МДИС и Phantom, усилен стартовый промпт.


04.12.2026: N11 принят исправленный g02, 11/33; мастер WebP подготовлен, бинарный перенос отложен. N12 – пять концепций предложены.


04.12.2026: N12 выбран по фото объекта владельца; g01 – композиция, g02 – ошибочный знак, g03 – исправление точным SVG из чистого g01, ожидается приёмка. В скилле §3.1 добавлено обязательное правило поиска реальных фотографий названных объектов до пяти концепций и запрет генеративной правки логотипа на готовом кадре.


04.12.2026: N12 g03 принят, 12/33; WebP мастер подготовлен, передача отложена. N13: пять концепций с референсами реальной Ростовской АЭС, права и фактический доступ к исходным фото требуют проверки перед генерацией.


04.12.2026: N13 g02 принят, 13/33; мастер WebP подготовлен, передача отложена. N14: пять концепций с реальными фото Ванкора; источники проверены, права и байты не подтверждены.


04.12.2026: N14 g02 принят в показанном виде, 14/33; WebP подготовлен, передача отложена. Два знака Phantom и знак Роснефти генеративные, не исправлять принятый кадр без указания владельца. N15 – пять концепций предложены.


04.12.2026: N15 g08 окончательно принят, 15/33; WebP мастер 1600×900 подготовлен и хеш проверен, бинарная передача отложена. N16 – пять концепций с реальными фото Ростовской АЭС; права и байты пока не подтверждены.


04.12.2026: N16 g04 принят, 16/33; WebP подготовлен, передача отложена. N17 – пять концепций предложены с фото строящейся Курской АЭС-2.


04.12.2026: N17 g02 не принят – изображён вымышленный корпус, знак Phantom неправильный, хотя исходник был найден. В скилле §3.2 добавлен проверенный каталог конкретных путей/ Git blob SHA и обязательная фактическая привязка файлов ASSET_BINDING для прямого композитинга; стартовый промпт синхронизирован. Принятые N01–N16 не изменены.
