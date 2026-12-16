#!/usr/bin/env python3
"""Independent, offline-safe Chromium regression for Phantom cookie choices."""
from __future__ import annotations

import json
import re
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-artifacts" / "cookie-consent"
OUT.mkdir(parents=True, exist_ok=True)
KEY = "mdis-privacy-choice"
TTL = 365 * 24 * 60 * 60 * 1000
VIDEO = [
    "news-ntv-ai-ban-2024.html",
    "news-ntv-ai-free-will-2023.html",
    "news-ntv-digital-freedom.html",
    "news-ntv-infosec-2022.html",
    "news-ntv-internet-future.html",
    "news-ntv-microchips-2024.html",
]
MAP = "contacts.html"
TILE = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#dbe5e8"/></svg>'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def state(page):
    return page.evaluate("(key)=>JSON.parse(localStorage.getItem(key))", KEY)


def consent(page, video, map_):
    value = state(page)
    check(value is not None, "No persisted decision")
    check(set(value) == {"version", "decidedAt", "expiresAt", "video", "map"}, "Unexpected persisted fields")
    check(value["version"] == 1 and value["expiresAt"] - value["decidedAt"] == TTL, "Version/TTL mismatch")
    check(value["video"] is video and value["map"] is map_, f"Wrong consent: {value}")
    check(page.evaluate("()=>[MDISPrivacy.allowed('video'), MDISPrivacy.allowed('map')]") == [video, map_],
          "Effective permissions differ from decision")


def static():
    pages = [p for p in ROOT.glob("*.html") if "assets/footer-next.js" in p.read_text(encoding="utf-8")]
    check(len(pages) >= 100, "Unexpected page inventory")
    for p in pages:
        source = p.read_text(encoding="utf-8")
        check(source.count("assets/cookie-consent.js") == 1, f"{p.name}: shared module absent/duplicated")
        check(not re.search(r'<iframe[^>]+src=["\x27]https?://', source, re.I), f"{p.name}: eager external iframe")
    for filename in VIDEO:
        source = (ROOT / filename).read_text(encoding="utf-8")
        check('data-mdis-video="https://rutube.ru/play/embed/' in source, f"{filename}: missing gated video")
    print(f"COOKIE_STATIC_PASS pages={len(pages)} videos={len(VIDEO)}", flush=True)
    return len(pages)


def browser_context(browser, base, width, theme, blocked=None, motion="reduce"):
    ctx = browser.new_context(viewport={"width":width,"height":900}, color_scheme=theme,
                              reduced_motion=motion, service_workers="block")
    attempted = []
    errors = []

    def intercept(route):
        url = route.request.url
        if url.startswith(base):
            route.continue_()
            return
        attempted.append(url)
        hostname = urlsplit(url).hostname
        if hostname == "rutube.ru":
            route.fulfill(status=200, content_type="text/html", body="<html><title>QA video fixture</title><p>QA video</p></html>")
        elif hostname == "tile.openstreetmap.org":
            route.fulfill(status=200, content_type="image/svg+xml", body=TILE)
        else:
            route.abort()

    ctx.route("**/*", intercept)
    if blocked == "read":
        ctx.add_init_script("Storage.prototype.getItem = function(){throw new Error('QA blocked storage read')}; Storage.prototype.setItem = function(){throw new Error('QA blocked storage write')};")
    elif blocked == "write":
        ctx.add_init_script("const oldSet = Storage.prototype.setItem; Storage.prototype.setItem = function(key,value){if(key==='mdis-privacy-choice')throw new Error('QA blocked consent write'); return oldSet.call(this,key,value)};")
    page = ctx.new_page()
    page.on("pageerror", lambda exc: errors.append({"page": page.url, "message": str(exc), "stack": exc.stack}))
    page.set_default_timeout(10000)
    return ctx, page, attempted, errors


def go(page, base, name):
    response = page.goto(base + name, wait_until="load", timeout=25000)
    check(response and response.ok, f"HTTP failure on {name}")
    expect(page.locator(".mdis-cookie-banner")).to_have_count(1)
    expect(page.locator(".mdis-cookie-footer")).to_have_count(1)
    check(page.locator("#site-footer .footer-legal").evaluate("""el=>{
      const items=[...el.querySelectorAll('a,button.mdis-cookie-footer')];
      const styles=items.map(e=>{const s=getComputedStyle(e);return [s.fontFamily,s.fontSize,s.fontWeight,s.lineHeight,s.color,s.textDecorationLine,s.textUnderlineOffset,s.textDecorationThickness,s.minHeight].join('|')});
      return items.length===3 && new Set(styles).size===1;
    }"""), f"{name}: footer policy links and cookie settings must share typography")


