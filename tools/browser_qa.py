#!/usr/bin/env python3
"""Browser QA of Phantom integration pages; run from the repository checkout."""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from playwright.sync_api import sync_playwright
from verify_legacy_archives import verify as verify_legacy_archives

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "company.html",
    "news.html",
    "clients.html",
    "partners.html",
    "history.html",
    "rewards.html",
    "articles.html",
    "news-article-sales-70.html",
    "news-article-marketing.html",
    "news-article-hotel-business.html",
    "news-article-customer-disputes.html",
    "news-article-corporate-security.html",
    "news-article-crm.html",
    "news-article-ip-telephony.html",
    "news-article-employee-errors.html",
    "news-article-energy.html",
    "news-article-dispatcher.html",
    "news-article-more-customers.html",
    "news-article-remote-workers.html",
    "news-article-staff-management.html",
    "news-article-service-quality.html",
    "news-article-sales-department.html",
    "news-article-sales-efficiency.html",
    "news-article-training.html",
    "reviews.html",
    "phantom-active.html",
    "certificates.html",
    "requisites.html",
    "contacts.html",
    "faq.html",
    "support.html",
    "support-phantom-2.html",
    "support-phantom-4.html",
    "support-phantom-active.html",
    "support-phantom-cross.html",
    "support-phantom-ultra.html",
    "support-stantsiya-zapisi.html",
    "phantom-home.html",
    "phantom-catalog.html",
    "privacy-policy.html",
    "cookie-policy.html",
    "atom-energy.html",
    "stantsiya-zapisi.html",
    "industrial.html",
    "government.html",
    "commercial.html",
    # Audit 05 and the previously uncovered pages from audits 07–12.
    # Phantom Active and the catalog are already listed above.
    "financial.html",
    "auto-dealers.html",
    "phantom-micro.html",
    "phantom-boards.html",
    "ip-telephony.html",
    # Audited pages 13–18: one real Chromium case per width and theme.
    "connection-schemes.html",
    "personal-solutions.html",
    "modernization.html",
    "training.html",
    "telephone-recording.html",
    "dispatcher-recording.html",
    # Audited pages 19–23; support, financial, IP and telephone are already covered.
    "pultex.html",
    "phantom-cross.html",
    "phantom-monitoring.html",
    "phantom-asr.html",
    "selective-recording.html",
    # Final prompt 46: full canonical site, including original CRM and model pages.
    "aviation-transport.html",
    "aviaton.html",
    "electroenergetika.html",
    "index.html",
    "phantom-pc-2.html",
    "phantom-pro-level-5.html",
    "phantom-pro-level-6.html",
    "phantom-ultra.html",
    "migration-progress.html",
]
VIEWPORTS = [(375, 812), (768, 900), (1024, 768), (1440, 900)]
THEMES = ["light", "dark"]
SHOTS = ROOT / "qa-artifacts"
ERRORS: list[str] = []
RESULTS: list[dict] = []


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def require(condition, message: str):
    if not condition:
        raise AssertionError(message)


def assert_theme(page, expected: str):
    actual = page.locator("html").get_attribute("data-theme")
    require(actual == expected, f"Theme mismatch: expected {expected}, got {actual}")
    pressed = page.locator(".site-theme-toggle").get_attribute("aria-pressed")
    require(pressed == str(expected == "dark").lower(),
            f"Theme toggle state mismatch: {pressed}")


def inspect_theme_persistence(page, base: str, initial: str):
    """Exercise real theme-toggle clicks, styling, navigation, and reload."""
    opposite = "dark" if initial == "light" else "light"
    original_paper = page.evaluate(
        "() => getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()")
    page.locator(".site-theme-toggle").click()
    assert_theme(page, opposite)
    require(page.evaluate("() => localStorage.getItem('mdis-theme')") == opposite,
            "Theme choice not saved")
    changed_paper = page.evaluate(
        "() => getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()")
    require(original_paper != changed_paper, "Theme did not change page styling")
    response = page.goto(base + "commercial.html", wait_until="load", timeout=25000)
    require(response is not None and response.status == 200,
            "Theme navigation target unavailable")
    assert_theme(page, opposite)
    require(page.evaluate("() => localStorage.getItem('mdis-theme')") == opposite,
            "Theme lost on navigation")
    page.reload(wait_until="load", timeout=25000)
    assert_theme(page, opposite)
    page.locator(".site-theme-toggle").click()
    assert_theme(page, initial)
    require(page.evaluate("() => localStorage.getItem('mdis-theme')") == initial,
            "Theme not restored after toggling back")
    response = page.goto(base + "company.html", wait_until="load", timeout=25000)
    require(response is not None and response.status == 200,
            "Could not return to company page")
    assert_theme(page, initial)


def inspect_active_underline_hover(page, filename: str, width: int):
    """The current top-level nav underline yields to a different hovered item."""
    if width != 1440 or filename not in {
        "connection-schemes.html", "atom-energy.html", "training.html",
        "company.html", "faq.html", "support.html", "news.html",
    }:
        return
    if filename == "news.html":
        active = page.locator(".site-nav > details.site-menu--current > summary")
        other = page.locator(".site-nav > details.site-menu").nth(1).locator("summary")
    elif filename in {"faq.html", "support.html"}:
        active = page.locator(".site-nav > details.site-menu--current > summary")
        other = page.locator('.site-nav > a[href="contacts.html"]')
    else:
        active = page.locator(".site-nav > details.site-menu--current > summary")
        other = page.locator('.site-nav > a[href="contacts.html"]')
    require(active.count() == 1 and other.count() == 1,
            f"Active/other nav items not resolved on {filename}")

    def underline_opacity():
        return float(active.evaluate(
            "(node) => getComputedStyle(node, '::after').opacity"))

    page.mouse.move(2, 500)
    page.wait_for_timeout(260)
    require(underline_opacity() > 0.95,
            "Current nav underline missing with pointer away")
    active.hover()
    page.wait_for_timeout(260)
    require(underline_opacity() > 0.95,
            "Current nav underline should stay while hovering its own item")
    other.hover()
    page.wait_for_timeout(260)
    require(underline_opacity() < 0.05,
            "Current nav underline remains visible while another nav item is hovered")
    page.mouse.move(2, 500)
    page.wait_for_timeout(260)
    require(underline_opacity() > 0.95,
            "Current nav underline did not return after pointer left navigation")


# Deterministic image response for browser QA only. Do not query OSM servers
# repeatedly in CI or mistake a synthetic screenshot for real map evidence.
OFFICE_TILE_URL = "https://tile.openstreetmap.org/**"
OFFICE_TILE_FIXTURE = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">'
    '<rect width="256" height="256" fill="#e9f0ef"/>'
    '<path d="M0 128H256M128 0V256" stroke="#a8b7b4" stroke-width="2"/>'
    '<text x="128" y="115" font-size="12" text-anchor="middle" fill="#445954">QA TEST TILE</text>'
    '</svg>'
)


def fulfill_office_tile(route):
    route.fulfill(status=200, content_type="image/svg+xml", body=OFFICE_TILE_FIXTURE)


def inspect_office_map(page, width: int):
    """Test approved map behavior, not live third-party routing or tile availability."""
    from urllib.parse import parse_qs

    links = page.locator(".office-actions a")
    require(links.count() == 2, "Both approved route links must exist")

    def assert_guide(mode):
        other = "auto" if mode == "walk" else "walk"
        link = page.locator(f'.office-actions a[data-office-route="{mode}"]')
        require(link.is_visible() and page.locator(f'.office-actions a[data-office-route="{other}"]').is_hidden(),
                "Only the current external route action may be visible")
        destination = urlsplit(link.get_attribute("href"))
        params = parse_qs(destination.query)
        expected = ("~55.763107,37.559358", "pd") if mode == "walk" else ("~55.763243,37.558176", "auto")
        require(destination.scheme == "https" and destination.netloc == "yandex.ru"
                and destination.path == "/maps/" and params.get("rtext") == [expected[0]]
                and params.get("rtt") == [expected[1]], "Yandex route destination or mode changed")
        require(link.get_attribute("target") == "_blank"
                and {"noopener", "noreferrer"}.issubset(set(link.get_attribute("rel").split())),
                "External route link must open safely in a new tab")
        require(page.locator(f'.office-panel-copy [data-office-route="{mode}"]').is_visible()
                and page.locator(f'.office-panel-copy [data-office-route="{other}"]').is_hidden(),
                "Visitor directions must follow route mode")
        image = page.locator(f'.office-entrance-media img[data-office-route="{mode}"]')
        require(image.is_visible() and page.locator(f'.office-entrance-media img[data-office-route="{other}"]').is_hidden()
                and image.evaluate("async e=>{try{await e.decode();return e.naturalWidth>0}catch{return false}}"),
                "Mode-specific entrance visual missing")
        require(page.locator(f'.office-meta [data-office-route="{mode}"]').is_visible()
                and page.locator(f'.office-meta [data-office-route="{other}"]').is_hidden(),
                "Visitor instructions must follow mode")

    assert_guide("walk")
    metro = page.locator('.office-copy-icon-metro')
    require(metro.count() == 1 and metro.get_attribute("src") == "assets/logos/moscow-metro.svg"
            and metro.evaluate("async e=>{try{await e.decode();return e.naturalWidth>0}catch{return false}}"),
            "Approved local metro SVG must load without an external request")

    root = page.locator("#office-map .office-local-map")
    require(root.count() == 1, "Interactive office map missing")
    if not page.evaluate("window.MDISPrivacy.allowed('map')"):
        require(root.is_hidden() and page.locator("#office-map .office-map-tile").count() == 0, "Map loaded before consent")
        page.locator("#office-map [data-open-cookie-settings]").click()
        page.locator(".mdis-cookie-dialog [name=map]").check()
        page.locator(".mdis-cookie-dialog button[type=submit]").click()
        root.wait_for(state="visible")
    require(root.is_visible(), "Consented office map missing")
    require(root.get_attribute("tabindex") == "0", "Map must support keyboard focus")
    require(page.locator("#office-map iframe,#show-office-map").count() == 0,
            "Consented map must be available without iframe or additional map controls")
    require(root.locator('.office-map-attribution a[href="https://www.openstreetmap.org/copyright"]').is_visible(),
            "OpenStreetMap attribution missing")
    page.wait_for_function("""() => {
        const tiles = [...document.querySelectorAll('#office-map .office-map-tile')];
        return tiles.length > 0 && tiles.every(i => i.complete && i.naturalWidth === 256
            && /^https:\/\/tile\.openstreetmap\.org\/\d+\/\d+\/\d+\.png$/.test(i.src));
    }""")
    require(root.locator(".office-map-unavailable").is_hidden(), "Map error despite loaded test tiles")
    route = root.locator(".office-map-route")
    surface = root.locator(".office-map-route-over")
    tunnel = root.locator(".office-map-route-tunnel")
    marker = root.locator(".office-map-marker")
    stairs = root.locator(".office-map-stairs")
    parking = root.locator(".office-map-parking")
    walk = page.locator('#office .office-map-modes button[data-mode="walk"]')
    auto = page.locator('#office .office-map-modes button[data-mode="auto"]')
    barrier = root.locator(".office-map-barrier")

    def point(locator):
        return locator.evaluate("e => [parseFloat(e.style.left), parseFloat(e.style.top)]")

    def camera():
        return root.evaluate("""e => ({
            pin: [e.querySelector('.office-map-marker').style.left,e.querySelector('.office-map-marker').style.top],
            tiles: [...e.querySelectorAll('.office-map-tile')].map(i=>[i.src,i.style.left,i.style.top,i.style.width,i.style.height]).sort((a,b)=>a[0].localeCompare(b[0]))
        })""")

    def near(p, q, tolerance=.15):
        return len(p) == len(q) and all(abs(x-y) <= tolerance for x,y in zip(p,q))

    def last_point(locator):
        return locator.evaluate("e => {const p=e.getPointAtLength(e.getTotalLength());return [p.x,p.y]}")

    def route_length():
        return surface.evaluate("e => e.getTotalLength()")

    def assert_walk():
        require(root.get_attribute("data-mode") == "walk"
                and walk.get_attribute("aria-pressed") == "true"
                and auto.get_attribute("aria-pressed") == "false", "Walking mode state incorrect")
        require(route.is_visible() and route_length() > 0
                and tunnel.evaluate("e => e.getTotalLength()") > 0,
                "Walking surface/tunnel route not drawn")
        require(near(last_point(surface), point(marker)), "Walking route does not end at office entrance")
        require(stairs.count() == 2 and all(s.is_visible() for s in stairs.all())
                and parking.is_hidden() and barrier.is_hidden(), "Walking waypoints incorrect")
        assert_guide("walk")
        require(surface.evaluate("e=>getComputedStyle(e).stroke") == "rgb(23, 100, 183)",
                "Walking route color incorrect")

    assert_walk()
    require(marker.is_visible() and root.locator(".office-map-start").is_visible(),
            "Office pin or route start missing")
    initial_camera = camera()
    walk_path = surface.get_attribute("d")
    # Close any mobile navigation popup before using map controls.
    mobile_menu = page.locator(".site-mobile-menu")
    if mobile_menu.get_attribute("open") is not None:
        mobile_menu.locator(":scope > summary").click()
    root.scroll_into_view_if_needed()
    require(walk.locator('img[src="assets/icons/office-pedestrian.svg"]').count() == 1
            and auto.locator('img[src="assets/icons/office-car.svg"]').count() == 1,
            "Approved map mode icons missing")
    boxes = [control.bounding_box() for control in (walk, auto, page.locator(".office-actions a:visible"))]
    size = 69 if width <= 600 else 78 if width <= 900 else 70
    require(all(box and abs(box["height"]-size)<1 and box["width"] >= 44 for box in boxes)
            and max(box["width"] for box in boxes)-min(box["width"] for box in boxes)<1
            and max(box["y"] for box in boxes)-min(box["y"] for box in boxes)<1,
            "Three approved route controls must share one equal-width, equal-height row")

    auto.click()
    require(root.get_attribute("data-mode") == "auto"
            and auto.get_attribute("aria-pressed") == "true"
            and walk.get_attribute("aria-pressed") == "false", "Driving mode state incorrect")
    require(surface.get_attribute("d") != walk_path and route_length() > 0
            and not tunnel.get_attribute("d"), "Driving route did not replace walking route")
    assert_guide("auto")
    require(parking.is_visible() and barrier.is_visible() and all(s.is_hidden() for s in stairs.all()),
            "Driving waypoints incorrect")
    require(near(last_point(surface), point(barrier)), "Driving route must end at the approved barrier")
    require(root.evaluate("""e=>{const b=e.querySelector('.office-map-route-over').getBBox();
            return b.x>=-1 && b.y>=-1 && b.x+b.width<=e.clientWidth+1 && b.y+b.height<=e.clientHeight+1}"""),
            "Driving route must refit inside map viewport")
    # Parking remains at the independently approved geographic midpoint, not
    # halfway between the new barrier and entrance (PR #344).
    from math import log, tan, pi
    def mercator_y(lat):
        return log(tan(pi / 4 + lat * pi / 360))
    gate, pin = point(barrier), point(marker)
    parking_lat = (55.76338 + 55.763107) / 2
    parking_lon = (37.55828 + 37.559358) / 2
    expected = [pin[0] + (gate[0]-pin[0])*(parking_lon-37.559358)/(37.558176-37.559358),
                pin[1] + (gate[1]-pin[1])*(mercator_y(parking_lat)-mercator_y(55.763107))/(mercator_y(55.763243)-mercator_y(55.763107))]
    require(near(point(parking), expected, .3), "Parking waypoint geographic anchor changed")
    require(surface.evaluate("e=>getComputedStyle(e).stroke") == "rgb(227, 15, 45)",
            "Driving route color incorrect")
    walk.focus()
    walk.press("Enter")
    assert_walk()
    require(camera() == initial_camera and surface.get_attribute("d") == walk_path,
            "Returning to walking mode changed map camera or route")

    # Real keyboard and wheel events. The QA context requests reduced motion,
    # so zoom geometry settles immediately without timing-dependent interpolation.
    root.focus()
    before = route_length()
    root.press("+")
    require(route_length() > before, "Keyboard zoom-in did not increase route geometry")
    before_pin = point(marker)
    root.press("ArrowRight")
    require(near(point(marker), [before_pin[0]-80,before_pin[1]]),
            "Keyboard pan did not move route and entrance together")
    assert_walk()
    root.press("Home")
    require(camera() == initial_camera and surface.get_attribute("d") == walk_path,
            "Home did not restore the original fitted camera")
    bounds = root.bounding_box()
    require(bounds and bounds["width"] > 0 and bounds["height"] > 0, "Map has no layout")
    page.mouse.move(bounds["x"]+bounds["width"]*.65, bounds["y"]+bounds["height"]*.55)
    before = route_length()
    page.mouse.wheel(0,-120)
    page.wait_for_function("old=>document.querySelector('#office-map .office-map-route-over').getTotalLength()>old+.1", arg=before)
    assert_walk()
    root.focus()
    root.press("Home")
    require(camera() == initial_camera and surface.get_attribute("d") == walk_path,
            "Map did not recover its fitted position after wheel zoom")
    # One independent offline-error scenario, not an actual network failure.
    if width == 375 and page.locator("html").get_attribute("data-theme") == "light":
        offline = page.context.new_page()
        try:
            offline.route(OFFICE_TILE_URL, lambda r: r.abort())
            offline.goto(page.url, wait_until="domcontentloaded", timeout=25000)
            fallback = offline.locator("#office-map .office-map-unavailable")
            fallback.wait_for(state="visible", timeout=10000)
            target = urlsplit(fallback.locator("a").get_attribute("href"))
            query = parse_qs(target.query)
            require(target.scheme == "https" and target.netloc == "yandex.ru"
                    and target.path == "/maps/"
                    and query.get("pt") == ["37.559358,55.763107"],
                    "Offline fallback does not point to the approved office entrance")
            print("PASS contacts map synthetic offline fallback", flush=True)
        finally:
            offline.close()
    print(f"PASS contacts map synthetic tiles / mode / keyboard / wheel {width}", flush=True)


