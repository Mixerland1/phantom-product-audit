#!/usr/bin/env python3
"""Separated client catalogue and all original letter galleries."""
import hashlib,json,threading,functools
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"qa-artifacts/clients-qa";OUT.mkdir(parents=True,exist_ok=True)
base=ROOT/"docs/page-audits/clients"
cards=json.loads((base/"source-manifest.json").read_text())["cards"]
sites=json.loads((base/"website-audit.json").read_text())["cards"]
logos=json.loads((base/"logo-audit.json").read_text())["cards"]
assert len(cards)==len(sites)==len(logos)==31
revision=json.loads((base/"client-status-revision.json").read_text())["cards"]
assert len(revision)==31 and [c["number"] for c in revision]==list(range(1,32))
public=[c for c in revision if c["public"]]
assert all(c["status"] in {"keep","current-brand-verified"} for c in public)
assert all(not c["public"] for c in revision if c["status"] in {"archive","merge","hold","rebrand"})
public_ids=[f'client-{c["number"]:02d}' for c in public]
public_set={c["number"] for c in public}
# Owner decision: separate original client records must not be collapsed by group or INN.
assert {9,10,11,14,17,18} <= public_set
assert all(revision[n-1]["status"]!="merge" and "mergedInto" not in revision[n-1] for n in (9,10,17,18))
assert len({revision[n-1]["currentName"] for n in (9,10,11,14,17,18)})==6
assert sum(len(c["documents"]) for c in cards)==42
aliases=json.loads((base/"review-duplicates.json").read_text())["aliases"]
assert len(aliases)==6
for pair in aliases:
    assert (ROOT/pair["display"]).is_file()
    assert hashlib.sha256((ROOT/pair["duplicate"]).read_bytes()).hexdigest()==pair["sourceSha256"]
for c in cards:
    for asset in [c["logo"],*c["documents"]]:
        data=(ROOT/asset["path"]).read_bytes();assert len(data)==asset["bytes"] and hashlib.sha256(data).hexdigest()==asset["sha256"]
for logo in logos:
    assert (ROOT/logo["display"]).is_file()
    if "sha256" in logo:assert hashlib.sha256((ROOT/logo["display"]).read_bytes()).hexdigest()==logo["sha256"]