def quiet(page, attempted, mark, name):
    # Flush pending synchronous/asynchronous image/iframe loading and map resize callbacks.
    page.wait_for_timeout(250)
    check(attempted[mark:] == [], f"{name}: attempted external requests {attempted[mark:]}")


def geometry(page, width):
    regions = page.locator(".mdis-cookie-banner,.mdis-cookie-dialog").evaluate_all(
        """els=>els.filter(e=>e.getClientRects().length).map(e=>{let b=e.getBoundingClientRect();return {left:b.left,right:b.right,width:b.width,scroll:e.scrollWidth,client:e.clientWidth}})""")
    for b in regions:
        check(b["left"] >= -1 and b["right"] <= width+1 and b["scroll"] <= b["client"]+2, f"Cookie UI overflow: {b}")


def open_settings(page, selector=".mdis-cookie-footer"):
    page.locator(selector).click()
    expect(page.locator(".mdis-cookie-dialog")).to_be_visible()


def save(page, video, map_):
    dlg = page.locator(".mdis-cookie-dialog")
    dlg.locator("[name=video]").set_checked(video)
    dlg.locator("[name=map]").set_checked(map_)
    dlg.locator("button[type=submit]").click()
    expect(dlg).to_be_hidden()
    consent(page, video, map_)


def revoke(page):
    open_settings(page)
    page.locator(".mdis-cookie-dialog [data-revoke]").click()
    expect(page.locator(".mdis-cookie-dialog")).to_be_hidden()
    consent(page, False, False)


