"""Read-only browser test of support request. No mail or server submissions."""
import hashlib
import json
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-artifacts"
OUT.mkdir(exist_ok=True)
subprocess.run(["node",str(ROOT/"tools/build_support_search_index.mjs"),"--check"],cwd=ROOT,check=True)
subprocess.run(["node",str(ROOT/"tools/build_site_search_index.mjs"),"--check"],cwd=ROOT,check=True)
# Preserve the original artwork and the verified lossless WebP derivative.
original_map=ROOT/"assets/map2.0b139232.png"
webp_map=ROOT/"assets/map2.0b139232.webp"
assert hashlib.sha256(original_map.read_bytes()).hexdigest()=="d08b254b9e6d48211021bd1ed1ff733595422817a08d47990ac8fc98232afa23"
assert original_map.read_bytes()==(ROOT/"assets/contact-map-granulex.png").read_bytes()
assert hashlib.sha256(webp_map.read_bytes()).hexdigest()=="4df7647918265abcb51f5c9b4b5bed68755077b13604b270eef9431288d98f49"
assert webp_map.stat().st_size<original_map.stat().st_size
for entry in json.loads((ROOT / "docs/page-audits/support/visual-assets-20261206.json").read_text(encoding="utf-8")):
    raw = (ROOT / entry["path"]).read_bytes()
    assert len(raw) == entry["bytes"] and hashlib.sha256(raw).hexdigest() == entry["sha256"], entry["path"]