class H(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,theme in [(375,"light"),(375,"dark"),(768,"light"),(768,"dark"),(1440,"light"),(1440,"dark")]:
            page=browser.new_page(viewport={"width":width,"height":900})
            page.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            page.goto(url+"/clients.html",wait_until="load")
            assert page.locator("html").get_attribute("data-theme")==theme
            assert page.locator(".client-card").evaluate_all("els=>els.map(e=>e.id)")==public_ids
            assert page.locator(".client-materials,.client-viewer,.site-consultation").count()==0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            assert page.locator(".solutions-switcher-neighbor--previous").get_attribute("href")=="requisites.html"
            assert page.locator(".solutions-switcher-neighbor--next").get_attribute("href")=="reviews.html"
            row_count=page.locator(".client-card").evaluate_all("els=>els.filter(e=>Math.abs(e.getBoundingClientRect().top-els[0].getBoundingClientRect().top)<2).length")
            assert row_count==(5 if width>1080 else 4 if width>650 else 2),row_count
            if len(public)==25 and width>650:
                rows=page.locator(".client-card").evaluate_all("""els=>{const rows=[];for(const e of els){const y=e.getBoundingClientRect().top;let r=rows.find(r=>Math.abs(r.y-y)<2);if(!r){r={y,n:0};rows.push(r)}r.n++}return rows.map(r=>r.n)}""")
                assert rows==([5]*5 if width>1080 else [4]*5+[3,2]),rows
            for c,s,l in zip(cards,sites,logos):
                if c["number"] not in public_set:continue
                card=page.locator(f'#client-{c["number"]:02d}');logo=card.locator("img")
                logo.scroll_into_view_if_needed();logo.evaluate("el=>el.decode()")
                assert logo.evaluate("el=>el.naturalWidth>0") and logo.get_attribute("src")==l["display"]
                assert card.locator(".client-logo + h2").count()==1
                assert card.locator("h2").inner_text()==revision[c["number"]-1]["currentName"]
                assert card.locator(".client-logo").evaluate("el=>getComputedStyle(el).backgroundColor==='rgb(255, 255, 255)'")
                tile=card.locator(".client-tile")
                if s["website"]:
                    assert tile.get_attribute("href")==s["website"] and tile.get_attribute("target")=="_blank"
                    assert card.locator("a").count()==1 and tile.locator("h2").count()==1 and tile.locator("img").count()==1
                else:assert card.locator("a").count()==0
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT/f"clients-{width}-{theme}.png"),full_page=True)
            page.goto(url+"/reviews.html",wait_until="load")
            assert page.locator(".client-materials").count()==35
            assert page.locator(".client-document-links a").count()==42
            assert page.locator(".site-consultation").count()==0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            viewer=page.locator(".client-viewer")
            assert viewer.locator("img").count()==0
            assert page.evaluate("""() => [...document.images].filter(i => i.complete && i.naturalWidth === 0 && new URL(i.src).origin === location.origin).length === 0""")
            expected={d["path"] for c in cards for d in c["documents"]}-{p["duplicate"] for p in aliases}
            assert set(page.locator('.client-document-links a[href^="assets/reviews/"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))"))=={p["display"] for p in aliases}
            actual=set(page.locator('.client-document-links a[href^="assets/clients/"]').evaluate_all("es=>es.map(e=>e.getAttribute('href'))"))
            assert expected==actual
            for card in page.locator(".review-card").all():
                docs=card.locator(".client-document-links a").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
                trigger=card.locator("summary");trigger.click();assert viewer.is_visible()
                for i,doc in enumerate(docs):
                    image=viewer.locator("img");image.evaluate("el=>el.decode()")
                    assert image.get_attribute("src")==doc and image.evaluate("el=>el.naturalWidth>0")
                    assert viewer.locator(".client-viewer-original").get_attribute("href")==doc
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{i+1} / {len(docs)}'
                    if i==0:assert viewer.locator(".client-viewer-prev").is_disabled()
                    if i+1<len(docs):viewer.locator(".client-viewer-next").click()
                    else:assert viewer.locator(".client-viewer-next").is_disabled()
                if len(docs)>1:
                    assert viewer.evaluate("el=>el.contains(document.activeElement)")
                    page.keyboard.press("ArrowLeft")
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{len(docs)-1} / {len(docs)}'
                    page.keyboard.press("ArrowRight")
                    assert viewer.locator(".client-viewer-counter").inner_text()==f'{len(docs)} / {len(docs)}'
                if card.get_attribute("id")=="review-client-11":
                    viewer.locator(".client-viewer-zoom").click()
                    assert viewer.locator(".client-viewer-frame").evaluate("el=>el.classList.contains('is-zoomed')&&el.scrollHeight>el.clientHeight")
                    viewer.locator(".client-viewer-zoom").click()
                    viewer.screenshot(path=str(OUT/f"viewer-{width}-{theme}.png"))
                page.keyboard.press("Escape");assert not viewer.is_visible();assert trigger.evaluate("el=>el===document.activeElement")
                assert viewer.locator("img").count()==0 and viewer.locator(".client-viewer-original").get_attribute("href") is None
                if card.get_attribute("id")=="review-client-02":
                    trigger.click();assert viewer.is_visible();viewer.locator("img").evaluate("el=>el.decode()")
                    viewer.locator(".client-viewer-close").click()
                    assert not viewer.is_visible() and viewer.locator("img").count()==0
                    trigger.click();assert viewer.is_visible();page.keyboard.press("Escape")
                    assert not viewer.is_visible() and viewer.locator("img").count()==0
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT/f"reviews-{width}-{theme}.png"),full_page=True)
            print(f"COMPANY_CATALOG_PASS {width} {theme} {len(public)} logos and 42 distinct document views",flush=True);page.close()
        page=browser.new_page(java_script_enabled=False);page.goto(url+"/reviews.html")
        assert page.locator(".client-materials").count()==35
        page.locator(".client-materials summary").first.click()
        assert page.locator(".client-document-links a:visible").count()==1
        page.close();browser.close()
    print(f"COMPANY_CATALOG_QA PASS 6 modes, {len(public)*6} logo decodes, 252 distinct document views, native fallback",flush=True)
finally:server.shutdown()
