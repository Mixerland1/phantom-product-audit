"""Verify the catalogue terrain, product photo display and four in-page links."""
import os
import base64
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = """phantom-pro-level-6 phantom-pro-level-5 phantom-pc-2 phantom-micro
phantom-ultra phantom-boards phantom-cross phantom-active phantom-monitoring
phantom-asr stantsiya-zapisi aviaton pultex""".split()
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

def check_idle_pixels(page, track, label):
    # Actual elapsed animation, not a manually set clock. The 11s cycle has a long idle window.
    handle=track.element_handle()
    page.wait_for_function("""track => {
      const rule=track.querySelector(".mdis-heading-wave-axis"), a=rule?.getAnimations()[0];
      if(!track.hasAttribute("data-wave-visible") || !a || a.currentTime===null) return false;
      const age=(a.currentTime-a.effect.getTiming().delay)%11000;
      return age>1750 && age<8000 && getComputedStyle(rule).clipPath==="none" &&
        [...track.querySelectorAll("i")].every(b=>b.getBoundingClientRect().height<.1);
    }""",arg=handle,timeout=15000)
    shot=track.locator(".mdis-heading-wave-axis").screenshot(path=str(OUT/f"heading-axis-idle-{label}.png"),animations="allow")
    pixels=page.evaluate("""async b64 => {
      const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
      const bitmap=await createImageBitmap(new Blob([bytes],{type:"image/png"}));
      const canvas=document.createElement("canvas"); canvas.width=bitmap.width; canvas.height=bitmap.height;
      const ctx=canvas.getContext("2d");ctx.drawImage(bitmap,0,0);
      const data=ctx.getImageData(0,Math.floor(canvas.height/2),canvas.width,1).data;
      const bad=[];
      for(let x=4;x<canvas.width-4;x++){
        const [r,g,b]=data.slice(x*4,x*4+3);
        if(r<210 || g>55 || b>85) bad.push([x,r,g,b]);
      }
      return {width:canvas.width,height:canvas.height,bad};
    }""",base64.b64encode(shot).decode("ascii"))
    assert not pixels["bad"], ("Persistent holes in idle red line",label,pixels)
    print("AXIS_PIXELS_PASS",label,pixels["width"],pixels["height"],flush=True)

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
                        expected = ("встроенные", "экран + клавиатура") if name == "phantom-ultra" else ("управление", "по сети или локально")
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
                    if name == "phantom-pc-2":
                        assert "Практичное решение для предприятий." in hero.locator(".lead").inner_text().replace("\u00a0", " ")
                        assert "даёт возможность расширять и модернизировать" in hero.locator(".lead").inner_text().replace("\u00a0", " ")
                    if name == "phantom-boards":
                        for section in ("ph200", "ph500", "ph600"):
                            assert all(" / " not in value for value in page.locator("#"+section+" .board-table").all_inner_texts())
                    if name == "phantom-active":
                        assert "Стерео или моно" in page.locator("#specification").inner_text().replace("\u00a0", " ")
                        assert "CSTA и IP-шлюз АТС" in page.locator("#specification").inner_text().replace("\u00a0", " ")
                    if name == "phantom-ultra":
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
                        assert page.locator("#families table").count() == 0
                        assert page.locator("#families .board-warning").count() == 1
                    if name == "phantom-asr":
                        assert page.locator("#workflow .process").count() == 0
                        assert page.locator(".hero .visual-node").count() == 3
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
                          const rule=track.querySelector(".mdis-heading-wave-axis");
                          const animations=bars.map(b=>b.getAnimations()[0]);
                          const cut=rule.getAnimations()[0], clocks=[...animations,cut];
                          const first=animations[0].effect.getTiming().delay, axis=track.getBoundingClientRect();
                          clocks.forEach(a=>a.pause());
                          await Promise.all(clocks.map(a=>a.ready));
                          const sample=ms=>{
                            clocks.forEach(a=>a.currentTime=first+ms);
                            const boxes=bars.map(b=>b.getBoundingClientRect());
                            return {ms,heights:boxes.map(b=>b.height),xs:boxes.map(b=>b.left-axis.left),
                              cut:getComputedStyle(rule).clipPath,
                              centered:boxes.every(b=>Math.abs((b.top+b.bottom)/2-(axis.top+axis.bottom)/2)<1)};
                          };
                          const rest=sample(-25);
                          const frames=Array.from({length:65},(_,i)=>sample(i*25));
                          const stationary=frames.every(f=>f.xs.every((x,i)=>Math.abs(x-frames[0].xs[i])<.1));
                          const inside=frames.every(f=>f.xs.every(x=>x>=-.1 && x+axis.height<=axis.width+.1));
                          const spaced=frames[0].xs.every((x,i)=>i===0 || Math.abs(x-frames[0].xs[i-1]-(axis.height+1))<.1);
                          const delays=Math.abs(cut.effect.getTiming().delay-first)<.1 && animations.every((a,i)=>Math.abs(a.effect.getTiming().delay-first-i*75)<.1);
                          const box=rule.getBoundingClientRect();
                          const aligned=rule.childElementCount===0 && Math.abs(box.left-axis.left)<.1 && Math.abs(box.width-axis.width)<.1 && Math.abs(box.height-axis.height)<.1 && getComputedStyle(rule).backgroundColor==='rgb(227, 15, 45)';
                          sample(400+(bars.length-1)*75/2);
                          return {frames,rest,aligned,width:axis.width,thickness:axis.height,transparent:getComputedStyle(track).backgroundColor==='rgba(0, 0, 0, 0)',stationary,spaced,inside,delays,count:bars.length,thick:bars.every(b=>Math.abs(b.getBoundingClientRect().width-axis.height)<.1),clip:getComputedStyle(track).clipPath,
                            centered:frames.every(f=>f.centered)};
                        }""")
                    def check_sweep(result, expected_count):
                        frames=result["frames"]
                        assert result["count"]==expected_count and result["aligned"] and result["transparent"] and result["stationary"] and result["thick"] and result["inside"] and result["spaced"] and result["delays"] and result["centered"] and result["clip"]!="none", {k:v for k,v in result.items() if k!="frames"}
                        peaks=[8,11,15,20,24,20,15,11,8] if expected_count==9 else [8,10,12,16,20,24,20,16,12,10,8]
                        end=(expected_count-1)*75+800
                        assert result["rest"]["cut"]=="none"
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
                            # Cut only BETWEEN visible strokes, not before or after them.
                            moving=[i for i,h in enumerate(expected) if h>result["thickness"]]
                            if all(abs(h-result["thickness"])>.05 for h in expected):
                                if len(moving)<2:
                                    assert f["cut"]=="none", (ms,f["cut"])
                                else:
                                    left=f["xs"][moving[0]]+result["thickness"]
                                    right=f["xs"][moving[-1]]
                                    assert f["cut"].startswith("polygon("), (ms,f["cut"])
                                    points=f["cut"][8:-1].split(",")
                                    assert len(points)==8, f["cut"]
                                    actual_left=float(points[1].strip().split()[0].removesuffix("px"))
                                    actual_right=float(points[3].strip().split()[0].removesuffix("px"))
                                    assert abs(actual_left-left)<.12 and abs(actual_right-right)<.12, (ms,f["cut"],left,right)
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
                    if name=="phantom-micro" and WIDTH in (375,1440):
                        check_idle_pixels(page,wave,f"h1-{theme}")
                    check_sweep(sweep(wave), 9 if WIDTH<=560 else 11)
                    if name=="phantom-micro" and WIDTH in (375,1440):
                        page.screenshot(path=str(OUT/f"heading-wave-h1-{theme}.png"))
                        target_wave=page.locator("main h2.mdis-section-title .mdis-heading-wave-track").first
                        target_wave.scroll_into_view_if_needed()
                        page.wait_for_function("!!document.querySelector('main h2.mdis-section-title .mdis-heading-wave-track[data-wave-visible]')")
                        assert target_wave.get_attribute("data-wave-visible") is not None
                        check_idle_pixels(page,target_wave,f"h2-{theme}")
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
        if WIDTH==1440:
            # Windows fractional display scaling is a common source of seams in segmented fills.
            for dpr in (1.25,1.5):
                context=browser.new_context(viewport={"width":WIDTH,"height":900},device_scale_factor=dpr,color_scheme="light",reduced_motion="no-preference")
                context.add_init_script("localStorage.setItem('mdis-theme','light')")
                context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
                page=context.new_page()
                page.goto(base+"phantom-micro.html",wait_until="load")
                for selector,level in [("main h1>.mdis-heading-wave-track","h1"),("main h2.mdis-section-title .mdis-heading-wave-track","h2")]:
                    track=page.locator(selector).first
                    track.scroll_into_view_if_needed()
                    check_idle_pixels(page,track,f"{level}-scale-{dpr}")
                context.close()
        browser.close()
finally:
    server.shutdown()
assert not errors, errors
print("PASS", len(PAGES)*2, "product/theme scenarios", WIDTH, flush=True)
