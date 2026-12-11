#!/usr/bin/env python3
"""Real browser playback of all 15 local originals and responsive player controls."""
import hashlib, json, threading, functools
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-artifacts/history-audio"; OUT.mkdir(parents=True,exist_ok=True)
data=json.loads((ROOT/"assets/history-audio/manifest.json").read_text())
tracks=data["tracks"]
assert len(tracks)==15 and len({t["year"] for t in tracks})==15
for t in tracks:
    b=(ROOT/"assets/history-audio"/t["file"]).read_bytes()
    assert len(b)==t["bytes"] and hashlib.sha256(b).hexdigest()==t["sha256"]
    assert len(t["peaks"])==256 and max(t["peaks"])==1 and len(set(t["peaks"]))>8
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/history.html"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        for width,theme in [(375,"light"),(375,"dark"),(1440,"light"),(1440,"dark")]:
            page=browser.new_page(viewport={"width":width,"height":900})
            page.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            page.goto(url,wait_until="load")
            page.wait_for_function("document.querySelectorAll('.history-player').length===15")
            assert page.locator(".history-audio audio").count()==15
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
            assert page.evaluate("[...document.querySelectorAll('.history-audio audio')].every(a=>a.paused)")
            for t in tracks:
                y=t["year"]; root=page.locator(f'.history-audio[data-year="{y}"]')
                button=root.locator("button"); audio=root.locator("audio")
                assert root.locator(".history-wave-base").get_attribute("d") == root.locator(".history-wave-progress").get_attribute("d")
                button.click()
                page.wait_for_function(f"(()=>{{const a=document.querySelector('[data-year=\"{y}\"] audio');return !a.paused && a.currentTime>0.08 && Number.isFinite(a.duration)}})()",timeout=12000)
                assert abs(audio.evaluate("a=>a.duration")-t["duration"])<1
                assert page.evaluate("[...document.querySelectorAll('.history-audio audio')].filter(a=>!a.paused).length===1")
                button.click(); assert audio.evaluate("a=>a.paused")
                root.locator("input").focus(); root.locator("input").press("End")
                page.wait_for_function(f"(()=>{{const a=document.querySelector('[data-year=\"{y}\"] audio');return a.currentTime>=a.duration-0.3}})()",timeout=5000)
                root.locator("input").press("Home")
                page.wait_for_function(f"document.querySelector('[data-year=\"{y}\"] audio').currentTime<0.3")
                print(f"HISTORY_PLAY_PASS {width} {theme} {y}",flush=True)
            a,b=tracks[:2]
            page.locator(f'.history-audio[data-year="{a["year"]}"] button').click()
            page.wait_for_function(f"!document.querySelector('[data-year=\"{a['year']}\"] audio').paused")
            page.locator(f'.history-audio[data-year="{b["year"]}"] button').click()
            page.wait_for_function(f"document.querySelector('[data-year=\"{a['year']}\"] audio').paused && !document.querySelector('[data-year=\"{b['year']}\"] audio').paused")
            root=page.locator(f'.history-audio[data-year="{b["year"]}"]')
            root.scroll_into_view_if_needed();root.screenshot(path=str(OUT/f"player-{width}-{theme}.png"))
            root.locator("button").click()
            page.screenshot(path=str(OUT/f"history-{width}-{theme}.png"),full_page=True)
            page.close()
        page=browser.new_page(java_script_enabled=False)
        page.goto(url);assert page.locator(".history-audio audio[controls]:visible").count()==15
        page.close();browser.close()
    print("HISTORY_AUDIO_QA PASS 60 playback/seek cases, 4 mutual exclusion cases, 15 native fallbacks",flush=True)
finally:server.shutdown()