source = (ROOT / "assets/support-request.js").read_text(encoding="utf-8")
assignment = "window.location.href = draft.href;"
assert source.count(assignment) == 1
# Replace only the OS mail handoff in memory; no test hook in shipped code.
probe = source.replace(assignment, "window.__supportDraft = draft.href;")
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
def guard(route):
    url=route.request.url
    if not url.startswith(base) or route.request.method != "GET":
        route.abort()
    elif url.split("?")[0] == base + "assets/support-request.js":
        route.fulfill(status=200, content_type="application/javascript", body=probe)
    else:
        route.continue_()
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # F03/F04/F05: narrow screens on preview and public-like local origins.
        for narrow_width in (320,375):
            for narrow_theme in ("light","dark"):
                for preview in (True,False):
                    origin=base if preview else "http://phantom-qa.invalid/"
                    ctx=browser.new_context(viewport={"width":narrow_width,"height":812},color_scheme=narrow_theme,reduced_motion="reduce")
                    def local_only(route):
                        url=route.request.url
                        if route.request.method!="GET":
                            route.abort()
                        elif url.startswith(base):
                            route.continue_()
                        elif not preview and url.startswith(origin):
                            route.fulfill(response=route.fetch(url=base+url[len(origin):],max_redirects=0))
                        else:
                            route.abort()
                    ctx.route("**/*",local_only)
                    page=ctx.new_page()
                    page.goto(origin+"support.html")
                    assert page.locator("html").get_attribute("data-theme")==narrow_theme
                    assert page.locator(".site-dev-progress").count()==int(preview)
                    logo=page.locator(".site-brand-logo")
                    assert abs(logo.bounding_box()["width"]-98)<1,logo.bounding_box()
                    assert page.evaluate("document.documentElement.scrollWidth")<=narrow_width
                    menu=page.locator(".site-mobile-menu > summary")
                    menu.click()
                    assert menu.evaluate("e=>e.parentElement.open")
                    assert page.evaluate("document.documentElement.scrollWidth")<=narrow_width
                    menu.click()
                    for selector in (".footer-support > a",".footer-support .footer-legal a"):
                        for link in page.locator(selector).all():
                            box=link.bounding_box()
                            assert box["height"]>=24 and box["width"]>=24,(selector,box)
                    image=page.locator(".footer-map > img")
                    assert image.get_attribute("loading")=="lazy"
                    assert image.get_attribute("src")=="assets/map2.0b139232.webp"
                    image.scroll_into_view_if_needed()
                    assert image.evaluate("async e=>{await e.decode();return e.naturalWidth>0&&e.naturalHeight>0}")
                    page.screenshot(path=str(OUT/f"shared-{narrow_width}-{narrow_theme}-{'dev' if preview else 'public'}.png"),full_page=True)
                    print(f"PASS shared {narrow_width} {narrow_theme} dev={preview}",flush=True)
                    ctx.close()
        for width,height in ((375,812),(768,900),(1024,768),(1440,900)):
            for theme in ("light","dark"):
                ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
                ctx.route("**/*",guard)
                ctx.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
                page=ctx.new_page()
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(base+"support.html")
                form=page.locator("#support-request-form")
                button=form.locator('button[type="submit"]')
                button.wait_for()
                assert button.is_enabled()
                assert page.locator("html").get_attribute("data-theme")==theme
                assert page.locator(".support-product").count()==0
                assert page.locator(".support-hero-motion").count()==1
                assert page.locator(".support-motion-toggle").is_hidden()
                assert page.locator(".support-hero").get_attribute("data-motion-active") is None
                assert page.locator(".support-motion-pulse").count()==8
                assert page.locator(".support-motion-pulse").first.is_hidden()
                assert page.locator(".support-motion-plate").count()==0
                assert page.locator(".support-hero-contacts a").count()==2
                assert page.locator(".site-consultation").count()==0
                assert page.locator(".support-formats").count()==0
                assert page.locator("#faq .support-faq-grid a").count()==4
                assert page.locator("#faq .support-faq-grid a").evaluate_all("(els)=>els.map(e=>e.getAttribute('href'))")==["faq.html#general","faq.html#versions","faq.html#archive","faq.html#commercial"]
                # Audit F09: descriptions start at the same height within each visual FAQ row.
                faq_geometry=page.locator("#faq .support-faq-grid > a").evaluate_all("""es=>es.map(e=>({top:e.getBoundingClientRect().top,description:e.querySelector(':scope > span').getBoundingClientRect().top}))""")
                for top in {round(g["top"]) for g in faq_geometry}:
                    row=[g["description"] for g in faq_geometry if abs(g["top"]-top)<1]
                    assert max(row)-min(row)<1, (width,theme,faq_geometry)
                # Audit F08: the actual empty input boundary must be >=3:1 on both adjacent surfaces.
                field_contrast=page.locator("#sr-name").evaluate("""e=>{
                    const rgb=v=>v.match(/[\\d.]+/g).slice(0,3).map(Number);
                    const lum=v=>rgb(v).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
                    const contrast=(a,b)=>{let x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
                    const s=getComputedStyle(e);
                    return [contrast(s.borderTopColor,s.backgroundColor),contrast(s.borderTopColor,getComputedStyle(e.closest('form')).backgroundColor)];
                }""")
                assert min(field_contrast)>=3, (theme,field_contrast)
                assert page.locator('label[for="sr-pbx"]').text_content()=="Модель и\u00a0версия АТС"
                assert page.locator('label[for="sr-error"]').text_content()=="Сообщение об\u00a0ошибке"
                search=page.locator("#support-search-query")
                search.wait_for(state="visible")
                for query,href in (("Как обновить версию программного обеспечения","faq.html#faq-update-version"),("Как обновить установленную версию Phantom","faq.html#faq-update-version"),("компрессия","faq.html#faq-audio-compression"),("сжатие","faq.html#faq-audio-compression"),("сертификат","certificates.html#certificates"),("схемы подключения","connection-schemes.html#ip-principle")):
                    page.goto(base+"support.html")
                    search.fill(query)
                    search.press("Enter")
                    result=page.locator(f'#support-results-list a[href="{href}"]')
                    result.wait_for(state="visible")
                    assert result.count()==1,(query,href)
                    result.click()
                    page.wait_for_url(base+href)
                    if href.startswith("faq.html#"):
                        target=page.locator("#"+href.split("#")[1])
                        assert target.get_attribute("open") is not None
                        page.wait_for_function("id=>document.activeElement===document.getElementById(id)?.querySelector('summary')",arg=href.split("#")[1])
                        assert target.locator(".faq-answer").is_visible()
                        assert target.locator("summary").evaluate("""e=>{
                            const nav=document.querySelector(".support-context-switcher");
                            return e.getBoundingClientRect().top>=nav.getBoundingClientRect().bottom-1
                        }"""), "Question must not be hidden behind sticky navigation"
                    else:
                        assert page.locator("#"+href.split("#")[1]).count()==1
                if width in (375,1440):
                    page.goto(base+"faq.html")
                    question=page.locator("#faq-special-technical-means")
                    summary=question.locator("summary")
                    summary.scroll_into_view_if_needed()
                    assert summary.locator(".faq-toggle svg").count()==1
                    assert summary.locator(".faq-toggle").evaluate("(e)=>getComputedStyle(e).borderRadius")=="0px"
                    assert question.get_attribute("open") is None
                    shots=ROOT/"qa-artifacts"
                    shots.mkdir(exist_ok=True)
                    page.locator("#general .faq-list").screenshot(path=str(shots/f"faq-closed-{width}-{theme}.png"))
                    summary.click()
                    assert question.locator(".faq-answer").is_visible()
                    page.locator("#general .faq-list").screenshot(path=str(shots/f"faq-open-{width}-{theme}.png"))
                    summary.click()
                    assert question.get_attribute("open") is None
                if width==1440 and theme=="light":
                    data=json.loads((ROOT/"assets/support/search-index.json").read_text(encoding="utf-8"))
                    assert len(data["items"])==103
                    page.goto(base+"faq.html")
                    assert page.locator(".faq-item").count()==42
                    assert page.locator(".faq-status").count()==0
                    assert page.locator(".faq-item summary .faq-toggle svg").count()==42
                    assert page.locator(".faq-index-links span").all_text_contents()==["6","5","7","8","7","4","5"]
                    assert page.locator(".faq-index > strong").count()==0
                    assert page.locator("#related h2").text_content()=="Документация"
                    geometry=page.locator("#related .category-chips").evaluate("""nav=>{const r=nav.getBoundingClientRect();const rows={};for(const a of nav.children){const b=a.getBoundingClientRect();(rows[Math.round(b.top)]??=[]).push({left:b.left,right:b.right,height:b.height});}return {left:r.left,right:r.right,rows:Object.values(rows)};}""")
                    assert [len(row) for row in geometry["rows"]]==([4,3] if width>900 else [2,2,2,1] if width>420 else [1]*7),geometry
                    for row in geometry["rows"]:
                        assert abs(row[0]["left"]-geometry["left"])<2 and abs(row[-1]["right"]-geometry["right"])<2,geometry
                        assert max(a["height"] for a in row)-min(a["height"] for a in row)<2,geometry
                    assert page.locator("#related .category-chips a").evaluate_all("(els)=>els.map(e=>[e.getAttribute('href'),e.textContent])")==[["support-phantom-cross.html","Phantom Cross"],["support-phantom-active.html","Phantom Active"],["support-phantom-4.html","Phantom 4"],["support-phantom-2.html","Phantom 2"],["support-phantom-ultra.html","Phantom Ultra"],["support-stantsiya-zapisi.html","Станция записи"],["connection-schemes.html","Схемы подключения"]]
                    for question,href,label in (("faq-version-documentation","#related","Документация"),("faq-operating-systems","#related","Документация по версиям"),("faq-export-audio","support-phantom-cross.html#user","Руководство пользователя Phantom Cross"),("faq-duplicate-server","phantom-cross.html#duplicate","Дублирование записей"),("faq-warranty","modernization.html#service","Гарантийное и послегарантийное обслуживание")):
                        link=page.locator(f"#{question} .faq-more a[href='{href}']")
                        assert link.count()==1 and link.text_content().replace("\xa0"," ").strip().startswith(label),question
                    page.goto(base+"faq.html#faq-version-documentation")
                    page.locator("#faq-version-documentation .faq-more a").click()
                    page.wait_for_url(base+"faq.html#related")
                    assert page.locator("#related").is_visible()
                    page.goto(base+"faq.html")
                    for anchor,terms in {
                        "faq-update-version":("тип интерфейсной платы","тип подключённых линий","номер установленной версии"),
                        "faq-special-technical-means":("Нет.","770","регистрации телефонных и диспетчерских переговоров"),
                        "faq-line-impact":("сбой","не приводит"),
                        "faq-pbx-compatibility":("со всеми существующими офисными атс",),
                        "faq-channel-capacity":("один адаптер","12 цифровых"),
                        "faq-archive-access":("паролю","замену носителей","закрыть доступ"),
                        "faq-audio-compression":("128/256","64","2:1","10:1"),
                        "faq-subscriber-number":("критерий поиска",),
                        "faq-remote-management":("равнозначны","подключённого к сети","системный администратор"),
                        "faq-network-archive":("равнозначны",),
                        "faq-storage-format":("стандартными мультимедийными",),
                        "faq-digital-pbx-models":("Avaya","NEC","Panasonic"),
                        "faq-archive-capacity":("5,8","13"),
                        "faq-long-term-storage":("да.","сменные hdd","cd-rw/dvd-rw","стримеры","modd"),
                        "faq-operating-systems":("windows 2000/sp4","xp professional edition/sp3","windows server 2003","vista","windows 7, 8 и 10","2.3","до windows 7","4.10","до windows 10","2016","2019","5.x","astra linux"),
                        "faq-warranty":("12","регистраторы","компьютеры","послегарантийного"),
                        "faq-custom-pbx-connection":("бесплатной","1–2 недели","nitsuko","bosch"),
                        "faq-regional-delivery":("доставка бесплатная","невозможно","проезд","проживание"),
                        "faq-trial-operation":("без залога","доставка оборудования","подключение бесплатны"),
                    }.items():
                        answer=page.locator("#"+anchor+" .faq-answer").text_content().replace("\xa0"," ").lower()
                        assert all(term.lower() in answer for term in terms),(anchor,answer)
                    for item in [x for x in data["items"] if x["kind"]=="faq"]:
                        page.goto(base+item["href"])
                        target=page.locator("#"+item["href"].split("#")[1])
                        page.wait_for_function("id=>document.getElementById(id)?.open && document.activeElement===document.getElementById(id).querySelector(\'summary\')",arg=item["href"].split("#")[1])
                        assert target.locator(".faq-answer").is_visible(),item
                    assert len({x["href"] for x in data["items"] if x["kind"]=="faq"})==42
                page.goto(base+"support.html")
                assert page.locator("#sr-product").get_attribute("required") is None
                assert page.locator("#sr-os").get_attribute("required") is None
                assert page.locator("#sr-product option").first.inner_text()=="Выберите"
                assert page.locator("#sr-os option").first.inner_text()=="Выберите"
                assert page.locator("main > section:not([hidden]):not(.site-consultation)").evaluate_all("(els)=>els.map(e=>e.id)")==["","contact","maintenance","certificates"]
                assert page.locator("#resources").count()==0
                nav=page.locator("nav.support-context-switcher")
                assert nav.count()==1
                assert nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="faq.html"
                assert nav.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="support.html#contact"
                page.goto(base+"support.html#generations")
                page.wait_for_url(base+"support-phantom-cross.html#documentation-menu")
                assert nav.locator(".solutions-switcher-label").get_attribute("href")=="support-phantom-cross.html#documentation-menu"
                assert nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="connection-schemes.html"
                assert nav.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="support-phantom-active.html"
                page.goto(base+"support.html")
                page.locator('.support-hero-actions a[href="#contact"]').click()
                page.wait_for_url(base+"support.html#contact")
                page.wait_for_function("""() => document.querySelector('.support-context-switcher .solutions-switcher-neighbor--previous')?.getAttribute('href') === 'support.html' && document.querySelector('.support-context-switcher .solutions-switcher-neighbor--next')?.getAttribute('href') === 'modernization.html'""")
                assert nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="support.html"
                assert nav.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="modernization.html"
                assert nav.locator(".solutions-switcher-label").text_content()=="Обращение в поддержку"
                nav.scroll_into_view_if_needed()
                nav.locator(".solutions-switcher-control").last.click()
                page.wait_for_url(base+"modernization.html")
                assert nav.locator(".solutions-switcher-label").text_content()=="Комплексная модернизация"
                assert nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="support.html#contact"
                assert nav.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="training.html"
                nav.locator(".solutions-switcher-control").last.click()
                page.wait_for_url(base+"training.html")
                assert nav.locator(".solutions-switcher-label").text_content()=="Обучение"
                assert nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="modernization.html"
                assert nav.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="faq.html"
                nav.locator(".solutions-switcher-control").last.click()
                page.wait_for_url(base+"faq.html")
                assert nav.locator(".solutions-switcher-label").text_content()=="Вопросы и ответы"
                assert nav.locator(".solutions-switcher-neighbor--previous").text_content()=="Обучение"
                assert nav.locator(".solutions-switcher-neighbor--next").text_content()=="Техническая поддержка"
                assert nav.locator(".solutions-switcher-label").get_attribute("href")=="faq.html"
                if width==1440 and theme=="light":
                    assert not (ROOT/"services.html").exists()
                    page.goto(base+"support.html")
                    assert page.locator('#maintenance a[href="modernization.html"]').count()==1
                    assert page.locator('#maintenance a[href="training.html"]').count()==1
                    page.goto(base+"solutions.html")
                    assert page.locator('main a[href="personal-solutions.html"]').count()>=1
                assert not (ROOT/"documentation.html").exists()
                for doc_page in ("support-phantom-cross.html","support-phantom-active.html","support-phantom-4.html","support-phantom-2.html","support-phantom-ultra.html","support-stantsiya-zapisi.html","connection-schemes.html"):
                    page.goto(base+doc_page)
                    assert page.locator(".documentation-menu a").count()==7
                    assert page.locator(".support-motion-toggle").count()==0
                    assert page.locator(".documentation-menu a[aria-current='page']").get_attribute("href")==doc_page
                    assert page.locator(".documentation-kicker").text_content()=="Документация"
                # Both original video links must open the same clean modal, also from search.
                # External media is deliberately blocked by guard; this is UI QA, not playback QA.
                for video_page in ("support-phantom-4.html","support-phantom-2.html"):
                    page.goto(base+video_page)
                    video_link=page.locator("main a[data-document-video]")
                    assert video_link.count()==1
                    video_href=video_link.get_attribute("href")
                    video_link.click()
                    dialog=page.locator("dialog.document-video-dialog")
                    assert dialog.is_visible()
                    assert dialog.locator("a").count()==0
                    player=dialog.locator("video")
                    assert player.get_attribute("src")==video_href
                    assert player.evaluate("e=>e.controls && !e.autoplay")
                    page.keyboard.press("Escape")
                    dialog.wait_for(state="hidden")
                    page.wait_for_function("() => !document.querySelector('.document-video-player')?.hasAttribute('src')")
                    page.locator("#support-search-query").fill("Видеоинструкция")
                    page.locator("#support-search-query").press("Enter")
                    result=page.locator(f'#support-results-list a[href="{video_href}"]')
                    result.wait_for(state="visible")
                    result.click()
                    assert dialog.is_visible()
                    assert dialog.locator("a").count()==0
                    assert player.get_attribute("src")==video_href
                    dialog.locator(".document-video-close").click()
                    dialog.wait_for(state="hidden")
                    page.wait_for_function("() => !document.querySelector('.document-video-player')?.hasAttribute('src')")
                page.goto(base+"support-phantom-cross.html")
                assert page.locator(".support-product").count()==6
                assert page.locator("#support-request-form").count()==0
                assert page.locator("#support-search-query").get_attribute("placeholder")=="Поиск по материалам"
                assert page.locator(".support-search-icon svg").count()==1
                assert page.locator(".support-hero-actions a").get_attribute("href")=="support.html#contact"
                assert page.locator(".support-hero-contacts a").count()==2
                search.fill("5.5.2")
                search.press("Enter")
                page.locator("#support-results-list a[href^='assets/support/support-phantom-cross/']").first.wait_for(state="visible")
                assert page.locator("#support-results-list a[href^='faq.html']").count()==0
                assert page.locator("#support-results-list a[href^='assets/support/support-phantom-cross/']").count()==3
                page.goto(base+"support.html")
                assert page.locator("#support-search-query").get_attribute("placeholder")=="Поиск по сайту"
                search.fill("Реквизиты")
                search.press("Enter")
                page.locator("#support-results-list a[href='requisites.html']").wait_for(state="visible")
                page.goto(base+"support.html")
                for section, target in (("faq","faq.html"),("certificates","certificates.html")):
                    link=page.locator(f'#{section} h2 a[href="{target}"]')
                    assert link.count()==1 and link.is_visible()
                    initial=link.evaluate("(e)=>getComputedStyle(e).color")
                    link.hover()
                    page.wait_for_timeout(250)
                    assert link.evaluate("(e)=>getComputedStyle(e).color")!=initial
                    page.mouse.move(1,1)
                cert_links = ["certificates.html#rosseti","certificates.html#certificates","certificates.html#software-registration","certificates.html#licenses","certificates.html#diplomas"]
                assert page.locator("#certificates .support-certificate-grid a").count()==5
                assert page.locator("#certificates .support-certificate-grid a").evaluate_all("(els)=>els.map(e=>e.getAttribute('href'))")==cert_links
                grid = page.locator(".support-certificate-grid")
                bounds = grid.bounding_box()
                cards = [grid.locator("a").nth(i).bounding_box() for i in range(5)]
                # Every visual row must fill the grid horizontally; no empty final cell.
                for top in {round(card["y"]) for card in cards}:
                    row = [card for card in cards if abs(card["y"]-top)<1]
                    assert abs(min(card["x"] for card in row)-bounds["x"])<2
                    assert abs(max(card["x"]+card["width"] for card in row)-(bounds["x"]+bounds["width"]))<2
                if width>600:
                    assert abs(cards[0]["y"]-cards[2]["y"])<1
                    assert cards[3]["y"]>cards[0]["y"]
                    assert abs(cards[3]["y"]-cards[4]["y"])<1
                    assert abs(cards[3]["width"]-cards[4]["width"])<2
                for target in cert_links:
                    filename, anchor = target.split("#")
                    response = page.request.get(base+filename)
                    assert response.status == 200 and f'id="{anchor}"' in response.text(), target
                assert page.locator("#contact a[href='contacts.html']").count()==0
                assert page.locator("#contact a[href^='mailto:sales@mdis.ru']").count()==0
                assert page.locator(".support-hero-contacts a[href='mailto:support@mdis.ru']").count()==1
                assert page.locator(".support-hero-contacts a[href='tel:+74957833379']").count()==1
                assert not page.locator("#sr-consent").is_checked()
                assert form.locator("a[href='support-consent.html']").count()==1
                assert form.locator("a[href='privacy-policy.html']").count()==1
                button.click()
                assert page.evaluate("window.__supportDraft === undefined")
                page.locator("#sr-name").fill("Test")
                page.locator("#sr-email").fill("invalid")
                page.locator("#sr-topic").select_option("update")
                assert page.locator("#sr-update-note").is_visible()
                page.locator("#sr-description").fill("Test issue")
                page.locator("#sr-consent").check()
                button.click()
                assert page.evaluate("window.__supportDraft === undefined")
                page.locator("#sr-email").fill("test@example.invalid")
                page.locator("#sr-consent").uncheck()
                button.click()
                assert page.evaluate("window.__supportDraft === undefined")
                page.locator("#sr-consent").check()
                page.locator("#sr-name").fill("   ")
                button.click()
                assert page.evaluate("window.__supportDraft === undefined")
                page.locator("#sr-name").fill("Test")
                page.locator("#sr-product").select_option("cross")
                page.locator("#sr-version").fill("5.5.2")
                page.locator("#prepare summary").click()
                page.locator("#sr-board").fill("Test board")
                page.locator("#sr-lines").fill("Test lines")
                button.click()
                draft=page.evaluate("window.__supportDraft")
                assert draft and urlsplit(draft).path=="support@mdis.ru"
                parsed=parse_qs(urlsplit(draft).query)
                assert parsed["subject"]==["Обновление ПО Phantom"]
                body=parsed["body"][0]
                for part in ("Test","test@example.invalid","Phantom Cross","5.5.2","Test board","Test lines","Согласие на обработку персональных данных","2026-12-06"):
                    assert part in body, part
                assert "Подтвердите отправку" in page.locator("#sr-status").inner_text()
                page.locator("#sr-description").fill("Длинное описание " * 200)
                page.evaluate("delete window.__supportDraft")
                button.click()
                assert page.locator("#sr-fallback").is_visible()
                assert "Длинное описание" in page.locator("#sr-draft-text").input_value()
                assert page.evaluate("window.__supportDraft === undefined")
                page.locator("#sr-description").fill("Test")
                assert page.locator("#sr-fallback").is_hidden()
                assert page.evaluate("document.documentElement.scrollWidth")<=width
                assert not errors, errors
                page.locator("#prepare summary").click()
                page.locator("#sr-consent").uncheck()
                form.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT/f"support-form-{width}-{theme}.png"),full_page=True)
                # Verify all four scheme links directly on the schemes page.
                scheme_links = ["#ip-principle","#tricom","#minicom","#protocols"]
                page.goto(base+"connection-schemes.html")
                scheme_grid = page.locator("#navigation .jump")
                assert scheme_grid.locator("a").evaluate_all("(els)=>els.map(e=>e.getAttribute('href'))")==scheme_links
                for target in scheme_links:
                    scheme_grid.locator(f'a[href="{target}"]').click()
                    page.wait_for_url(base+"connection-schemes.html"+target)
                    section = page.locator(target)
                    assert section.count()==1 and section.is_visible()
                    assert section.locator("h2").is_visible()
                page.goto(base+"support.html")
                # Click all five visible categories and verify real anchor navigation.
                for target in cert_links:
                    page.locator(f'#certificates a[href="{target}"]').click()
                    page.wait_for_url(base+target)
                    anchor = target.split("#")[1]
                    assert page.locator(f'[id="{anchor}"]').count()==1
                    assert page.locator(f'[id="{anchor}"]').is_visible()
                    page.goto(base+"support.html")
                for origin,selector,target in (("support.html","#faq h2 a","faq.html"),("support.html","#certificates h2 a","certificates.html"),("support-phantom-cross.html",".support-schemes-link","connection-schemes.html")):
                    page.goto(base+origin)
                    page.locator(selector).click()
                    page.wait_for_url(base+target)
                    assert page.locator("h1").count()==1
                    page.goto(base+"support.html")
                # Independent consent document, no synthetic mailing.
                page.goto(base+"support-consent.html")
                assert page.locator("h1").count()==1
                assert "Согласие" in page.locator("h1").inner_text()
                assert page.locator('main a[href="support.html#contact"]:not(.support-context-switcher a)').count()==1
                assert page.locator('nav.support-context-switcher .solutions-switcher-label[href="support.html#contact"]').count()==1
                assert page.locator('nav.support-context-switcher .solutions-switcher-neighbor--next[href="modernization.html"]').count()==1
                assert page.locator("form").count()==0
                assert page.locator('meta[name="robots"]').get_attribute("content")=="noindex, nofollow"
                assert not errors, errors
                ctx.close()
                print(f"PASS support request {width} {theme}",flush=True)
        # Separate real-motion contexts: all themes/widths, actual progress, pause/resume,
        # exact shared track geometry, stationary layout, off-screen pause, reduced-motion change.
        for width,height in ((375,812),(768,900),(1024,768),(1440,900)):
            for theme in ("light","dark"):
                ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="no-preference")
                ctx.route("**/*",guard)
                ctx.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
                page=ctx.new_page()
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(base+"support.html")
                hero=page.locator(".support-hero")
                toggle=hero.locator(".support-motion-toggle")
                pulse=hero.locator(".support-motion-pulse").first
                page.wait_for_function("() => document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                assert toggle.is_visible() and toggle.get_attribute("aria-pressed")=="false"
                assert hero.locator(".support-motion-track").count()==8
                assert hero.locator(".support-motion-pulse").count()==8
                assert hero.locator(".support-motion-plate").count()==0
                assert hero.locator(".support-motion-nodes").count()==1
                rings=hero.locator(".support-node-ripple")
                assert rings.count()==hero.locator(".support-motion-nodes circle:not(.ring)").count()==22
                assert rings.evaluate_all("""els=>{
                    const group=els[0].parentElement;
                    const dots=[...group.querySelectorAll('circle:not(.ring)')];
                    return new Set(els.map(e=>getComputedStyle(e).animationDuration)).size>1
                        && new Set(els.map(e=>getComputedStyle(e).animationDelay)).size>1
                        && els.every(e=>dots.some(d=>d.getAttribute('cx')===e.getAttribute('cx')&&d.getAttribute('cy')===e.getAttribute('cy')))
                        && els.every(e=>getComputedStyle(e).animationPlayState==='running');
                }""")
                assert rings.first.evaluate("""el=>el.getAnimations()[0].effect.getKeyframes().some(k=>k.transform==='scale(3.2)'&&Number(k.opacity)===0)""")
                geometry=hero.locator(".support-hero-motion").evaluate("""el => {
                    const tracks=[...el.querySelectorAll('.support-motion-track')];
                    const pulses=[...el.querySelectorAll('.support-motion-pulse')];
                    return tracks.every((track,i)=>track.getAttribute('d')===pulses[i].getAttribute('d') && Math.abs(track.getTotalLength()-pulses[i].getTotalLength())<.01);
                }""")
                assert geometry
                bounds=hero.bounding_box()
                phase=pulse.evaluate("el=>getComputedStyle(el).strokeDashoffset")
                page.wait_for_function("(old) => getComputedStyle(document.querySelector('.support-motion-pulse')).strokeDashoffset!==old",arg=phase)
                # Compare the first hero position over a live animation interval.
                later=hero.bounding_box()
                assert all(abs(bounds[key]-later[key])<.5 for key in ("x","y","width","height"))
                assert page.evaluate("document.documentElement.scrollWidth")<=width
                assert hero.locator(".support-hero-motion").evaluate("el=>getComputedStyle(el).pointerEvents")=="none"
                page.screenshot(path=str(OUT/f"support-hero-motion-{width}-{theme}.png"))
                # The pause control is a real keyboard-accessible button.
                toggle.focus()
                toggle.press("Enter")
                assert toggle.get_attribute("aria-pressed")=="true"
                assert pulse.evaluate("el=>getComputedStyle(el).animationPlayState")=="paused"
                assert rings.evaluate_all("els=>els.every(e=>getComputedStyle(e).animationPlayState==='paused')")
                # A CSS pause can be pending until the next rendering update.
                # Wait for the animation's ready promise, not just computed CSS;
                # then require the actual animation clock AND rendered phase to stay fixed.
                frozen=pulse.evaluate("""async el => {
                    const animation=el.getAnimations()[0];
                    if(!animation) throw new Error('Missing pulse animation');
                    await animation.ready;
                    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
                    if(animation.pending || animation.playState!=='paused') throw new Error('Pause not committed');
                    return {phase:getComputedStyle(el).strokeDashoffset,time:animation.currentTime};
                }""")
                page.wait_for_timeout(150)
                assert pulse.evaluate("""el=>({phase:getComputedStyle(el).strokeDashoffset,time:el.getAnimations()[0].currentTime})""")==frozen
                toggle.click()
                assert toggle.get_attribute("aria-pressed")=="false"
                page.wait_for_function("() => document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                page.evaluate("window.scrollTo({top:document.body.scrollHeight,behavior:'instant'})")
                page.wait_for_function("() => !document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                assert pulse.evaluate("el=>getComputedStyle(el).animationPlayState")=="paused"
                page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                page.wait_for_function("() => document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                page.emulate_media(reduced_motion="reduce")
                page.wait_for_function("() => !document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                assert toggle.is_hidden() and pulse.is_hidden()
                assert rings.evaluate_all("els=>els.every(e=>getComputedStyle(e).animationName==='none')")
                assert hero.locator(".support-node-ripple[data-generated]").first.is_hidden()
                page.goto(base+"support-phantom-cross.html")
                assert hero.locator(".support-motion-toggle").count()==0
                assert hero.get_attribute("data-motion-active") is None
                assert hero.locator(".support-motion-track").count()==8
                assert hero.locator(".support-motion-pulse").count()==8
                assert hero.locator(".support-motion-plate").count()==0
                page.emulate_media(reduced_motion="no-preference")
                page.wait_for_function("() => document.querySelector('.support-hero').hasAttribute('data-motion-active')")
                assert hero.locator(".support-node-ripple").count()==22
                assert hero.locator(".support-node-ripple").first.evaluate("e=>getComputedStyle(e).animationPlayState")== "running"
                page.screenshot(path=str(OUT/f"documentation-hero-{width}-{theme}.png"))
                assert not errors,errors
                ctx.close()
                print(f"PASS support hero motion {width} {theme}",flush=True)
        # Two remaining distinct artwork backgrounds: 16 live-motion cases.
        for filename,kind in (("faq.html","faq"),("certificates.html","certificates")):
            for width,height in ((375,812),(768,900),(1024,768),(1440,900)):
                for theme in ("light","dark"):
                    ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="no-preference")
                    ctx.route("**/*",guard)
                    ctx.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
                    page=ctx.new_page()
                    page.goto(base+filename)
                    hero=page.locator(".support-art-hero")
                    assert hero.get_attribute("data-art")==kind
                    assert page.locator("nav.support-context-switcher").count()==1
                    if kind=="faq":
                        assert hero.locator("h1").inner_text()=="Вопросы и ответы"
                        assert page.locator("main > section.site-consultation").count()==1
                        assert page.locator("#site-consultation-form").count()==1
                        assert page.locator("#request").count()==1
                        assert page.locator("#request .request-action").count()==0
                        assert " ".join(page.locator("#site-consultation-heading").text_content().split())=="Подберём конфигурацию под вашу задачу"
                    if kind=="certificates":
                        assert page.locator('main #contact, main .contact-actions, #types a[href="#contact"]').count()==0
                        assert page.locator("main > section.site-consultation").count()==1
                        assert page.locator("#site-consultation-form").count()==1
                        assert " ".join(page.locator("#site-consultation-heading").text_content().split())=="Подберём конфигурацию под вашу задачу"
                        assert page.locator("#types .document-index a").count()==6
                        assert page.locator("#types .panel-title").count()==0
                        assert " ".join(hero.locator(".hero-subtitle").text_content().split())=="Соответствие нормативным и отраслевым требованиям"
                        assert hero.locator(".lead").is_visible()
                        assert page.locator("#types .document-index").evaluate("(el)=>getComputedStyle(el).gridTemplateColumns.split(' ').length")==1
                        assert page.locator("#diplomas article.doc").count()==5
                        assert page.locator('main a[href^="https://mdis.ru/upload/iblock/"][href$=".pdf"]').count()==19
                        transport=page.locator('#declarations a[href="https://mdis.ru/upload/iblock/f71/frml4uarwusvxblrgjqjw94yyd5xqppo.pdf"]')
                        assert transport.count()==1 and transport.is_visible()
                        assert "МВД.03.001755" in (transport.get_attribute("aria-label") or "")
                        assert page.locator("main .hero-facts, main .doc-head, main .status, main .doc-meta, main .doc-kind").count()==0
                        assert page.locator("#declarations").inner_text().find("19.08.2028")==-1
                    page.wait_for_function("() => document.querySelector('.support-art-hero').hasAttribute('data-art-active')")
                    assert hero.locator(".support-art-motion").evaluate("(e)=>getComputedStyle(e).backgroundImage.includes('support-"+kind+"-hero.webp')")
                    assert page.evaluate("""async kind => {const image=new Image();image.src='assets/backgrounds/support-'+kind+'-hero.webp';await image.decode();return image.naturalWidth===1671&&image.naturalHeight===941}""",kind)
                    # Cover crop and SVG share one coordinate system in every viewport/theme.
                    assert hero.locator(".support-art-motion").evaluate("""e=>{
                        const r=e.getBoundingClientRect(),svg=e.querySelector('svg'),m=svg.getScreenCTM();
                        const s=Math.max(r.width/1671,r.height/941),x=r.x+(r.width-1671*s)/2,y=r.y+(r.height-941*s)/2;
                        const style=getComputedStyle(e);
                        return svg.viewBox.baseVal.width===1671&&svg.viewBox.baseVal.height===941
                            &&svg.getAttribute('preserveAspectRatio')==='xMidYMid slice'
                            &&Math.max(Math.abs(m.a-s),Math.abs(m.d-s),Math.abs(m.e-x),Math.abs(m.f-y))<.5
                            &&style.backgroundSize.split(',').every(v=>v.trim()==='cover')
                            &&style.pointerEvents==='none';
                    }""")
                    assert hero.locator(".support-art-track,.support-art-halo").count()==0
                    selector=".support-art-node" if kind=="certificates" else ".support-art-pulse"
                    objects=hero.locator(selector)
                    assert objects.count()=={"faq":4,"certificates":115,"schemes":10}[kind]
                    assert hero.locator(".support-art-pulse" if kind=="certificates" else ".support-art-node").count()==0
                    if kind=="certificates":
                        positions=objects.evaluate_all("es=>es.map(e=>[e.getAttribute('cx'),e.getAttribute('cy')])")
                        assert len({tuple(p) for p in positions})==115
                        assert objects.evaluate_all("""es=>{
                            const zones={left:0,floor:0,right:0};
                            for(const e of es){
                                const x=+e.getAttribute('cx'),y=+e.getAttribute('cy'),zone=e.dataset.meshZone;
                                if(!(zone in zones)||!Number.isFinite(x)||!Number.isFinite(y))return false;
                                if(zone==='left'&&!(x<450&&y>=535&&y<725))return false;
                                if(zone==='floor'&&!(x<1000&&y>=725&&y<928))return false;
                                if(zone==='right'&&!(x>1000&&y>=480&&y<860))return false;
                                zones[zone]++;
                            }
                            return zones.left===45&&zones.floor===44&&zones.right===26;
                        }""")
                        assert hero.locator(".support-art-motion svg").evaluate("e=>getComputedStyle(e).maskImage==='none'")
                        assert objects.evaluate_all("es=>es.every(e=>(getComputedStyle(e).filter.match(/drop-shadow/g)||[]).length===3)")
                        assert objects.evaluate_all("es=>new Set(es.map(e=>e.getAnimations()[0].effect.getTiming().duration)).size>1")
                        phase=objects.evaluate_all("es=>es.map(e=>Number(getComputedStyle(e).opacity))")
                        page.wait_for_function("old=>[...document.querySelectorAll('.support-art-node')].some((e,i)=>Math.abs(Number(getComputedStyle(e).opacity)-old[i])>.005)",arg=phase)
                        assert positions==objects.evaluate_all("es=>es.map(e=>[e.getAttribute('cx'),e.getAttribute('cy')])")
                    else:
                        routes=hero.locator(".support-art-route")
                        assert routes.count()==objects.count()
                        assert objects.evaluate_all("es=>es.every(e=>(getComputedStyle(e).filter.match(/drop-shadow/g)||[]).length===3)")
                        assert objects.evaluate_all("""es=>es.every(e=>e.tagName==='circle'&&Number(e.getAttribute('r'))===2.7&&getComputedStyle(e).stroke==='none'&&e.getAnimations().length===1)&&new Set(es.map(e=>e.getAnimations()[0].effect.getTiming().direction)).size===2""")
                        assert routes.evaluate_all("""es=>es.every(e=>e.getTotalLength()>0&&(e.getAttribute('d').match(/M/g)||[]).length===1&&getComputedStyle(e).stroke==='none')""")
                        phase=objects.evaluate_all("es=>es.map(e=>getComputedStyle(e).transform)")
                        page.wait_for_function("old=>[...document.querySelectorAll('.support-art-pulse')].every((e,i)=>getComputedStyle(e).transform!==old[i])",arg=phase)
                        # Verify moving centres against original route geometry in SVG units.
                        assert objects.evaluate_all("""es=>es.every(e=>{
                            const route=e.previousElementSibling,a=e.getAnimations()[0],t=a.effect.getComputedTiming().progress;
                            const p=route.getPointAtLength(t*route.getTotalLength());
                            const m=new DOMMatrix(getComputedStyle(e).transform);
                            return Math.hypot(m.e-p.x,m.f-p.y)<3;
                        })""")
                    if kind=="schemes" and width>900:
                        assert hero.locator(".wrap").evaluate("""e=>{
                            const h=e.querySelector('h1'),r=h.getBoundingClientRect();
                            return r.left<=Math.max(33,(innerWidth-1440)/2+1)&&r.width<=Math.min(741,innerWidth*.53+1);
                        }""")
                    assert page.evaluate("document.documentElement.scrollWidth")<=width
                    page.screenshot(path=str(OUT/f"support-{kind}-hero-{width}-{theme}.png"))
                    toggle=hero.locator(".support-art-toggle")
                    toggle.focus()
                    toggle.press("Enter")
                    assert toggle.get_attribute("aria-pressed")=="true"
                    page.wait_for_function("s=>[...document.querySelectorAll(s)].every(e=>e.getAnimations().length===1&&e.getAnimations()[0].playState==='paused'&&!e.getAnimations()[0].pending)",arg=selector)
                    times=objects.evaluate_all("es=>es.map(e=>e.getAnimations()[0].currentTime)")
                    page.wait_for_timeout(120)
                    assert times==objects.evaluate_all("es=>es.map(e=>e.getAnimations()[0].currentTime)")
                    toggle.click()
                    page.wait_for_function("() => document.querySelector('.support-art-hero').hasAttribute('data-art-active')")
                    page.evaluate("window.scrollTo({top:document.body.scrollHeight,behavior:'instant'})")
                    page.wait_for_function("() => !document.querySelector('.support-art-hero').hasAttribute('data-art-active')")
                    page.wait_for_function("s=>[...document.querySelectorAll(s)].every(e=>e.getAnimations().length===1&&e.getAnimations()[0].playState==='paused'&&!e.getAnimations()[0].pending)",arg=selector)
                    page.emulate_media(reduced_motion="reduce")
                    assert toggle.is_hidden() and hero.locator(".support-art-motion svg").is_hidden()
                    ctx.close()
                    print(f"PASS support artwork {filename} {width} {theme}",flush=True)
        ctx=browser.new_context(java_script_enabled=False)
        ctx.route("**/*",guard)
        page=ctx.new_page()
        page.goto(base+"support.html")
        assert page.locator('#support-request-form button[type="submit"]').is_disabled()
        assert page.locator(".support-hero-motion").is_visible()
        assert page.locator(".support-motion-toggle").is_hidden()
        assert page.locator(".support-hero").get_attribute("data-motion-ready") is None
        assert page.locator(".support-hero-contacts a[href='mailto:support@mdis.ru']").count()==1
        ctx.close()
        browser.close()
        print("PASS support request: no-JS fallback, 8 responsive cases; no mail sent",flush=True)
finally:
    server.shutdown()
    server.server_close()
