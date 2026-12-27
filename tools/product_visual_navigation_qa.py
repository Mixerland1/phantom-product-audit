"""Verify the catalogue terrain, product photo display and four in-page links."""
import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = """phantom-pro-level-6 phantom-pro-level-5 phantom-pc-2 phantom-micro
phantom-ultra phantom-boards phantom-cross phantom-active phantom-monitoring
stantsiya-zapisi aviaton pultex""".split()
SPEC_NOTES = {
    "phantom-pc-2": ("#specification .product-spec-note", "Количество плат и состав поставки зависят от выбранной конфигурации."),
    "phantom-pro-level-5": ("#specification .product-spec-note", "Количество плат и состав поставки зависят от выбранной конфигурации."),
    "phantom-pro-level-6": ("#specification .product-spec-note", "Количество плат и состав поставки зависят от выбранной конфигурации."),
    "phantom-ultra": ("#specification .product-spec-note", "Количество плат и состав поставки зависят от выбранной конфигурации."),
    "phantom-boards": ("#ph600 .product-spec-note", "Тип и количество плат зависят от линий связи и конфигурации регистратора."),
    "phantom-cross": ("#requirements .product-spec-note", "В таблице приведены минимальные требования к серверу установки. Процессор, оперативную память, сеть и архив подбирают с учётом числа каналов, VoIP-трафика, пользователей и размещения компонентов."),
    "phantom-active": ("#specification .product-spec-note", "В таблице приведены характеристики Phantom Active с Siemens HiPath 4000. Для OpenScape и других совместимых АТС число контролируемых линий, одновременных разговоров и состав функций определяются документацией конкретной интеграции."),
    "phantom-monitoring": ("#parameters .product-spec-note", "Перечень контролируемых параметров зависит от версии Phantom Cross и конфигурации системы."),
    "stantsiya-zapisi": ("#specification .product-spec-note", "Количество и состав оборудования Станции записи зависят от конфигурации проекта."),
    "aviaton": ("#specification .product-spec-note", "В ранее поставлявшейся версии количество станций и каналов записи зависело от конфигурации системы."),
    "pultex": ("#architecture .product-spec-note", "Число диспетчерских рабочих мест, одновременных вызовов и состав оборудования определяются проектом."),
    "phantom-micro": ("#specification .micro-note", "Количество каналов и состав поставки зависят от выбранной конфигурации."),
}
WIDTH = int(os.environ.get("PHANTOM_QA_WIDTH", "375"))
OUT = ROOT / "qa-artifacts" / f"product-visual-{WIDTH}"
OUT.mkdir(parents=True, exist_ok=True)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
errors = []

