#!/usr/bin/env python3
"""Verify all source bytes, cards and document viewer in four real browser modes."""
import hashlib,json,threading,functools
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"qa-artifacts/clients-qa";OUT.mkdir(parents=True,exist_ok=True)
cards=json.loads((ROOT/"docs/page-audits/clients/source-manifest.json").read_text())["cards"]
assert len(cards)==31 and sum(len(c["documents"]) for c in cards)==42
for c in cards:
    for asset in [c["logo"],*c["documents"]]:
        data=(ROOT/asset["path"]).read_bytes();assert len(data)==asset["bytes"] and hashlib.sha256(data).hexdigest()==asset["sha256"]
class H(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/clients.html"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,theme in [(375,"light"),(375,"dark"),(1440,"light"),(1440,"dark")]:
            page=browser.new_page(viewport={"width":width,"height":900})
            page.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            page.goto(url,wait_until="load")
            assert page.locator("html").get_attribute("data-theme")==theme
            assert page.locator(".client-card").count()==31
            assert page.locator(".client-materials").count()==29
            assert page.locator(".client-document-links a").count()==42
            assert page.locator(".site-consultation").count()==0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            assert page.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="requisites.html"
            assert page.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="reviews.html"
            viewer=page.locator(".client-viewer")
            assert viewer.locator("img").count()==0, "Closed viewer must not contain a source-less image"
            assert page.evaluate("""() => [...document.images].filter(i => i.complete && i.naturalWidth === 0 && new URL(i.src).origin === location.origin).length === 0"""), "Global broken-image probe must pass"
            for c in cards:
                card=page.locator(f'#client-{c["number"]:02d}');logo=card.locator("img")
                logo.scroll_into_view_if_needed();logo.evaluate("el=>el.decode()")
                assert logo.evaluate("el=>el.naturalWidth>0") and logo.get_attribute("src")==c["logo"]["path"]
                if not c["documents"]:
                    assert card.locator("summary").count()==0;continue
                trigger=card.locator("summary");trigger.click()
                assert viewer.is_visible()
                for i,doc in enumerate(c["documents"]):
                    image=viewer.locator("img");image.evaluate("el=>el.decode()")
                    assert image.get_attribute("src")==doc["path"] and image.evaluate("el=>el.naturalWidth>0")
                    assert viewer.locator(".client-viewer-original").get_attribute("href")==doc["path"]
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{i+1} / {len(c["documents"])}'
                    if i==0:assert viewer.locator(".client-viewer-prev").is_disabled()
                    if i+1<len(c["documents"]):viewer.locator(".client-viewer-next").click()
                    else:assert viewer.locator(".client-viewer-next").is_disabled()
                if len(c["documents"])>1:
                    assert viewer.evaluate("el=>el.contains(document.activeElement)"), "Focus must remain in viewer at gallery boundary"
                    page.keyboard.press("ArrowLeft")
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{len(c["documents"])-1} / {len(c["documents"])}', "Left arrow must navigate from last document"
                    page.keyboard.press("ArrowRight")
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{len(c["documents"])} / {len(c["documents"])}', "Right arrow must return to last document"
                    assert viewer.evaluate("el=>el.contains(document.activeElement)")
                if c["number"]==11:
                    viewer.locator(".client-viewer-zoom").click()
                    assert viewer.locator(".client-viewer-frame").evaluate("el=>el.classList.contains('is-zoomed')&&el.scrollHeight>el.clientHeight")
                    viewer.locator(".client-viewer-zoom").click()
                    viewer.screenshot(path=str(OUT/f"viewer-{width}-{theme}.png"))
                page.keyboard.press("Escape");assert not viewer.is_visible();assert trigger.evaluate("el=>el===document.activeElement")
                assert viewer.locator("img").count()==0, "Closed viewer must release document image"
                assert viewer.locator(".client-viewer-original").get_attribute("href") is None
                if c["number"]==2:
                    trigger.click();assert viewer.is_visible()
                    viewer.locator("img").evaluate("el=>el.decode()")
                    assert viewer.locator("img").get_attribute("src")==c["documents"][0]["path"]
                    viewer.locator(".client-viewer-close").click()
                    assert not viewer.is_visible() and viewer.locator("img").count()==0
                    assert trigger.evaluate("el=>el===document.activeElement")
                    trigger.click();assert viewer.is_visible()
                    page.keyboard.press("Escape")
                    assert not viewer.is_visible() and viewer.locator("img").count()==0
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT/f"clients-{width}-{theme}.png"),full_page=True)
            print(f"CLIENTS_PASS {width} {theme} 31 logos, 42 documents, viewer and navigation",flush=True);page.close()
        page=browser.new_page(java_script_enabled=False);page.goto(url)
        assert page.locator(".client-materials").count()==29
        page.locator(".client-materials summary").first.click()
        assert page.locator(".client-document-links a:visible").count()==1
        page.close();browser.close()
    print("CLIENTS_QA PASS 124 logos, 168 document views, 116 standard dialog opens, 8 immediate reopens and native fallback",flush=True)
finally:server.shutdown()