def inspect_nav(page, filename: str, width: int):
    """Exercise real shared header disclosures and their local routes."""
    require(page.locator(".site-header").count() == 1, "Shared header missing")
    require(page.locator('.support-motion-toggle, .support-art-toggle, button[aria-label*="анимации фона"], button[title*="анимацию фона"]').count() == 0, "Background animation controls are forbidden")
    require(page.locator('a[href="solutions.html"], a[href^="solutions.html#"]').count() == 0, "Retired solutions hub link")
    if filename in {"company.html","history.html","clients.html","reviews.html","partners.html","rewards.html","certificates.html","requisites.html"}:
        art = page.locator('main > .support-art-hero[data-art="certificates"] > .support-art-motion')
        require(art.count() == 1 and art.evaluate("el=>getComputedStyle(el).backgroundImage.includes('support-certificates-hero.webp')"), "Corporate background must use certificate artwork")
        require(art.locator(".support-art-node").count() == 115, "Corporate background must share all certificate nodes")
        streaks = art.locator("svg .support-art-streak")
        require(streaks.count() == 8, "All corporate pages must share eight moving raster-aligned tracks")
        page.wait_for_function("() => document.querySelector('.support-art-tracks')?.getAttribute('data-track-alignment') !== 'pending'")
        require(art.locator(".support-art-tracks").get_attribute("data-track-alignment") == "raster", "Corporate streaks must use pixel-traced original artwork on the HTTP preview")
        require(streaks.evaluate_all("es=>es.every(e=>e.getAttribute('d').split('L').length>30)"), "Corporate tracks must be densely sampled, not shortcut curves")
        locked = art.locator("svg .support-art-streak[data-track-locked]")
        require(locked.count() == 3, "Upper red and both phases of the continuous right track must be locked")
        require(locked.evaluate_all("es=>es.every(e=>e.getAttribute('data-track-refinement')==='bounded-raster')"), "Locked tracks must use bounded centerline correction without branch search")
        require(locked.evaluate_all("""es=>es.every(e=>{
          const p=e.getAttribute('d').match(/(?:M|L)[0-9.]+ [0-9.]+/g).map(s=>s.slice(1).split(' ').map(Number));
          return p.length>100&&p.every((q,i)=>i===0||(q[0]>p[i-1][0]&&Math.hypot(q[0]-p[i-1][0],q[1]-p[i-1][1])<2.53));
        })"""), "Locked streak paths must be monotone and continuous, without branch jumps")
        require(art.locator('[data-track-id="right-continuous-a"]').get_attribute("d") == art.locator('[data-track-id="right-continuous-b"]').get_attribute("d"), "Right red-white-red line must not have a gap between phases")
        require(locked.evaluate_all("es=>es.every(e=>getComputedStyle(e).getPropertyValue('--streak-start').trim()==='25'&&getComputedStyle(e).getPropertyValue('--streak-end').trim()==='-1000')"), "Locked tracks must traverse the whole line without mid-route wrap")
        require(streaks.evaluate_all("es=>es.every(e=>e.getTotalLength()>0&&e.getAttribute('pathLength')==='1000')"), "Corporate streak geometry must be valid")
        require(streaks.evaluate_all("es=>es.every(e=>matchMedia('(prefers-reduced-motion: reduce)').matches?getComputedStyle(e).animationName==='none':getComputedStyle(e).animationName==='support-art-streak')"), "Track animation must honor reduced motion")
    if filename != "migration-progress.html":
        require(page.locator(".footer").count() >= 1, "Footer missing")
    require(page.locator('.site-call-link').count() == 0,
            "One-tap phone control must not appear in the site header")
    if filename != "migration-progress.html":
        require(page.locator('.footer-directions-link[href="contacts.html"]').count() == 1,
                "Footer office address lacks direct Contacts route")
        require(page.locator('.footer-logos a[href="company.html"]').count() == 1,
                "MDIS footer logo must link to local company page")
    dev = page.locator('.site-dev-progress[href="migration-progress.html"]')
    require(dev.count() == 1, "Preview-only DEV progress button missing")
    require(dev.is_visible(), "DEV progress button must be visible in shared header")
    require(page.locator('.site-dev-mobile-link[href="migration-progress.html"]').count() == 1,
            "DEV progress route missing from mobile menu")
    if width > 1080:
        require(page.locator('.site-nav > a[href="contacts.html"]').count() == 1,
                "Contacts must be a visible top-level desktop menu link")
        require(page.locator('.site-nav > a[href="contacts.html"]').is_visible(),
                "Desktop Contacts link is hidden")
        groups = page.locator(".site-nav details.site-menu")
        labels = [group.locator("summary").inner_text().strip() for group in groups.all()]
        require(labels == ["Решения", "Продукты", "Документация", "Поддержка", "Компания", "Публикации"],
                f"Desktop menu labels: {labels}")
        for label, expected in [
            ("Решения", "atom-energy.html"),
            ("Продукты", "phantom-catalog.html"),
            ("Компания", "certificates.html"),
            ("Публикации", "news.html"),
            ("Документация", "support-phantom-cross.html"),
            ("Поддержка", "support.html"),
        ]:
            idx = labels.index(label)
            group = groups.nth(idx)
            group.locator("summary").click()
            require(group.get_attribute("open") is not None, f"{label} did not open")
            item = group.locator(f'a[href="{expected}"]')
            require(item.count() == 1 and item.is_visible(), f"{label} missing local route {expected}")
            if label in {"Решения", "Продукты"}:
                actual = group.locator(".site-menu-group-links a").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                expected_routes = (["atom-energy.html", "electroenergetika.html", "industrial.html", "commercial.html",
                                    "aviation-transport.html", "government.html", "financial.html", "auto-dealers.html",
                                    "telephone-recording.html", "dispatcher-recording.html", "ip-telephony.html",
                                    "selective-recording.html", "index.html", "personal-solutions.html"] if label == "Решения" else
                                   ["phantom-pro-level-6.html", "phantom-pro-level-5.html", "phantom-pc-2.html", "phantom-micro.html", "phantom-ultra.html", "phantom-boards.html", "phantom-cross.html",
                                    "phantom-active.html", "phantom-monitoring.html", "phantom-asr.html", "https://granulex.ru/", "stantsiya-zapisi.html", "aviaton.html", "pultex.html"])
                require(actual == expected_routes, f"{label} routes: {actual}")
            if label == "Решения":
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Solutions must have no intermediary hub")
            if label == "Документация":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["support-phantom-cross.html", "support-phantom-active.html", "support-phantom-4.html", "support-phantom-2.html", "support-phantom-ultra.html", "support-stantsiya-zapisi.html", "connection-schemes.html"], f"Documentation routes: {actual}")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Documentation must have no intermediary hub")
            if label == "Поддержка":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["faq.html", "support.html", "modernization.html", "training.html"], f"Support routes: {actual}")
                require([card.inner_text().replace("↗", "").strip() for card in group.locator(".site-menu-card").all()] == ["Вопросы и ответы", "Техническая поддержка", "Комплексная модернизация", "Обучение"],
                        "Support item labels mismatch")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Support must not have a separate hub footer")
            if label == "Публикации":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["news.html", "articles.html"], f"Publication routes: {actual}")
            if label == "Компания":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["company.html", "history.html", "certificates.html", "requisites.html", "clients.html", "reviews.html", "partners.html", "rewards.html"], f"Company routes: {actual}")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Company must have no separate menu footer")
                rects = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el=>{const r=el.getBoundingClientRect();return {x:r.x,y:r.y};})")
                require(all(abs(rects[i]["x"]-rects[0]["x"])<2 for i in range(4)) and all(abs(rects[i]["x"]-rects[4]["x"])<2 for i in range(4,8)) and rects[4]["x"]>rects[0]["x"] and all(rects[i]["y"]<rects[i+1]["y"] for i in (0,1,2,4,5,6)), "Company desktop must have two columns of four, filled top to bottom")
            box = group.locator(".site-menu-panel").bounding_box()
            if box:
                require(box["x"] >= -3 and box["x"] + box["width"] <= width + 3,
                        f"{label} panel outside viewport: {box}")
            group.locator("summary").click()
    else:
        mobile = page.locator(".site-mobile-menu")
        mobile.locator(":scope > summary").click()
        require(mobile.get_attribute("open") is not None, "Mobile menu did not open")
        require(mobile.locator('nav.site-mobile-popover > a[href="contacts.html"]').count() == 1,
                "Mobile Contacts direct link missing")
        require(mobile.locator('nav.site-mobile-popover > a[href="contacts.html"]').is_visible(),
                "Mobile Contacts direct link is hidden")
        groups = mobile.locator("details.site-mobile-group")
        labels = [group.locator("summary").inner_text().strip() for group in groups.all()]
        require(labels == ["Решения", "Продукты", "Документация", "Поддержка", "Компания", "Публикации"],
                f"Mobile menu labels: {labels}")
        for label, route in [
            ("Решения", "atom-energy.html"),
            ("Продукты", "phantom-catalog.html"),
            ("Компания", "certificates.html"),
            ("Публикации", "news.html"),
            ("Документация", "support-phantom-cross.html"),
            ("Поддержка", "support.html"),
        ]:
            group = groups.nth(labels.index(label))
            group.locator("summary").click()
            require(group.get_attribute("open") is not None, f"Mobile {label} did not open")
            require(group.locator(f'a[href="{route}"]').count() >= 1,
                    f"Mobile {label} missing {route}")
            if label in {"Решения", "Продукты"}:
                actual = group.locator(".site-menu-group-links a").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                expected_routes = (["atom-energy.html", "electroenergetika.html", "industrial.html", "commercial.html",
                                    "aviation-transport.html", "government.html", "financial.html", "auto-dealers.html",
                                    "telephone-recording.html", "dispatcher-recording.html", "ip-telephony.html",
                                    "selective-recording.html", "index.html", "personal-solutions.html"] if label == "Решения" else
                                   ["phantom-pro-level-6.html", "phantom-pro-level-5.html", "phantom-pc-2.html", "phantom-micro.html", "phantom-ultra.html", "phantom-boards.html", "phantom-cross.html",
                                    "phantom-active.html", "phantom-monitoring.html", "phantom-asr.html", "https://granulex.ru/", "stantsiya-zapisi.html", "aviaton.html", "pultex.html"])
                require(actual == expected_routes, f"{label} routes: {actual}")
            if label == "Решения":
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Solutions must have no intermediary hub")
            if label == "Документация":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["support-phantom-cross.html", "support-phantom-active.html", "support-phantom-4.html", "support-phantom-2.html", "support-phantom-ultra.html", "support-stantsiya-zapisi.html", "connection-schemes.html"], f"Documentation routes: {actual}")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Documentation must have no intermediary hub")
            if label == "Поддержка":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["faq.html", "support.html", "modernization.html", "training.html"], f"Support routes: {actual}")
                require([card.inner_text().replace("↗", "").strip() for card in group.locator(".site-menu-card").all()] == ["Вопросы и ответы", "Техническая поддержка", "Комплексная модернизация", "Обучение"],
                        "Support item labels mismatch")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Support must not have a separate hub footer")
            if label == "Публикации":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["news.html", "articles.html"], f"Publication routes: {actual}")
            if label == "Компания":
                actual = group.locator(".site-menu-card").evaluate_all("(els) => els.map(el => el.getAttribute('href'))")
                require(actual == ["company.html", "history.html", "certificates.html", "requisites.html", "clients.html", "reviews.html", "partners.html", "rewards.html"], f"Company routes: {actual}")
                require(group.locator(".site-menu-all, .site-mobile-all").count() == 0, "Company must have no separate menu footer")
            group.locator("summary").click()
        # Header checks must not leave the mobile popover covering page controls.
        mobile.locator(":scope > summary").click()
        require(mobile.get_attribute("open") is None, "Mobile menu must close after header checks")
    solution_cycle = ["atom-energy.html","electroenergetika.html","industrial.html","commercial.html","aviation-transport.html","government.html","financial.html","auto-dealers.html","telephone-recording.html","dispatcher-recording.html","ip-telephony.html","selective-recording.html","index.html","personal-solutions.html"]
    if filename in solution_cycle or filename == "phantom-home.html":
        switcher = page.locator("nav.solutions-switcher .solutions-switcher-label")
        require(switcher.count() == 1 and switcher.get_attribute("data-open-site-menu") == "Решения", "Solutions strip must open menu")
        if filename in solution_cycle:
            pos = solution_cycle.index(filename)
            require(page.locator(".solutions-switcher-neighbor--previous").get_attribute("href") == solution_cycle[(pos-1)%len(solution_cycle)], "Solutions predecessor mismatch")
            require(page.locator(".solutions-switcher-neighbor--next").get_attribute("href") == solution_cycle[(pos+1)%len(solution_cycle)], "Solutions successor mismatch")
        before = page.url
        switcher.click()
        menu = page.locator(".site-nav .site-menu").first if width > 1080 else page.locator(".site-mobile-group").first
        require(menu.get_attribute("open") is not None and menu.locator('a[href="personal-solutions.html"]').is_visible() and page.url == before, "Solutions strip must actually open the existing menu")
        page.keyboard.press("Escape")
        require(menu.get_attribute("open") is None, "Escape must close Solutions menu")
        require(menu.locator("summary").evaluate("el=>document.activeElement===el"), "Escape must restore keyboard focus")
        # This interaction deliberately leaves keyboard focus on the summary.
        # Isolate subsequent pointer-only underline checks from :focus-visible.
        page.evaluate("document.activeElement?.blur()")
        if width <= 1080:
            page.locator(".site-mobile-menu").evaluate("el=>el.removeAttribute('open')")
    product_cycle = ["phantom-pro-level-6.html","phantom-pro-level-5.html","phantom-pc-2.html","phantom-micro.html","phantom-ultra.html","phantom-boards.html","phantom-cross.html","phantom-active.html","phantom-monitoring.html","phantom-asr.html","stantsiya-zapisi.html","aviaton.html","pultex.html"]
    if filename in product_cycle:
        pos = product_cycle.index(filename)
        prev_product, next_product = product_cycle[(pos-1)%len(product_cycle)], product_cycle[(pos+1)%len(product_cycle)]
        require(page.locator(".product-switcher").count() == 0, "Legacy product strip must not return")
        require(page.locator(f'.solutions-switcher-neighbor--previous[href="{prev_product}"]').count() == 1, "Previous product mismatch")
        require(page.locator(f'.solutions-switcher-neighbor--next[href="{next_product}"]').count() == 1, "Next product mismatch")
        require(page.locator('.solutions-switcher-label[href="phantom-catalog.html"]').count() == 1, "Product catalogue hub missing")
    if filename == "pultex.html":
        require(page.locator('a[href^="https://pultex.pro/wp-content/uploads/"]').count() == 4,
                "PultEx must link four specific manufacturer documents")
        require(page.locator('[role="row"]').count() >= 8,
                "PultEx comparison rows need accessible semantics")
    if filename == "phantom-cross.html":
        require(page.locator('a[href="phantom-monitoring.html"]').filter(
            has_text="Возможности модуля мониторинга").count() == 1,
                "Cross monitoring link must describe the technical page, not a news item")
        for href in ["phantom-asr.html", "support-phantom-cross.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Cross related page missing: {href}")
    if filename == "phantom-monitoring.html":
        require(page.locator("#snmp").count() == 1,
                "Monitoring SNMP architecture anchor missing")
        require(page.locator('a[href="support-phantom-cross.html"]').count() >= 1,
                "Monitoring has no local documentation link")
    if filename == "phantom-asr.html":
        require(page.locator(".hero .visual .visual-node").count() == 3
                and page.locator("#workflow ol.process").count() == 0
                and "АТС" in page.locator("#workflow").inner_text()
                and "IP-инфраструктуру" in page.locator("#workflow").inner_text(),
                "ASR must retain its one hero diagram and upstream source details without a duplicate diagram")
    if filename == "selective-recording.html":
        for href in ["phantom-active.html", "ip-telephony.html",
                     "telephone-recording.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Selective recording missing local route: {href}")
    if filename == "financial.html":
        for href in ["index.html", "news.html#news-minprom",
                     "phantom-pro-level-5.html", "phantom-pro-level-6.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Financial page missing local route {href}")
        require(page.locator(".demo").count() == 0,
                "Financial page still shows a draft notice")
    if filename == "auto-dealers.html":
        for href in ["clients.html#client-28", "phantom-asr.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Autodealers page missing local route {href}")
        require(page.locator(".demo").count() == 0,
                "Autodealers still shows a draft notice")
    if filename == "phantom-micro.html":
        require(page.locator('img.micro-product-image[src="assets/products/phantom-micro-catalog-cutout-20261215.svg"]').count() == 1,
                "MICRO corrected catalogue cutout missing")
        require(page.locator('a[href="phantom-catalog.html"]').count() >= 1,
                "MICRO missing catalog backlink")
        require(page.locator(".micro-spec").count() == 1,
                "MICRO technical specifications missing")
    if filename == "phantom-boards.html":
        for asset in ["phantom-ph-200.jpg", "phantom-ph-500.png", "phantom-ph-600.jpg"]:
            require(page.locator(f'img[src="assets/products/{asset}"]').count() == 1,
                    f"Individual Phantom board image missing: {asset}")
        for href in ["support-phantom-2.html", "support-phantom-4.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Boards missing documentation route {href}")
    if filename == "phantom-active.html":
        for href in ["support-phantom-active.html#manuals",
                     "support-phantom-active.html#integrations",
                     "support-phantom-active.html#brochures", "training.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Phantom Active missing local route {href}")
    if filename == "ip-telephony.html":
        for href in ["phantom-active.html", "phantom-monitoring.html",
                     "connection-schemes.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"IP telephony missing local route {href}")
        require(page.locator('a[href^="https://mdis.ru/"]').count() == 0,
                "IP telephony links to old MDIS site")
    for strip in page.locator("main nav.solutions-switcher, main .product-switcher").all():
        if strip.is_visible():
            require(strip.evaluate("""el => {
                const labels = [...el.querySelectorAll('.solutions-switcher-neighbor')];
                const center = el.querySelector('.solutions-switcher-label');
                const s = getComputedStyle(el);
                return el.matches('nav.solutions-switcher') && s.position === 'sticky' && labels.length === 2 && center && labels.every(x => getComputedStyle(x).fontSize === '12px') && getComputedStyle(center).fontSize === '13px' && el.scrollWidth <= el.clientWidth + 2;
            }"""), f"Shared sticky navigation standard failed on {filename}")
            require(strip.evaluate("""el => {
                const center = el.querySelector('.solutions-switcher-label');
                const row = el.querySelector('.solutions-switcher-layout');
                if (!center || !row) return false;
                const b=center.getBoundingClientRect(), r=row.getBoundingClientRect();
                return Math.abs((b.left+b.right)/2-(r.left+r.right)/2) <= 3 &&
                    [...el.querySelectorAll('.solutions-switcher-control')].every(x=>getComputedStyle(x).borderRadius==='0px'&&getComputedStyle(x).boxShadow==='none');
            }"""), f"Sticky navigation alignment failed on {filename}")
    if filename == "phantom-catalog.html":
        require(page.locator("#boards a.board-photo").evaluate_all("els=>els.length===3&&els.every(e=>getComputedStyle(e).overflow==='hidden'&&getComputedStyle(e).perspective==='650px')"), "Board flip must be clipped inside photo tiles")
        require(page.locator(".product-card .product-image img").count() == 5,
                "Catalog must show five individual model images")
        for href in ["phantom-micro.html", "phantom-pc-2.html",
                     "phantom-pro-level-5.html", "phantom-pro-level-6.html",
                     "phantom-ultra.html"]:
            require(page.locator(f'.product-image[href="{href}"]').count() == 1,
                    f"Catalog model card missing route {href}")
        require(page.locator("#comparison table tbody tr").count() == 5, "Catalog comparison must preserve five original models")
        require(page.locator("#boards .small-card").count() == 3, "Catalog must list three board families")
        require(page.locator("#comparison tbody th a").evaluate_all("(els) => els.map(el => el.getAttribute('href'))") == ["phantom-pro-level-6.html", "phantom-pro-level-5.html", "phantom-pc-2.html", "phantom-micro.html", "phantom-ultra.html"], "Catalog comparison links/order differ from cards")
        for family in ("200", "500", "600"):
            card = page.locator(f'#boards .small-card:has(a.board-photo[href="phantom-boards.html#ph{family}"])')
            require(card.count() == 1 and card.locator(f'a[href="phantom-boards.html#ph{family}"]').count() == 2, "Board photo and detail must target the same family")
        require(page.locator("#boards .details").count() == 0, "Detached PCI/PCIe note must not return")
        require(page.locator(".phantom-landscape[data-landscape=products] .product-route-signal animateMotion").count() == 8, "Catalog signals must use paced SVG motion")
        require(page.locator(".phantom-landscape[data-landscape=products] .product-route-signal animateMotion").evaluate_all("""els=>els.every(e=>e.getAttribute('calcMode')==='paced' && parseFloat(e.getAttribute('dur'))>=18.2 && e.getAttribute('path')===e.parentElement.previousElementSibling.getAttribute('d'))"""), "Catalog signal trajectory or speed changed")
        if width > 760:
            for photo in page.locator("main.catalog a.product-image, main.catalog a.board-photo").all():
                photo.hover()
                require(photo.evaluate("""el=>{const s=getComputedStyle(el),expected=document.documentElement.dataset.theme==='dark'?'rgb(128, 190, 255)':'rgb(53, 124, 196)';return s.borderTopColor===expected}"""), "Catalog image hover frame must match corporate blue")
        require(page.locator("#platform .small-card h3").first.inner_text().replace("\u00a0", " ") == "Phantom Cross 5.5", "Catalog Cross version mismatch")
        require(page.locator("#platform .small-card").count() == 4, "Catalog must list four Phantom software products")
        require(page.locator("#dispatcher-recording .small-card").count() == 4, "Catalog must list four specialized products including Granulex")
        require(page.locator('#dispatcher-recording a[href="https://granulex.ru/"]').count() == 1, "Granulex official route missing")
        require(page.locator("#boards .board-photo img").count() == 3, "Catalog board photos missing")
        require(page.locator(".phantom-landscape[data-landscape=products] .terrain-wire").count() == 1 and page.locator(".software-circuit .card-track").count() >= 3 and page.locator(".complex-circuit .card-track").count() >= 3, "Catalog decorative circuit layers missing")
        require(page.locator("main > .hero + .catalog-sticky-nav").count() == 1 and page.locator(".catalog-sticky-nav").evaluate("el => getComputedStyle(el).position") == "sticky", "Catalog sticky navigation missing")
        require(page.locator(".catalog-sticky-nav .solutions-switcher-layout > .solutions-switcher-toolbar > .solutions-switcher-control").count() == 2, "Catalog must use the shared strip layout and two arrow controls")
        require(page.locator(".catalog-sticky-nav .solutions-switcher-label").get_attribute("data-open-site-menu") == "Продукты", "Catalog strip must open the products menu")
        require(page.locator(".catalog-sticky-nav .solutions-switcher-neighbor").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)") == 12, "Catalog strip typography must match the shared navigation")
        require(page.locator(".catalog-sticky-nav .solutions-switcher-neighbor--previous").get_attribute("href") == "pultex.html" and page.locator(".catalog-sticky-nav .solutions-switcher-neighbor--next").get_attribute("href") == "phantom-micro.html", "Catalog sticky navigation routes changed")
        require(page.locator("#comparison .details").count() == 0, "Catalog redundant comparison commentary returned")
        expected_catalog = ["", "telephone-recording", "comparison", "boards", "platform", "dispatcher-recording", "site-consultation"]
        require(page.locator("main > section:not([hidden])").evaluate_all("(els) => els.map(el => el.id)") == expected_catalog, "Catalog should contain only product groups and consultation")
        require(page.locator(".catalog-jump a").count() == 5, "Catalog section links missing")
        for href in ["phantom-cross.html", "phantom-active.html", "phantom-monitoring.html", "phantom-asr.html", "stantsiya-zapisi.html", "aviaton.html", "pultex.html"]:
            require(page.locator(f'main .small-card a[href="{href}"]').count() == 1, f"Catalog route missing: {href}")
    if filename == "support-phantom-cross.html":
        require(page.locator("main .doc-card a.doc-open").count() == 3, "Cross manual count changed")
        require(page.locator("main .doc-card .doc-date, main .doc-card .doc-version").count() == 0, "Redundant manual metadata returned")
        require("28.07.2026" in (page.locator("#user").get_attribute("data-search-details") or ""), "Verified edition search alias missing")
        require(page.locator("#guide").count() == 1 and page.locator("#guide a").count() == 0, "Cross redundant jump buttons returned")
        require(page.locator("#request").count() == 1 and page.locator("#request a, #request h2").count() == 0, "Cross legacy request anchor or unified layout changed")
        require(page.locator('.support-hero-actions a[href="support.html#contact"]').count() == 1, "Cross support request route missing")
    if filename == "connection-schemes.html":
        expected = ["ip-principle", "tricom", "minicom", "protocols"]
        for anchor in expected:
            require(page.locator(f"#{anchor}").count() == 1,
                    f"Missing original connection scheme section: {anchor}")
        for img in ["ip-principle.webp", "tricom-gip.webp",
                    "minicom-dx500.webp", "protocols-sip-h323.webp"]:
            src = f"assets/schemes/{img}"
            if img == "protocols-sip-h323.webp":
                src += "?v=20261116-lan123"
            if img == "tricom-gip.webp":
                src += "?v=20261207-gsm"
            require(page.locator(f'img[src="{src}"]').count() == 1,
                    f"Connection scheme image missing: {img}")
            require(page.locator(f'a.scheme-fullsize[href="{src}"]').count() == 1,
                    f"Full-size connection scheme URL is stale: {img}")
            require(page.locator(f'a.scheme-image-link[href="{src}"][tabindex="-1"]').count() == 1,
                    f"Image pointer link must match compact keyboard link: {img}")
            require(page.locator(f'img[src="{src}"]').evaluate("e=>Math.abs(e.getBoundingClientRect().height/e.getBoundingClientRect().width-1086/1448)<.01"),
                    f"Connection scheme space must be reserved before lazy load: {img}")
        require(page.locator("a[href^='https://mdis.ru/']").count() == 0,
                "Connection schemes link to legacy site")
        require(page.locator(".scheme-list > li").count() == 4, "Expected four ordered scheme cards")
        require(page.locator(".scheme-number").all_text_contents() == ["01", "02", "03", "04"], "Scheme numbering is not separately styled")
        require(page.locator("#project-checklist").inner_text().strip() == "", "Unnecessary project checklist is still present")
        require(page.locator("main > section.site-consultation").count() == 1, "Shared consultation missing")
        require(" ".join(page.locator("#site-consultation-heading").inner_text().split()) == "Подберём конфигурацию под вашу задачу", "Wrong consultation heading")
        require(page.locator("#site-consultation-form").count() == 1, "Shared consultation form missing")
        require(page.get_by_text("Нужна схема для вашей АТС?", exact=True).count() == 0, "Old request still present")
        for anchor in expected:
            card = page.locator(f"#{anchor} .scheme-card")
            card.locator(".scheme-fullsize").scroll_into_view_if_needed()
            preview = card.locator(".scheme-image")
            preview.evaluate("e=>e.decode()")
            rect = preview.bounding_box()
            require(rect["height"] <= page.evaluate("innerHeight") - 100, f"Preview taller than useful viewport: {anchor}")
            copy = card.locator(".scheme-text").bounding_box()
            figure = card.locator(".diagram").bounding_box()
            trigger = card.locator(".scheme-fullsize")
            action = trigger.bounding_box()
            require(card.locator(".scheme-copy .scheme-action .scheme-fullsize").count() == 1, f"Expand action must belong to text column: {anchor}")
            require(card.locator(".diagram").evaluate("e=>{const s=getComputedStyle(e);return parseFloat(s.borderTopWidth)===0 && parseFloat(s.paddingTop)===0 && s.boxShadow==='none' && s.backgroundColor==='rgba(0, 0, 0, 0)'}"), f"Nested diagram frame still occupies space: {anchor}")
            if width >= 768:
                gap = rect["x"] - (action["x"] + action["width"])
                bottom_delta = (rect["y"] + rect["height"]) - (action["y"] + action["height"])
                require(copy["x"] + copy["width"] <= figure["x"] + 1 and abs(gap - 16) <= 1 and abs(bottom_delta) <= 1, f"Expand action not aligned to lower-left image corner: {anchor}, gap={gap}, bottom_delta={bottom_delta}")
                require(action["y"] >= copy["y"] + copy["height"] + 8, f"Expand action overlaps description: {anchor}")
                if rect["height"] >= copy["height"] + 108:
                    require(abs((copy["y"] + copy["height"]/2) - (rect["y"] + rect["height"]/2)) <= 2, f"Description not independently centered: {anchor}")
            else:
                require(copy["y"] + copy["height"] <= figure["y"] + 1 and action["y"] >= figure["y"] + figure["height"] - 1, f"Wrong mobile scheme/action order: {anchor}")
            require(trigger.inner_text().strip() == "Развернуть", "Wrong action label")
            trigger.click()
            viewer = page.locator("#scheme-viewer")
            viewer.wait_for(state="visible")
            large = viewer.locator(".scheme-viewer-image")
            large.evaluate("e=>e.decode()")
            require(large.evaluate("e=>e.naturalWidth===1448 && e.naturalHeight===1086"), f"Original image resolution lost: {anchor}")
            expanded = large.bounding_box()["width"]
            require(expanded >= rect["width"] * 1.10, f"Expanded scheme did not grow: {anchor}")
            viewer.locator('[data-viewer="in"]').click()
            require(large.bounding_box()["width"] > expanded * 1.2, f"Zoom did not enlarge scheme: {anchor}")
            viewer.locator('[data-viewer="out"]').click()
            require(abs(large.bounding_box()["width"] - expanded) <= 3, f"Zoom out mismatch: {anchor}")
            viewer.locator('[data-viewer="fit"]').click()
            stage = viewer.locator(".scheme-viewer-stage").bounding_box()
            fitted = large.bounding_box()
            require(fitted["width"] <= stage["width"] and fitted["height"] <= stage["height"], f"Fit action clips scheme: {anchor}")
            page.keyboard.press("Escape")
            viewer.wait_for(state="hidden")
            page.wait_for_function("(id)=>document.activeElement===document.querySelector('#'+id+' .scheme-fullsize')", arg=anchor)
            trigger.press("Enter")
            viewer.wait_for(state="visible")
            viewer.locator('[data-viewer="close"]').click()
            viewer.wait_for(state="hidden")
            page.wait_for_function("(id)=>document.activeElement===document.querySelector('#'+id+' .scheme-fullsize')", arg=anchor)
            require(page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), "Horizontal page overflow after viewer")
        page.evaluate("scrollTo({top:0,behavior:'instant'})")
        require(page.locator(".constraint").count()==0, "Public audit commentary must be absent")
    if filename == "support-phantom-2.html":
        require(" ".join(page.locator("main .hero-subtitle").inner_text().split()) == "Дистрибутивы и инструкции", "Phantom 2 materials must have a neutral source-based heading")
        require(page.title() == "Phantom 2 — документация и дистрибутивы | МДИС", "Phantom 2 metadata must not classify documentation as archival")
        require("архивн" not in page.locator('meta[name="description"]').get_attribute("content").lower(), "Unsupported archival label in Phantom 2 description")
    if filename == "personal-solutions.html":
        require(page.locator('.solutions-switcher-label[data-open-site-menu="Решения"]').count() == 1, "Solutions menu trigger missing")
        require(page.locator('.solutions-switcher-neighbor--previous[href="index.html"]').count() == 1, "Personal solutions predecessor must be CRM")
        require(page.locator('.solutions-switcher-neighbor--next[href="atom-energy.html"]').count() == 1, "Personal solutions must wrap to first industry")
        require(page.locator(".site-nav .site-menu--current summary").inner_text().strip() == "Решения" if width>1080 else page.locator(".site-mobile-group--current summary").text_content().strip() == "Решения", "Personal solutions must belong to Solutions")
    if filename in {"modernization.html", "phantom-home.html"}:
        orbit = page.locator("svg[data-ripple-orbits]")
        require(orbit.count() == 1, "Exactly one hardware ripple animation per hero")
        page.wait_for_function("() => document.querySelector('svg[data-ripple-orbits]')?.hasAttribute('data-ripple-ready')")
        require(orbit.locator(".ripple-orbit").count() == 4, "Four hardware ripple orbits")
        require(orbit.evaluate("e=>Math.abs(Number(getComputedStyle(e).opacity)-(e.dataset.rippleOrbits==='streak'?.64:.8))<.001"), "Hardware ripple opacity must match the page-specific approved value")
        require(orbit.locator(".ripple-orbit").evaluate_all("""gs=>gs.every(g=>{
          const r=g.querySelector('.ripple-ring'),m=g.querySelector('.ripple-marker');
          if(g.children.length!==2||!r||!m)return false;
          const cx=+r.getAttribute('cx'),cy=+r.getAttribute('cy'),radius=+r.getAttribute('r');
          if(m.tagName.toLowerCase()==='circle')return Math.abs(Math.hypot(+m.getAttribute('cx')-cx,+m.getAttribute('cy')-cy)-radius)<.01;
          const l=m.getTotalLength();return l>0&&[0,.25,.5,.75,1].every(t=>{const p=m.getPointAtLength(l*t);return Math.abs(Math.hypot(p.x-cx,p.y-cy)-radius)<.05});
        })"""), "One dot or curved streak must lie on each expanding circle, without drift")
        require(orbit.get_attribute("data-ripple-orbits") == ("dot" if filename=="modernization.html" else "streak"), "Correct marker type for each hero")
        require(orbit.get_attribute("data-ripple-cycle-ms") == ("24000" if filename=="modernization.html" else "30000"), "Homepage hardware ripple expansion must be 20 percent slower without changing board animation")
    if filename == "modernization.html":
        require(page.locator("#software .mod-versions").count() == 0, "Owner removed version-specific installation details from modernization")
        require("техническую поддержку" in page.locator("#software").inner_text(), "Software update support route must remain")
        require("регулярно выпускаем новые версии" in page.locator("#software p").inner_text().lower(), "Mention regular software releases as requested by owner")
        require(page.locator("#boards p").inner_text().startswith("Адаптируем"), "Avoid repeating the equipment expansion heading in the body")
        require(page.locator("#minimal-parts-note").inner_text().strip().endswith("Комплектующие оплачивает заказчик"), "Minimum contract excludes customer-paid parts")
        require(page.locator('a[href="#minimal-parts-note"]').count() == 1, "Minimum contract footnote must have one internal reference")
        require("2021" not in page.locator("#case").inner_text(), "Owner removed year from modernization case")
        require(page.locator(".mod-service-card").evaluate("e=>getComputedStyle(e).textAlign==='center'&&getComputedStyle(e).flexDirection==='column'"), "Post-warranty parent card must be centered")
        require("архивн" not in page.locator("#situations").inner_text().lower(), "No generalized archival labels for modernization")
        require(page.locator("#case a").count() == 0, "Owner removed redundant links from the modernization case")
        require("сократить затраты" in page.locator(".mod-hero .lead").inner_text(), "Original modernization cost-saving benefit must remain")
        require(page.locator("#situations .mod-directions > .mod-card").count() == 4, "Modernization must present four compact directions")
        require(page.locator("#situations #service > .mod-service-card").count() == 1, "Post-warranty service must be part of modernization")
        require(page.locator("#situations .mod-card").count() == 7, "Modernization requires four directions, one service parent, two plans")
        require(page.locator("#service .mod-connector").count() == 2, "Service must be visually connected to the directions and both plans")
        print(f"TRACE {filename} {width}px: waiting for modernization brackets at browser_qa.py:800", flush=True)
        page.wait_for_function("() => document.querySelector('.mod-side-brackets')?.hasAttribute('data-brackets-ready')", timeout=10000)
        require(page.locator(".mod-side-brackets .mod-connector-line").evaluate_all("""es=>{const mobile=matchMedia('(max-width:650px)').matches;return es.every(e=>{const enabled=mobile?e.dataset.bracket==='mobile':e.dataset.bracket!=='mobile';return enabled?e.getTotalLength()>0&&getComputedStyle(e).display!=='none':getComputedStyle(e).display==='none'})}"""), "Both direction rows must connect via symmetrical side brackets or mobile vertical links")
        require(page.locator(".mod-side-brackets").evaluate("e=>getComputedStyle(e).pointerEvents==='none'"), "Decorative connectors must not block interaction")
        require(page.locator("main > .hero[data-art='faq'] .support-art-motion").evaluate("e=>getComputedStyle(e).backgroundImage.includes('support-faq-hero.webp')"), "Modernization must reuse FAQ artwork")
        require(page.locator(".mod-board-rings .ripple-ring").count() == 4, "Board image must contain four decorative ripples")
        require(page.locator(".mod-board-rings .ripple-dot").count() == 4, "Each board ring must have exactly one orbiting dot")
        require("Замена плат, обновление ПО и ремонт оборудования" in " ".join(page.locator(".hero-subtitle").inner_text().split()), "Modernization hero must communicate replacement, updates and repair")
        require("доплатить разницу" in " ".join(page.locator("#exchange").inner_text().split()), "Warranty price difference must be explicit")
        require("скидку" in page.locator("#after-warranty").inner_text(), "Post-warranty exchange discount must be explicit")
        require(page.locator("#software a").count() == 1 and page.locator('#software a[href="support.html"]').count() == 1, "Software updates must link directly to the technical support page")
        require(" ".join(page.locator("#software a").inner_text().split()) == "в техническую поддержку", "Support link must cover the exact requested phrase")
        require(page.locator("#software a").evaluate("""e=>{const a=getComputedStyle(e),p=getComputedStyle(e.parentElement);return ['fontFamily','fontSize','fontWeight','fontStyle','lineHeight','letterSpacing'].every(k=>a[k]===p[k])}"""), "Inline support link must inherit paragraph typography")
        require(page.locator("#exchange .mod-icon path").evaluate_all("""es=>es.length===4&&es.map(e=>e.getAttribute('d')).join('|')==='M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8|M21 3v5h-5|M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16|M8 16H3v5'"""), "Exchange must use standard Lucide refresh-cw artwork")
        require(page.locator(".mod-side-brackets").evaluate("""svg=>{
          if(matchMedia('(max-width:650px)').matches)return true;
          const cards=[...svg.parentElement.querySelectorAll(':scope > .mod-card')];
          return ['left','right'].every((side,i)=>{
            const p=svg.querySelector('.mod-connector-line[data-bracket="'+side+'"]'),m=p.getScreenCTM();
            const start=p.getPointAtLength(0).matrixTransform(m),end=p.getPointAtLength(p.getTotalLength()).matrixTransform(m);
            const a=cards[i].getBoundingClientRect(),b=cards[i+2].getBoundingClientRect();
            return Math.hypot(start.x-a[side],start.y-a.top-a.height/2)<.5&&Math.hypot(end.x-b[side],end.y-b.top-b.height/2)<.5;
          });
        }"""), "Every bracket must touch both card side midpoints in screen coordinates, not merely have a nonempty path")
        require(page.locator(".mod-side-brackets").evaluate("""e=>{if(matchMedia('(max-width:650px)').matches)return true;const v=e.viewBox.baseVal;return [...e.querySelectorAll('.mod-connector-line:not([data-bracket=mobile])')].every(p=>{const b=p.getBBox();return b.x>=v.x+1&&b.x+b.width<=v.x+v.width-1&&b.y>=v.y&&b.y+b.height<=v.y+v.height})}"""), "Both complete side brackets must fit inside the padded SVG viewport")
        require(page.locator("#boards a").count() == 0, "No redundant links in equipment card")
        require(page.locator("#minimal-parts-ref").evaluate("""e=>{
          const word=e.closest('.mod-footnote-word'),note=document.querySelector('#minimal-parts-note');
          return word&&getComputedStyle(word).whiteSpace==='nowrap'&&word.parentElement.parentElement.matches('.mod-checks li')
             &&e.parentElement.tagName==='SUP'&&getComputedStyle(e).textDecorationLine==='none'
             &&note.querySelector('a[href="#minimal-parts-ref"]')&&getComputedStyle(note,'::before').height==='1px';
        }"""), "Footnote marker must stay beside its word, with separator above the note and a return link")
        require(page.locator("#service .mod-plan").count() == 2, "Both official post-warranty contracts must remain")
        require("Бесплатная замена плат" in " ".join(page.locator("#service").inner_text().split()), "Full contract must preserve free board replacement")
        require("67" in page.locator("#case .mod-kpi").inner_text(), "Keep the confirmed 67-site case")
        require(page.locator(".site-consultation").count() == 1, "Modernization must have one unified consultation")
    if filename == "training.html":
        require(page.locator("#programs .training-card").count() == 4, "Four original training programs must remain")
        require("архивн" not in page.locator("#programs").inner_text().lower(), "No archival labels for training programs")
        require(page.locator("#programs .training-note").count() == 0, "Unsupported training availability disclaimer must not return")
        require(page.locator('main a[href="connection-schemes.html"]').count() == 0, "Training page must not include unrelated connection schemes")
        expected_training_programs = [
            "Внедрение и сопровождение ПО «Фантом» версия 2.3",
            "Внедрение, интеграция и сопровождение ПО «Фантом» версия 4.9",
            "Внедрение и интеграция ПО «Phantom-Active» v.4.1512.22",
            "Подбор конфигурации МЦКРС «Фантом» под техническую задачу",
        ]
        actual_training_programs = [" ".join(x.split()) for x in page.locator("#programs .training-card h3").all_text_contents()]
        require(actual_training_programs == expected_training_programs, "Training program names must match original text")
        program_copy = page.locator("#programs .training-card h3").all_text_contents()
        require("версия\u00a02.3" in program_copy[0] and "версия\u00a04.9" in program_copy[1], "Version label and number must not wrap separately")
        require(page.locator("#programs .training-unbreak").count() == 2, "Keep Phantom-Active and its version indivisible")
        require(page.locator("#programs .training-unbreak").evaluate_all("els=>els.every(e=>getComputedStyle(e).whiteSpace==='nowrap')"), "Technical names must not wrap")
        require(page.locator("#results #certificate.training-award").count() == 1, "Dedicated certificate panel missing")
        require(page.locator("#results .training-award h3").inner_text() == "Именной сертификат", "Certificate heading mismatch")
        require(page.locator("#results a[href='support.html#generations']").count() == 0, "Unnecessary self-study link must not return")
        award_box = page.locator("#certificate").bounding_box()
        results_box = page.locator(".training-results").bounding_box()
        require(award_box is not None and results_box is not None, "Certificate and results must be visible")
        if width >= 901:
            require(award_box["x"] >= results_box["x"] + results_box["width"] - 1, "Certificate must sit beside results on desktop")
        else:
            require(award_box["y"] >= results_box["y"] + results_box["height"] - 1, "Certificate must follow results on narrow screens")
        require(page.locator("main .training-visual").count() == 0, "Decorative training illustration must not return")
        index = page.locator(".training-index a")
        require(index.evaluate_all("els=>els.map(e=>e.getAttribute('href'))") == ["#programs", "#curriculum", "#formats", "#results"], "Training hero section navigation mismatch")
        form = page.locator("#training-request-form")
        require(form.count() == 1 and page.locator("main > section.site-consultation").count() == 1, "One dedicated training form required")
        program = form.locator("select[name=program]")
        options = program.locator("option").all_text_contents()
        require([" ".join(x.split()) for x in options[1:]] == expected_training_programs, "Training form course options must match original text")
        consent = form.locator("input[name=consent]")
        require(consent.count() == 1 and not consent.is_checked() and consent.get_attribute("required") is not None, "Training consent must be separate, mandatory and unchecked")
        require(form.locator("a[href='privacy-policy.html']").count() == 1, "Training privacy policy link missing")
        require(form.locator("input[name=location]").count() == 3, "Training location choices missing")
        require(page.locator("#curriculum .training-list li").count() == 5 and page.locator("#curriculum .training-practice li").count() == 3, "Training topics and practice formats must remain complete")
        require(page.locator("#results h2").inner_text() == "Результаты обучения", "Training results heading mismatch")
        if width == 375:
            page.locator(".training-course").nth(2).click()
            require(program.input_value() == "3" and page.evaluate("location.hash") == "#request", "Course card must populate form and navigate to request")
            require(page.locator(".training-course[aria-current=true]").get_attribute("data-course") == "3", "Course selection state mismatch")
            program.select_option("2")
            require(page.locator(".training-course[aria-current=true]").get_attribute("data-course") == "2", "Form selection must update course card")
            form.locator("input[name=email]").fill("qa@example.invalid")
            require(not form.evaluate("el=>el.checkValidity()"), "Unconsented request must be invalid")
            consent.check()
            require(form.evaluate("el=>el.checkValidity()"), "Consented complete request must be valid")
            consent.uncheck()
            form.locator("input[name=email]").fill("")
            program.select_option("")
            require(page.locator(".training-course[aria-current=true]").count() == 0, "Reset must clear selected course")
            page.go_back(wait_until="load", timeout=15000)
        if width == 375:
            index.first.click()
            require(page.evaluate("location.hash") == "#programs", "Training hero link did not navigate to programs")
            page.go_back(wait_until="load", timeout=15000)
        if width == 375:
            page.locator(".solutions-switcher-control").last.click()
            page.wait_for_url("**/faq.html", timeout=15000)
            page.go_back(wait_until="load", timeout=15000)
            require(page.url.endswith("/training.html"), "Support next arrow did not navigate and return correctly")
    if filename == "telephone-recording.html":
        for href in ["phantom-boards.html", "connection-schemes.html",
                     "phantom-catalog.html#telephone-recording"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Telephone-recording local route missing: {href}")
    if filename == "electroenergetika.html":
        require(page.locator('a.related-link[href="certificates.html#rosseti"]').count() == 1, "Electricity must link directly to the attestation documents")
    if filename == "dispatcher-recording.html":
        for href in ["certificates.html#rosseti", "telephone-recording.html",
                     "connection-schemes.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Dispatcher-recording local route missing: {href}")
    if filename == "faq.html":
        for anchor in ["general", "versions", "telephony", "archive", "security", "updates", "commercial"]:
            require(page.locator(f"#{anchor}").count() == 1, f"FAQ anchor missing: {anchor}")
        require(page.locator("main > section.site-consultation").count() == 1, "FAQ must use the shared engineer consultation")
        require(page.locator("#request").count() == 1, "FAQ legacy request anchor lost")
        require(page.locator("#request h2, #request .request-action").count() == 0, "Former FAQ request still present")
    company_cycle = ["company.html", "history.html", "certificates.html", "requisites.html", "clients.html", "reviews.html", "partners.html", "rewards.html"]
    company_labels = ["О компании", "История МДИС", "Сертификаты и лицензии", "Реквизиты", "Наши клиенты", "Отзывы клиентов", "Партнёры", "Награды"]
    if filename in company_cycle:
        pos = company_cycle.index(filename)
        strip = page.locator("nav.solutions-switcher")
        center = strip.locator(".solutions-switcher-label")
        require(center.count() == 1 and center.get_attribute("href") == filename and center.text_content().strip() == company_labels[pos], "Company strip current page mismatch")
        require(center.evaluate("(el) => getComputedStyle(el).textTransform") == "none"
                and center.inner_text().strip() == company_labels[pos], "Company strip rendered label mismatch")
        require(strip.locator(".solutions-switcher-neighbor--previous").get_attribute("href") == company_cycle[(pos-1)%len(company_cycle)], "Company previous item mismatch")
        require(strip.locator(".solutions-switcher-neighbor--next").get_attribute("href") == company_cycle[(pos+1)%len(company_cycle)], "Company next item mismatch")
    if filename == "news.html":
        require(page.locator('a[href="articles.html"]').count() >= 1, "News lack articles link")
        require(page.locator('.solutions-switcher-label[href="#updates"]').count() == 1,
                "News hub context-navigation link missing")
        require(page.locator('.solutions-switcher-neighbor--next[href="articles.html"]').count() == 1,
                "News must lead to Articles")
        require(page.locator('a[href="#news-cross"]').count() >= 1,
                "News hub back navigation missing")
        for anchor in ["news-asr", "news-minprom", "news-aviaton", "news-cross"]:
            require(page.locator(f"#{anchor}").count() == 1,
                    f"News article anchor missing: {anchor}")
        require(page.locator('.site-nav .site-menu--current a[href="news.html"][aria-current="page"]').count() == 1,
                "News active menu highlight missing")
    if filename == "history.html":
        require(page.locator("nav.history-nav").count() == 0,
                "Obsolete duplicate history navigation remains")
        require(page.locator('a[href="news.html#news-cross"]').count() >= 1,
                "History missing local Cross release")
        years = ["1995","1997","1999","2001","2002","2003","2004","2005","2006","2009","2012","2013","2014","2015","2017","2021","2022","2025","2026"]
        require(page.locator(".timeline-year time").all_text_contents() == years, "History must preserve all original years in order and dated news")
        for year, fragments in {"1995":["7 человек","первой"],"2001":["INTERPOLITEX","10–13 ноября","G3 Ultra"],"2003":["Ph-300","экстренных ситуациях","Технологии Безопасности 2003"],"2004":["70 центрах","ЦУП","Северо-Кавказской","ИСО 9000-2001"],"2012":["HiPath Trading","OpenScape Xpert","HiPath 4000"],"2013":["сейсмостойкость","DXDP","Internal Names","СМС-уведомления"],"2021":["67 объектах","MS SQL","МЭС Востока","аттестационная комиссия"],"2022":["Advanced","OpenScape 4000","27 декабря 2021","28 декабря 2021","МАГАТЭ"],"2025":["модулем мониторинга"],"2026":["10838442","5.5.0","ASR"]}.items():
            copy = " ".join(page.locator("#year-" + year).inner_text().split()).lower()
            require(all(fragment.lower() in copy for fragment in fragments), f"Source history details lost: {year}")
        require(page.locator(".site-consultation, #site-consultation-form, script[src*='site-consultation.js'], link[href*='site-consultation.css']").count() == 0, "History must not load or display engineer consultation")
        require(page.locator("main").evaluate("el=>el.lastElementChild.id") == "current", "History must end with chronology")
        require(page.locator(".hero-graphic, .hero-facts, .timeline-tag, .compatibility-panel").count() == 0, "Duplicate or editorial history blocks remain")
        for anchor in ["foundation","networks","active","modernization","current"]:
            require(page.locator(f".epoch-links a[href='#{anchor}']").count() == 1 and page.locator("#" + anchor).count() == 1, "History period navigation missing: " + anchor)
    if filename == "clients.html":
        revision = json.loads((ROOT / "docs/page-audits/clients/client-status-revision.json").read_text())
        expected_ids = [f'client-{n:02d}' for n in revision["catalogueOrder"]]
        require(page.locator(".client-group > h2").all_text_contents() == [g["title"] for g in revision["catalogueGroups"]], "Client group headings differ from catalogue register")
        require(page.locator(".client-card").evaluate_all("els=>els.map(e=>e.id)") == expected_ids, "Catalogue must contain exactly the audited current clients")
        require(page.locator(".client-materials, .client-viewer, .client-document-links").count() == 0, "Client catalogue must not contain review galleries")
        require(page.locator(".client-card .client-tile > .client-logo + h3").count() == len(expected_ids), "All client captions must be below logo cards")
        require(page.locator(".site-consultation, .notice, .fineprint, .request").count() == 0, "Inappropriate CTA or editorial copy remains")
        require(page.locator("nav.solutions-switcher .solutions-switcher-neighbor--next").get_attribute("href") == "reviews.html", "Clients must lead to reviews in agreed sequence")
    if filename == "company.html":
        require("ведущий российский разработчик и производитель современных систем" in " ".join(page.locator("main .company-hero-copy").inner_text().split()), "Company source positioning lost")
        require("Объединение удалённых объектов в единую систему" in " ".join(page.locator(".company-benefits").inner_text().split()), "Source network capability lost")
        require(" ".join(page.locator(".company-mission-foundation").inner_text().split()) == "Современные технологии и понимание задач заказчика – основа нашей работы", "Approved mission tagline changed")
        require(page.locator("#mission h3").last.inner_text() == "Возможности систем «Фантом»", "Approved capability heading changed")
        require(page.locator('#mission a[href="certificates.html#rosseti"]').inner_text() == "аттестовано", "Contextual attestation link missing")
        require(page.locator('#mission a[href="news-rosseti-recommendation.html"]').inner_text() == "рекомендовано", "Contextual recommendation link missing")
        geography = page.locator("#company-geography-map")
        geography.scroll_into_view_if_needed()
        page.wait_for_function("() => document.querySelector('#company-geography-map')?.dataset.markerCount === '23'")
        original = json.loads((ROOT / "docs/page-audits/company/GEOGRAPHY_SOURCE_2026-12-09.json").read_text(encoding="utf-8"))
        actual = geography.locator(".company-map-pins .company-map-pin").evaluate_all("es=>es.map(e=>[Number(e.dataset.latitude), Number(e.dataset.longitude)])")
        require(actual == [[p["lat"],p["lon"]] for p in original["points"]], "Geographic markers differ from the original site")
        require(hashlib.sha256((ROOT / original["originalIcon"]["path"]).read_bytes()).hexdigest() == original["originalIcon"]["sha256"], "Original map icon changed")
        require(geography.get_attribute("data-map-language") == "ru" and geography.get_attribute("data-basemap") == "natural-earth", "Russian local overview map missing")
        require(geography.locator("canvas.company-map-canvas").evaluate("el=>el.width>0&&el.height>0"), "Local map canvas not rendered")
        require(geography.locator('a[href="https://www.naturalearthdata.com/"]').count()==1, "Map attribution missing")
        initial = float(geography.get_attribute("data-zoom"))
        geography.locator('[data-map-zoom="in"]').click()
        require(float(geography.get_attribute("data-zoom")) > initial, "Geography map zoom did not change")
        geography.locator('[data-map-zoom="fit"]').click()
        require(abs(float(geography.get_attribute("data-zoom")) - initial) < .001, "Map full extent was not restored")
        require(geography.locator(".company-map-pins .company-map-pin").evaluate_all("es=>es.every(e=>{const r=e.getBoundingClientRect(),p=e.closest('#company-geography-map').getBoundingClientRect();return r.left>=p.left-1&&r.right<=p.right+1&&r.top>=p.top-1&&r.bottom<=p.bottom+1})"), "Original geographic markers do not fit the map")
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        for href in ["clients.html", "partners.html", "history.html"]:
            require(page.locator(f'a[href="{href}"]').count() >= 1,
                    f"Company missing local destination {href}")
    if filename == "partners.html":
        require(page.locator("main > .hero .hero-facts, main > .hero .diagram").count() == 0, "Partners hero must not mix categories and project schemes")
        require(page.locator("main > section:not(.hero)").evaluate_all("es=>es.map(e=>e.id)") == ["technology","russia","cis"], "Partners must contain only three owner-approved sections")
        require(page.locator("main .review-section-head h2.section-heading").count() == 3, "All partner headings must use the centered review pattern")
        require(page.locator("#technology .review-grid > .review-card").count() == 5, "Four source certificates plus approved Microsoft card required")
        require(page.locator("#technology .review-card h3").all_inner_texts() == ["РусБИТех-Астра","РусБИТех-Астра","Ассоциация ЕВРААС","Atos Unify Technology","Silver Microsoft Partner"], "Partner captions and order must match owner-approved labels")
        require(page.locator("#technology .review-grid").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == (3 if width > 1080 else 2 if width > 650 else 1), "Certificate gallery must use 3+2 desktop layout")
        require(page.locator("#microsoft, .partner-history-note").count() == 0, "No separate Microsoft section or status text")
        require(page.locator("#partner-document-microsoft .review-letter img").evaluate("async e=>{await e.decode();return e.naturalWidth===720&&e.naturalHeight===960}"), "Approved Microsoft portrait image required")
        require(page.locator("#technology .review-grid").evaluate("""g=>{const c=[...g.children].map(e=>e.getBoundingClientRect()),b=g.getBoundingClientRect(),n=getComputedStyle(g).gridTemplateColumns.split(' ').length;if(n===1)return true;const tail=c.slice(n===3?3:4);return Math.abs((tail[0].left+tail[tail.length-1].right)/2-(b.left+b.right)/2)<2}"""), "Last row must be centered")
        require(page.locator("main .partner-catalog a[href^='tel:'], main .partner-catalog a[href^='mailto:'], main .partner-catalog address").count() == 0, "Partner catalogue must not show contact details")
        documents=page.locator("main .review-letter")
        require(documents.count() == 5, "All five source images must be available in the shared viewer")
        for document in documents.all():
            document.scroll_into_view_if_needed()
            document.click()
            viewer=page.locator("dialog.client-viewer")
            require(viewer.is_visible(), "Partner certificate must open fullscreen")
            image=viewer.locator("img")
            image.evaluate("el=>el.decode()")
            require(image.get_attribute("src")==document.get_attribute("href"), "Partner viewer must display local source copy")
            require(viewer.locator(".client-viewer-original").count()==0, "No original button in shared viewer")
            viewer.locator(".client-viewer-plus").click()
            require(viewer.locator(".client-viewer-frame.is-zoomed").count()==1, "Plus must enlarge partner document")
            viewer.locator(".client-viewer-minus").click()
            require(viewer.locator(".client-viewer-frame.is-zoomed").count()==0, "Minus must restore partner document")
            image.click()
            require(not viewer.is_visible(), "Click on open partner document must close viewer")
        tiles = page.locator("main .partner-catalog .client-card")
        require(tiles.count() == 20, "Exactly 20 source partner cards required")
        require(page.locator("main #russia .client-card").count() == 18 and page.locator("main #cis .client-card").count() == 2,
                "Partner groups must preserve 18 Russia and 2 CIS records")
        require(page.locator("main .partner-catalog .client-card > a.client-tile[target='_blank']").count() == 20,
                "Every complete card must be an external link")
        require(page.locator("main .partner-catalog .client-card > a.client-tile[href='https://forton.optima-24.ru/']").count() == 1,
                "Forton must use the owner-confirmed URL")
        require(page.locator("main .partner-catalog .partner-link, main .partner-catalog button").count() == 0,
                "Partner cards must not use separate website buttons")
        logos = page.locator("main .partner-catalog .client-logo img")
        require(logos.count() == 20, "Every partner card must contain a logo")
        require(logos.evaluate_all("async es => (await Promise.all(es.map(async e => { e.loading='eager'; try { await e.decode(); return e.naturalWidth > 0 && e.naturalHeight > 0; } catch { return false; } }))).every(Boolean)"),
                "All partner logos must load from local assets")
    if filename == "contacts.html":
        require(page.locator('.site-nav > a[href="contacts.html"][aria-current="page"]').count() == 1,
                "Contacts current-page navigation state is missing")
        phone = page.locator('.hero-phone a.contact-phone-minimal[href="tel:+74957833379"]')
        require(phone.count() == 1 and phone.is_visible(),
                "Owner-approved click-to-call contact phone missing (PR #322)")
        require(page.locator('.hero-phone').count() == 1 and
                "+7 (495) 783-33-79" in " ".join(phone.inner_text().split()),
                "Telephone number missing from contact hero")
        icon = phone.locator('svg.contact-phone-icon')
        require(icon.count() == 1 and icon.is_visible() and icon.get_attribute("aria-hidden") == "true"
                and icon.get_attribute("viewBox") == "0 0 64 64" and icon.locator("path").count() == 3,
                "Contact phone must use a simple handset with two signal arcs")
        icon_box = icon.bounding_box()
        require(icon_box is not None and 50 <= icon_box["width"] <= 73
                and abs(icon_box["width"] - icon_box["height"]) <= 1,
                "Contact phone icon must stay compact and square")
        require(page.locator('.hero-actions a[href="mailto:support@mdis.ru"]').count() == 1,
                "Support email CTA missing from contact hero")
        require(page.locator('.hero-actions a[href="mailto:sales@mdis.ru"]').count() == 1,
                "Sales email CTA missing from contact hero")
        require(page.locator('main a[href="mailto:sales@mdis.ru"]').count() == 3,
                "Contacts page must expose sales email in cards and common consultation")
        require(page.locator('main a[href="mailto:support@mdis.ru"]').count() == 2,
                "Contacts page lacks technical support email")
        require(page.locator('.contact-card').count() == 2,
                "Two contact departments must be present")
        require(page.locator('.contact-card a[href="requisites.html"]').count() == 1,
                "Sales requisites link missing")
        require(page.locator('.contact-card a[href="support.html"]').count() == 1,
                "Support documentation link missing")
        require(page.locator('.cross-links').count() == 0,
                "Extra links should not appear under extension numbers")
        require(page.locator('main address').count() == 1, "Office address not semantic")
        require("123022" in page.locator('main address').inner_text(),
                "Contact address must use verified index 123022")
        inspect_office_map(page, width)
        require(page.locator('main #departments, main .dept-list').count() == 0,
                "Removed internal extensions must not reappear (PR #326)")
        if width > 600:
            boxes = [page.locator('.contact-card').nth(i).bounding_box() for i in range(2)]
            require(boxes[0] is not None and boxes[1] is not None,
                    "Contact card bounding boxes unavailable")
            require(abs(boxes[0]['height'] - boxes[1]['height']) <= 2,
                    f"Unequal department cards: {boxes}")
        nav = page.locator('nav.solutions-switcher[aria-label="Переход между разделами компании"]')
        require(nav.count() == 1, "Contacts company navigation tape missing")
        require(nav.locator('.solutions-switcher-neighbor--previous[href="requisites.html"]').count() == 1,
                "Contacts previous navigation must lead to requisites")
        require(nav.locator('.solutions-switcher-neighbor--next[href="partners.html"]').count() == 1,
                "Contacts next navigation must lead to partners")
        page.evaluate("window.scrollTo({top: document.body.scrollHeight * 0.65, behavior: 'instant'})")
        page.wait_for_timeout(100)
        metrics = nav.evaluate("""el => ({
            position: getComputedStyle(el).position,
            top: el.getBoundingClientRect().top,
            expected: parseFloat(getComputedStyle(document.documentElement)
                .getPropertyValue('--site-header-height')) || 64,
            headerBottom: document.querySelector('.site-header').getBoundingClientRect().bottom
        })""")
        require(metrics['position'] == 'sticky',
                f"Company navigation tape is not sticky: {metrics}")
        require(abs(metrics['top'] - metrics['headerBottom']) <= 3,
                f"Company navigation tape does not stick below menu: {metrics}")
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        page.wait_for_timeout(100)
        mobile_menu = page.locator(".site-mobile-menu")
        if mobile_menu.get_attribute("open") is not None:
            mobile_menu.locator(":scope > summary").click()
        page.screenshot(path=str(SHOTS / f"contacts-test-tiles-{width}-{page.locator('html').get_attribute('data-theme')}.png"),
                        full_page=True, timeout=15000)
        if width == 375 and page.locator('html').get_attribute('data-theme') == 'light':
            page.locator('nav.solutions-switcher .solutions-switcher-control').last.click()
            page.wait_for_url("**/partners.html", timeout=15000)
            page.go_back(wait_until="domcontentloaded", timeout=15000)
            require(page.url.endswith("/contacts.html"),
                    "Contacts next company arrow did not return correctly")
    if filename == "requisites.html":
        require(page.locator("main .document-file-card--single").count() == 2, "Requisites must use the Phantom 4 document card layout")
        require(page.locator("main .doc-meta, main .doc-card p, main .note, #which h2, #request h2").count() == 0, "No repeated document descriptions or procedural blocks")
        require(page.locator("main .hero-subtitle").inner_text().replace("\u00a0", " ").strip() == "Учётные карточки предприятий МДИС для оформления договоров, счетов и закупочной документации", "Requisites hero must describe the documents directly")
        require(page.locator("#documents .section-head").count() == 0, "No repeated visible section heading after requisites hero")
        require(page.locator("#documents h2").evaluate("el=>el.getBoundingClientRect().width <= 1 && el.getBoundingClientRect().height <= 1"), "Semantic heading must be visually hidden")
        require(page.locator("#documents").inner_text().count("Учётные карточки") == 0, "Do not repeat the hero phrase in document catalog")
        require(page.locator("main > .hero #documents .document-file-card").count() == 2, "Both requisites cards must be inside the hero")
        surfaces = page.locator("#documents .document-file-card").evaluate_all(
            "(els)=>els.map(e=>{const s=getComputedStyle(e);return {alpha:Number(s.backgroundColor.split(',').pop().replace(')','').trim()),opacity:Number(s.opacity)}})")
        require(all(abs(s["alpha"] - 0.8) <= 0.01 and s["opacity"] == 1 for s in surfaces),
                f"Only the requisites card background should be translucent: {surfaces}")
        hero = page.locator("main > .hero").evaluate("el=>({height:el.getBoundingClientRect().height,minHeight:parseFloat(getComputedStyle(el).minHeight)})")
        if width > 900:
            require(abs(hero["height"] - 632) <= 1, f"Requisites must preserve desktop hero rhythm: {hero}")
        else:
            require(hero["minHeight"] == 0, f"Requisites mobile hero must fit its content: {hero}")
        cards = page.locator("#documents .document-file-card").evaluate_all(
            "(els)=>els.map(e=>({top:e.getBoundingClientRect().top+scrollY,bottom:e.getBoundingClientRect().bottom+scrollY}))")
        require(len(cards) == 2 and max(c["bottom"] for c in cards) <= page.evaluate("innerHeight") + 1,
                f"Both requisites downloads must fit on the initial viewport: {cards}")
        if width > 700:
            titles = page.locator("#documents .document-file-content h3").evaluate_all(
                "(els)=>els.map(e=>({y:e.getBoundingClientRect().y,height:e.getBoundingClientRect().height,line:parseFloat(getComputedStyle(e).lineHeight)}))")
            require(len(titles) == 2 and abs(titles[0]["y"]-titles[1]["y"]) <= 1
                    and all(t["height"] >= 2*t["line"]-1 for t in titles),
                    f"Requisites headings must reserve two lines: {titles}")
            for selector in (".document-file-footer", ".document-file-size", ".document-file-action"):
                boxes = page.locator("#documents " + selector).evaluate_all(
                    "(els)=>els.map(e=>({y:e.getBoundingClientRect().y,bottom:e.getBoundingClientRect().bottom}))")
                require(len(boxes) == 2 and abs(boxes[0]["y"]-boxes[1]["y"]) <= 1
                        and abs(boxes[0]["bottom"]-boxes[1]["bottom"]) <= 1,
                        f"Requisites paired rows must align: {selector}: {boxes}")
        downloads = [
            ("assets/requisites/mdis-ooo-mdis.pdf", "Реквизиты_ООО_МДИС.pdf",
             "04372497b5ba585312f6c5fbd8433dad80c2e5494131d92cdc09c16e09d0e7c0"),
            ("assets/requisites/mdis-information-systems.pdf",
             "Реквизиты_ООО_МД_Информационные_Системы.pdf",
             "23d3a51ea49eb88e823d171a4d6ba9eecc1a11441b7c9a0e90a998fac3addd62"),
        ]
        require(page.locator('.doc-card a.open-link[href$=".pdf"]').count() == 2,
                "Expected exactly two PDF requisites downloads")
        require(page.locator('main a[href$=".jpg"], main a[href$=".jpeg"]').count() == 0,
                "JPG requisites downloads must not be shown")
        for href, name, checksum in downloads:
            link = page.locator(f'.doc-card a.open-link[href="{href}"][download="{name}"]')
            require(link.count() == 1, f"Local requisites PDF download missing: {href}")
            if width == 375:
                with page.expect_download(timeout=15000) as download_event:
                    link.click()
                saved = download_event.value
                require(saved.suggested_filename == name,
                        f"Unexpected PDF filename: {saved.suggested_filename}")
                actual = hashlib.sha256(Path(saved.path()).read_bytes()).hexdigest()
                require(actual == checksum, f"Requisites PDF checksum mismatch: {href}")
    if filename == "rewards.html":
        require(page.locator("main > section:not(.hero)").evaluate_all("es=>es.map(e=>e.id)") == ["diplomas"], "Awards must contain only the source award gallery")
        require(page.locator("main .hero-facts, main .hero-archive, main .hero-links, main .note, main #related, main details, .site-consultation").count() == 0, "Unrelated and redundant awards sections must not return")
        require(page.locator('a[href^="assets/awards/"][type="application/pdf"]').count() == 5, "Five local award originals must remain available")
        require(page.locator("#diplomas .review-card").count() == 5 and page.locator("#diplomas .review-letter img").count() == 5, "Five original awards must be displayed as images")
        require(page.locator("#diplomas .review-letter[target]").count() == 0, "Award documents must not open another tab on normal click")
        require(page.locator("#diplomas .review-caption").evaluate_all("es=>es.every(e=>e.children.length===1&&e.firstElementChild.tagName==='H3')"), "Only award titles in captions")
        require(page.locator("#diplomas .review-caption h3").evaluate_all("es=>es.map(e=>e.innerText.replace(/\\u00a0/g, String.fromCharCode(32)))") == ["Информационные технологии","Связь на море и реке","ЕВРААС","TransRussia","Информационные технологии в ТЭК"], "Award captions must not repeat quotes or year")
        require(page.locator("#diplomas .review-grid").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == (3 if width>1080 else 2 if width>650 else 1), "Award layout must be 3+2 desktop, 2+2+1 tablet, one column mobile")
        require(page.locator("#diplomas .review-letter img").evaluate_all("async es=>{await Promise.all(es.map(e=>{e.loading='eager';return e.decode()}));const hs=es.map(e=>e.getBoundingClientRect().height);return es.every(e=>e.naturalWidth>0)&&Math.max(...hs)-Math.min(...hs)<2}"), "All cropped awards must load at equal display height")
        require(page.locator("#diplomas .review-grid").evaluate("g=>{const es=[...g.children].map(e=>e.getBoundingClientRect()),b=g.getBoundingClientRect(),n=getComputedStyle(g).gridTemplateColumns.split(' ').length;if(n===1)return true;const tail=es.slice(n===3?3:4);return Math.abs((tail[0].left+tail[tail.length-1].right)/2-(b.left+b.right)/2)<2}"), "Last row must be centered")
        trigger=page.locator("#diplomas .review-letter").first
        trigger.scroll_into_view_if_needed()
        trigger.evaluate("e=>e.click()")
        viewer=page.locator("dialog.client-viewer")
        require(viewer.is_visible(), "Award must open in the shared fullscreen viewer")
        image=viewer.locator("img")
        image.evaluate("el=>el.decode()")
        require(image.get_attribute("src")==trigger.get_attribute("data-viewer-src"), "Viewer source must match selected award")
        before=image.bounding_box()["width"]
        viewer.locator(".client-viewer-plus").click()
        require(image.bounding_box()["width"]>before, "Plus must enlarge the award")
        require(image.evaluate("e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return Math.abs(a.left+a.width/2-b.left-f.clientLeft-f.clientWidth/2)<3}"), "Zoom must preserve horizontal center")
        viewer.locator(".client-viewer-minus").click()
        require(abs(image.bounding_box()["width"]-before)<2, "Minus must restore fit")
        viewer.locator(".client-viewer-next").click()
        image.evaluate("el=>el.decode()")
        require(viewer.locator(".client-viewer-counter").inner_text()=="2 / 5", "Navigation between awards must work")
        image.click()
        require(not viewer.is_visible(), "Clicking an open award must close viewer")
    if filename == "reviews.html":
        require(page.locator('a[href^="assets/reviews/"]').count() == 6,
                "Six local customer letter scans missing")
        require(page.locator('.review-letter[href^="assets/clients/"]').count() == 36, "36 additional original client letters must be in Reviews after verified duplicate removal")
        require(page.locator(".client-viewer").count() == 1, "Reviews must use the tested document viewer")
        require(page.locator(".review-letter img").count() == 42, "All 42 original letters must be shown directly")
        require(page.locator("main .client-materials, main .review-thumb").count() == 0, "Obsolete collapsed letter galleries")
    if filename == "articles.html":
        cards = page.locator("#updates .news-grid > article.news-card")
        require(cards.count() == 17, "All 17 original articles must be listed")
        require(page.locator("main .topic-grid, main .archive-grid, main details, main .hero-panel").count() == 0,
                "No duplicate editorial sections or hidden articles")
        require(page.locator("main > .hero.hero--news").count() == 1, "Articles must share the News hero")
        require(page.locator("main > .hero + .solutions-switcher").evaluate("el=>getComputedStyle(el).display==='none'"),
                "Article feed must use the same visible navigation as News")
        article_copy = page.locator("main").inner_text().lower()
        require(not re.search(r"архивн[а-яё]*|архив\s+(?:статей|публикаций|материалов)|(?:статья|материал)\s+в\s+архиве", article_copy), "Unsupported archival article labels must not return")
        require("архив" not in page.locator('meta[name="description"]').get_attribute("content").lower(), "Article SEO must be neutral")
        require(page.locator('.site-nav .site-menu--current a[href="articles.html"][aria-current="page"]').count() == 1, "Articles active publication menu missing")
        require(page.locator('a[href="news.html"]').count() >= 1, "Articles lack news backlink")
        links = cards.locator("h3 a").evaluate_all("(els)=>els.map(e=>e.getAttribute('href'))")
        expected = ["news-article-sales-70.html","news-article-marketing.html","news-article-hotel-business.html","news-article-customer-disputes.html","news-article-corporate-security.html","news-article-crm.html","news-article-ip-telephony.html","news-article-employee-errors.html","news-article-energy.html","news-article-dispatcher.html","news-article-more-customers.html","news-article-remote-workers.html","news-article-staff-management.html","news-article-service-quality.html","news-article-sales-department.html","news-article-sales-efficiency.html","news-article-training.html"]
        require(links == expected, "Article order and individual local routes must match the source inventory")
        images = cards.locator(".news-media img")
        require(images.count() == 17, "Each article needs exactly one image")
        require(images.evaluate_all("els=>els.map(e=>e.getAttribute('src'))") == [f"assets/articles/{i}.webp" for i in range(1,18)], "Article illustration mapping changed")
        require(images.evaluate_all("async els=>{await Promise.all(els.map(e=>{e.loading='eager';return e.decode()}));return els.every(e=>e.naturalWidth>0)}"), "Article images must decode")
        require(page.locator("main > section.site-consultation, #site-consultation-form").count() == 0, "Articles hub must not include consultation")
        if width >= 901:
            ys = cards.locator(".news-excerpt").evaluate_all("els=>els.map(e=>e.getBoundingClientRect().top)")
            require(all(abs(ys[i]-ys[i+1])<=2 for i in range(0,16,2)), "Article excerpts must align across every two-card row")
    if filename.startswith("news-article-"):
        expected = ["news-article-sales-70.html","news-article-marketing.html","news-article-hotel-business.html","news-article-customer-disputes.html","news-article-corporate-security.html","news-article-crm.html","news-article-ip-telephony.html","news-article-employee-errors.html","news-article-energy.html","news-article-dispatcher.html","news-article-more-customers.html","news-article-remote-workers.html","news-article-staff-management.html","news-article-service-quality.html","news-article-sales-department.html","news-article-sales-efficiency.html","news-article-training.html"]
        i = expected.index(filename)
        require(page.locator(".publication-copy").inner_text().strip() != "", "Article body missing")
        require(page.locator(".publication-figure img").get_attribute("src") == f"assets/articles/{i+1}.webp", "Wrong article illustration")
        require(page.locator(".publication-figure img").evaluate("async e=>{await e.decode();return e.naturalWidth>0}"), "Article image failed to decode")
        require(page.locator(".news-publication-switcher .solutions-switcher-label").get_attribute("href") == "articles.html#" + filename.removeprefix("news-").removesuffix(".html"), "Article must return to its own card")
        require(page.locator(".news-publication-switcher .solutions-switcher-neighbor--previous").get_attribute("href") == (expected[i-1] if i else expected[-1]), "Previous article route mismatch")
        require(page.locator(".news-publication-switcher .solutions-switcher-neighbor--next").get_attribute("href") == (expected[i+1] if i<16 else expected[0]), "Next article route mismatch")
        require(page.locator("main").evaluate("el=>el.lastElementChild.matches('section.site-consultation')"), "Consultation must be the final block")
    documentation_cycle = ["support-phantom-cross.html", "support-phantom-active.html", "support-phantom-4.html", "support-phantom-2.html", "support-phantom-ultra.html", "support-stantsiya-zapisi.html", "connection-schemes.html"]
    support_cycle = ["faq.html", "support.html", "support.html#contact", "modernization.html", "training.html"]
    if filename in documentation_cycle or filename in support_cycle:
        is_documentation = filename in documentation_cycle
        cycle = documentation_cycle if is_documentation else support_cycle
        pos = cycle.index(filename) if filename in cycle else -1
        nav = page.locator("nav.support-context-switcher")
        require(nav.count() == 1, f"{filename} must have exactly one contextual navigation strip")
        require(nav.evaluate("(el) => el.previousElementSibling?.matches('.hero')"), "Navigation must follow hero")
        hub = "support-phantom-cross.html#documentation-menu" if is_documentation else filename
        require(nav.locator(f'a.solutions-switcher-label[href="{hub}"]').count() == 1, "Context hub link missing")
        if is_documentation:
            require(page.locator("main > section.site-consultation").count() == 1, "Unified documentation consultation missing")
            require(page.locator("main > section.site-consultation").is_visible(), "Documentation consultation hidden")
            require(page.locator("#site-consultation-form").count() == 1, "Documentation consultation form missing or duplicated")
            require(page.locator("main").evaluate("(el) => el.lastElementChild?.matches('section.site-consultation')"), "Consultation must be the final documentation block")
            removed_sections = {"support-phantom-cross.html":["versions","request"],"support-phantom-4.html":["versions","upgrade","navigation","request"],"support-phantom-active.html":["contact"],"support-phantom-2.html":["next-steps","request"],"support-phantom-ultra.html":["related","request"],"support-stantsiya-zapisi.html":["related","request"]}
            for old_id in removed_sections.get(filename, []):
                require(page.locator(f"#{old_id}").count() == 1, f"Legacy documentation anchor missing: {old_id}")
                require(page.locator(f"section#{old_id}").count() == 0, f"Redundant documentation block returned: {old_id}")
            require(page.locator("main .hero h1").count() == 1, "Documentation page heading missing")
            if filename == "support-phantom-active.html":
                brochures = page.locator("#brochures .document-brochure-grid")
                require(brochures.locator("article.document-file-card--group").count() == 3, "Three brochure families required")
                require(brochures.locator(".document-edition-row").count() == 6, "All six brochure editions required")
                require(brochures.locator(".document-edition-label").all_text_contents() == ["Версия 1", "Версия 2"] * 3, "Use neutral version labels, not years")
                require(brochures.locator(".document-edition-link").evaluate_all("(els)=>els.every(e=>e.textContent.trim()==='Открыть ↗' && e.hasAttribute('data-search-original-title'))"), "Brochure links must have concise action labels and source aliases")
                require(brochures.locator(".document-edition-row").evaluate_all("(els)=>els.every(e=>{const s=getComputedStyle(e);return parseFloat(s.borderLeftWidth)===0&&parseFloat(s.borderRightWidth)===0&&parseFloat(s.borderBottomWidth)===0&&parseFloat(s.borderRadius)===0})"), "Nested brochure frames must be absent")
                if width > 900:
                    boxes = brochures.locator("article").evaluate_all("(els)=>els.map(e=>({x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y,bottom:e.getBoundingClientRect().bottom,width:e.getBoundingClientRect().width}))")
                    require(len(boxes)==3 and boxes[0]["x"]<boxes[1]["x"]<boxes[2]["x"] and all(abs(b["y"]-boxes[0]["y"])<=1 and abs(b["bottom"]-boxes[0]["bottom"])<=1 and abs(b["width"]-boxes[0]["width"])<=1 for b in boxes), "Brochure cards must share an aligned desktop row")
                else:
                    require(brochures.locator("article").evaluate_all("(els)=>els.every((e,i)=>i===0||e.getBoundingClientRect().top>=els[i-1].getBoundingClientRect().bottom)"), "Brochure cards must stack on narrow viewports")
            if filename == "support-phantom-4.html":
                pair = page.locator(".document-section-pair")
                require(pair.locator("section").evaluate_all("(els)=>els.map(e=>e.id)") == ["maintenance","voip"], "Single-document sections must share a row")
                require(pair.locator(".eyebrow").count() == 0, "Redundant paired section labels remain")
                require(pair.locator("article.document-file-card").count() == 2, "Paired document inventory changed")
                if width > 700:
                    for selector in ("h2","article.document-file-card","h3",".document-file-content > p",".document-file-footer"):
                        boxes = pair.locator(selector).evaluate_all("(els)=>els.map(e=>({x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y,bottom:e.getBoundingClientRect().bottom}))")
                        require(len(boxes)==2 and abs(boxes[0]["y"]-boxes[1]["y"])<=1, f"Paired rows must align: {selector}: {boxes}")
                    cards = pair.locator("article.document-file-card").evaluate_all("(els)=>els.map(e=>({x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y,bottom:e.getBoundingClientRect().bottom}))")
                    require(cards[1]["x"]>cards[0]["x"] and abs(cards[0]["bottom"]-cards[1]["bottom"])<=1, "Paired cards must be symmetric")
                else:
                    cards = pair.locator("article.document-file-card").evaluate_all("(els)=>els.map(e=>({x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y,bottom:e.getBoundingClientRect().bottom}))")
                    require(abs(cards[0]["x"]-cards[1]["x"])<=1 and cards[1]["y"]>cards[0]["bottom"], "Paired sections must stack on mobile")
            require(page.locator(".support-motion-toggle").count() == 0, "Documentation animation toggle must be absent")
            require(page.locator('main section:not(.hero) :is(.related-inline,.related-links) a, main section:not(.hero) a.text-link[href="ip-telephony.html"], main section:not(.hero) a.text-link[href="connection-schemes.html"]').count() == 0, "Redundant related document links returned")
            require(page.locator(".documentation-menu h2").count() == 0 and page.locator(".documentation-menu").get_attribute("aria-label") == "Разделы документации", "Sidebar must omit redundant visual heading but retain accessible name")
            require(page.locator(".documentation-menu a").evaluate_all("(els)=>els.map(e=>e.getAttribute('href'))") == documentation_cycle, "All seven documentation links must be present in the hero")
            require(page.locator(".documentation-menu a[aria-current='page']").get_attribute("href") == filename, "Current documentation page must be highlighted")
            require(nav.locator(".solutions-switcher-label").get_attribute("data-open-site-menu") == "Документация", "Sticky strip must open documentation menu")
            if width > 900:
                require(page.locator(".documentation-menu").bounding_box()["x"] < page.locator(".documentation-copy").bounding_box()["x"], "Documentation menu must be on the left")
                page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
                require(nav.evaluate("(el) => el.getBoundingClientRect().bottom <= innerHeight + 1"), "Documentation navigation strip must fit in the initial desktop viewport")
                require(page.locator(".documentation-hero").evaluate("(el) => parseFloat(getComputedStyle(el).minHeight) <= 460"), "Documentation hero must not retain the 632px minimum")
        if not is_documentation:
            labels = nav.locator(".solutions-switcher-neighbor, .solutions-switcher-label").all_text_contents()
            require(len(set(labels)) == 3, f"Support navigation repeats labels: {labels}")
        require(nav.locator(".solutions-switcher-neighbor--previous").get_attribute("href") == cycle[(pos-1)%len(cycle)], "Previous route mismatch")
        require(nav.locator(".solutions-switcher-neighbor--next").get_attribute("href") == cycle[(pos+1)%len(cycle)], "Next route mismatch")
        require(nav.evaluate("(el) => getComputedStyle(el).position") == "sticky", "Support navigation must be sticky")
        print(f"TRACE {filename} {width}px: sticky before {page.evaluate('''() => {const n=document.querySelector('.support-context-switcher'),h=document.querySelector('.site-header');return {scrollY,remaining:document.documentElement.scrollHeight-innerHeight-scrollY,navTop:n.getBoundingClientRect().top,headerBottom:h.getBoundingClientRect().bottom}}''')}", flush=True)
        nav.evaluate("(el) => window.scrollTo({top: window.scrollY + el.getBoundingClientRect().top - document.querySelector('.site-header').getBoundingClientRect().bottom + 12, behavior: 'instant'})")
        print(f"TRACE {filename} {width}px: sticky after {page.evaluate('''() => {const n=document.querySelector('.support-context-switcher'),h=document.querySelector('.site-header');return {scrollY,remaining:document.documentElement.scrollHeight-innerHeight-scrollY,navTop:n.getBoundingClientRect().top,headerBottom:h.getBoundingClientRect().bottom}}''')}", flush=True)
        print(f"TRACE {filename} {width}px: waiting for sticky nav at browser_qa.py:1296", flush=True)
        page.wait_for_function("""() => {
            const nav = document.querySelector('.support-context-switcher');
            const header = document.querySelector('.site-header');
            return Math.abs(nav.getBoundingClientRect().top - header.getBoundingClientRect().bottom) <= 3;
        }""")
        print(f"TRACE {filename} {width}px: sticky nav ready", flush=True)
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        expected_section = "Документация" if is_documentation else "Поддержка"
        require(page.locator(".site-nav .site-menu--current summary").inner_text().strip() == expected_section if width>1080 else page.locator(".site-mobile-group--current summary").text_content().strip() == expected_section, "Current-section highlight mismatch")
    if filename in {"support.html", "faq.html", "modernization.html", "training.html"}:
        compact = page.locator("main > .hero.support-compact-hero[data-art='faq']")
        require(compact.count() == 1, "Support pages must share compact FAQ artwork")
        require(compact.locator(".support-art-motion").evaluate("el=>getComputedStyle(el).backgroundImage.includes('support-faq-hero.webp')"), "Shared FAQ artwork must actually render")
        require(compact.locator(".support-art-route").count() == 4, "Shared FAQ motion routes must remain")
        require(compact.locator(".support-hero-motion").count() == 0, "Legacy support background must not return")
        geometry = compact.evaluate("""el=>{const s=getComputedStyle(el),b=el.getBoundingClientRect(),c=el.querySelector(':scope > .wrap').getBoundingClientRect();return {minHeight:parseFloat(s.minHeight),height:b.height,top:c.top-b.top,bottom:b.bottom-c.bottom}}""")
        require(geometry["top"] >= 20 and geometry["bottom"] >= 20, f"Hero content must remain fully visible: {geometry}")
        if width >= 901:
            require(abs(geometry["minHeight"] - 460) <= 1, f"Support desktop minimum height must be 460: {geometry}")
            require(geometry["height"] < 632, f"Support hero must be shorter than the previous desktop stage: {geometry}")
        else:
            require(geometry["minHeight"] == 0, "Support mobile hero must follow content")
        if filename == "support.html" and width >= 901:
            require(compact.locator(".support-faq-panel").evaluate("el=>el.getBoundingClientRect().width > el.parentElement.querySelector('.support-hero-copy').getBoundingClientRect().width"), "FAQ panel must be wider than search column")
    if filename == "phantom-home.html":
        require(page.locator(".preview-note").count() == 0, "Homepage approval banner must be removed")
        require(page.locator("main > .hero > .hero-depth").count() == 0, "Rejected squared homepage background must not return")
        require(page.locator(".hero").first.evaluate("el=>getComputedStyle(el).backgroundImage.includes('phantom-home-sectors-v4.svg')"), "Static sectional artwork must be the homepage background")
        require(page.locator(".hero-panel-motion").evaluate("el=>getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)' && getComputedStyle(el,'::after').content==='none'"), "Moving panel layer must not obscure the static image")
        require(page.locator(".hero-panel-motion canvas").count() == 1 and page.locator(".hero-motion-pulse").count() == 4, "Existing panel and signal animation must remain")
        require(page.locator(".hero-adaptive-art").count() == 1, "Adaptive background must remain a single original artwork")
        if not page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches"):
            page.wait_for_function("document.querySelector('.hero-adaptive-art')?.hasAttribute('data-adaptive-ready')", timeout=15000)
            require(page.locator(".hero-adaptive-art linearGradient stop").count() == 24, "All original gradient stops must be retained")
            require(page.locator(".hero-adaptive-art").evaluate("""async el=>{
              const src=new DOMParser().parseFromString(await (await fetch('assets/backgrounds/phantom-home-sectors-v4.svg')).text(),'image/svg+xml');
              const original=new Map([...src.querySelectorAll('linearGradient')].map(g=>[g.id,[...g.querySelectorAll('stop')].map(s=>s.getAttribute('stop-color'))]));
              const changed=[...el.querySelectorAll('linearGradient')].filter(g=>[...g.querySelectorAll('stop')].some((s,i)=>s.getAttribute('stop-color')!==original.get(g.id)[i]));
              return changed.length<=1&&changed.every(g=>g.id===el.dataset.adaptiveSector&&g.id!=='base'&&g.id!=='edge');
            }"""), "Only one conflicting colored stripe may change; all others must retain their exact original colors")
            require(page.locator(".hero-adaptive-art").evaluate("el=>getComputedStyle(el).pointerEvents==='none' && el.nextElementSibling.matches('.hero-motion')"), "Artwork must stay behind the moving panels")

    if filename == "phantom-catalog.html" or filename in documentation_cycle:
        kind = "products" if filename == "phantom-catalog.html" else "documentation"
        wave = page.locator(f'.phantom-landscape[data-landscape="{kind}"] .terrain-wave-node')
        require(wave.count() >= 50, "Mesh wave requires sufficient illuminated vertices")
        if kind == "documentation":
            require(wave.first.evaluate("el=>['rgb(255, 240, 245)','rgb(255, 233, 242)'].includes(getComputedStyle(el).fill)"), "Documentation nodes must have a subtle rose tint")
        else:
            require(wave.first.evaluate("el=>getComputedStyle(el).fill==='rgb(255, 255, 255)'"), "Product nodes must stay white")
        require(wave.evaluate_all("""(els, kind) => {
            const axis = e => kind === 'documentation' ? -Number(e.getAttribute('cy')) : Number(e.getAttribute('cx'));
            const sorted = els.slice().sort((a,b)=>axis(a)-axis(b));
            const times = sorted.map(e=>Number(e.dataset.waveArrival));
            return times.every((t,i)=>Number.isFinite(t)&&(i===0||t>=times[i-1])) &&
                times[0]===0 && times[times.length-1] >= 8 &&
                els.every(e=>getComputedStyle(e).animationName==='phantom-node-wave' || matchMedia('(prefers-reduced-motion: reduce)').matches);
        }""", kind), "Node wave must move upwards in documentation and rightwards in products")
    if filename in documentation_cycle:
        require(page.locator(".phantom-landscape[data-landscape=documentation] .terrain-wire").count() == 1, "Documentation wave landscape missing")
        require(page.locator(".phantom-landscape .land-track").count() == 8 and page.locator(".phantom-landscape .land-signal").count() == 8, "Documentation wave routes missing")
        require(page.locator(".phantom-landscape .doc-route-signal animateMotion").count() == 8, "Documentation signals must use native paced motion")
        require(page.locator(".phantom-landscape .doc-route-signal animateMotion").evaluate_all("""els=>els.every(e=>e.getAttribute('calcMode')==='paced' && parseFloat(e.getAttribute('dur'))>=19.6 && e.getAttribute('path')===e.parentElement.previousElementSibling.getAttribute('d'))"""), "Slower signals must follow the exact original routes")
        require(page.locator(".phantom-landscape .doc-route-signal").first.evaluate("el=>getComputedStyle(el).animationName==='none' && getComputedStyle(el).filter==='none'"), "Moving dash and filter repaint must not return")
        require(page.locator(".support-hero-motion").count() == 0, "Previous documentation background returned")
    if filename == "support.html" or filename in documentation_cycle:
        require(page.locator(".support-search-icon svg").count() == 1, "Search magnifier missing")
        require(page.locator("#support-search-query").get_attribute("placeholder") == ("Поиск по материалам" if filename in documentation_cycle else "Поиск по сайту"), "Search scope placeholder mismatch")
        require(page.locator("#support-request-form").count() == (1 if filename == "support.html" else 0), "Support form must remain only on support")
        require(page.locator(".support-product").count() == (6 if filename in documentation_cycle else 0), "Product documentation catalog must remain only on documentation")
        require(page.locator(".support-hero-actions a").get_attribute("href") == ("support.html#contact" if filename in documentation_cycle else "#contact"), "Support CTA route mismatch")
    if filename == "support.html":
        for anchor in ["general", "versions", "archive", "commercial"]:
            require(page.locator(f'a[href="faq.html#{anchor}"]').count() >= 1,
                    f"Support hub missing FAQ route {anchor}")



class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.refs.append((key, attrs[key]))


def check_local_links():
    """Check local HTML/CSS/JS assets and fragment anchors across all root pages."""
    files = sorted(ROOT.glob("*.html"))
    parsed = {}
    for filename in files:
        parser = LinkParser()
        parser.feed(filename.read_text(encoding="utf-8"))
        parsed[filename.resolve()] = parser
    broken = []
    checked = 0
    for file, parser in parsed.items():
        for _kind, ref in parser.refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc or ref.startswith("//"):
                continue
            if url.path:
                target = (ROOT / unquote(url.path.lstrip("/"))).resolve() if url.path.startswith("/") else (file.parent / unquote(url.path)).resolve()
            else:
                target = file
            if not target.is_file():
                # Directory-only links can be valid routes when served by a web server.
                if target.is_dir() or (not url.path and not url.fragment):
                    continue
                broken.append(f"{file.name}: missing target {ref}")
                continue
            checked += 1
            if url.fragment and target.suffix.lower() in (".html", ".htm"):
                if target in parsed and unquote(url.fragment) not in parsed[target].ids:
                    broken.append(f"{file.name}: broken anchor {ref}")
    print(f"LINK AUDIT: {len(files)} HTML pages, {checked} local references, {len(broken)} broken", flush=True)
    for item in broken[:100]:
        ERRORS.append(item)
        print("BROKEN LINK", item, flush=True)



def verify_original_assets():
    manifest_path = ROOT / "assets/original-asset-manifest.json"
    require(manifest_path.is_file(), "Original asset manifest not present")
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(len(entries) == 11, f"Expected 11 verified originals, got {len(entries)}")
    pdfs = [e for e in entries if e['path'].endswith('.pdf')]
    pngs = [e for e in entries if e['path'].endswith('.png')]
    require(len(pdfs) == 5 and len(pngs) == 6,
            f'Expected 5 award PDFs and 6 letter PNGs; got {len(pdfs)}, {len(pngs)}')
    require(len({e['path'] for e in entries}) == 11,
            'Duplicate original asset manifest paths')
    import hashlib
    for entry in entries:
        path = ROOT / entry["path"]
        require(path.is_file(), f"Missing original: {entry['path']}")
        data = path.read_bytes()
        magic = b"%PDF-" if path.suffix == ".pdf" else bytes.fromhex("89504e470d0a1a0a")
        require(data.startswith(magic), f"Not a valid original: {path}")
        require(len(data) == entry["bytes"], f"Size mismatch: {path}")
        require(hashlib.sha256(data).hexdigest() == entry["sha256"], f"Hash mismatch: {path}")
    print("ORIGINAL ASSETS: 5 PDF and 6 PNG, signatures and SHA256 verified", flush=True)


def inspect_mobile_footer_logos(page, width: int):
    """Check visible logo artwork, not only its untransformed anchor layout."""
    if width != 375:
        return
    boxes = page.evaluate("""() => {
        const anchors = [...document.querySelectorAll(
            '#site-footer .footer-logo-band .footer-logos > a'
        )];
        return anchors.map(a => {
            const img = [...a.querySelectorAll('img')].find(i => {
                const r = i.getBoundingClientRect();
                return getComputedStyle(i).display !== 'none' && r.width > 0;
            });
            if (!img) return null;
            const r = img.getBoundingClientRect();
            return {left: r.left, right: r.right, top: r.top, bottom: r.bottom};
        });
    }""")
    require(len(boxes) == 4 and all(box is not None for box in boxes),
            "Four responsive brand logos should remain visible")
    for i, rect in enumerate(boxes):
        require(rect["left"] >= -1 and rect["right"] <= width + 1,
                f"Mobile footer logo {i+1} clips outside viewport: {rect}")
        if i:
            require(rect["left"] >= boxes[i-1]["right"] - 1,
                    f"Mobile footer logos {i} and {i+1} overlap")


def main():
    require(len(PAGES) == len(set(PAGES)),
            "Duplicate HTML pages in browser QA matrix")
    check_local_links()
    verify_original_assets()
    verify_legacy_archives()
    handler = partial(QuietHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    SHOTS.mkdir(exist_ok=True)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
            try:
                redirect_page = browser.new_page()
                try:
                    redirect_page.goto(base + "attestation-fsk-ees.html", wait_until="domcontentloaded")
                    redirect_page.wait_for_url(base + "certificates.html#rosseti", timeout=10000)
                    require(redirect_page.locator("#rosseti h2").is_visible(), "Retired attestation URL must reach the documents")
                finally:
                    redirect_page.close()
                selected_width = os.environ.get("PHANTOM_QA_WIDTH")
                viewports = [vp for vp in VIEWPORTS if str(vp[0]) == selected_width] if selected_width else VIEWPORTS
                require(viewports, f"Unknown PHANTOM_QA_WIDTH: {selected_width}")
                for width, height in viewports:
                    for theme in THEMES:
                        context = browser.new_context(
                            viewport={"width": width, "height": height},
                            device_scale_factor=1,
                            reduced_motion="reduce",
                        )
                        context.add_init_script(f"""if (!localStorage.getItem('mdis-theme')) {{
                            localStorage.setItem('mdis-theme','{theme}');
                        }}""")
                        page = context.new_page()
                        for filename in PAGES:
                            errors = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            ident = f"{filename} {width}px {theme}"
                            try:
                                if filename == "contacts.html":
                                    page.route(OFFICE_TILE_URL, fulfill_office_tile)
                                response = page.goto(base + quote(filename), wait_until="load", timeout=25000)
                                require(response is not None and response.status == 200, "HTML returned non-200")
                                if page.locator(".mdis-cookie-banner:not([hidden]) [data-choice=necessary]").count():
                                    page.locator(".mdis-cookie-banner [data-choice=necessary]").click()
                                    require(page.locator(".mdis-cookie-banner").is_hidden(), "Necessary-only cookie choice must hide banner")
                                require(page.locator("h1").count() == 1, "Missing or duplicated H1")
                                require(page.locator('meta[name="robots"]').get_attribute("content")
                                        == "noindex, nofollow", "Preview noindex missing")
                                if errors:
                                    raise AssertionError("JavaScript pageerror: " + "; ".join(errors))
                                metrics = page.evaluate("""() => ({
                                    viewport: document.documentElement.clientWidth,
                                    scroll: document.documentElement.scrollWidth,
                                    body: document.body.scrollWidth
                                })""")
                                require(metrics["scroll"] <= metrics["viewport"] + 2
                                        and metrics["body"] <= metrics["viewport"] + 2,
                                        f"Horizontal overflow: {metrics}")
                                broken = page.evaluate("""() => [...document.images]
                                    .filter(i => i.complete && i.naturalWidth === 0 &&
                                       new URL(i.src).origin === location.origin)
                                    .map(i => i.getAttribute('src'))""")
                                require(not broken, f"Broken local images: {broken}")
                                assert_theme(page, theme)
                                inspect_nav(page, filename, width)
                                if filename != "migration-progress.html":
                                    inspect_mobile_footer_logos(page, width)
                                inspect_active_underline_hover(page, filename, width)
                                if filename == "contacts.html":
                                    scene = page.locator("main > .hero .contacts-hero-scene")
                                    require(scene.count() == 1 and scene.locator("svg").count() == 1
                                            and scene.locator(".contact-wave-node").count() == 290
                                            and scene.locator(".contact-flow-core").count() == 3,
                                            "Approved vector contact hero (PRs #318–323) missing")
                                    require(scene.get_attribute("data-active") is None,
                                            "Contact hero motion must pause under reduced-motion")
                                if filename in ("news.html", "articles.html"):
                                    expected_asset = "news-hero-original-20261117.webp"
                                    hero_bg = page.locator("main > .hero").evaluate(
                                        "(el) => getComputedStyle(el).backgroundImage")
                                    require(expected_asset in hero_bg,
                                            f"{filename}: original background overridden by shared CSS: {hero_bg}")
                                    image_ok = page.evaluate("""async (fileName) => {
                                        const picture = new Image();
                                        picture.src = "assets/backgrounds/" + fileName;
                                        try {
                                            await picture.decode();
                                            return picture.naturalWidth >= 1600 && picture.naturalHeight >= 880;
                                        } catch { return false; }
                                    }""", expected_asset)
                                    require(image_ok,
                                            f"{filename}: original WebP background not loaded or damaged")
                                if filename == "phantom-home.html":
                                    require(page.locator('.contact-area #contact-form').count() == 1,
                                            "Homepage must retain its original engineer consultation form")
                                elif filename in {"support.html", "support-consent.html", "news.html", "articles.html", "history.html", "clients.html", "reviews.html", "partners.html", "rewards.html", "privacy-policy.html", "cookie-policy.html"} or (filename.startswith("news-") and not filename.startswith("news-article-")):
                                    require(page.locator("main > section.site-consultation").count() == 0,
                                            "Pages excluded by context must not inject a commercial engineer consultation")
                                    require(page.locator('script[src*="site-consultation.js"]').count() == 0,
                                            "Contextually inappropriate consultation script must not be loaded")
                                elif filename == "training.html":
                                    require(page.locator("main > section.site-consultation.training-form").count() == 1,
                                            "Training must retain its own consultation section")
                                    require(page.locator("main > section.site-consultation.training-form form").count() == 1,
                                            "Training must retain its own request form")
                                elif filename != "migration-progress.html":
                                    require(page.locator('main > section.site-consultation').count() == 1,
                                            "Consultation-enabled page must retain its shared engineer consultation section")
                                    require(page.locator('main > section.site-consultation').is_visible(),
                                            "Shared engineer consultation is hidden")
                                    require(page.locator('#site-consultation-form').count() == 1,
                                            "Shared engineer consultation form is missing")
                                    consultation = page.locator("main > section.site-consultation")
                                    require(consultation.get_attribute("data-sc-transition-ready") is not None,
                                            "Shared consultation must classify the previous visible background")
                                    require(consultation.evaluate("""e=>{
                                      const s=getComputedStyle(e),soft=e.hasAttribute('data-sc-after-soft');
                                      return soft?s.borderTopWidth==='1px'&&s.backgroundImage.includes('160px'):s.borderTopWidth==='0px'&&!s.backgroundImage.includes('160px');
                                    }"""), "Only gray-to-consultation seams receive the subtle separator and top tint")
                                    if filename == "modernization.html":
                                        print(f"TRACE {filename} {width}px: consultation seam {consultation.evaluate('''e=>{const p=e.previousElementSibling;return {soft:e.hasAttribute('data-sc-after-soft'),previous:p?.tagName,previousClass:p?.className,previousBackground:p?getComputedStyle(p).backgroundImage:null,previousColor:p?getComputedStyle(p).backgroundColor:null,explicit:document.querySelectorAll('[data-sc-preceding]').length}}''')}", flush=True)
                                        require(consultation.get_attribute("data-sc-after-soft") is not None,
                                                "Gray preceding sections must get a distinct consultation seam")
                                    if filename == "faq.html":
                                        require(consultation.get_attribute("data-sc-after-soft") is None,
                                                "White FAQ preceding section must keep the original seam")
                                if filename == "certificates.html":
                                    for href in ["attestation-fsk-ees.html", "news.html#news-minprom", "atom-energy.html", "stantsiya-zapisi.html"]:
                                        require(page.locator(f'main a[href="{href}"]').count() == 0, f"Unrequested related link remains: {href}")
                                    require(page.locator('main #contact, main .contact-actions, #types a[href="#contact"]').count() == 0, "Removed document request still present")
                                    pdfs = page.locator('main a[href^="https://mdis.ru/upload/iblock/"][href$=".pdf"]')
                                    require(pdfs.count() == 19, "All 19 original PDF documents must remain on this page")
                                    require(pdfs.evaluate_all("els=>els.map(e=>e.getAttribute('href'))") == ["https://mdis.ru/upload/iblock/fe0/fe011e81cdc173b24a19d89d5808a880.pdf","https://mdis.ru/upload/iblock/5d9/5d9f32868d72f539b126def834e9286e.pdf","https://mdis.ru/upload/iblock/41b/41bdcc4c357f3b4ccb472abb37f743ca.pdf","https://mdis.ru/upload/iblock/b54/8rbgykiga4ymrd938tx04asvy6hcs0qy.pdf","https://mdis.ru/upload/iblock/f71/frml4uarwusvxblrgjqjw94yyd5xqppo.pdf","https://mdis.ru/upload/iblock/b9f/b9ff3efe9e2e586ee2a742af52320d48.pdf","https://mdis.ru/upload/iblock/47b/47b8d56e6cd2d49a307bd71a24a58ba1.pdf","https://mdis.ru/upload/iblock/3cc/3cc9a8dd1831a74bfc5f86e8761306df.pdf","https://mdis.ru/upload/iblock/985/985df4129f4bd2aecfb091594987dfad.pdf","https://mdis.ru/upload/iblock/582/58200aacefd24962b3cdade4dfd621a0.pdf","https://mdis.ru/upload/iblock/592/59268aa0052ed61e5cc370b940282a69.pdf","https://mdis.ru/upload/iblock/bfc/bfc30a88e75d6246b82c462189c2a899.pdf","https://mdis.ru/upload/iblock/99e/99ea840402b07382543d836c3952e4c0.pdf","https://mdis.ru/upload/iblock/a39/a39e6ca9f46f2d8b70fa67f1df0c30e0.pdf","https://mdis.ru/upload/iblock/dff/dff33a58a90211ff68ec95ce6311285f.pdf","https://mdis.ru/upload/iblock/11f/11ff038dfa7ca4b4b1b3f932b0c3437e.pdf","https://mdis.ru/upload/iblock/e35/e35bfffe9761ec67923cd5e0c8f4876c.pdf","https://mdis.ru/upload/iblock/dbc/dbca74aa76d559bde0e9a9a8cdf137b8.pdf","https://mdis.ru/upload/iblock/f05/f056e3ce7a2e74c594c628670b65586f.pdf"], "Original PDF order or URL changed")
                                    labels = pdfs.evaluate_all("es=>es.map(e=>e.getAttribute('aria-label'))")
                                    require(all(labels) and len(set(labels)) == 19, "PDF accessible names must be unique")
                                    require(page.locator("#diplomas article.review-card").count() == 5, "Diplomas must be present on the original page")
                                    require(page.locator("#types .document-index a").evaluate_all("els=>els.map(e=>e.getAttribute('href'))") == ["#rosseti","#certificates","#software-registration","#licenses","#diplomas","#software-register"], "Document index must preserve original five groups and registry")
                                    require(page.locator("main .hero-facts, main .doc-head, main .status, main .doc-meta, main .doc-kind").count() == 0, "Redundant certificate dates and metadata returned")
                                    require(page.locator("main article.doc").count() == 4 and page.locator("main article.review-card").count() == 16, "Preserve three attestation cards, registry card and all 16 gallery documents")
                                    require(page.locator("main article.doc").evaluate_all("es=>es.every(e=>['H3,P,A','H3,A','H3,P,SPAN,A','H3,SPAN,A','P,H3,P,SPAN,A','P,H3,P,A'].includes(Array.from(e.children).map(c=>c.tagName).join(',')) && Array.from(e.children).filter(c=>c.tagName==='SPAN').every(c=>c.classList.contains('doc-deadline')))"), "Certificate cards must contain title, optional source subtitle/deadline and document action")
                                    require(page.locator("main article.doc a.doc-link").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().height>=44)"), "Document action too small or hidden")
                                    require([" ".join(x.split()) for x in page.locator("#software-register .doc > :is(p,h3)").all_text_contents()] == ["Запись № 3128", "ПО «ФАНТОМ»", "Правообладатель: ООО «МД Информационные Системы»"], "Registry card must match approved wording and hierarchy")
                                    require([" ".join(x.split()) for x in page.locator("main .doc-deadline").all_text_contents()] == ["до 05.09.2029"], "Keep attestation deadline only; no duplicated gallery dates")
                                    require("срок действия" not in page.locator("main").inner_text().lower(), "Redundant validity wording")
                                    require(" ".join(page.locator("#minprom h3").inner_text().split()) == "Министерство промышленности и торговли РФ (Минпромторг)", "Official name and abbreviation must remain together")
                                    require(page.locator("#rosseti .doc-deadline").evaluate_all("""es=>es.every(e=>{const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect(),card=e.parentElement.matches('.doc'),heading=e.parentElement.querySelector(card?'h3':'h2').getBoundingClientRect();return Math.abs(p.right-r.right-(card?1:0))<2 && Math.abs(r.top-p.top-(card?1:0))<2 && getComputedStyle(e).clipPath.startsWith('polygon(') && r.left>=p.left && (card?r.bottom<=heading.top:heading.right<=r.left) && parseFloat(getComputedStyle(e).fontSize)<parseFloat(getComputedStyle(e.parentElement).fontSize)})"""), "Deadline corner labels must join the card contour without overlapping titles")
                                    require("Следующая проверка" not in page.locator("#rosseti").inner_text(), "Do not reinterpret source validity deadline")
                                    require("Соответствие МЦКРС «Фантом» техническим требованиям ПАО «Россети» до 05.09.2029" in " ".join(page.locator("#rosseti article.doc").first.inner_text().split()), "Source validity wording changed")
                                    require(page.locator("#archive .review-letter[href$='.pdf']").is_visible(), "Historical certificate must open directly without an accordion")
                                    require(page.locator("main .certificate-gallery .review-section-head h2").count() == 4, "All four galleries must use the shared heading pattern")
                                    require([page.locator("#"+s+" .review-card").count() for s in ["certificates","software-registration","licenses","diplomas"]] == [6,3,2,5], "Source document groups or order changed")
                                    require(page.locator(".certificate-gallery .review-letter img").evaluate_all("async es=>(await Promise.all(es.map(async e=>{try{e.loading='eager';await e.decode();return e.naturalWidth>0&&e.naturalHeight>0}catch{return false}}))).every(Boolean)"), "All sixteen local document previews must load")
                                    require(page.locator(".certificate-gallery .review-grid").evaluate_all("es=>es.every(e=>getComputedStyle(e).gridTemplateColumns.split(' ').length===(innerWidth>1080?3:innerWidth>650?2:1))"), "Gallery must use three/two/one responsive columns")
                                    require(page.locator(".certificate-gallery .review-caption").evaluate_all("es=>es.every(e=>e.children.length===1&&e.firstElementChild.tagName==='H3')"), "Gallery captions contain titles only")
                                    require(page.locator(".certificate-gallery .review-caption h3").evaluate_all("es=>es.every(e=>!/[«»]/.test(e.textContent)&&!e.textContent.includes('2004'))"), "Gallery titles must not contain redundant quotation marks or diploma year")
                                    require(page.locator(".certificate-gallery .review-grid").evaluate_all("async gs=>{for(const g of gs){const es=[...g.querySelectorAll('img')];await Promise.all(es.map(e=>{e.loading='eager';return e.decode()}));const hs=es.map(e=>e.getBoundingClientRect().height);if(Math.max(...hs)-Math.min(...hs)>2||!es.every(e=>Math.abs(e.getBoundingClientRect().width/e.getBoundingClientRect().height-e.naturalWidth/e.naturalHeight)<.015))return false;}return true}"), "Document images must have equal actual height and preserve intrinsic aspect ratio")
                                    require(page.locator(".certificate-gallery .review-letter[target], .certificate-gallery .review-letter[data-native-pdf], .certificate-gallery .certificate-pdf-count").count() == 0, "No new-tab behavior or PDF count labels in galleries")
                                    require(page.locator(".certificate-gallery .review-letter[data-viewer-pages]").count() == 16, "Every gallery document must open in the shared-style viewer")
                                    require(page.locator(".certificate-gallery .review-letter").evaluate_all("es=>es.every(e=>e.dataset.viewerPages.split(' ').length===Number(e.closest('.review-card').dataset.sourcePages)&&e.dataset.viewerPages.split(' ')[0]===e.querySelector('img').getAttribute('src'))&&es.reduce((n,e)=>n+e.dataset.viewerPages.split(' ').length,0)===31"), "All 31 pages and source order must be present")
                                    require(page.locator(".certificate-gallery .review-letter").evaluate_all("async es=>(await Promise.all(es.flatMap(e=>e.dataset.viewerPages.split(' ')).map(async src=>{const im=new Image();im.src=src;try{await im.decode();return im.naturalWidth>0&&im.naturalHeight>0}catch{return false}}))).every(Boolean)"), "All local document pages must decode")
                                    trigger=page.locator("#minprom .review-letter")
                                    trigger.scroll_into_view_if_needed()
                                    trigger.evaluate("e=>e.click()")
                                    viewer=page.locator("dialog.client-viewer")
                                    require(viewer.is_visible(), "Multipage registry extract must open fullscreen in the same page")
                                    image=viewer.locator("img")
                                    for page_no in range(1,4):
                                        image.evaluate("el=>el.decode()")
                                        require(viewer.locator(".client-viewer-counter").inner_text()==f"{page_no} / 3", "Viewer page position is incorrect")
                                        print(f"TRACE {filename} {width}px: certificate fit page={page_no} {image.evaluate('''e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return {naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight,imageWidth:a.width,imageHeight:a.height,frameClientWidth:f.clientWidth,frameClientHeight:f.clientHeight,frameWidth:b.width,frameHeight:b.height}}''')}", flush=True)
                                        require(image.evaluate("e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect();return Math.abs(a.width-f.clientWidth)<3||Math.abs(a.height-f.clientHeight)<3}"), "Every page must use maximum fit")
                                        before=image.bounding_box()["width"]
                                        viewer.locator(".client-viewer-plus").click()
                                        require(image.bounding_box()["width"]>before, "Plus must enlarge the selected page")
                                        require(image.evaluate("e=>{const f=e.closest('.client-viewer-frame'),a=e.getBoundingClientRect(),b=f.getBoundingClientRect();return Math.abs(a.left+a.width/2-b.left-f.clientLeft-f.clientWidth/2)<3}"), "Zoom must stay horizontally centered")
                                        viewer.locator(".client-viewer-minus").click()
                                        require(abs(image.bounding_box()["width"]-before)<2, "Minus must restore fit")
                                        if page_no<3:
                                            viewer.locator(".client-viewer-next").click()
                                    require(viewer.locator(".client-viewer-next").is_disabled(), "Last page boundary must be enforced")
                                    viewer.locator(".client-viewer-prev").click()
                                    image.evaluate("el=>el.decode()")
                                    require(viewer.locator(".client-viewer-counter").inner_text()=="2 / 3", "Previous page control failed")
                                    image.click()
                                    require(not viewer.is_visible(), "Repeat click must close the viewer")
                                    trigger=page.locator("#declarations .review-letter")
                                    trigger.evaluate("e=>e.click()")
                                    image=viewer.locator("img")
                                    image.evaluate("el=>el.decode()")
                                    require(viewer.is_visible() and viewer.locator(".client-viewer-counter").inner_text()=="1 / 1", "Single-page document must use the same viewer")
                                    require(viewer.locator(".client-viewer-prev").is_disabled() and viewer.locator(".client-viewer-next").is_disabled(), "Single-page navigation boundaries")
                                    viewer.locator(".client-viewer-close").click()

                                if filename == "phantom-home.html":
                                    switcher = page.locator("a.solutions-switcher-label")
                                    require(switcher.count() == 1, "Solutions hub link is missing or duplicated")
                                    require(switcher.get_attribute("href") == "phantom-home.html#industries" and switcher.get_attribute("data-open-site-menu") == "Решения",
                                            "Solutions link must open the menu with a homepage fallback")
                                    require(page.locator("#industries").count() == 1,
                                            "Homepage industries section must remain available")
                                    require(page.locator("#trust + #faq + #contact").count() == 1, "Home FAQ must follow attestation and precede consultation")
                                    require(page.locator("#faq .home-faq-grid a").evaluate_all("els=>els.map(e=>[e.getAttribute('href'),e.textContent.replace(/\\s+/g,' ').trim()])") == [["faq.html#general","Общие вопросы"],["faq.html#versions","Версии и установка"],["faq.html#telephony","Подключение к АТС"],["faq.html#archive","Хранение записей"],["faq.html#security","Доступ и безопасность"],["faq.html#updates","Обновление и поддержка"],["faq.html#commercial","Коммерческие вопросы"]], "Home FAQ categories differ from FAQ page")
                                    geometry = page.locator("#faq .home-faq-grid").evaluate("""nav=>{const r=nav.getBoundingClientRect();const rows={};for(const a of nav.children){const b=a.getBoundingClientRect();(rows[Math.round(b.top)]??=[]).push({left:b.left,right:b.right});}return {left:r.left,right:r.right,rows:Object.values(rows)};}""")
                                    require([len(row) for row in geometry["rows"]] == ([4,3] if width>900 else [2,2,2,1] if width>420 else [1]*7), "Home FAQ grid row counts")
                                    require(all(abs(row[0]["left"]-geometry["left"])<2 and abs(row[-1]["right"]-geometry["right"])<2 for row in geometry["rows"]), "Home FAQ rows must fill width")
                                if filename == "support-stantsiya-zapisi.html":
                                    require(page.locator('main a[href="faq.html"]').count() >= 1,
                                            "Station support FAQ link is missing")
                                    require(page.locator('main a[href$=".pdf"]').count() == 2,
                                            "Station support must expose two local PDF originals")
                                if filename in {"privacy-policy.html", "cookie-policy.html"}:
                                    require(page.locator("main .site-consultation, #site-consultation-form, link[href*='site-consultation.css'], main .legal-foot, main .related-policy").count() == 0,
                                            "Legal documents must not contain commercial consultation or repeated footer blocks")
                                    hero = page.locator("main > .hero.legal-hero.support-art-hero[data-art='certificates']")
                                    require(hero.count() == 1, "Legal page must use the compact corporate hero")
                                    require(hero.locator(".support-art-motion").evaluate("el=>getComputedStyle(el).backgroundImage.includes('support-certificates-hero.webp')"),
                                            "Legal page must share the corporate artwork")
                                    require(hero.locator("h1").count() == 1 and hero.locator("h1").evaluate("el=>getComputedStyle(el).fontWeight==='750'"),
                                            "Legal heading must match the corporate hierarchy")
                                    require(hero.locator("h1").evaluate("el=>parseFloat(getComputedStyle(el,'::after').width)>0"),
                                            "Legal heading must retain the red accent")
                                    require(hero.bounding_box()["height"] < 400, "Legal hero must remain compact")
                                    require(page.locator("main > .legal-document").count() == 1,
                                            "Legal page must retain the shared document column")
                                    require(page.locator(".legal-index a").evaluate_all("els=>els.every(e=>document.getElementById(e.hash.slice(1)))"),
                                            "All legal contents anchors must resolve")
                                if filename == "privacy-policy.html":
                                    require(page.locator("article.policy-content section.policy-section").count() == 8,
                                            "Privacy policy must retain eight legal sections")
                                    require(page.locator("article.policy-content p.clause").count() == 22,
                                            "Privacy policy must retain 22 legal clauses")
                                    require(page.locator('article.policy-content a[href="cookie-policy.html"]').count() >= 2,
                                            "Privacy policy must link locally to cookie policy")
                                if filename == "cookie-policy.html":
                                    require(page.locator("main section.legal-section").count() == 8,
                                            "Cookie policy must retain eight legal sections")
                                    require(page.locator('main nav.legal-index a[href^="#policy-section-"]').count() == 8,
                                            "Cookie policy contents links must cover all eight sections")
                                    require(page.locator('main a[href="privacy-policy.html"]').count() >= 1,
                                            "Cookie policy must link locally to privacy policy")
                                if filename == "migration-progress.html":
                                    rows = page.locator("tr.page-row")
                                    require(rows.count() == 53, "Migration registry must list exactly 53 actual site pages")
                                    page_numbers = page.locator("tr.page-row .page-number").all_text_contents()
                                    require(sorted(page_numbers) == [f"{i:02d}" for i in range(1, 58) if i not in (2, 3, 15, 57)],
                                            "Registry must preserve stable identifiers except retired pages 02, 03, 15 and 57")
                                    require(page.locator(".group-index").count() == 0,
                                            "Section headings should not display ordinal numbers")
                                    require(page.locator(".group-row th[colspan='7']").count() == 11,
                                            "Eleven actual site categories must span seven table columns")
                                    expected_groups = [["Основные разделы",["01","49"]],["Решения – по отраслям",["07","13","08","09","14","11","12","10"]],["Решения – по задачам",["17","18","19","20","21","36"]],["Продукты – каталог и оборудование",["16","24","27","28","29","30","25"]],["Продукты – программное обеспечение",["33","26","34","35"]],["Продукты – специализированные комплексы",["31","32","22"]],["Документация",["43","42","41","40","44","45","23"]],["Поддержка",["39","05","37","38"]],["Компания",["06","52","47","48","46","53","50","51"]],["Публикации",["04","54"]],["Юридические документы",["55","56"]]]
                                    actual_groups = page.locator("tbody[data-section]").evaluate_all("(els) => els.map(el => [el.dataset.section, [...el.querySelectorAll('.page-number')].map(n => n.textContent.trim())])")
                                    require(actual_groups == expected_groups, "Registry groups and their stable IDs must match the navigation classification")
                                    group_counts = page.locator("tbody[data-section]").evaluate_all("(els) => els.map(el => [Number(el.querySelector('.group-count').textContent), el.querySelectorAll('.page-row').length])")
                                    require(all(a == b for a, b in group_counts), "Every group counter must match its actual rows")
                                    require(page.locator('tbody[data-section="Архивные HTML-дубли"]').count() == 0,
                                            "Historical duplicate category must be completely absent")
                                    require(page.locator('[data-legacy]').count() == 0,
                                            "Historical duplicate attributes must not appear in the progress table")
                                    filter_counts = page.locator('.filter-count').all_text_contents()
                                    require(filter_counts == ["53", "27", "13", "13"],
                                            "Filters must count only the 53 relevant pages")
                                    metric_values = page.locator(".metrics .metric").all_text_contents()
                                    require(len(metric_values) == 5
                                            and "53" in metric_values[0] and "Страниц сайта" in metric_values[0]
                                            and "27" in metric_values[1] and "Готовы" in metric_values[1]
                                            and "13" in metric_values[2] and "В работе" in metric_values[2]
                                            and "26" in metric_values[3] and "Не готовы" in metric_values[3]
                                            and "50,9%" in metric_values[4] and "Готовность сайта" in metric_values[4],
                                            "Migration dashboard must show all four current summary metrics")
                                    require(page.locator(".metric--not-ready").get_attribute("title") == "13 страниц в работе и 13 без статуса готовности",
                                            "Not-ready total must include active and unassigned pages")
                                    ready_metric_color = page.locator(".metric--ready strong").evaluate("(el) => getComputedStyle(el).color")
                                    ready_check_color = page.locator(".check.ready").first.evaluate("(el) => getComputedStyle(el).color")
                                    require(ready_metric_color == ready_check_color,
                                            "Ready counter must match the green completion checkmarks")
                                    work_metric_color = page.locator(".metric--in-work strong").evaluate("(el) => getComputedStyle(el).color")
                                    require(work_metric_color != ready_metric_color,
                                            "In-progress counter must remain visually distinct from ready counter")
                                    if page.locator(".work-status").count():
                                        work_label_color = page.locator(".work-status").first.evaluate("(el) => getComputedStyle(el).color")
                                        require(work_metric_color == work_label_color,
                                                "In-progress counter must match the yellow work status")
                                    neutral_metric_color = page.locator(".metrics .metric").first.locator("strong").evaluate("(el) => getComputedStyle(el).color")
                                    not_ready_metric_color = page.locator(".metric--not-ready strong").evaluate("(el) => getComputedStyle(el).color")
                                    require(neutral_metric_color == not_ready_metric_color,
                                            "Totals must remain visually neutral")
                                    require(page.locator("footer.footer").count() == 0,
                                            "Progress registry must not render the site footer")
                                    require(page.locator(".site-consultation").count() == 0,
                                            "Progress registry must not display an engineer consultation form")
                                    require(page.locator('script[src*="site-consultation.js"]').count() == 0,
                                            "Progress registry must not load consultation injection")
                                    require(page.locator("header.site-header").count() == 1,
                                            "Progress registry must preserve the shared site header")
                                    header_titles = page.locator(".registry thead th").all_text_contents()
                                    require(header_titles == ["№", "Страница", "Старый сайт", "Новый сайт", "Код", "Перенесена", "Статус"],
                                            "Migration comparison table must have seven clear column names")
                                    ready_rows = page.locator('tr.page-row[data-ready="true"]')
                                    require(ready_rows.count() == 27,
                                            "Only twenty-seven agreed pages must be ready")
                                    ready_files = ready_rows.locator(".page-file").all_text_contents()
                                    require(set(ready_files) == {"company.html", "phantom-home.html", "contacts.html", "electroenergetika.html", "news.html", "support.html", "faq.html", "connection-schemes.html", "certificates.html", "support-phantom-4.html", "support-phantom-cross.html", "support-phantom-active.html", "support-phantom-2.html", "support-phantom-ultra.html", "support-stantsiya-zapisi.html", "requisites.html", "articles.html", "history.html", "clients.html", "reviews.html", "partners.html", "rewards.html", "modernization.html", "training.html", "phantom-catalog.html", "privacy-policy.html", "cookie-policy.html"},
                                            "Ready flags must match the twenty-seven owner-approved pages")
                                    require(ready_rows.locator(".check.ready").count() == 27,
                                            "Each ready page must have a visible checkmark")
                                    require(ready_rows.locator(".ready-status").count() == 27,
                                            "Each finished page needs a textual ready status")
                                    require(all(text.strip() == "✓Готово" for text in ready_rows.locator(".ready-status").all_text_contents()),
                                            "Ready statuses must display a green check followed by the word Готово")
                                    require(page.locator(".registry thead th.status-heading").inner_text() == "Статус",
                                            "The most important status column must be visibly highlighted")
                                    status_header_style = page.locator(".registry thead th.status-heading").evaluate(
                                        "(el) => ({background: getComputedStyle(el).backgroundColor, weight: parseFloat(getComputedStyle(el).fontWeight), shadow: getComputedStyle(el).boxShadow})")
                                    standard_header_style = page.locator(".registry thead th").first.evaluate(
                                        "(el) => ({background: getComputedStyle(el).backgroundColor, weight: parseFloat(getComputedStyle(el).fontWeight)})")
                                    require(status_header_style["background"] == standard_header_style["background"]
                                            and status_header_style["weight"] > standard_header_style["weight"]
                                            and status_header_style["shadow"] != "none",
                                            "Status heading must be prominent but share the table header background")
                                    status_cell = ready_rows.first.locator('td[data-label="Статус"]')
                                    status_cell_background = status_cell.evaluate("(el) => getComputedStyle(el).backgroundColor")
                                    ordinary_cell_background = ready_rows.first.locator('td[data-label="Код"]').evaluate("(el) => getComputedStyle(el).backgroundColor")
                                    require(status_cell_background == ordinary_cell_background,
                                            "Status cells must share row backgrounds so the column is not visually detached")
                                    ready_pill_background = ready_rows.first.locator(".ready-status").evaluate("(el) => getComputedStyle(el).backgroundColor")
                                    require(ready_pill_background != status_cell_background,
                                            "Ready labels must remain distinct compact status pills")
                                    if width > 900:
                                        status_separator = float(status_cell.evaluate("(el) => getComputedStyle(el).borderLeftWidth").replace("px", ""))
                                        status_right_separator = float(status_cell.evaluate("(el) => getComputedStyle(el).borderRightWidth").replace("px", ""))
                                        header_left = float(page.locator(".registry thead th.status-heading").evaluate("(el) => getComputedStyle(el).borderLeftWidth").replace("px", ""))
                                        header_right = float(page.locator(".registry thead th.status-heading").evaluate("(el) => getComputedStyle(el).borderRightWidth").replace("px", ""))
                                        ordinary_separator = float(ready_rows.first.locator('td[data-label="Код"]').evaluate("(el) => getComputedStyle(el).borderLeftWidth").replace("px", ""))
                                        title_separator = float(ready_rows.first.locator('th[scope="row"]').evaluate("(el) => getComputedStyle(el).borderLeftWidth").replace("px", ""))
                                        require(ordinary_separator == 1 and title_separator == 1
                                                and status_separator == 3 and status_right_separator == 3
                                                and header_left == 3 and header_right == 3,
                                                "Columns need thin 1px separators and 3px borders on both sides of Status")
                                    else:
                                        require(status_cell.evaluate("(el) => getComputedStyle(el).borderLeftWidth") in ("0px", "0"),
                                                "Mobile cards must not have a separating vertical border")

                                    require(page.locator('a.link.old.row-action').count() == 53,
                                            "All 53 site pages must have an old-site action")
                                    require(page.locator('a.link.stage.row-action').count() == 53,
                                            "Every canonical row must have a new-site action")
                                    require(page.locator('a.link.github.row-action').count() == 53,
                                            "All 53 site pages must have a code action")
                                    require(page.locator('a.link.old').first.inner_text().startswith("Открыть"),
                                            "Old-site links must use an action label")
                                    require(page.locator('a.link.stage').first.inner_text().startswith("Открыть"),
                                            "New-site links must use an action label")
                                    require(page.locator('a.link.github').first.inner_text().startswith("Посмотреть"),
                                            "Code links must use an action label")
                                    require("старую версию" in page.locator('a.link.old').first.get_attribute("aria-label"),
                                            "Old-site action must explain its destination accessibly")
                                    require("новую версию" in page.locator('a.link.stage').first.get_attribute("aria-label"),
                                            "New-site action must explain its destination accessibly")
                                    require(page.locator('a.link.stage[href^="https://relay.mixerland.ru:8443/mdis-preview/"]').count() == 53,
                                            "All 53 canonical rows must keep their AEZA URLs")
                                    require(page.get_by_role("heading", name="Как сравнить страницы").count() == 1,
                                            "Registry must explain how to compare the pages")
                                    require(page.locator(".guide-steps li").count() == 3,
                                            "Comparison guide must have three clear steps")
                                    require(page.locator('a.hero-jump[href="#registry"]').count() == 1,
                                            "Hero must provide a direct link to the table")
                                    ready_color = ready_rows.locator(".check.ready").first.evaluate("(el) => getComputedStyle(el).color")
                                    transferred_color = page.locator(".check:not(.ready)").first.evaluate("(el) => getComputedStyle(el).color")
                                    require(ready_color == transferred_color,
                                            "Ready checks must use the same green color as transferred checks")
                                    if width <= 900:
                                        mobile_display = rows.first.evaluate("(el) => getComputedStyle(el).display")
                                        require(mobile_display == "grid",
                                                "Registry rows must become readable cards on small screens")
                                        require(page.locator('.registry').evaluate("(el) => el.getBoundingClientRect().width") <= width,
                                                "Mobile registry must fit inside the viewport")
                                    page.locator("#page-search").fill("контакты")
                                    require(page.locator("tr.page-row:visible").count() == 1,
                                            "Registry text search does not isolate Contacts")
                                    page.locator("#page-search").fill("06")
                                    require(page.locator('tr.page-row').filter(has=page.locator('.page-number', has_text="06")).first.is_visible(),
                                            "Registry text search must support row numbers")
                                    page.locator("#page-search").fill("")
                                    page.locator('button[data-filter="ready"]').click()
                                    require(page.locator("tr.page-row:visible").count() == 27,
                                            "Ready filter must show twenty-seven pages")
                                    page.locator('button[data-filter="pending"]').click()
                                    require(page.locator("tr.page-row:visible").count() == 13,
                                            "Remaining thirteen product pages must be in progress")
                                    work_rows = page.locator('tr.page-row[data-progress="true"]')
                                    require(work_rows.count() == 13 and set(work_rows.locator(".page-file").all_text_contents()) == {"phantom-micro.html", "phantom-pc-2.html", "phantom-pro-level-5.html", "phantom-pro-level-6.html", "phantom-ultra.html", "phantom-boards.html", "phantom-cross.html", "phantom-active.html", "phantom-monitoring.html", "phantom-asr.html", "stantsiya-zapisi.html", "aviaton.html", "pultex.html"},
                                            "Exactly the thirteen remaining product pages must be in progress")
                                    require(page.locator('.work-status').count() == 13,
                                            "All thirteen active pages have work badges")
                                    require(page.locator(".legend-work").count() == 1,
                                            "Yellow status must be explained in the legend")
                                    page.locator('button[data-filter="queued"]').click()
                                    require(page.locator("tr.page-row:visible").count() == 13,
                                            "Unassigned filter should show remaining 13 pages")
                                    require(page.locator('button[data-filter="archive"]').count() == 0,
                                            "Archive filter must not be present")
                                    page.locator('button[data-filter="all"]').click()
                                    require(page.locator("tr.page-row:visible").count() == 53,
                                            "All filter must show only the 53 relevant pages")
                                if filename == "company.html":
                                    inspect_theme_persistence(page, base, theme)
                                RESULTS.append({"page": filename, "width": width, "theme": theme, "ok": True})
                                print("PASS", ident, flush=True)
                            except Exception as error:
                                ERRORS.append(f"{ident}: {error}")
                                print("FAIL", ident, error, flush=True)
                                try:
                                    page.screenshot(path=str(SHOTS / f"{filename}-{width}-{theme}.png"),
                                                    full_page=True, timeout=15000)
                                except Exception:
                                    pass
                            finally:
                                if filename == "contacts.html":
                                    page.unroute(OFFICE_TILE_URL, fulfill_office_tile)
                        context.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    report = {"passed": len(RESULTS), "failed": len(ERRORS), "errors": ERRORS}
    (SHOTS / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False), flush=True)
    if ERRORS:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
