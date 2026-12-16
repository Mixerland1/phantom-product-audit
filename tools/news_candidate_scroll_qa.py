"""News-only browser checks: actual user scrolling, no eager-load mutation.
Run in isolated checkout with Playwright, serving only loopback."""
import hashlib
import json
import os
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("NEWS_QA_OUT", "qa-news-scroll"))
OUT.mkdir(parents=True, exist_ok=True)
SHA = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
assert SHA == os.environ["AUDIT_SHA"]
records = json.loads((ROOT / "docs/page-audits/news/news-image-integration-map.json").read_text(encoding="utf-8"))["records"]
assert len(records) == 37 and len({u for r in records for u in r["legacy_urls"]}) == 34
for r in records:
    raw = (ROOT / r["asset"]).read_bytes()
    assert len(raw) == r["bytes"] and hashlib.sha256(raw).hexdigest() == r["sha256"], r["asset"]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f"http://127.0.0.1:{server.server_port}"
cases = []
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (375, 768, 1024, 1440):
            for theme in ("light", "dark"):
                label = f"{width}-{theme}"
                ctx = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=theme, reduced_motion="reduce")
                ctx.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") and route.request.method in ("GET", "HEAD") else route.abort())
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                case = {"id": label, "images": [], "errors": errors}
                cases.append(case)
                try:
                    assert page.goto(origin + "/news.html").status == 200
                    assert page.locator(".site-consultation").count() == 0
                    assert page.locator('script[src*="site-consultation.js"]').count() == 0
                    page.evaluate("(t)=>localStorage.setItem('mdis-theme', t)", theme)
                    assert page.reload().status == 200
                    assert page.locator("html").get_attribute("data-theme") == theme
                    assert page.locator(".news-card").count() == 37
                    assert page.locator(".news-card").evaluate_all("(els)=>els.map(e=>e.id)") == [r["news_id"] for r in records]
                    dates = [r["approved_publication_date"] for r in records]
                    assert dates == sorted(dates, reverse=True)
                    assert page.locator(".news-date-note, .news-disclosure").count() == 0
                    assert page.locator(".hero--news .hero-links").count() == 0
                    assert page.locator(".hero--news .hero-subtitle").count() == 0
                    assert page.locator(".editorial-tabs").count() == 0
                    assert page.locator(".news-hero-motion").get_attribute("aria-hidden") == "true"
                    assert page.locator(".news-hero-pulse").count() == 4
                    page.wait_for_function("document.querySelector('.news-hero-signals').dataset.veinsReady === 'true'")
                    assert int(page.locator(".news-hero-signals").get_attribute("data-veins-active")) >= 1
                    traces = page.locator(".news-hero-pulse").evaluate_all("""els => els.map(e=>({samples:Number(e.dataset.veinSamples), mean:Number(e.dataset.veinMean), positive:Number(e.dataset.veinPositive), maxStep:Number(e.dataset.veinMaxStep), maxOffset:Number(e.dataset.veinMaxOffset), active:e.style.display!=='none'}))""")
                    assert all(p["samples"] > 100 and p["mean"] > .25 and p["positive"] > .50 and p["maxStep"] <= 4 and p["maxOffset"] <= 14 for p in traces if p["active"]), traces
                    case["vein_traces"] = traces
                    assert page.locator(".news-hero-panels i").count() == 4
                    assert page.locator(".news-hero-panels i").first.evaluate("(e)=>getComputedStyle(e).animationName") == "none"
                    assert page.locator(".news-hero-pulse").first.evaluate("(e)=>getComputedStyle(e).animationName") == "none"
                    nav = page.locator(".site-mobile-popover" if width <= 1080 else ".site-nav")
                    order = nav.evaluate("""e => Array.from(e.children).slice(0,7).map(x => (x.matches('details') ? x.querySelector('summary') : x).textContent.trim())""")
                    assert order == ["Решения", "Продукты", "Документация", "Поддержка", "Компания", "Публикации", "Контакты"], order
                    assert nav.locator('a[href="news.html"]').get_attribute("aria-current") == "page"
                    assert nav.locator('a[href="articles.html"]').count() == 1
                    assert nav.locator('a[href="articles.html"]').get_attribute("aria-current") is None
                    publications = nav.locator("details").filter(has=page.locator("summary", has_text="Публикации"))
                    assert publications.count()==1
                    assert publications.locator("summary").get_attribute("aria-current")=="page"
                    if width <= 1080:
                        page.locator(".site-mobile-menu > summary").click()
                    publications.locator("summary").click()
                    assert publications.locator('a[href="articles.html"]').is_visible()
                    publications.locator("summary").click()
                    if width <= 1080:
                        page.locator(".site-mobile-menu > summary").click()
                    page.emulate_media(reduced_motion="no-preference")
                    assert page.locator(".news-hero-pulse").first.evaluate("(e)=>getComputedStyle(e).animationName") == "news-hero-signal"
                    assert page.locator(".news-hero-panels i").first.evaluate("(e)=>getComputedStyle(e).animationName") == "news-hero-panel"
                    if width > 1080:
                        colors = nav.evaluate("""e => Array.from(e.children).slice(0,7).map(x=>getComputedStyle(x.matches('details')?x.querySelector('summary'):x).color)""")
                        assert colors[0] != colors[-1], colors
                    page.emulate_media(reduced_motion="reduce")
                    assert page.locator("main details").count() == 0
                    assert page.locator("h1").count() == 1
                    for r in records:
                        card = page.locator("#" + r["news_id"])
                        assert card.locator("a").count() == 1
                        assert card.locator(".news-card__date").inner_text().endswith(str(r["publication_year"]))
                        assert card.locator(".news-card__date .news-year-estimate").count() == 0
                        assert card.locator("h3 a").get_attribute("href") == r["stage1_hub_href"]
                        img = card.locator("img")
                        assert img.get_attribute("src") == r["asset"]
                        assert img.get_attribute("alt") == r["alt"]
                        img.scroll_into_view_if_needed()
                        img.evaluate("(e)=>e.decode()")
                        actual = img.evaluate("(e)=>({w:e.naturalWidth,h:e.naturalHeight,box:e.getBoundingClientRect().toJSON(),fit:getComputedStyle(e).objectFit})")
                        assert (actual["w"], actual["h"]) == (r["width"], r["height"]), r["asset"]
                        assert abs(actual["box"]["width"] / actual["box"]["height"] - 16/9) < .02 and actual["fit"] == "contain"
                        case["images"].append(r["asset"])
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
                    page.evaluate("scrollTo(0,0)")
                    page.screenshot(path=str(OUT / f"hub-{label}-full.png"), full_page=True, animations="disabled")
                    image = page.locator("#news-asr .news-media img")
                    image.scroll_into_view_if_needed()
                    point = image.evaluate("""e => {const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}}""")
                    hit = page.evaluate("""p => {const a=document.elementFromPoint(p.x,p.y)?.closest('a');return a?.getAttribute('href')||null}""", point)
                    assert hit == "news-asr.html", {"image_hit_target": hit, "point": point}
                    page.mouse.click(point["x"],point["y"])
                    page.wait_for_url(origin + "/news-asr.html")
                    assert page.locator("h1").count() == 1
                    assert page.locator(".publication-figure img").get_attribute("src") == records[0]["asset"]
                    page.locator(".publication-figure img").evaluate("(e)=>e.decode()")
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
                    page.screenshot(path=str(OUT / f"article-{label}-full.png"), full_page=True, animations="disabled")
                    assert page.locator(".publication-intro").count() == 1
                    assert page.locator(".publication-figure figcaption").count() == 0
                    assert page.locator(".publication-content").evaluate("(e)=>getComputedStyle(e).display") == "block"
                    assert page.locator(".publication-figure").evaluate("(e)=>getComputedStyle(e).cssFloat") == "none"
                    layout = page.evaluate("""() => {
                        const rect = s => document.querySelector(s).getBoundingClientRect();
                        const h = rect('.publication-heading'), f = rect('.publication-figure'),
                              im = rect('.publication-figure img'), lead = rect('.publication-intro'),
                              body = rect('.publication-copy');
                        return {heading: h.width, width: f.width, ratio: im.width / im.height,
                                aligned: Math.abs(h.left-f.left)<2 && Math.abs(f.left-lead.left)<2 && Math.abs(f.left-body.left)<2,
                                ordered: f.bottom<=lead.top && lead.bottom<=body.top,
                                bodyWidth:body.width};
                    }""")
                    assert layout["aligned"] and layout["ordered"], layout
                    assert layout["width"] <= 722 and layout["bodyWidth"] <= 722, layout
                    assert abs(layout["ratio"] - 16/9) < .02, layout
                    case["article_layout"] = layout
                    assert page.locator(".publication-copy ul li").count() == 3
                    assert page.locator(".news-publication-switcher").evaluate("(e)=>getComputedStyle(e).position") == "sticky"
                    assert page.locator(".news-publication-switcher .solutions-switcher-neighbor--previous").get_attribute("href") == "phantom-home.html"
                    assert page.locator(".news-publication-switcher .solutions-switcher-neighbor--next").get_attribute("href") == "news-minprom.html"
                    assert page.locator(".publication-content a").count() == 0
                    page.locator(".news-publication-switcher .solutions-switcher-label").click()
                    page.wait_for_url(origin + "/news.html#news-asr")
                    page.locator("#news-asr h3 a").focus()
                    page.keyboard.press("Enter")
                    page.wait_for_url(origin + "/news-asr.html")
                    case["keyboard_roundtrip"] = True
                    page.locator(".news-publication-switcher .solutions-switcher-label").click()
                    page.wait_for_url(origin + "/news.html#news-asr")
                    assert page.goto(origin + "/articles.html").status == 200
                    assert page.locator(".site-consultation").count() == 0
                    assert page.locator('script[src*="site-consultation.js"]').count() == 0
                    assert page.locator(".editorial-tabs").count() == 0
                    article_nav = page.locator(".site-mobile-popover" if width <= 1080 else ".site-nav")
                    assert article_nav.locator('a[href="articles.html"]').get_attribute("aria-current") == "page"
                    assert article_nav.locator('a[href="news.html"]').get_attribute("aria-current") is None
                    assert article_nav.locator('a[href="news.html"]').get_attribute("data-section-current") is None
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
                    assert all(rec["stage1_hub_href"] == rec["full_page_proposed"] for rec in records)
                    assert not errors, errors
                    case["status"] = "PASS"
                except Exception as exc:
                    case["status"] = "FAIL"
                    case["failure"] = __import__('traceback').format_exc()
                # Independent per-article checks, including after a hub failure.
                case["articles"] = []
                for idx, rec in enumerate(records):
                    item = {"id": rec["news_id"]}
                    case["articles"].append(item)
                    try:
                        assert page.goto(origin + "/" + rec["full_page_proposed"]).status == 200
                        assert page.locator("h1").count() == 1
                        assert page.locator(".publication-figure img").get_attribute("src") == rec["asset"]
                        assert page.locator(".publication-copy").inner_text().strip()
                        if rec.get("video_url"):
                            frame = page.locator(".publication-video iframe")
                            assert frame.count() == 1
                            expected = rec["video_url"].replace("/video/", "/play/embed/")
                            assert frame.get_attribute("data-mdis-video") == expected
                            assert frame.get_attribute("src") is None and frame.is_hidden(), "Video loaded before consent"
                            assert "autoplay" not in (frame.get_attribute("allow") or "")
                            assert frame.get_attribute("title")
                            page.locator(".publication-video [data-open-cookie-settings]").click()
                            page.locator(".mdis-cookie-dialog [name=video]").check()
                            page.locator(".mdis-cookie-dialog button[type=submit]").click()
                            frame.wait_for(state="visible")
                            assert frame.get_attribute("src") == expected
                            box = frame.bounding_box()
                            assert box and abs(box["width"] / box["height"] - 16/9) < .02
                            page.locator(".mdis-cookie-footer").click()
                            page.locator(".mdis-cookie-dialog [data-revoke]").click()
                            assert frame.get_attribute("src") is None and frame.is_hidden(), "Video not revoked"
                        else:
                            assert page.locator(".publication-video iframe").count() == 0
                        assert page.locator('meta[name="robots"]').get_attribute("content") == "noindex, nofollow"
                        assert page.locator(".news-publication-switcher .solutions-switcher-label").get_attribute("href") == rec["hub"]
                        prev = records[idx-1]["full_page_proposed"] if idx else "phantom-home.html"
                        nxt = records[idx+1]["full_page_proposed"] if idx < len(records)-1 else "phantom-home.html"
                        assert page.locator(".news-publication-switcher .solutions-switcher-neighbor--previous").get_attribute("href") == prev
                        assert page.locator(".news-publication-switcher .solutions-switcher-neighbor--next").get_attribute("href") == nxt
                        assert page.locator(".publication-figure img").evaluate("(e)=>e.decode().then(()=>e.naturalWidth)") == rec["width"]
                        assert page.locator(".publication-figure").evaluate("(e)=>getComputedStyle(e).cssFloat") == "none"
                        assert page.locator(".publication-content").evaluate("(e)=>e.getBoundingClientRect().width") <= 722
                        item["geometry"] = page.evaluate("""() => ({width:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>innerWidth+2&&getComputedStyle(e).visibility!=='hidden'}).slice(0,12).map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',right:Math.round(e.getBoundingClientRect().right)}))})""")
                        assert item["geometry"]["scrollWidth"] <= width+2, item["geometry"]
                        assert page.locator(".publication-figure img").get_attribute("alt") == rec["alt"]
                        page.screenshot(path=str(OUT / f'{label}-{rec["news_id"]}-full.png'), full_page=True, animations="disabled")
                        item["status"] = "PASS"
                    except Exception as exc:
                        item["status"] = "FAIL"
                        item["failure"] = str(exc)
                        try:
                            page.screenshot(path=str(OUT / f'{label}-{rec["news_id"]}-failure.png'), full_page=True, animations="disabled", timeout=8000)
                        except Exception:
                            pass
                if any(a["status"] != "PASS" for a in case["articles"]) or errors:
                    case["status"] = "FAIL"
                ctx.close()
        browser.close()
finally:
    server.shutdown()
    report = {"checkout": SHA, "cases": cases}
    (OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("NEWS_SCROLL_SUMMARY", json.dumps({"checkout": SHA, "cases": [{"id": c["id"], "status": c.get("status"), "images": len(c["images"]), "articles_pass": sum(a["status"]=="PASS" for a in c.get("articles",[])), "article_failures": [a for a in c.get("articles",[]) if a["status"]!="PASS"], "failure": c.get("failure")} for c in cases]}, ensure_ascii=False))
assert len(cases) == 8 and all(c.get("status") == "PASS" for c in cases)