def viewport_case(browser, base, width, theme):
    ctx, page, attempted, errors = browser_context(browser, base, width, theme)
    try:
        # First visit incl. keyboard and settings dialog close without decision.
        go(page, base, "phantom-home.html")
        banner = page.locator(".mdis-cookie-banner")
        expect(banner).to_be_visible()
        check(page.locator("html").get_attribute("data-theme") == theme, "Theme mismatch")
        geometry(page, width)
        check(banner.evaluate("e=>getComputedStyle(e).position") == "fixed", "Consent card is not floating")
        rect = banner.bounding_box()
        check(abs(rect["x"] + rect["width"]/2 - width/2) <= 1 and rect["width"] <= 440 and 0 <= 900 - rect["y"] - rect["height"] <= 32, "Consent card not centered at bottom")
        for selector in ("[data-choice=all]", "[data-choice=necessary]", ".mdis-cookie-gear"):
            button = banner.locator(selector)
            expect(button).to_be_visible()
            check(button.bounding_box()["height"] >= 44, "Touch target smaller than 44px")
        all_button = banner.locator("[data-choice=all]")
        reject_button = banner.locator("[data-choice=necessary]")
        expect(all_button).to_have_text("Принять")
        expect(reject_button).to_have_text("Отклонить")
        gear = banner.locator(".mdis-cookie-gear")
        expect(gear).to_have_text("⚙")
        expect(gear).to_have_attribute("aria-label", "Настройки cookie")
        a, b, g = (button.bounding_box() for button in (all_button, reject_button, gear))
        check(abs(a["width"] - b["width"]) <= 1 and abs(g["width"] - 44) <= 1, "Consent buttons must be equal, settings icon compact")
        check(max(a["y"], b["y"], g["y"]) - min(a["y"], b["y"], g["y"]) <= 1, "All consent controls must share one row")
        check(all_button.evaluate("e=>[getComputedStyle(e).backgroundColor,getComputedStyle(e).color,getComputedStyle(e).fontWeight]") ==
              reject_button.evaluate("e=>[getComputedStyle(e).backgroundColor,getComputedStyle(e).color,getComputedStyle(e).fontWeight]"),
              "Accept and decline must have equal visual weight")
        expect(banner.locator("a[href='cookie-policy.html']")).to_have_count(1)
        expect(banner.locator("a[href='cookie-policy.html']")).to_have_text("Подробнее")
        expect(banner.locator("p").first).not_to_contain_text("Внешние видео и карта")
        gear.focus()
        gear.press("Enter")
        expect(page.locator(".mdis-cookie-dialog")).to_be_visible()
        geometry(page, width)
        expect(page.locator(".mdis-cookie-dialog [name=video]")).not_to_be_checked()
        expect(page.locator(".mdis-cookie-dialog [name=map]")).not_to_be_checked()
        page.screenshot(path=str(OUT / f"settings-{width}-{theme}.png"), animations="disabled")
        page.keyboard.press("Escape")
        expect(page.locator(".mdis-cookie-dialog")).to_be_hidden()
        expect(gear).to_be_focused()
        check(state(page) is None, "Closing settings silently created consent")
        page.screenshot(path=str(OUT / f"banner-{width}-{theme}.png"), animations="disabled")
        quiet(page, attempted, 0, "Home before consent")

        # Direct internal entry before choice, including six real video pages and map.
        for filename in VIDEO + [MAP, "privacy-policy.html", "cookie-policy.html"]:
            go(page, base, filename)
            expect(banner).to_be_visible()
            if filename in VIDEO:
                expect(page.locator("[data-mdis-video]")).to_be_hidden()
                check(page.locator("[data-mdis-video]").get_attribute("src") is None, f"{filename}: src before consent")
            if filename == MAP:
                expect(page.locator("#office-map .office-local-map")).to_be_hidden()
                expect(page.locator(".office-map-tile")).to_have_count(0)
            quiet(page, attempted, 0, filename + " before consent")
        # Reject, then reopen settings; refusal survives navigation.
        banner.locator("[data-choice=necessary]").click()
        expect(banner).to_be_hidden()
        consent(page, False, False)
        go(page, base, VIDEO[0])
        expect(banner).to_be_hidden()
        quiet(page, attempted, 0, "Video after refusal")
        open_settings(page, ".publication-video [data-open-cookie-settings]")
        save(page, True, False)
        mark = len(attempted)
        page.locator("[data-mdis-video]").scroll_into_view_if_needed()
        expect(page.locator("[data-mdis-video]")).to_be_visible()
        # The route fixture records the attempted network request; no live provider call.
        page.frame_locator("[data-mdis-video]").get_by_text("QA video").wait_for()
        check(any(urlsplit(u).hostname == "rutube.ru" for u in attempted), "No consented video request")
        check(not any(urlsplit(u).hostname == "tile.openstreetmap.org" for u in attempted), "Unexpected map request")
        go(page, base, MAP)
        expect(page.locator("#office-map .office-local-map")).to_be_hidden()
        mark = len(attempted)
        quiet(page, attempted, mark, "Map with video-only consent")
        open_settings(page, "#office-map [data-open-cookie-settings]")
        save(page, False, True)
        expect(page.locator("#office-map .office-local-map")).to_be_visible()
        page.wait_for_function("()=>[...document.querySelectorAll('.office-map-tile')].some(i=>i.complete&&i.naturalWidth===256)")
        check(any(urlsplit(u).hostname == "tile.openstreetmap.org" for u in attempted[mark:]), "No consented map request")
        revoke(page)
        expect(page.locator(".office-map-tile")).to_have_count(0)
        expect(page.locator("#office-map .office-local-map")).to_be_hidden()
        mark = len(attempted)
        quiet(page, attempted, mark, "Map after revoke")
        go(page, base, VIDEO[0])
        quiet(page, attempted, mark, "Video after revoke")
        # First visit again: all accepts exactly both actual categories.
        page.evaluate("(key)=>localStorage.removeItem(key)", KEY)
        go(page, base, VIDEO[0])
        expect(banner).to_be_visible()
        banner.locator("[data-choice=all]").click()
        consent(page, True, True)
        page.locator("[data-mdis-video]").scroll_into_view_if_needed()
        page.frame_locator("[data-mdis-video]").get_by_text("QA video").wait_for()
        # Cross-tab withdrawal removes active iframe and forbids new external requests.
        other = ctx.new_page()
        go(other, base, MAP)
        expect(other.locator("#office-map .office-local-map")).to_be_visible()
        other.wait_for_function("()=>[...document.querySelectorAll('.office-map-tile')].some(i=>i.complete&&i.naturalWidth===256)")
        revoke(other)
        expect(page.locator("[data-mdis-video]")).to_be_hidden()
        check(page.locator("[data-mdis-video]").get_attribute("src") is None, "Cross-tab video still has src")
        mark = len(attempted)
        quiet(page, attempted, mark, "After cross-tab revoke")
        other.close()
        check(not errors, f"JS errors: {errors}")
    except Exception:
        page.screenshot(path=str(OUT / f"failure-{width}-{theme}.png"), animations="disabled")
        raise
    finally:
        ctx.close()