def terrain(page):
    return page.locator("main > .hero > .phantom-landscape[data-landscape=products] > svg").evaluate("(svg) => svg.outerHTML")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in ("light", "dark"):
            context = browser.new_context(viewport={"width": WIDTH,"height": 900},color_scheme=theme,reduced_motion="reduce")
            context.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            page = context.new_page()
            page.goto(base+"phantom-catalog.html", wait_until="load")
            reference = terrain(page)
            page.goto(base+"phantom-micro.html", wait_until="load")
            micro_hero = page.locator("main > #product-description")
            micro_height = micro_hero.bounding_box()["height"]
            micro_metrics = micro_hero.evaluate("""e => {
                const h=getComputedStyle(e), v=e.querySelector(".micro-visual"), s=getComputedStyle(v);
                return [h.minHeight,h.paddingTop,h.paddingBottom,s.minHeight,s.paddingTop,s.backgroundColor,getComputedStyle(v,"::before").backgroundImage];
            }""")
            for name in PAGES:
                try:
                    response = page.goto(base+name+".html", wait_until="load")
                    assert response.status == 200, "HTTP"
                    note_selector, note_text = SPEC_NOTES[name]
                    spec_note = page.locator(note_selector)
                    assert spec_note.count() == 1 and spec_note.is_visible(), "Specification note missing"
                    assert " ".join(spec_note.inner_text().split()) == note_text, "Specification note text"
                    assert spec_note.evaluate("(e) => getComputedStyle(e).marginTop === '20px'"), "Specification note spacing"
                    assert spec_note.evaluate("(e) => e === e.parentElement.lastElementChild"), "Specification note placement"
                    assert page.locator("html").get_attribute("data-theme") == theme, "Theme"
                    assert terrain(page) == reference, "Catalogue SVG differs"
                    hero = page.locator("main > .hero.product-landscape-hero")
                    assert hero.evaluate("(e) => getComputedStyle(e).backgroundImage") == "none", "Legacy background"
                    assert hero.locator(".phantom-landscape").get_attribute("aria-hidden") == "true", "Terrain accessibility"
                    assert hero.locator(".phantom-landscape").get_attribute("data-landscape-active") is None, "Reduced motion"
                    assert hero.locator(".wrap").first.evaluate("(e) => +getComputedStyle(e).zIndex >= 1"), "Foreground stacking"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Horizontal overflow"
                    photos = page.locator('main img[src*="assets/products/"]')
                    for photo in photos.all():
                        photo.scroll_into_view_if_needed()
                        assert photo.evaluate("(e) => e.decode().then(() => e.naturalWidth > 0)"), "Photo decode"
                        if any(x in photo.get_attribute("src") for x in ("phantom-active-hero.webp","phantom-ph-200.jpg","phantom-ph-600.jpg")):
                            assert photo.evaluate("(e) => getComputedStyle(e).clipPath !== 'none'"), "Photo mask missing"
                    if name in ("phantom-pc-2","phantom-pro-level-5","phantom-pro-level-6","phantom-ultra"):
                        visual = hero.locator(".compact-product-visual")
                        assert visual.count() == 1
                        metrics = hero.evaluate("""e => {
                            const h=getComputedStyle(e), v=e.querySelector(".compact-product-visual"), s=getComputedStyle(v);
                            return [h.minHeight,h.paddingTop,h.paddingBottom,s.minHeight,s.paddingTop,s.backgroundColor,getComputedStyle(v,"::before").backgroundImage];
                        }""")
                        assert metrics == micro_metrics, f"MICRO hero style mismatch: {metrics} vs {micro_metrics}"
                        assert visual.evaluate("(e) => getComputedStyle(e).boxShadow === 'none' && getComputedStyle(e).backgroundImage === 'none'"), "Rectangular photo card returned"
                        if WIDTH == 1440:
                            assert abs(hero.bounding_box()["height"] - micro_height) <= 2, "Desktop hero height differs from MICRO"
                        print("MICRO_HERO_MATCH", WIDTH, theme, name, hero.bounding_box()["height"], flush=True)
                    if name == "phantom-micro":
                        # The accepted comparison intentionally contains three other models.
                        # Verify these exact original images and routes, not a single filename for all.
                        micro_photo = "assets/products/phantom-micro-catalog-cutout-20261215.svg"
                        hero_photo = hero.locator("img.micro-product-image")
                        assert hero_photo.count() == 1
                        assert hero_photo.get_attribute("src").split("?")[0] == micro_photo
                        choice = page.locator("#comparison .micro-choice")
                        assert choice.locator(".micro-model").count() == 4
                        assert choice.locator(".micro-model--current img").get_attribute("src").split("?")[0] == micro_photo
                        model_links = {
                            "phantom-pc-2.html": "assets/products/phantom-pc-2-cutout.png",
                            "phantom-pro-level-5.html": "assets/products/phantom-pro-level-5-cutout.png",
                            "phantom-pro-level-6.html": "assets/products/phantom-pro-level-6-open-20261117.webp",
                        }
                        assert choice.locator("a.micro-model").count() == len(model_links)
                        for href, src in model_links.items():
                            model = choice.locator(f'a.micro-model[href="{href}"]')
                            assert model.count() == 1
                            assert model.locator("img").get_attribute("src").split("?")[0] == src
                        assert photos.count() == 5
                    if page.locator(".mdis-cookie-banner button", has_text="Отклонить").is_visible():
                        page.locator(".mdis-cookie-banner button", has_text="Отклонить").click()
                    page.add_style_tag(content="html{scroll-behavior:auto!important}")
                    page.evaluate("window.scrollTo(0,0)")
                    assert page.locator("main .product-sector-links").count() == 0, "Redundant sector links returned"
                    context_nav = page.locator("main > nav.solutions-switcher")
                    assert context_nav.count() == 1, "Product context navigation missing"
                    assert context_nav.locator(".solutions-switcher-label").get_attribute("href") == "phantom-catalog.html"
                    if name == "phantom-cross":
                        assert page.locator('main section a[href="phantom-monitoring.html"]').count() == 1
                        assert page.locator('main #docs a[href$=".pdf"]').count() == 3
                    if name == "phantom-monitoring":
                        assert page.locator('main section a[href="phantom-cross.html"]').count() == 1
                        assert page.locator('main section a[href="support-phantom-cross.html"]').count() == 1
                    if name == "phantom-active":
                        for href in ("selective-recording.html", "ip-telephony.html"):
                            assert page.locator(f'main section a[href="{href}"]').count() == 1
                    if name == "aviaton":
                        assert page.locator('#product-application a[href="aviation-transport.html"]').count() == 1
                        assert page.locator('#product-application a[href="electroenergetika.html"]').count() == 0
                    if name == "pultex":
                        assert page.locator('main section a[href="https://pultex.pro/"]').count() == 1
                    nav = page.locator("main > .product-section-nav")
                    links = nav.locator("a")
                    assert links.all_text_contents() == ["Описание","Преимущества","Применение","Спецификация"]
                    if name == "phantom-micro":
                        assert page.locator("section#interfaces,.micro-pair").count() == 0
                        assert page.locator("#interfaces").count() == 1
                        assert page.locator("#specification .micro-spec").count() == 1
                        assert page.locator(".hero").get_by_text("До 8", exact=True).count() == 1
                        assert page.locator(".hero").get_by_text("До 20", exact=True).count() == 1
                    if name in ("phantom-ultra", "phantom-pc-2", "phantom-pro-level-5", "phantom-pro-level-6"):
                        assert "ёмкост" not in page.locator("main #product-benefits").inner_text().lower()
                    if name in ("phantom-ultra", "phantom-pc-2", "phantom-pro-level-5"):
                        point = page.locator(".hero-points li").nth(2)
                        expected = ("встроенные", "экран + клавиатура") if name == "phantom-ultra" else ("управление", "по сети и локально" if name == "phantom-pro-level-5" else "по сети или локально")
                        assert point.locator("strong").inner_text().replace("\u00a0", " ") == expected[0]
                        assert point.locator("span").inner_text().replace("\u00a0", " ") == expected[1]
                    if name in ("phantom-pc-2", "phantom-pro-level-5", "phantom-pro-level-6", "phantom-micro"):
                        platform = page.locator("#specification [role=row]").filter(has=page.get_by_role("rowheader", name="ОС и СУБД", exact=True))
                        assert platform.count() == 1
                        cell = platform.locator("[role=cell]")
                        assert cell.locator("br").count() == 1, "Platform pairs must be on separate lines"
                        assert cell.inner_text().replace("\u00a0", " ").splitlines() == ["Windows 10 Pro Rus, MS SQL", "Astra Linux, PostgreSQL"]
                        if name != "phantom-micro":
                            assert page.locator('#specification a[href="phantom-boards.html"]').count() == 1
                            assert "RAM DDR" not in page.locator("#specification").inner_text()
                    if name in ("phantom-pro-level-5", "phantom-pro-level-6"):
                        # Shared vertical boundaries and equal-height stacks on desktop.
                        section = page.locator("#product-benefits")
                        left = section.locator(".capacity-card").bounding_box()
                        right = section.locator(".capacity > .benefits").bounding_box()
                        upper = [el.bounding_box() for el in section.locator(".capacity > .benefits > .benefit").all()]
                        lower = [el.bounding_box() for el in section.locator(".product-dedup-two > .feature").all()]
                        metrics = [el.bounding_box() for el in section.locator(".capacity-item").all()]
                        track = section.locator(".capacity > .benefits > .benefit").first
                        assert track.evaluate("el => getComputedStyle(el, '::before').content") == '""'
                        assert track.evaluate("el => getComputedStyle(el, '::before').animationName") == "none", "Reduced motion must leave only static tracks"
                        assert section.locator(".product-dedup-two > .feature").first.evaluate("el => getComputedStyle(el, '::after').content") == '""'
                        if WIDTH == 1440 and theme == "light":
                            page.emulate_media(reduced_motion="no-preference")
                            section.scroll_into_view_if_needed()
                            page.wait_for_function("document.querySelector('.pro-benefits').hasAttribute('data-pro-motion')")
                            assert track.evaluate("el => getComputedStyle(el, '::before').animationPlayState") == "running"
                            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                            page.wait_for_function("!document.querySelector('.pro-benefits').hasAttribute('data-pro-motion')")
                            assert track.evaluate("el => getComputedStyle(el, '::before').animationPlayState") == "paused"
                            page.emulate_media(reduced_motion="reduce")
                        if WIDTH > 900:
                            near = lambda a, b: abs(a-b) <= 1
                            assert near(left["width"], right["width"]), "Pro benefit columns differ in width"
                            assert near(left["y"], upper[0]["y"]) and near(left["y"]+left["height"], upper[-1]["y"]+upper[-1]["height"]), "Pro benefit stack edges do not align"
                            assert all(near(i["height"], upper[0]["height"]) for i in upper), "Pro benefit cards have unequal height"
                            for a, b in zip((left, right), lower):
                                assert near(a["x"], b["x"]) and near(a["width"], b["width"]), "Pro upper and lower columns do not align"
                            assert near(metrics[0]["height"], metrics[2]["height"]), "Pro capacity rows have unequal height"
                            assert near(left["y"]+left["height"]-metrics[-1]["y"]-metrics[-1]["height"], metrics[0]["x"]-left["x"]), "Pro capacity grid does not fill the card"
                    if name in ("phantom-pro-level-5", "phantom-pro-level-6"):
                        app = page.locator("#capabilities .pro-application-grid")
                        cards = app.locator(".feature")
                        assert cards.count() == 3
                        assert all(value in app.inner_text() for value in ("Энсертико", "ВНИИАС", "9001:2015", "Россети"))
                        assert app.locator("a[href='certificates.html#rosseti']").count() == 1
                        if WIDTH > 900:
                            bounds = [el.bounding_box() for el in cards.all()]
                            actions = [el.bounding_box() for el in app.locator(".pro-application-links").all()]
                            assert all(abs(b["width"]-bounds[0]["width"]) <= 1 and abs(b["height"]-bounds[0]["height"]) <= 1 for b in bounds)
                            assert all(abs(b["y"]-actions[0]["y"]) <= 1 for b in actions), "Pro application actions must align"
                    if name == "phantom-pro-level-5":
                        capacity = page.locator("#product-benefits .capacity-card")
                        assert capacity.locator("p").count() == 0
                        assert capacity.locator(".capacity-item b").all_inner_texts() == ["32", "48", "6", "30"]
                        technical = page.locator("#product-benefits .pro5-technical-features").inner_text()
                        assert all(value in technical for value in ("D‑канале", "Создание базы данных", "Panasonic"))
                        application = page.locator("#capabilities")
                        assert all(value in application.inner_text() for value in ("Энсертико", "ВНИИАС", "9001:2015", "Россети"))
                        assert application.locator("a[href='certificates.html']").count() == 1
                    if name == "phantom-pro-level-6":
                        capacity = page.locator("#product-benefits .capacity-card")
                        assert capacity.locator("p").count() == 0
                        assert capacity.locator(".capacity-item b").all_inner_texts() == ["88", "132", "22", "30"]
                        benefits = page.locator("#product-benefits")
                        assert benefits.locator(".benefit").count() == 3
                        assert "Подключение новых линий" in benefits.inner_text()
                        technical = benefits.locator(".pro6-technical-features")
                        assert technical.locator("article.feature").count() == 2 and "Panasonic" in technical.inner_text()
                        application = page.locator("#capabilities")
                        assert "Проверено десятилетиями работы" in application.inner_text()
                        assert all(application.locator(f"a[href='{path}']").count() == 1 for path in ("clients.html", "reviews.html", "certificates.html"))
                    if name == "phantom-pc-2":
                        assert "Стандартные комплектующие офисных компьютеров широко доступны и сравнительно недороги. Это делает Phantom PC 2 выгодным решением для небольших систем записи переговоров." in " ".join(page.locator("#capabilities").inner_text().split()), "PC 2 small-channel application"
                        assert "Окончательная спецификация согласовывается" not in page.locator("main").inner_text()
                        assert "Практичное решение для предприятий." in hero.locator(".lead").inner_text().replace("\u00a0", " ")
                        assert "даёт возможность расширять и модернизировать" in hero.locator(".lead").inner_text().replace("\u00a0", " ")
                    if name == "phantom-boards":
                        board_visual = hero.locator(".boards-hero-side.compact-product-visual")
                        assert board_visual.count() == 1
                        assert board_visual.evaluate("""e => {
                            const s=getComputedStyle(e), cards=[...e.querySelectorAll('figure')];
                            const [a,b,c]=cards.map(f=>f.getBoundingClientRect());
                            const gallery=e.querySelector('.boards-photo-list').getBoundingClientRect();
                            return cards.length===3 && s.boxShadow==='none' &&
                                s.backgroundColor==='rgba(0, 0, 0, 0)' && s.backgroundImage==='none' &&
                                cards.every(f=>{
                                    const t=getComputedStyle(f), i=f.querySelector('img').getBoundingClientRect();
                                    return t.backgroundColor==='rgba(0, 0, 0, 0)' && t.borderTopWidth==='0px' &&
                                        t.boxShadow==='none' && i.width>0 && i.height>0 &&
                                        i.width<=f.getBoundingClientRect().width+1;
                                }) &&
                                Math.abs(a.top-b.top)<=2 && b.left>=a.right &&
                                c.top>=Math.max(a.bottom,b.bottom)-1 &&
                                Math.abs((c.left+c.right)/2-(gallery.left+gallery.right)/2)<=2;
                        }"""), "Boards hero must show two borderless rows (2+1), with the last board centered"
                        benefits = page.locator("#processing .boards-benefits .feature")
                        assert benefits.locator("h3").all_inner_texts() == [
                            "Минимальные затраты", "Простота установки", "Самостоятельная конфигурация",
                            "Аппаратная обработка", "Масштабируемость", "Надёжность",
                        ]
                        assert benefits.count() == 6
                        assert page.locator("#processing h2").inner_text().replace("\u00a0", " ") == "Запись на базе компьютера"
                        assert page.locator("#processing").inner_text().lower().count("экономичн") == 1
                        assert page.locator("#processing .feature").first.locator("p").inner_text().count("Платы Phantom") == 0
                        assert benefits.first.evaluate("""e => {
                            const grid=e.parentElement, columns=getComputedStyle(grid).gridTemplateColumns.split(' ').length;
                            const expected=innerWidth>1024?3:innerWidth>560?2:1;
                            return columns===expected && [...grid.children].every(c=>c.scrollWidth<=c.clientWidth+2);
                        }"""), "Boards benefit grid must fit and adapt to viewport"
                        board_text = page.locator("#processing").inner_text().replace("\u00a0", " ")
                        hero_text = hero.locator(".lead").inner_text().replace("\u00a0", " ")
                        assert hero_text == "Платы Phantom соединяют компьютер с линиями связи. Они сжимают и обрабатывают сигнал, не используя вычислительные ресурсы компьютера. На их основе можно строить надёжные системы компьютерной телефонии с большим числом каналов.", "Board hero must use the approved copy"
                        assert "вычислительные ресурсы компьютера" not in board_text
                        for phrase in ("самое экономичное решение", "компании-интеграторы", "АОН", "DTMF",
                                       "Дополнительные платы увеличивают число каналов", "временной синхронизации"):
                            assert phrase.casefold() in board_text.casefold(), f"Missing board benefit: {phrase}"
                        assert page.locator("#scenarios h2").inner_text().replace("\u00a0", " ") == "Запись телефонных и диспетчерских переговоров"
                        applications = page.locator("#scenarios .boards-applications li").all_inner_texts()
                        assert [text.replace("\u00a0", " ") for text in applications] == [
                            "Ph-200 – запись переговоров по аналоговым линиям связи.",
                            "Ph-500 – запись разговоров по цифровым абонентским линиям УАТС, линиям баз DECT и межстанционным линиям ISDN BRI.",
                            "Ph-600 – запись переговоров в крупных корпоративных системах с подключением к потокам E1.",
                        ]
                        history = page.locator("#ph500").inner_text().replace("\u00a0", " ")
                        assert "Платы Ph-500 пришли на смену PH Pro-D4 – первой отечественной плате для цифровых линий УАТС. Они поддерживают двух- и четырёхпроводные линии и используют усовершенствованный алгоритм обработки сигнала." in history, "Missing approved Ph-500 history"
                        assert page.locator("#ph500").get_by_role("heading", name="Развитие семейства", exact=True).count() == 0, "Obsolete Ph-500 history heading"
                        for section, expected in {
                            "ph200": ("ADSP-2185NBST-320", "ATmega8535L-16AI", "Bellcore LSSGR Sec. 6", "Импульсный набор", "Caller ID"),
                            "ph500": ("ADSP2189M", "300h–340h", "До 16", "Выбирается программно"),
                            "ph600": ("TMS320C6415", "500 МГц", "−39 до 0 dBm", "40 мс", "ITU-T Q.23", "EIA 464"),
                        }.items():
                            section_text = page.locator(f"#{section} table").all_inner_texts()
                            spec_text = " ".join(section_text).replace("\u00a0", " ")
                            for phrase in expected:
                                assert phrase in spec_text, f"Missing {section} specification: {phrase}"
                        assert page.locator("#ph200 details, #ph600 details").count() == 0
                        assert page.locator("#ph500 details").count() == 1
                        assert not any(phrase in page.locator("main").text_content() for phrase in ("прежней аппаратной версии", "ранее описанной", "опубликованной конфигурации", "прежних версий"))
                        compatibility = page.locator("#ph500 details").first.text_content().replace("\u00a0", " ")
                        assert "все протоколы крупнейших производителей УАТС, в том числе" in compatibility
                        assert all(model in compatibility for model in ("Nortel Meridian", "Lucent Definity", "Siemens HiCom", "Ericsson MD 110", "NEC NEAX 7400"))
                        assert page.locator("main .board-table caption").count() == 6
                        assert page.locator("main .board-table caption").first.evaluate("e => getComputedStyle(e).clipPath === 'inset(50%)'")
                        for section in ("ph200", "ph500", "ph600"):
                            assert all(" / " not in value for value in page.locator("#"+section+" .board-table").all_inner_texts())
                    if name == "phantom-active":
                        assert "Стерео или моно" in page.locator("#specification").inner_text().replace("\u00a0", " ")
                        assert "CSTA и IP-шлюз АТС" in page.locator("#specification").inner_text().replace("\u00a0", " ")
                    if name == "phantom-ultra":
                        mode = hero.locator(".ultra-hero-mode")
                        assert mode.evaluate("el => getComputedStyle(el).display === 'block'")
                        if WIDTH >= 768:
                            assert mode.evaluate("el => { const r=document.createRange(); r.selectNodeContents(el); return r.getClientRects().length === 1; }"), "Black-box sentence must fit on its own line"
                        benefits = page.locator("#product-benefits .benefit h3")
                        assert benefits.all_inner_texts() == ["Автономность", "Промышленное исполнение", "«Чёрный ящик»"]
                        assert "Одновременная запись до 32 линий. Длительное хранение переговоров в архиве. Восстановление хода событий по записям." in page.locator("#product-benefits .benefit").last.inner_text().replace("\u00a0", " ")
                        features = page.locator("#capabilities .feature")
                        assert [t.replace("\u00a0", " ") for t in features.locator("h3").all_inner_texts()] == ["Подключение и контроль", "Доступ к архиву 24/7", "Единая система"]
                        assert "Автоматическое информирование оператора о состоянии линий" in features.nth(0).inner_text().replace("\u00a0", " ")
                        assert "встроенную акустику" in features.nth(1).inner_text().replace("\u00a0", " ")
                        assert "Регистраторы соединяются по Ethernet. Постройте из них единую систему записи. Подключайте любое количество устройств." in features.nth(2).inner_text().replace("\u00a0", " ")
                        assert "невозможно установить полнофункциональную систему записи" in page.locator("#capabilities .intro").inner_text().replace("\u00a0", " ")
                        compare = page.locator("#product-benefits .spec--compare")
                        assert compare.count() == 1
                        assert compare.locator("[role=columnheader]").all_text_contents() == ["Параметр", "2U", "3U"]
                        assert compare.evaluate("""el => {
                          const r=el.getBoundingClientRect();
                          return el.scrollWidth <= el.clientWidth+2 &&
                            [...el.querySelectorAll('[role=columnheader],[role=cell]')].every(c=>{
                              const b=c.getBoundingClientRect();
                              return b.left >= r.left-1 && b.right <= r.right+1 && c.scrollWidth <= c.clientWidth+2;
                            });
                        }"""), "Both Ultra configurations must fit without horizontal scroll"
                    if name == "phantom-boards":
                        assert page.locator("main > section#families, main > section#computer").count() == 0
                        assert page.locator("main > .section").first.get_attribute("id") == "processing"
                        assert hero.locator("#families").count() == 1
                        assert page.locator("#scenarios #computer").count() == 0
                        assert hero.locator(".hero-subtitle").count() == 0
                        assert hero.locator(".hero-actions a").all_inner_texts() == ["Подобрать плату", "Характеристики"]
                        assert hero.locator(".hero-actions a").last.get_attribute("href") == "#ph200"
                        assert page.locator(".product-section-nav a").first.get_attribute("href") == "#product-description"
                        assert page.locator("main .board-warning, main .board-note").count() == 0
                        assert page.locator("#ph600 .product-spec-note").count() == 1
                        assert page.locator("main section#registry, main section#support").count() == 0
                        assert page.locator('main a[href="support-phantom-2.html"], main a[href="support-phantom-4.html"]').count() == 0
                        expected_specifications = [[[["Модель","Каналы","Интерфейс ПК"],["PH-232","2","PCI 32-bit v.2.3"],["PH-234","4","PCI 32-bit v.2.3"],["PH-236","6","PCI 32-bit v.2.3"],["PH-238","8","PCI 32-bit v.2.3"],["PH-232 PCI-E","2","PCI-E x1 v.2.1"],["PH-234 PCI-E","4","PCI-E x1 v.2.1"],["PH-236 PCI-E","6","PCI-E x1 v.2.1"],["PH-238 PCI-E","8","PCI-E x1 v.2.1"]],[["Параметр","Значение"],["Каналы","2, 4, 6 или 8"],["Типы входных сигналов","Двухпроводные аналоговые телефонные линии, 2- и 3-проводные микрофоны, линейные выходы аппаратуры"],["Вход","Высокоомный"],["Подключение","Параллельное"],["Сигнальный процессор","ADSP-2185NBST-320"],["Мониторинг телефонных линий","ATmega8535L-16AI"],["Интерфейс ПК","PCI 2.3 или PCI-E 2.1 в зависимости от модификации"],["Разрядность АЦП","16 бит"],["Частота дискретизации","8 или 16 кГц"],["Входной разъём","DB-25"],["Входной предусилитель","Программно регулируемое усиление до 22,5 дБ"],["Входное сопротивление (постоянный ток)","Более 2 МОм"],["Входное сопротивление (переменный ток)","Более 100 кОм"],["Отношение сигнала к шуму","60 дБ"],["Диапазон при 8 кГц","300–3400 Гц"],["Диапазон при 16 кГц","300–6800 Гц"],["Компрессия","μ-law, A-law, GSM 6.10"],["Распознавание DTMF","0–9, *, #, A–D (Bellcore LSSGR Sec. 6)"],["Импульсный набор","10 цифр"],["Определение номера звонящего","АОН по запросу и Caller ID"]]],[[["Модель","Каналы","Интерфейс ПК"],["PH-523","3","PCI 32-bit v.2.3"],["PH-526","6","PCI 32-bit v.2.3"],["PH-529","9","PCI 32-bit v.2.3"],["PH-5212","12","PCI 32-bit v.2.3"]],[["Параметр","Значение"],["Каналы","3, 6, 9 или 12"],["Тип линий","Двух- и четырёхпроводные цифровые абонентские линии УАТС (ISDN BRI и аналогичные интерфейсы)"],["Вход","Высокоомный"],["Плат на систему","До 16"],["Подключение","Параллельное"],["Сигнальные процессоры","Два Analog Devices ADSP2189M"],["Интерфейс ПК","PCI 2.3"],["Базовый адрес","300h–340h"],["Прерывание","Выбирается программно"],["Компрессия","GSM 6.10, μ-law/A-law (ИКМ, 8 кГц); 13–64 кбит/с"],["АРУ","Программно отключаемое и настраиваемое"]]],[[["Модель","Потоки E1","Интерфейс ПК"],["PH-622","1","PCI 32-bit v.2.3"],["PH-624","2","PCI 32-bit v.2.3"]],[["Параметр","Значение"],["Потоки E1","1 или 2"],["Интерфейс линий","E1, ISDN PRI"],["Плат на систему","По числу PCI-слотов"],["Подключение","Параллельное или терминальное"],["Сигнальный процессор","TMS320C6415, 500 МГц"],["Форм-фактор","Низкопрофильная короткая PCI-плата"],["Интерфейс ПК","PCI 2.3"],["Разъём","DB-25"],["Распознавание DTMF","0–9, *, #, A–D (Bellcore LSSGR Sec. 6)"],["Динамический диапазон DTMF","От −39 до 0 dBm на тон"],["Минимальная длительность DTMF-сигнала","40 мс"],["Допустимые отклонения частоты","По ITU-T Q.23"],["Устойчивость к шумам","По Bellcore LSSGR Sec. 6 и EIA 464"],["Компрессия","GSM 6.10, μ-law/A-law (ИКМ, 8 кГц)"],["Сигнализация","Euro ISDN (EDSS1), Q-SIG, CorNet"]]]]
                        for family, expected_tables in zip(("ph200", "ph500", "ph600"), expected_specifications):
                            for table, expected_rows in zip(page.locator(f"#{family} table").all(), expected_tables):
                                actual_rows = table.locator("tr").evaluate_all(r"""rows => rows.map(row => Array.from(row.cells, cell => cell.textContent.replace(/\s+/g,' ').trim()))""")
                                assert actual_rows == expected_rows, f"Board specification differs: {family}"
                        expected_links = {
                            "ph200": "Распиновка Ph-200 →",
                            "ph500": "Распиновка Ph-500 →",
                            "ph600": "Распиновка Ph-600 и RJ45 →",
                        }
                        for family, label in expected_links.items():
                            target = f"connection-schemes.html#pinouts-{family}"
                            scheme_link = page.locator(f"#{family} a.board-inline-link")
                            assert scheme_link.count() == 1
                            assert scheme_link.inner_text().replace("\u00a0", " ") == label
                            assert scheme_link.get_attribute("href") == target
                        scheme_page = context.new_page()
                        try:
                            scheme_response = scheme_page.goto(base + scheme_link.get_attribute("href"), wait_until="load")
                            assert scheme_response.status == 200
                            assert scheme_page.url.endswith("#pinouts-ph600")
                            pinouts = scheme_page.locator("#board-pinouts")
                            assert pinouts.is_visible()
                            for family in expected_links:
                                assert pinouts.locator(f"#pinouts-{family} table").count() == 1
                                assert pinouts.locator(f"#pinouts-{family}").is_visible()
                            assert scheme_page.locator("#navigation a[href='#board-pinouts']").count() == 1
                            assert scheme_page.locator(".scheme-list > li").count() == 4
                            tables = pinouts.locator("table")
                            assert tables.count() == 5
                            expected_pinouts = [[["№ канала","PH-232 (2A)","PH-234 (4A)","PH-236 (6A)","PH-238 (8A)"],["1","1–14 ●","1–14 ●","1–14 ●","1–14 ●"],["2","2–15 ●","2–15 ●","2–15 ●","2–15 ●"],["3","","3–16 ●","","3–16 ●"],["4","","4–17 ●","","4–17 ●"],["5","","","5–18 ●","5–18 ●"],["6","","","6–19 ●","6–19 ●"],["7","","","7–20 ●","7–20 ●"],["8","","","8–21 ●","8–21 ●"]],[["№ канала","PH-523 (3D)","PH-526 (6D)","PH-529 (9D)","PH-5212 (12D)"],["1","13–25 ●","13–25 ●","13–25 ●","13–25 ●"],["2","12–24 ●","12–24 ●","12–24 ●","12–24 ●"],["3","11–23 ●","11–23 ●","11–23 ●","11–23 ●"],["4","","10–22 ●","","10–22 ●"],["5","","9–21 ●","","9–21 ●"],["6","","8–20 ●","","8–20 ●"],["7","","","7–19 ●","7–19 ●"],["8","","","6–18 ●","6–18 ●"],["9","","","5–17 ●","5–17 ●"],["10","","","4–16 ●","4–16 ●"],["11","","","3–15 ●","3–15 ●"],["12","","","2–14 ●","2–14 ●"]],[["Номер канала","Контакты разъёма","RJ45"],["1 in","1–14 ● / ○●","К Rx1"],["1 out","4–17 ● / ○●","К Tx1"],["2 in","7–20 ● / ○●","К Rx2"],["2 out","10–23 ● / ○●","К Tx2"]],[["Направление","RJ45"],["Rx1-Rx2","1,2 ●"],["Tx1-Tx2","4,5 ●"]],[["Направление","RJ45"],["Rx1-Rx2","1,2 ●"],["Tx1-Tx2","4,5 ●"]]]
                            expected_colors = [[[[],[],[],[],[]],[[],["blue"],["blue"],["blue"],["blue"]],[[],["orange"],["orange"],["orange"],["orange"]],[[],[],["green"],[],["green"]],[[],[],["brown"],[],["brown"]],[[],[],[],["blue"],["blue"]],[[],[],[],["orange"],["orange"]],[[],[],[],["green"],["green"]],[[],[],[],["brown"],["brown"]]],[[[],[],[],[],[]],[[],["blue"],["blue"],["blue"],["blue"]],[[],["orange"],["orange"],["orange"],["orange"]],[[],["green"],["green"],["green"],["green"]],[[],[],["brown"],[],["brown"]],[[],[],["blue"],[],["blue"]],[[],[],["orange"],[],["orange"]],[[],[],[],["green"],["green"]],[[],[],[],["brown"],["brown"]],[[],[],[],["blue"],["blue"]],[[],[],[],["orange"],["orange"]],[[],[],[],["green"],["green"]],[[],[],[],["brown"],["brown"]]],[[[],[],[]],[[],["blue","white","blue"],[]],[[],["orange","white","orange"],[]],[[],["green","white","green"],[]],[[],["brown","white","brown"],[]]],[[[],[]],[[],["blue"]],[[],["orange"]]],[[[],[]],[[],["green"]],[[],["brown"]]]]
                            for table, expected_rows, expected_markers in zip(tables.all(), expected_pinouts, expected_colors):
                                actual_rows = table.locator("tr").evaluate_all(r"""rows => rows.map(row => Array.from(row.cells, cell => cell.textContent.replace(/\s+/g,' ').trim()))""")
                                assert actual_rows == expected_rows, f"Pinout rows differ from guide: {table.get_attribute('aria-label')}"
                                actual_markers = table.locator("tr").evaluate_all("""rows => rows.map(row => Array.from(row.cells, cell => Array.from(cell.querySelectorAll(".pin-dot"), dot => [...dot.classList].find(c => c !== "pin-dot").replace("pin-", ""))))""")
                                assert actual_markers == expected_markers, "Pinout wire colors differ from guide"
                            assert pinouts.locator(".pin-dot").count() == 66
                            assert pinouts.locator(".pin-dot[role='img'][aria-label]").count() == pinouts.locator(".pin-dot").count()
                            assert scheme_page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Pinouts overflow viewport"
                        finally:
                            scheme_page.close()
                    if name == "stantsiya-zapisi":
                        assert page.locator("#workflow .sz-flow").count() == 0
                        assert page.locator("#lines [role=row]").count() == 4
                    if name == "aviaton":
                        assert page.locator(".capacity-list").count() == 0
                        assert "192" in page.locator(".capacity-note").first.inner_text()
                    if name == "pultex":
                        assert page.locator("section#energy").count() == 0
                        assert page.locator("#industries #energy").count() == 1
                    rubrics = page.locator("main .product-section-rubric")
                    assert rubrics.count() == 3
                    for link in links.all()[1:]:
                        label=link.inner_text().strip()
                        section=page.locator(f'[id="{link.get_attribute("href")[1:]}"]')
                        rubric=section.locator(".product-section-rubric").first
                        assert rubric.inner_text().casefold() == label.casefold(), f"Rubric mismatch: {label}"
                        assert rubric.evaluate("""el=>{const s=getComputedStyle(el);return s.textAlign==='left'&&s.fontWeight==='800'&&s.textTransform==='uppercase'&&s.color===(document.documentElement.dataset.theme==='dark'?'rgb(255, 120, 142)':'rgb(200, 16, 46)')&&el.scrollWidth<=el.clientWidth+2}"""), f"Rubric style: {label}"
                    assert nav.evaluate("(e) => getComputedStyle(e).position") == "sticky"
                    assert nav.evaluate("(e) => e.scrollWidth <= e.clientWidth+2")
                    if WIDTH in (375,1440):
                        page.screenshot(path=str(OUT/f"{name}-{theme}-full.png"),full_page=True,animations="disabled")
                    for link in links.all():
                        target_id=link.get_attribute("href")[1:]
                        assert page.locator(f'[id="{target_id}"]').count()==1
                        link.click()
                        page.wait_for_function("(id) => location.hash === '#' + id", arg=target_id, timeout=3000)
                        page.wait_for_timeout(200)
                        target=page.locator(f'[id="{target_id}"]')
                        rect=target.bounding_box()
                        assert rect and rect["y"] < 900 and rect["y"] >= -2, f"Target out of view: {target_id} {rect}"
                        if target_id != "product-description":
                            bounds=nav.bounding_box()
                            assert bounds and rect["y"] >= bounds["y"]+bounds["height"]-3, f"Target hidden beneath tabs: {target_id}"
                        assert link.get_attribute("aria-current")=="location", f"Active tab mismatch: {target_id}; rect={rect}; nav={nav.bounding_box()}; active={nav.locator('a[aria-current]').all_text_contents()}"
                        print("ANCHOR", WIDTH, theme, name, target_id, rect["y"], flush=True)
                    # Test active terrain independently from the reduced-motion snapshots.
                    page.evaluate("window.scrollTo(0,0)")
                    page.emulate_media(reduced_motion="no-preference")
                    page.wait_for_function("!!document.querySelector('.phantom-landscape[data-landscape-active]')")
                    wave = page.locator("main h1 > .mdis-heading-wave-track")
                    page.wait_for_function("!!document.querySelector('main h1 > .mdis-heading-wave-track[data-wave-visible]')")
                    assert wave.get_attribute("aria-hidden")=="true"
                    def sweep(track):
                        return track.evaluate("""async track => {
                          const pulse=track.querySelector(".mdis-heading-wave-pulse");
                          const bars=[...pulse.querySelectorAll("i")].filter(b=>getComputedStyle(b).display!=="none");
                          const bases=[...track.querySelectorAll(".mdis-wave-axis-base")], gaps=[...track.querySelectorAll(".mdis-wave-axis-gap")];
                          const animations=bars.map(b=>b.getAnimations()[0]);
                          const clocks=[...animations,...gaps.map(b=>b.getAnimations()[0])];
                          const first=animations[0].effect.getTiming().delay, axis=track.getBoundingClientRect();
                          clocks.forEach(a=>a.pause());
                          await Promise.all(clocks.map(a=>a.ready));
                          const sample=ms=>{
                            clocks.forEach(a=>a.currentTime=first+ms);
                            const boxes=bars.map(b=>b.getBoundingClientRect());
                            return {ms,heights:boxes.map(b=>b.height),xs:boxes.map(b=>b.left-axis.left),
                              baseOpacity:bases.map(b=>Number(getComputedStyle(b).opacity)),
                              gapOpacity:gaps.map(b=>Number(getComputedStyle(b).opacity)),
                              centered:boxes.every(b=>Math.abs((b.top+b.bottom)/2-(axis.top+axis.bottom)/2)<1)};
                          };
                          const rest=sample(-25);
                          const frames=Array.from({length:65},(_,i)=>sample(i*25));
                          const stationary=frames.every(f=>f.xs.every((x,i)=>Math.abs(x-frames[0].xs[i])<.1));
                          const inside=frames.every(f=>f.xs.every(x=>x>=-.1 && x+axis.height<=axis.width+.1));
                          const spaced=frames[0].xs.every((x,i)=>i===0 || Math.abs(x-frames[0].xs[i-1]-(axis.height+1))<.1);
                          const delays=animations.every((a,i)=>Math.abs(a.effect.getTiming().delay-first-i*75)<.1);
                          const aligned=bases.length===bars.length && gaps.length===bars.length-1 &&
                            bases.every((b,i)=>Math.abs(b.getBoundingClientRect().left-axis.left-frames[0].xs[i])<.1 && Math.abs(b.getBoundingClientRect().width-axis.height)<.1) &&
                            gaps.every((b,i)=>Math.abs(b.getBoundingClientRect().left-axis.left-frames[0].xs[i]-axis.height)<.1 && Math.abs(b.getBoundingClientRect().width-1)<.1);
                          sample(400+(bars.length-1)*75/2);
                          return {frames,rest,aligned,thickness:axis.height,transparent:getComputedStyle(track).backgroundColor==='rgba(0, 0, 0, 0)',stationary,spaced,inside,delays,count:bars.length,thick:bars.every(b=>Math.abs(b.getBoundingClientRect().width-axis.height)<.1),clip:getComputedStyle(track).clipPath,
                            centered:frames.every(f=>f.centered)};
                        }""")
                    def check_sweep(result, expected_count):
                        frames=result["frames"]
                        assert result["count"]==expected_count and result["aligned"] and result["transparent"] and result["stationary"] and result["thick"] and result["inside"] and result["spaced"] and result["delays"] and result["centered"] and result["clip"]!="none", {k:v for k,v in result.items() if k!="frames"}
                        peaks=[8,11,15,20,24,20,15,11,8] if expected_count==9 else [8,10,12,16,20,24,20,16,12,10,8]
                        end=(expected_count-1)*75+800
                        assert all(o>.99 for o in result["rest"]["baseOpacity"]+result["rest"]["gapOpacity"])
                        for f in frames:
                            ms=f["ms"]
                            expected=[]
                            for i in range(expected_count):
                                phase=(ms-i*75)/100
                                lift=peaks[i]
                                shape=[0,lift*.3,lift*.65,lift*.9,peaks[i],lift*.9,lift*.65,lift*.3,0]
                                if 0<=phase<8:
                                    lo=int(phase)
                                    height=shape[lo]+(shape[lo+1]-shape[lo])*(phase-lo)
                                else:
                                    height=0
                                expected.append(height)
                            assert all(abs(a-b)<.12 for a,b in zip(f["heights"],expected)), (ms,f["heights"],expected)
                            # No holes ahead of or behind the wave: only between visible neighbours.
                            assert all(o>.99 for o in f["baseOpacity"]), (ms,f["baseOpacity"])
                            thickness=result["thickness"]
                            for i,o in enumerate(f["gapOpacity"]):
                                pair=expected[i:i+2]
                                if all(abs(h-thickness)>.05 for h in pair):
                                    assert (o<.01 if min(pair)>thickness else o>.99), (ms,i,o,pair)
                            active=[i for i,h in enumerate(f["heights"]) if h>.12]
                            if 0<ms<end:
                                assert active and active==list(range(active[0],active[-1]+1)), f
                            else:
                                assert not active, f
                        for i in range(expected_count):
                            rise=frames[(i*75+300)//25]
                            peak=frames[(i*75+400)//25]
                            fall=frames[(i*75+500)//25]
                            assert rise["heights"][i]<peak["heights"][i] and fall["heights"][i]<peak["heights"][i]
                            assert abs(peak["heights"][i]-peaks[i])<.12
                        middle=frames[(400+(expected_count-1)*75//2)//25]["heights"]
                        assert all(abs(a-b)<.12 for a,b in zip(middle,reversed(middle))), middle
                        assert abs(middle[expected_count//2]-24)<.12, middle
                    check_sweep(sweep(wave), 9 if WIDTH<=560 else 11)
                    if name=="phantom-micro" and WIDTH in (375,1440):
                        page.screenshot(path=str(OUT/f"heading-wave-h1-{theme}.png"))
                        target_wave=page.locator("main h2.mdis-section-title .mdis-heading-wave-track").first
                        target_wave.scroll_into_view_if_needed()
                        page.wait_for_function("!!document.querySelector('main h2.mdis-section-title .mdis-heading-wave-track[data-wave-visible]')")
                        assert target_wave.get_attribute("data-wave-visible") is not None
                        check_sweep(sweep(target_wave),11)
                        page.screenshot(path=str(OUT/f"heading-wave-h2-{theme}.png"))
                    page.emulate_media(reduced_motion="reduce")
                    page.wait_for_function("!document.querySelector('.phantom-landscape[data-landscape-active]')")
                    page.wait_for_function("!document.querySelector('.mdis-heading-wave-track')")
                    print("PASS", WIDTH, theme, name, "terrain, photos, four anchors", flush=True)
                except Exception as exc:
                    import traceback
                    traceback.print_exc()
                    errors.append((WIDTH, theme, name, str(exc)))
                    print("FAIL", WIDTH, theme, name, str(exc), flush=True)
                    page.screenshot(path=str(OUT/f"{name}-{theme}-error.png"))
                finally:
                    page.emulate_media(reduced_motion="reduce")
            context.close()
        browser.close()
finally:
    server.shutdown()
assert not errors, errors
print("PASS", len(PAGES)*2, "product/theme scenarios", WIDTH, flush=True)
