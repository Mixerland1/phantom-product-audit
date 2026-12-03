#!/usr/bin/env python3
"""Public comparison evidence only; isolated from local site, no authenticated browsing."""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
MODES=(("desktop",1440,900),("mobile",375,812))
def allowed(url, hosts):
    try:
        u=urlsplit(url)
        return u.scheme=="https" and not u.username and not u.password and u.port in (None,443) and any(u.hostname==h or u.hostname.endswith("."+h) for h in hosts)
    except (ValueError,AttributeError): return False

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--page",default="")
    parser.add_argument("--request-file",type=Path,required=True)
    parser.add_argument("--expected-sha",required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    req=json.loads(args.request_file.read_text(encoding="utf-8"))
    page_name=args.page or req["page"]
    actual=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
    if actual!=args.expected_sha: parser.error("checkout SHA mismatch")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.html",page_name): parser.error("invalid selected page")
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    result={"checkout":actual,"page":page_name,"captured_at":datetime.now(timezone.utc).isoformat(),"scope":"public HTTPS GET/HEAD only, fresh anonymous context, only explicit rejection of optional cookies; no acceptance or form clicks, restricted resource domains; screenshots for expert review only","cases":[]}
    def write(): (out/"benchmark.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    refs=req.get("benchmark",[]) if page_name==req["page"] else []
    if len(refs)<3 or len(refs)>5:
        result["status"]="NOT_RUN";result["reason"]="provide 3–5 relevant references for selected page";write();print("AUDIT_BENCH_SUMMARY "+json.dumps(result,ensure_ascii=False),flush=True);return
    ids=set()
    for ref in refs:
        key=ref["id"];host=ref["host"]
        if not re.fullmatch(r"[a-z0-9-]+",key) or key in ids or not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+",host) or not allowed(ref["url"],[host]): parser.error("invalid benchmark manifest")
        ids.add(key)
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        result["browser"]=browser.version
        try:
            for ref in refs:
                # Third party trackers and unrelated origins deliberately blocked.
                hosts=[ref["host"],*ref.get("asset_hosts",[])]
                for mode,width,height in MODES:
                    label=ref["id"]+"-"+mode
                    case={"id":label,"url":ref["url"],"reason_for_comparison":ref.get("why"),"width":width,"height":height,"status":"BLOCKED","blocked_hosts":{},"failed_requests":[],"screenshots":[]}
                    result["cases"].append(case)
                    ctx=browser.new_context(viewport={"width":width,"height":height},color_scheme="light",locale="en-US",reduced_motion="reduce",service_workers="block",accept_downloads=False)
                    def route_handler(route):
                        u=urlsplit(route.request.url)
                        # Navigation is restricted to primary domain, assets to declared domains.
                        scope=[ref["host"]] if route.request.is_navigation_request() else hosts
                        if route.request.method in ("GET","HEAD") and (allowed(route.request.url,scope) or u.scheme in ("data","blob") and not route.request.is_navigation_request()):
                            route.continue_()
                        else:
                            key=u.hostname or u.scheme
                            case["blocked_hosts"][key]=case["blocked_hosts"].get(key,0)+1
                            route.abort()
                    ctx.route("**/*",route_handler)
                    ctx.route_web_socket("**/*",lambda ws:ws.close())
                    page=ctx.new_page()
                    page.on("requestfailed",lambda q:case["failed_requests"].append({"url":q.url,"failure":q.failure}) if len(case["failed_requests"])<30 else None)
                    try:
                        response=page.goto(ref["url"],wait_until="domcontentloaded",timeout=35000)
                        case["http"]=response.status if response else None
                        case["final_url"]=page.url
                        if not allowed(page.url,[ref["host"]]): raise RuntimeError("unexpected redirect host")
                        page.evaluate("Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,3500))])")
                        page.wait_for_timeout(1200)
                        case["cookie_rejection"]="not_offered"
                        # Only unambiguous rejection of non-essential cookies, never accept.
                        reject=page.get_by_role("button",name=re.compile(r"^(reject all(?: cookies)?|decline all(?: cookies)?|only necessary cookies|deny all(?: cookies)?)$",re.I))
                        visible_reject=[reject.nth(i) for i in range(reject.count()) if reject.nth(i).is_visible()]
                        if len(visible_reject)==1:
                            fn=label+"-before-cookie-rejection.jpg"
                            page.screenshot(path=str(out/fn),type="jpeg",quality=82,animations="disabled",timeout=12000)
                            case["screenshots"].append(fn)
                            try:
                                visible_reject[0].click(timeout=4000)
                                page.wait_for_timeout(600)
                                case["cookie_rejection"]="clicked_explicit_reject" if not visible_reject[0].is_visible() else "still_visible"
                            except Exception as exc:
                                case["cookie_rejection"]="failed: "+str(exc)[:160]
                        elif len(visible_reject)>1:
                            case["cookie_rejection"]="ambiguous_not_clicked"
                        case["title"]=page.title()
                        case["dom"]=page.evaluate("""() => ({height:document.documentElement.scrollHeight,width:document.documentElement.scrollWidth,textLength:document.body.innerText.length,headings:[...document.querySelectorAll('h1,h2,h3')].slice(0,20).map(e=>e.innerText.trim()),images:[...document.images].slice(0,80).map(e=>({loaded:e.complete&&e.naturalWidth>0,src:e.currentSrc,rect:[e.getBoundingClientRect().width,e.getBoundingClientRect().height]})),intro:document.body.innerText.trim().slice(0,450)})""")
                        for n in range(3):
                            page.evaluate("(y)=>window.scrollTo(0,y)",int(n*height*.9))
                            page.wait_for_timeout(450)
                            fn=label+"-"+str(n)+".jpg"
                            page.screenshot(path=str(out/fn),type="jpeg",quality=82,animations="disabled",timeout=12000)
                            case["screenshots"].append(fn)
                        if case["dom"]["height"]<=12000:
                            page.evaluate("window.scrollTo(0,0)")
                            fn=label+"-full.jpg"
                            page.screenshot(path=str(out/fn),type="jpeg",quality=78,full_page=True,animations="disabled",timeout=15000)
                            case["screenshots"].append(fn)
                        challenge=re.search(r"access denied|verify (that )?you are human|request blocked|captcha|just a moment|unauthorized|you do not have access",case["title"]+" "+case["dom"]["intro"],re.I)
                        case["review_flags"]=[]
                        if case["dom"]["width"]>width+2: case["review_flags"].append("document_wider_than_viewport")
                        if re.search(r"cookies and data processing|cookie consent|cookie preferences",case["dom"]["intro"],re.I): case["review_flags"].append("possible_cookie_overlay")
                        if case["cookie_rejection"] not in ("not_offered","clicked_explicit_reject"): case["review_flags"].append("cookie_rejection_incomplete")
                        if case["http"]!=200 or challenge or case["dom"]["textLength"]<150:
                            case["status"]="BLOCKED";case["reason"]="HTTP/challenge/insufficient rendered content"
                        else: case["status"]="CAPTURED" # visual reviewer must judge quality and consent overlay
                    except Exception as exc: case["reason"]=str(exc)[:600]
                    finally: ctx.close();write()
                    print("AUDIT_BENCH_CASE "+json.dumps({k:case.get(k) for k in ("id","url","final_url","http","status","title","reason","screenshots","blocked_hosts","cookie_rejection","review_flags")},ensure_ascii=False),flush=True)
        finally: browser.close()
    result["status"]="CAPTURED" if all(c["status"]=="CAPTURED" for c in result["cases"]) else "PARTIAL"
    write()
    print("AUDIT_BENCH_SUMMARY "+json.dumps({"checkout":actual,"page":page_name,"status":result["status"],"cases":len(result["cases"]),"captured":sum(c["status"]=="CAPTURED" for c in result["cases"]),"sha256":hashlib.sha256((out/"benchmark.json").read_bytes()).hexdigest()},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