def invalid_cases(browser, base):
    for case in ("expired", "version", "future", "malformed", "bad-type"):
        ctx, page, attempted, errors = browser_context(browser, base, 768, "light")
        try:
            go(page, base, MAP)
            page.evaluate("""([key,kind,ttl])=>{
                const now=Date.now(); let v={version:1,decidedAt:now,expiresAt:now+ttl,video:true,map:true};
                if(kind==='expired'){v.decidedAt-=ttl+1;v.expiresAt=v.decidedAt+ttl}
                if(kind==='version')v.version=0;
                if(kind==='future'){v.decidedAt+=60000;v.expiresAt=v.decidedAt+ttl}
                if(kind==='bad-type')v.video='true';
                localStorage.setItem(key,kind==='malformed'?'not JSON':JSON.stringify(v))
            }""", [KEY, case, TTL])
            go(page, base, MAP)
            expect(page.locator(".mdis-cookie-banner")).to_be_visible()
            expect(page.locator("#office-map .office-local-map")).to_be_hidden()
            quiet(page, attempted, 0, case)
            check(not errors, f"{case}: JS errors {errors}")
        finally:
            ctx.close()
        print("COOKIE_INVALID_PASS", case, flush=True)
    for blocked in ("read", "write"):
        ctx, page, attempted, errors = browser_context(browser, base, 768, "light", blocked)
        try:
            # Browser storage exceptions cannot cause a request, even on Accept all.
            go(page, base, VIDEO[0])
            page.locator("[data-choice=all]").click()
            expect(page.locator(".mdis-cookie-banner")).to_be_visible()
            expect(page.locator(".mdis-cookie-banner [role=status]")).to_contain_text("Не удалось сохранить выбор")
            expect(page.locator("[data-mdis-video]")).to_be_hidden()
            quiet(page, attempted, 0, "Storage " + blocked)
            check(not errors, f"Storage {blocked}: JS errors {errors}")
        finally:
            ctx.close()
        print("COOKIE_STORAGE_PASS", blocked, flush=True)


def intro_case(browser, base):
    ctx, page, attempted, errors = browser_context(browser, base, 1440, "light", motion="no-preference")
    try:
        go(page, base, "phantom-home.html")
        page.wait_for_function("()=>!document.documentElement.classList.contains('phantom-intro-pending')", timeout=10000)
        expect(page.locator(".mdis-cookie-banner")).to_be_visible()
        check(page.locator(".mdis-cookie-banner [data-choice=necessary]").is_enabled(), "Consent unusable after intro")
        page.locator(".mdis-cookie-banner [data-choice=necessary]").click()
        consent(page, False, False)
        quiet(page, attempted, 0, "Normal-motion intro")
        check(not errors, f"Intro JS errors {errors}")
    finally:
        ctx.close()
    print("COOKIE_INTRO_PASS", flush=True)


def main():
    report = {"checkout":subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip(), "cases":[]}
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        report["pages"] = static()
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                for width in (375, 768, 1024, 1440):
                    for theme in ("light","dark"):
                        label = f"{width}-{theme}"
                        try:
                            viewport_case(browser, base, width, theme)
                            report["cases"].append({"case":label,"status":"PASS"})
                            print("COOKIE_VIEWPORT_PASS", label, flush=True)
                        except Exception as exc:
                            report["cases"].append({"case":label,"status":"FAIL","error":str(exc)})
                            print("COOKIE_VIEWPORT_FAIL", label, str(exc), flush=True)
                invalid_cases(browser, base)
                intro_case(browser, base)
                report["invalid_storage"] = "PASS"
                check(all(case["status"]=="PASS" for case in report["cases"]), "Viewport scenarios failed")
            finally:
                browser.close()
        report["status"] = "PASS"
        print("COOKIE_BROWSER_QA_PASS", json.dumps(report, ensure_ascii=False), flush=True)
    except Exception as exc:
        report["status"] = "FAIL"
        report["error"] = str(exc)
        print("COOKIE_BROWSER_QA_FAIL", json.dumps(report, ensure_ascii=False), flush=True)
        raise
    finally:
        server.shutdown()
        (OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()

