#!/usr/bin/env python3
"""Read-only targeted browser evidence for the Phantom page audit. No deployment."""
import argparse
import functools
import hashlib
import json
import re
import subprocess
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from page_audit_checks import static_inventory, rendered_links, TYPO, keyboard_trace, edge_modes, form_probe, extra_summary

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = [(375, 812), (768, 900), (1024, 768), (1440, 900)]
THEMES = ("light", "dark")
GEOMETRY = """() => {
 const rect=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}};
 const measure=e=>{const s=getComputedStyle(e);return {tag:e.tagName,id:e.id,cls:typeof e.className==='string'?e.className:'',text:(e.innerText||'').trim().slice(0,200),rect:rect(e),fontSize:s.fontSize,fontWeight:s.fontWeight,lineHeight:s.lineHeight,color:s.color,background:s.backgroundColor,padding:s.padding,margin:s.margin,maxWidth:s.maxWidth,radius:s.borderRadius,display:s.display}};
 const headings=[...document.querySelectorAll('main h1, main h2, main h3')].map(e=>{
  const walker=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);const lines=new Set();let n;
  while(n=walker.nextNode()){const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>0&&q.height>0)lines.add(Math.round(q.top));}
  return {...measure(e),lines:lines.size};
 });
 const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';
 const overflow=[...document.querySelectorAll('main *')].filter(e=>visible(e)&&e.getBoundingClientRect().width>0&&(e.getBoundingClientRect().left < -2||e.getBoundingClientRect().right>innerWidth+2)).slice(0,30).map(measure);
 const hero=document.querySelector('main > .hero h1');const bar=hero?getComputedStyle(hero,'::after'):null;
 return {viewport:[innerWidth,innerHeight],documentWidth:document.documentElement.scrollWidth,
 theme:document.documentElement.dataset.theme,headings,overflow,geometry:[...document.querySelectorAll('.site-header,.site-theme-toggle,main > .hero,.hero-grid,.hero-events,main .wrap,.news-card,.archive-news,.solutions-switcher,.footer')].map(measure),
 redBar:bar?{width:bar.width,height:bar.height,background:bar.backgroundColor}:null,
 images:[...document.images].map(e=>({src:e.getAttribute('src'),alt:e.getAttribute('alt'),loaded:e.complete&&e.naturalWidth>0,natural:[e.naturalWidth,e.naturalHeight],rect:rect(e)})),
 links:[...document.querySelectorAll('a[href]')].map(e=>({href:e.getAttribute('href'),text:(e.innerText||e.getAttribute('aria-label')||'').trim()})),
 forms:document.querySelectorAll('main form').length,
 details:document.querySelectorAll('main article details').length,
 duplicateIds:[...document.querySelectorAll('[id]')].map(e=>e.id).filter((x,i,a)=>a.indexOf(x)!==i),
 visibleText:document.body.innerText};
}"""
PERFORMANCE = """() => ({navigation:performance.getEntriesByType('navigation').map(e=>({duration:e.duration,domContentLoaded:e.domContentLoadedEventEnd,load:e.loadEventEnd,transferSize:e.transferSize})),resources:performance.getEntriesByType('resource').map(e=>({name:e.name,initiator:e.initiatorType,duration:e.duration,transferSize:e.transferSize,decodedBodySize:e.decodedBodySize})),observed:window.__auditPerf||{}})"""
INIT = """() => {window.__auditPerf={lcp:null,cls:0,types:[]};for(const type of ['largest-contentful-paint','layout-shift'])try{new PerformanceObserver(list=>{for(const e of list.getEntries()){if(type==='largest-contentful-paint')window.__auditPerf.lcp=e.startTime;else if(!e.hadRecentInput)window.__auditPerf.cls+=e.value;}}).observe({type,buffered:true});window.__auditPerf.types.push(type);}catch(e){}}"""

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass
    def do_POST(self):
        self.send_error(405)

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()

