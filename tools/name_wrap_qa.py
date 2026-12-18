"""Focused QA for official-name wrapping and the homepage product cards."""
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WIDTH = int(os.environ.get("PHANTOM_QA_WIDTH", "375"))
PAGES = ("phantom-home.html", "company.html", "history.html", "clients.html",
         "requisites.html", "contacts.html", "phantom-catalog.html", "phantom-cross.html",
         "phantom-active.html", "aviation-transport.html", "news.html", "support.html",
         "phantom-asr.html", "phantom-pro-level-5.html", "phantom-pro-level-6.html")

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in ("light", "dark"):
            context = browser.new_context(viewport={"width": WIDTH, "height": 1000},
                                          reduced_motion="reduce", color_scheme=theme)
            context.add_init_script(f"localStorage.setItem('mdis-theme', '{theme}')")
            page = context.new_page()
            for name in PAGES:
                page.goto(base + name, wait_until="domcontentloaded")
                page.locator("link[href*='brand-typography.css']").wait_for(state="attached")
                page.evaluate("document.fonts.ready")
                assert page.evaluate("document.documentElement.dataset.theme") == theme, (name, theme)
                result = page.evaluate("""() => {
                    const units = [...document.querySelectorAll('.phantom-name-unit')]
                        .filter(x => x.getClientRects().length && x.clientWidth > 0);
                    return {bad: units.filter(x => x.scrollWidth > x.clientWidth + 2)
                         .map(x => x.textContent), documentWidth: document.documentElement.scrollWidth,
                         viewport: document.documentElement.clientWidth};
                }""")
                assert not result["bad"], (name, WIDTH, theme, result)
                assert result["documentWidth"] <= result["viewport"] + 2, (name, WIDTH, theme, result)
                if name == "phantom-home.html":
                    cards = page.locator(".product-copy h3.product-name-two-lines")
                    assert cards.count() == 4
                    for card in cards.all():
                        assert card.evaluate("""x => x.getBoundingClientRect().height + 1
                          >= 2 * parseFloat(getComputedStyle(x).lineHeight)"""), card.inner_text()
                    for model in ("Phantom\u00a0PC\u00a02", "«Фантом\u00a0Ультра»"):
                        matching = [x for x in cards.all() if x.text_content() == model]
                        assert len(matching) == 1, model
                        assert matching[0].locator("br").count() == 0
                print(f"PASS {name} {WIDTH} {theme}", flush=True)
            context.close()
        browser.close()
finally:
    server.shutdown()
