"""Check the shared company heading standard on every public search-index page."""
import json
import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
index=root/"assets/support"
manifest=json.loads((index/"site-search-index.json").read_text())
pages=[x["href"] for i in range(1,manifest["parts"]+1) for x in json.loads((index/f"site-search-index-{i}.json").read_text())["items"]]
assert len(pages)==manifest["count"]==len(set(pages))
width=int(os.environ.get("PHANTOM_QA_WIDTH","375"))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
errors=[]
def fail(name,theme,detail):
    errors.append((name,theme,detail))
    print("FAIL",name,width,theme,detail,flush=True)
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for theme in ("light","dark"):
            context=browser.new_context(viewport={"width":width,"height":1000},color_scheme=theme,reduced_motion="reduce")
            context.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            def route(r):
                if not r.request.url.startswith(base) or r.request.resource_type in ("image","media"):r.abort()
                else:r.continue_()
            context.route("**/*",route)
            page=context.new_page()
            def collect():
                return page.evaluate("""() => {
                  const px=x=>parseFloat(x);
                  const properties=x=>{const s=getComputedStyle(x);return [s.fontSize,s.fontWeight,s.lineHeight,s.letterSpacing,s.color,s.fontFamily]};
                  const measure=x=>{const r=x.getBoundingClientRect();return {x:r.x,w:r.width,scroll:x.scrollWidth,client:x.clientWidth}};
                  const titles=[...document.querySelectorAll('main h1')];
                  const visible=x=>x.getClientRects().length&&x.clientWidth>0;
                  const h2=[...document.querySelectorAll('main h2.mdis-section-title,main h2.mdis-section-title-existing,main h2.mdis-prose-heading')].filter(visible);
                  const bad=h2.filter(x=>x.classList.contains('mdis-section-title')||x.classList.contains('mdis-section-title-existing')).filter(x=>{
                    const existing=x.classList.contains('mdis-section-title-existing');
                    const parent=existing?x.parentElement:x;
                    const red=existing?x:x.querySelector('.mdis-heading-label');
                    return !red||getComputedStyle(red,'::after').height!=='3px'||getComputedStyle(parent,'::before').height!=='1px'||getComputedStyle(parent,'::after').height!=='1px'||getComputedStyle(x).textAlign!=='center'||x.scrollWidth>x.clientWidth+2
                  }).map(x=>x.textContent.slice(0,120));
                  const subtitle=[...document.querySelectorAll('main > .hero .hero-subtitle')].filter(visible).map(properties);
                  return {theme:document.documentElement.dataset.theme,subtitle,h1:titles.map(x=>({style:properties(x),box:measure(x),bar:getComputedStyle(x,'::after').width})),h2:h2.map(x=>({style:properties(x),text:x.textContent.slice(0,120)})),bad,css:!!document.querySelector('link[href*="site-heading-standard.css"]')};
                }""")
            page.goto(base+"company.html",wait_until="domcontentloaded")
            reference=collect()
            assert len(reference["h1"])==1 and reference["h2"]
            expected1=reference["h1"][0]["style"];expected2=reference["h2"][0]["style"];expected_subtitle=reference["subtitle"][0]
            for name in pages:
                try:
                    page.goto(base+name,wait_until="domcontentloaded",timeout=20000)
                    now=collect()
                    if not now["css"]:fail(name,theme,"missing shared stylesheet")
                    if now["theme"]!=theme:fail(name,theme,"theme not applied")
                    if len(now["h1"])!=1:fail(name,theme,"not exactly one H1");continue
                    h=now["h1"][0]
                    if h["style"]!=expected1:fail(name,theme,("H1 mismatch",h["style"],expected1))
                    b=h["box"]
                    if b["x"]< -2 or b["x"]+b["w"]>width+2 or b["scroll"]>b["client"]+2:fail(name,theme,("H1 overflow",b))
                    if h["bar"]!=("44px" if width<=560 else "54px"):fail(name,theme,"wrong H1 accent")
                    for item in now["h2"]:
                        if item["style"]!=expected2:fail(name,theme,("H2 mismatch",item))
                    for subtitle in now["subtitle"]:
                        if subtitle!=expected_subtitle:fail(name,theme,("subtitle mismatch",subtitle,expected_subtitle))
                    if now["bad"]:fail(name,theme,("section heading geometry",now["bad"]))
                    # Exercise the actual enhancement on every public page, not just reduced-motion CSS.
                    assert page.locator(".mdis-heading-wave-track").count()==0, "Reduced motion must preserve the original divider"
                    selector="main h1, main h2.mdis-section-title > .mdis-heading-label, main h2.mdis-section-title-existing"
                    geometry="""selector => [...document.querySelectorAll(selector)].filter(host=>{
                      const r=host.getBoundingClientRect();
                      return r.width>=10 && r.height>=10 && !host.closest("[hidden],[aria-hidden='true']") && getComputedStyle(host).visibility==='visible';
                    }).map(host=>{
                      const r=host.getBoundingClientRect(), track=host.querySelector(":scope > .mdis-heading-wave-track");
                      return {w:r.width,h:r.height, track:track?{w:track.offsetWidth,h:track.offsetHeight,
                        axis:track.querySelectorAll(".mdis-heading-wave-axis").length,axisChildren:track.querySelector(".mdis-heading-wave-axis")?.childElementCount,
                        aria:track.getAttribute("aria-hidden"),bars:[...track.querySelectorAll("i")].filter(i=>getComputedStyle(i).display!=="none").length,
                        pseudo:getComputedStyle(host,"::after").display}:null,h1:host.tagName==="H1"};
                    })"""
                    before=page.evaluate(geometry,selector)
                    page.emulate_media(reduced_motion="no-preference")
                    page.wait_for_function("n => document.querySelectorAll('.mdis-heading-wave-track').length===n",arg=len(before),timeout=3000)
                    after=page.evaluate(geometry,selector)
                    assert len(before)==len(after)
                    for old,new in zip(before,after):
                        assert abs(old["w"]-new["w"])<=1 and abs(old["h"]-new["h"])<=1, ("Heading layout changed",old,new)
                        bar=new["track"]
                        assert bar and bar["aria"]=="true" and bar["bars"]==(9 if new["h1"] and width<=560 else 11) and bar["pseudo"]=="none"
                        assert bar["axis"]==1 and bar["axisChildren"]==0
                        assert bar["w"]==(54 if new["h1"] and width>560 else 44) and bar["h"]==(4 if new["h1"] else 3)
                    page.emulate_media(reduced_motion="reduce")
                    page.wait_for_function("!document.querySelector('.mdis-heading-wave-track')",timeout=3000)
                except Exception as exc:fail(name,theme,str(exc))
                finally:page.emulate_media(reduced_motion="reduce")
            context.close()
        browser.close()
finally:server.shutdown()
assert not errors, f"{len(errors)} heading errors"
print(f"PASS {len(pages)*2} public page/theme checks at {width}px")