def exercise(page, initial):
    results = {}
    def record(name, fn):
        try:
            results[name] = {"ok": bool(fn())}
        except Exception as exc:
            results[name] = {"ok": False, "error": str(exc)[:500]}
    detail = page.locator("main article details")
    if detail.count():
        def details():
            count=detail.count()
            for i in range(count):
                d=detail.nth(i)
                s=d.locator("summary")
                was=d.get_attribute("open") is not None
                s.click(timeout=4000)
                if (d.get_attribute("open") is not None)==was:
                    return False
                s.click(timeout=4000)
                if (d.get_attribute("open") is not None)!=was:
                    return False
            return True
        record("all_article_details", details)
        def keyboard():
            d=detail.first
            s=d.locator("summary")
            was=d.get_attribute("open") is not None
            s.focus()
            s.press("Enter")
            changed=(d.get_attribute("open") is not None)!=was
            s.press("Enter")
            return changed and (d.get_attribute("open") is not None)==was
        record("details_keyboard", keyboard)
    toggle=page.locator(".site-theme-toggle")
    if toggle.count()==1:
        def theme():
            other="dark" if initial=="light" else "light"
            toggle.click(timeout=4000)
            changed=page.locator("html").get_attribute("data-theme")==other
            saved=page.evaluate("localStorage.getItem('mdis-theme')")==other
            page.reload(wait_until="load",timeout=20000)
            persists=page.locator("html").get_attribute("data-theme")==other
            toggle.click(timeout=4000)
            return changed and saved and persists and page.locator("html").get_attribute("data-theme")==initial
        record("theme_toggle_reload",theme)
    else:
        results["theme_toggle_reload"]={"ok":False,"error":"expected shared toggle"}
    def nav():
        if page.locator(".site-mobile-menu:visible > summary").count():
            summary=page.locator(".site-mobile-menu:visible > summary").first
        else:
            summary=page.locator(".site-nav details.site-menu:visible > summary").first
        parent=summary.locator("..")
        summary.click(timeout=4000)
        opened=parent.get_attribute("open") is not None
        page.keyboard.press("Escape")
        escape_closed=parent.get_attribute("open") is None
        if not escape_closed:
            summary.click(timeout=4000)
        results["navigation_escape"]={"ok":escape_closed}
        return opened and parent.get_attribute("open") is None
    record("navigation_open_close",nav)
    if urlsplit(page.url).path.endswith("/phantom-micro.html"):
        def request_anchor():
            page.locator(".hero a[href='#request']").click(timeout=5000)
            page.wait_for_function("location.hash === '#request' && document.getElementById('request')?.closest('.site-consultation') !== null")
            page.wait_for_function("Math.abs(document.getElementById('request').getBoundingClientRect().top - 85) < 8",timeout=6000)
            return page.locator(".site-consultation form").is_visible()
        record("micro_consultation_anchor",request_anchor)
        def product_link(selector,dest):
            page.locator(selector).first.click(timeout=5000)
            page.wait_for_url("**/"+dest,timeout=10000)
            result=page.locator("main h1").is_visible()
            page.go_back(wait_until="load",timeout=15000)
            return result
        record("micro_previous_product",lambda:product_link(".product-carousel-control:first-child","pultex.html"))
        record("micro_next_product",lambda:product_link(".product-carousel-control:last-child","phantom-pc-2.html"))
        record("micro_catalog",lambda:product_link(".product-parent-link","phantom-catalog.html"))
        dispatcher=page.locator("#specification a[href='phantom-boards.html'], #one-card a[href='phantom-boards.html']")
        if dispatcher.count(): record("micro_dispatcher",lambda:product_link("#specification a[href='phantom-boards.html'], #one-card a[href='phantom-boards.html']","phantom-boards.html"))
    return results

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--page")
    parser.add_argument("--request-file",type=Path)
    parser.add_argument("--expected-sha",required=True)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--axe-js",type=Path)
    parser.add_argument("--chromium-path")
    parser.add_argument("--profile",choices=("quick","full"),default="quick")
    parser.add_argument("--engines",help="Optional explicit engines; defaults to Chromium for quick, all three for full")
    args=parser.parse_args()
    if args.engines is None: args.engines="chromium" if args.profile=="quick" else "chromium,firefox,webkit"
    engine_names=args.engines.split(",")
    if not engine_names or len(set(engine_names))!=len(engine_names) or any(e not in ("chromium","firefox","webkit") for e in engine_names): parser.error("invalid engines")
    widths=lambda engine: WIDTHS if (args.profile=="full" or args.page=="phantom-micro.html") and engine=="chromium" else [WIDTHS[0],WIDTHS[-1]]
    if args.request_file:
        request=json.loads(args.request_file.read_text(encoding="utf-8"))
        if request.get("schema")!=1: parser.error("unsupported audit request schema")
        if not args.page: args.page=request.get("page")
    if not args.page: args.page="news.html"
    if not isinstance(args.page,str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.html",args.page):
        parser.error("root HTML only")
    actual=git("rev-parse","HEAD")
    if actual!=args.expected_sha: parser.error("checkout SHA mismatch")
    if not (ROOT/args.page).is_file(): parser.error("page missing")
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(QuietHandler,directory=str(ROOT)))
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    base="http://127.0.0.1:"+str(server.server_port)
    result={"schema":2,"checkout":actual,"page":args.page,"blob":git("rev-parse",actual+":"+args.page),"cases":[],"engine_errors":{},"profile":args.profile,"requested_engines":engine_names,"scope":"local lab; external requests blocked; no real form submission","omitted_by_profile":(["extended edge modes","other engines unless explicitly selected","additional widths","independent Lighthouse/benchmark not part of this runner"] if args.profile=="quick" else [])}
    result["inventory"]=static_inventory(ROOT,args.page)
    def restrict(route):
        u=urlsplit(route.request.url)
        if u.scheme in ("data","blob") or (u.scheme=="http" and u.netloc==urlsplit(base).netloc and route.request.method in ("GET","HEAD")):
            route.continue_()
        else:
            route.abort()
    def write():
        (out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try:
        with sync_playwright() as pw:
            for engine in engine_names:
                if engine not in ("chromium","firefox","webkit"): parser.error("invalid engine")
                try:
                    kwargs={"executable_path":args.chromium_path} if engine=="chromium" and args.chromium_path else {}
                    browser=getattr(pw,engine).launch(**kwargs)
                except Exception as exc:
                    result["engine_errors"][engine]=str(exc)[:700];write();continue
                try:
                    for width,height in widths(engine):
                        for theme in THEMES:
                            label=f"{engine}-{width}-{theme}"
                            case={"id":label,"engine":engine,"version":browser.version,"width":width,"height":height,"theme":theme,"errors":[],"external_blocked":[]}
                            result["cases"].append(case)
                            ctx=None
                            try:
                                ctx=browser.new_context(viewport={"width":width,"height":height},color_scheme=theme,reduced_motion="reduce",service_workers="block")
                                page=ctx.new_page()
                                def route_handler(route):
                                    u=urlsplit(route.request.url)
                                    if u.scheme in ("data","blob") or (u.scheme=="http" and u.netloc==urlsplit(base).netloc and route.request.method in ("GET","HEAD")):
                                        route.continue_()
                                    else:
                                        case["external_blocked"].append(route.request.url);route.abort()
                                ctx.route("**/*",route_handler)
                                page.on("pageerror",lambda e:case["errors"].append({"type":"pageerror","message":str(e)}))
                                page.on("response",lambda r:case["errors"].append({"type":"http","status":r.status,"url":r.url}) if r.status>=400 else None)
                                page.on("requestfailed",lambda req:case["errors"].append({"type":"requestfailed","url":req.url,"failure":req.failure,"phase":case.get("phase","initial_load")}) if req.url.startswith(base+"/") else None)
                                page.add_init_script("("+INIT+")()")
                                response=page.goto(base+"/"+args.page,wait_until="load",timeout=25000)
                                page.evaluate("document.fonts.ready")
                                page.wait_for_timeout(800)
                                if args.page=="phantom-micro.html":
                                    reject=page.get_by_role("button",name="Отклонить",exact=True)
                                    if reject.is_visible(): reject.click(timeout=5000)
                                case["http"]=response.status if response else None
                                case["geometry"]=page.evaluate(GEOMETRY)
                                case["performance"]=page.evaluate(PERFORMANCE)
                                case["phase"]="diagnostics"
                                case["screenshots"]=[]
                                for suffix,full in [("viewport",False),("full",True)]:
                                    fn=label+"-"+suffix+".png"
                                    page.screenshot(path=str(out/fn),full_page=full,animations="disabled",timeout=20000)
                                    case["screenshots"].append(fn)
                                if args.axe_js and args.axe_js.is_file():
                                    try:
                                        page.add_script_tag(path=str(args.axe_js.resolve()))
                                        axe=page.evaluate("async () => await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})")
                                        case["axe"]={"version":axe.get("testEngine",{}).get("version"),"violations":[{"id":v["id"],"impact":v.get("impact"),"nodes":[{"target":n.get("target"),"summary":n.get("failureSummary")} for n in v["nodes"]]} for v in axe["violations"]],"incomplete":[{"id":v["id"],"nodes":len(v["nodes"])} for v in axe["incomplete"]],"passes":len(axe["passes"])}
                                    except Exception as exc:
                                        case["axe"]={"error":str(exc)[:500]}
                                else:
                                    case["axe"]={"status":"NOT_RUN","reason":"axe-core JS absent"}
                                case["typography"]=page.evaluate(TYPO)
                                if engine=="chromium" and width==1440 and theme=="light":
                                    result["rendered_links"]=rendered_links(ROOT,args.page,browser,base,ctx,page,case["geometry"]["links"])
                                case["phase"]="interaction"
                                case["interactions"]=exercise(page,theme)
                                if engine=="chromium" and width in (375,1440):
                                    case["keyboard"]=keyboard_trace(page)
                                case["checks"]={"http_200":case["http"]==200,"theme":case["geometry"]["theme"]==theme,"no_horizontal_document_overflow":case["geometry"]["documentWidth"]<=width+2,"no_duplicate_ids":not case["geometry"]["duplicateIds"],"single_h1":sum(h["tag"]=="H1" for h in case["geometry"]["headings"])==1,"local_images_loaded":all(i["loaded"] for i in case["geometry"]["images"] if not (i["src"] or "").startswith(("http:","https:"))),"no_local_runtime_errors":not case["errors"]}
                                if page.locator("main article details").count():
                                    page.locator("main article details").first.evaluate("(el)=>{el.open=true;el.scrollIntoView({block:'center'})}")
                                    fn=label+"-expanded.png";page.screenshot(path=str(out/fn),animations="disabled",timeout=15000);case["screenshots"].append(fn)
                            except Exception as exc:
                                case["exception"]=str(exc)[:1000]
                            finally:
                                if ctx:ctx.close()
                                write()
                                summary={"id":label,"version":case["version"],"checks":case.get("checks"),"interactions":case.get("interactions"),"axe":[(v["id"],len(v["nodes"])) for v in case.get("axe",{}).get("violations",[])],"axe_error":case.get("axe",{}).get("error") or case.get("axe",{}).get("status"),"geometry":{k:case.get("geometry",{}).get(k) for k in ("documentWidth","redBar","theme","details")},"performance":case.get("performance",{}).get("observed"),"errors":case["errors"][:8],"screenshots":case.get("screenshots",[]),"exception":case.get("exception")}
                                print("AUDIT_CASE "+json.dumps(summary,ensure_ascii=False),flush=True)
                    if engine=="chromium":
                        if args.profile=="full":
                            result["edge_modes"]=edge_modes(browser,base,args.page,restrict,out)
                        else:
                            result["edge_modes_status"]="NOT_RUN (quick profile; escalate on reflow/zoom risk)"
                        # Keep a canonical form check when the target actually contains the shared form.
                        if args.profile=="full" or any(c.get("geometry",{}).get("forms") for c in result["cases"] if c.get("engine")=="chromium"):
                            result["form_probe"]=form_probe(browser,base,args.page,restrict)
                        else:
                            result["form_probe"]={"status":"NOT_RUN","reason":"quick profile; no form detected; page-specific actions require scoped scenario"}
                        write()
                        if args.profile=="full": print("AUDIT_EXTRA "+json.dumps(extra_summary(result),ensure_ascii=False),flush=True)
                finally:
                    browser.close()
    finally:
        server.shutdown();server.server_close();write()
    print("AUDIT_SUMMARY "+json.dumps({"checkout":actual,"page":args.page,"blob":result["blob"],"profile":args.profile,"cases":len(result["cases"]),"engine_errors":result["engine_errors"],"complete":sum("checks" in c for c in result["cases"]),"report_sha256":hashlib.sha256((out/"report.json").read_bytes()).hexdigest()},ensure_ascii=False),flush=True)
    if result["engine_errors"] or any("checks" not in c for c in result["cases"]) or (args.profile=="full" and "chromium" in engine_names and (len(result.get("edge_modes",[]))!=6 or any("error" in c for c in result.get("edge_modes",[])))):
        raise SystemExit(2)

if __name__=="__main__":
    main()
