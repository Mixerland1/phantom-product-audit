"""Compare all visible inter-page navigation strips against Company / Reviews."""
import json
import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "assets/support"
manifest = json.loads((INDEX / "site-search-index.json").read_text())
pages = [x["href"] for i in range(1, manifest["parts"]+1)
         for x in json.loads((INDEX / f"site-search-index-{i}.json").read_text())["items"]]
assert len(pages) == manifest["count"] == len(set(pages))
assert "phantom-asr.html" not in pages
products = "phantom-pro-level-6 phantom-pro-level-5 phantom-pc-2 phantom-micro phantom-ultra phantom-boards phantom-cross phantom-active phantom-monitoring stantsiya-zapisi aviaton pultex".split()
width = int(os.getenv("PHANTOM_QA_WIDTH", "375"))
out = ROOT / "qa-artifacts" / f"context-navigation-{width}"
out.mkdir(parents=True, exist_ok=True)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_args): pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
errors = []
script = """el => {
    const center=el.querySelector('.solutions-switcher-label'), row=el.querySelector('.solutions-switcher-layout');
    const left=el.querySelector('.solutions-switcher-neighbor--previous'), right=el.querySelector('.solutions-switcher-neighbor--next');
    const arrows=[...el.querySelectorAll('.solutions-switcher-control')];
    if(!center||!row||!left||!right||arrows.length!==2)return {invalid:true};
    const style=(x,keys,pseudo)=>keys.map(k=>getComputedStyle(x,pseudo)[k]);
    const rect=x=>{const r=x.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}};
    const textKeys=['fontSize','fontWeight','fontFamily','color','lineHeight'];
    const r=rect(row),c=rect(center),l=rect(left),n=rect(right),a=arrows.map(rect);
    return {
       palette:style(el,['backgroundColor','borderBottomColor','borderBottomWidth','boxShadow']),
       center:style(center,textKeys),neighbors:[style(left,textKeys),style(right,textKeys)],
       underline:style(center,['backgroundColor','width','height'],'::after'),
       arrows:arrows.map(x=>style(x,['borderRadius','boxShadow','backgroundColor','color','width','height'])),
       sticky:getComputedStyle(el).position==='sticky', overflow:el.scrollWidth>el.clientWidth+2,
       aligned:Math.abs((c.left+c.right-r.left-r.right)/2)<=3,
       geometry:a[0].right<=l.left+2&&n.right<=a[1].left+2&&
              (innerWidth<=700?c.bottom<=Math.min(l.top,n.top)+3:l.right<=c.left+2&&c.right<=n.left+2),
       links:[left,center,right].map(x=>x.href),
       accessible:arrows.every(x=>x.getAttribute('aria-label')?.length>10)
    };
}"""
try:
    with sync_playwright() as p:
        executable = os.getenv("PHANTOM_CHROMIUM")
        browser = p.chromium.launch(**({"executable_path":executable} if executable else {}))
        for theme in ("light","dark"):
            context = browser.new_context(viewport={"width":width,"height":900},color_scheme=theme,reduced_motion="reduce")
            context.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
            context.route("**/*", lambda r:r.continue_() if r.request.url.startswith(base) and r.request.resource_type not in ("image","media") else r.abort())
            page = context.new_page()
            page.goto(base+"reviews.html",wait_until="domcontentloaded")
            reference = page.locator("main nav.solutions-switcher").evaluate(script)
            assert reference["sticky"] and not reference["overflow"] and reference["aligned"] and reference["geometry"], reference
            visible = skipped = 0
            for name in pages:
                try:
                    page.goto(base+name,wait_until="domcontentloaded")
                    assert page.locator("html").get_attribute("data-theme")==theme
                    assert page.locator("main .product-switcher").count()==0, "legacy strip"
                    strips=page.locator("main nav.solutions-switcher:visible")
                    if not strips.count():
                        assert name not in [x+".html" for x in products], "missing product strip"
                        skipped+=1
                        continue
                    assert strips.count()==1, "duplicate strip"
                    visible+=1
                    now=strips.evaluate(script)
                    for key in ("palette","center","neighbors","underline","arrows"):
                        assert now[key]==reference[key], (key,now[key],reference[key])
                    for key in ("sticky","aligned","geometry","accessible"):
                        assert now[key], (key,now)
                    assert not now["overflow"], "overflow"
                    for href in now["links"]:
                        url=urlsplit(href)
                        if href.startswith(base):
                            assert (ROOT/unquote(url.path.lstrip("/"))).is_file(), href
                    if name.removesuffix(".html") in products:
                        i=products.index(name.removesuffix(".html"))
                        expected=[products[(i-1)%len(products)]+".html","phantom-catalog.html",products[(i+1)%len(products)]+".html"]
                        assert [urlsplit(h).path.lstrip("/") for h in now["links"]]==expected
                        assert page.locator("main > .product-section-nav a").all_text_contents()==["Описание","Преимущества","Применение","Спецификация"]
                    if width in (375,1440) and name in ("reviews.html","phantom-micro.html","phantom-catalog.html","support.html","atom-energy.html","stantsiya-zapisi.html"):
                        dismiss=page.locator(".mdis-cookie-banner button",has_text="Отклонить")
                        if dismiss.is_visible(): dismiss.click()
                        strips.screenshot(path=str(out/f"{name}-{theme}.png"),animations="disabled")
                except Exception as exc:
                    errors.append((name,theme,str(exc)))
                    print("FAIL",width,theme,name,exc,flush=True)
            print("COVERAGE",width,theme,"visible",visible,"not visible",skipped,flush=True)
            context.close()
        browser.close()
finally:
    server.shutdown()
print("CONTEXT_NAVIGATION",width,"FAIL" if errors else "PASS","errors",len(errors),flush=True)
raise SystemExit(bool(errors))
