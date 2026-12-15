#!/usr/bin/env python3
"""Independent browser gate for article listing and 17 local publications."""
from __future__ import annotations

import json
import re
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-artifacts" / "articles"
SIZES = [(375, 812), (768, 900), (1024, 768), (1440, 900)]
THEMES = ["light", "dark"]
FILES = ["sales-70", "marketing", "hotel-business", "customer-disputes",
         "corporate-security", "crm", "ip-telephony", "employee-errors",
         "energy", "dispatcher", "more-customers", "remote-workers",
         "staff-management", "service-quality", "sales-department",
         "sales-efficiency", "training"]
PAGES = ["articles.html"] + [f"news-article-{x}.html" for x in FILES]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def local_url(base, link):
    return link.startswith(base)

def check_page(page, filename, base, width, theme):
    errors = []
    failed = []
    def error_handler(error):
        errors.append(str(error))
    def response_handler(response):
        if local_url(base, response.url) and response.status >= 400:
            failed.append(f"{response.status} {response.url}")
    page.on("pageerror", error_handler)
    page.on("response", response_handler)
    try:
        response = page.goto(base + filename, wait_until="load", timeout=25000)
        require(response and response.ok, f"HTTP: {filename}")
        if filename != "articles.html":
            page.locator("section.site-consultation").wait_for(state="visible", timeout=10000)
        require(page.locator("h1").count() == 1, "H1 count")
        require(page.locator("html").get_attribute("data-theme") == theme, "Theme")
        require(page.locator('meta[name="robots"]').get_attribute("content") == "noindex, nofollow", "Robots")
        require(page.locator('meta[name="description"]').get_attribute("content"), "Description")
        require(page.locator(".site-header").count() == 1, "Shared header missing")
        require(page.locator(".footer").count() == 1, "Shared footer missing")
        if filename == "articles.html":
            require(page.locator("section.site-consultation, #site-consultation-form").count() == 0, "No consultation on articles hub")
            require(page.locator('script[src*="site-consultation.js"]').count() == 0, "No consultation script on articles hub")
        else:
            require(page.locator("main > section.site-consultation").count() == 1, "Consultation count")
            require(page.locator("main").evaluate("el=>el.lastElementChild.matches('section.site-consultation')"), "Consultation order")
            require(page.locator("#site-consultation-form").count() == 1, "Consultation form")
        if filename == "articles.html":
            cards = page.locator("#updates .news-grid > article.news-card")
            require(cards.count() == 17, "Cards")
            require(cards.locator("h3 a").evaluate_all("els=>els.map(e=>e.getAttribute('href'))") == PAGES[1:], "Card order/links")
            images = cards.locator(".news-media img")
            require(images.evaluate_all("els=>els.map(e=>e.getAttribute('src'))") == [f"assets/articles/{i}.webp" for i in range(1,18)], "Image mapping")
            require(images.evaluate_all("async els=>{await Promise.all(els.map(e=>{e.loading='eager';return e.decode()}));return els.every(e=>e.naturalWidth>0)}"), "WebP decode")
            require("news-hero-original-20261117.webp" in page.locator("main > .hero").evaluate("e=>getComputedStyle(e).backgroundImage"), "Hero background")
            if width >= 901:
                positions = cards.locator(".news-excerpt").evaluate_all("els=>els.map(e=>e.getBoundingClientRect().top)")
                require(all(abs(positions[i]-positions[i+1])<=2 for i in range(0,16,2)), f"Card row alignment: {positions}")
            else:
                positions = cards.evaluate_all("els=>els.map(e=>e.getBoundingClientRect().left)")
                require(max(positions)-min(positions)<=2, "Single-column mobile cards")
        else:
            i = PAGES.index(filename)
            figure = page.locator(".publication-figure img")
            require(figure.count() == 1 and figure.get_attribute("src") == f"assets/articles/{i}.webp", "Publication illustration")
            require(figure.evaluate("async e=>{await e.decode();return e.naturalWidth>0}"), "Publication WebP decode")
            require(page.locator(".publication-copy").inner_text().strip(), "Article body")
            nav = page.locator(".news-publication-switcher")
            require(nav.count() == 1 and nav.is_visible(), "Publication navigation")
            require(nav.get_by_text("Все статьи", exact=True).count() == 1, "Duplicate list label")
            require(nav.locator(".solutions-switcher-label").get_attribute("href") == f"articles.html#article-{FILES[i-1]}", "Return link")
            require(nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href") == (PAGES[i-1] if i>1 else PAGES[-1]), "Previous link")
            require(nav.locator(".solutions-switcher-neighbor--next").get_attribute("href") == (PAGES[i+1] if i<17 else PAGES[1]), "Next link")
        metrics = page.evaluate("()=>({vw:document.documentElement.clientWidth, sw:document.documentElement.scrollWidth,bw:document.body.scrollWidth})")
        require(max(metrics["sw"],metrics["bw"]) <= metrics["vw"]+2, f"Horizontal overflow: {metrics}")
        require(not errors, f"JavaScript errors: {errors}")
        require(not failed, f"Broken local requests: {failed}")
        if width in (375,1440):
            page.screenshot(path=str(OUT / f"{filename}-{width}-{theme}.png"), full_page=True, timeout=30000)
    finally:
        page.remove_listener("pageerror", error_handler)
        page.remove_listener("response", response_handler)

def check_navigation(page, base):
    for i, file in enumerate(FILES, 1):
        page.goto(base + "articles.html", wait_until="load")
        card = page.locator("#article-" + file)
        card.locator("h3 a").click()
        require(urlsplit(page.url).path.endswith("/" + PAGES[i]), f"Card click: {file}")
        page.locator(".news-publication-switcher .solutions-switcher-label").click()
        require(urlsplit(page.url).fragment == "article-" + file, f"Return navigation: {file}")
    page.goto(base + PAGES[1], wait_until="load")
    page.locator(".news-publication-switcher .solutions-switcher-control").first.click()
    require(urlsplit(page.url).path.endswith("/" + PAGES[-1]), "First-to-last wrap")
    page.locator(".news-publication-switcher .solutions-switcher-control").last.click()
    require(urlsplit(page.url).path.endswith("/" + PAGES[1]), "Last-to-first wrap")
    for i in range(2,18):
        page.locator(".news-publication-switcher .solutions-switcher-control").last.click()
        require(urlsplit(page.url).path.endswith("/" + PAGES[i]), f"Next click: {PAGES[i]}")
    for i in range(16,0,-1):
        page.locator(".news-publication-switcher .solutions-switcher-control").first.click()
        require(urlsplit(page.url).path.endswith("/" + PAGES[i]), f"Previous click: {PAGES[i]}")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    server = ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            for width,height in SIZES:
                for theme in THEMES:
                    context = browser.new_context(viewport={"width":width,"height":height},device_scale_factor=1,reduced_motion="reduce")
                    context.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
                    page = context.new_page()
                    for filename in PAGES:
                        result = {"page":filename,"width":width,"theme":theme}
                        try:
                            check_page(page,filename,base,width,theme)
                            result["ok"] = True
                            print("PASS",filename,width,theme,flush=True)
                        except Exception as exc:
                            result.update(ok=False,error=str(exc))
                            print("FAIL",filename,width,theme,str(exc),flush=True)
                            try:
                                page.screenshot(path=str(OUT / f"FAIL-{filename}-{width}-{theme}.png"),full_page=True,timeout=10000)
                            except Exception:
                                pass
                        results.append(result)
                    if width == 375 and theme == "light":
                        try:
                            check_navigation(page,base)
                            results.append({"page":"navigation","width":width,"theme":theme,"ok":True})
                        except Exception as exc:
                            results.append({"page":"navigation","width":width,"theme":theme,"ok":False,"error":str(exc)})
                            print("FAIL navigation",str(exc),flush=True)
                    context.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        report = {"expected_page_cases":144,"cases":results,"passed":sum(x["ok"] for x in results),"failed":sum(not x["ok"] for x in results)}
        (OUT / "report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print("ARTICLE QA",report["passed"],"PASS",report["failed"],"FAIL",flush=True)
    return 0 if len(results)==145 and all(x["ok"] for x in results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
