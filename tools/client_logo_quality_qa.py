#!/usr/bin/env python3
"""Measure effective source density and logo motion on the actual browser layout."""
import functools,json,threading,hashlib
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-artifacts/clients-qa";OUT.mkdir(parents=True,exist_ok=True)
all_logos=json.loads((ROOT/"docs/page-audits/clients/logo-audit.json").read_text())["cards"]
revision=json.loads((ROOT/"docs/page-audits/clients/client-status-revision.json").read_text())["cards"]
pending={c["number"] for c in revision if c["public"] and c.get("logoPending")}
public={c["number"] for c in revision if c["public"] and not c.get("logoPending")}
assert all(c["display"] is None for c in all_logos if c["number"] in pending)
print(f"PREVIEW_ONLY: {len(pending)} logo-pending cards; not release acceptance",flush=True)
manifest=[c for c in all_logos if c["number"] in public]
assert len(manifest)==len(public)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/clients.html"
result=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (375,768,1024,1440,1920):
            for theme in ("light","dark"):
                page=browser.new_page(viewport={"width":width,"height":900},device_scale_factor=2)
                page.add_init_script(f"localStorage.setItem('mdis-theme','{theme}')")
                page.goto(url,wait_until="load")
                for c in manifest:
                    card=page.locator(f'#client-{c["number"]:02d}')
                    img=card.locator(".client-logo img")
                    img.scroll_into_view_if_needed();img.evaluate("e=>e.decode()")
                    m=img.evaluate("""e=>{const r=e.getBoundingClientRect();return {w:e.naturalWidth,h:e.naturalHeight,renderW:r.width,renderH:r.height,path:e.getAttribute('src'),filter:getComputedStyle(e).filter};}""")
                    assert m["path"]==c["display"] and m["w"]>0 and m["h"]>0
                    assert m["renderW"]>0 and m["renderH"]>0
                    source_w,source_h=c.get("restorationSourceSize",[m["w"],m["h"]])
                    assert m["renderW"]<=source_w+0.5 and m["renderH"]<=source_h+0.5, (c["number"],m,"pre-restoration source cap")
                    assert abs(m["renderW"]/m["renderH"]-m["w"]/m["h"])<0.08, (c["number"],m)
                    assert m["filter"]=="none"
                    density=min(source_w/m["renderW"],source_h/m["renderH"])
                    output_density=min(m["w"]/m["renderW"],m["h"]/m["renderH"])
                    result.append({"number":c["number"],"viewport":width,"theme":theme,**m,"sourceNative":[source_w,source_h],"nativePerCssPixel":round(density,3),"outputPerCssPixel":round(output_density,3),"retina2x":density>=1.99})
                page.evaluate("window.scrollTo(0,0)")
                if width==1440:page.screenshot(path=str(OUT/f"logos-2x-{theme}.png"),full_page=True)
                page.close()
        # Real mouse entry, animation leaves layout fixed, does not stop or loop.
        page=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="no-preference")
        page.goto(url);page.mouse.move(0,0)
        first=page.locator("#client-01");tile=first.locator(".client-logo");img=tile.locator("img")
        tile.scroll_into_view_if_needed();img.evaluate("e=>e.decode()")
        before=first.evaluate("e=>{const a=e.getBoundingClientRect(),b=e.querySelector('h2').getBoundingClientRect();return [a.x,a.y,a.width,a.height,b.x,b.y,b.width,b.height]}")
        tile.hover()
        page.wait_for_function("()=>document.querySelector('#client-01 img').getAnimations().length===1")
        timing=img.evaluate("e=>{const a=e.getAnimations()[0];return {duration:a.effect.getTiming().duration,iterations:a.effect.getTiming().iterations,keyframes:a.effect.getKeyframes().map(k=>k.transform)}}")
        assert timing=={"duration":1680,"iterations":1,"keyframes":["rotateY(0deg)","rotateY(360deg)"]},timing
        page.mouse.move(0,0)
        assert img.evaluate("e=>e.getAnimations().length")==1, "Mouse leave must not cancel"
        tile.hover()
        assert img.evaluate("e=>e.getAnimations().length")==1,"Re-entry must not stack animations"
        after=first.evaluate("e=>{const a=e.getBoundingClientRect(),b=e.querySelector('h2').getBoundingClientRect();return [a.x,a.y,a.width,a.height,b.x,b.y,b.width,b.height]}")
        assert before==after,"Card and title must stay still"
        page.wait_for_function("()=>document.querySelector('#client-01 img').getAnimations().length===0")
        assert img.evaluate("e=>getComputedStyle(e).transform")== "none"
        # Holding pointer must not restart. Explicit new mouse entry must restart.
        page.wait_for_timeout(1740)
        assert img.evaluate("e=>e.getAnimations().length")==0
        page.mouse.move(0,0);tile.hover()
        page.wait_for_function("()=>document.querySelector('#client-01 img').getAnimations().length===1")
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("()=>document.querySelector('#client-01 img').getAnimations().length===0")
        page.mouse.move(0,0);tile.hover()
        assert img.evaluate("e=>e.getAnimations().length")==0
        page.close()
        # Test that every other logo (including unlinked cards) can animate.
        page=browser.new_page(viewport={"width":1440,"height":900})
        page.goto(url);page.mouse.move(0,0)
        for c in manifest:
            tile=page.locator(f'#client-{c["number"]:02d} .client-logo')
            tile.scroll_into_view_if_needed();page.mouse.move(0,0);tile.hover()
            assert tile.locator("img").evaluate("e=>e.getAnimations().length")==1,c["number"]
            tile.locator("img").evaluate("e=>e.getAnimations()[0].finish()")
        page.close()
        mobile=browser.new_context(viewport={"width":375,"height":812},has_touch=True,is_mobile=True,device_scale_factor=2)
        page=mobile.new_page();page.goto(url)
        assert page.evaluate("matchMedia('(hover: hover) and (pointer: fine)').matches")==False
        page.locator("#client-06 .client-logo").dispatch_event("pointerenter",{"pointerType":"touch"})
        assert page.locator("#client-06 img").evaluate("e=>e.getAnimations().length")==0
        mobile.close();browser.close()
    summary=[]
    for c in manifest:
        rows=[x for x in result if x["number"]==c["number"]]
        summary.append({"number":c["number"],"path":c["display"],"native":rows[0]["sourceNative"],"displayAssetSize":[rows[0]["w"],rows[0]["h"]],"restored":bool(c.get("restorationSourceSize")),"minOutputPerCssPixel":min(x["outputPerCssPixel"] for x in rows),"minNativePerCssPixel":min(x["nativePerCssPixel"] for x in rows),"retina2xAllModes":all(x["retina2x"] for x in rows)})
    # Historical logos are now archive assets, verified by checksum in clients_candidate_qa.py.
    assert {x["number"] for x in summary}==public
    assert len(result)==len(public)*10
    (OUT/"logo-quality.json").write_text(json.dumps({"checks":len(result),"summary":summary,"measurements":result},ensure_ascii=False,indent=2))
    print("LOGO_QUALITY_SUMMARY "+json.dumps(summary,ensure_ascii=False),flush=True)
    print(f"LOGO_MOTION_QA PASS {len(public)} logos, full turn, no loop, no overlap, stable layout, reduced motion and touch disabled",flush=True)
    print(f"LOGO_NATIVE_QA PASS {len(result)} measurements, no enlargement above native resolution",flush=True)
finally:server.shutdown()
