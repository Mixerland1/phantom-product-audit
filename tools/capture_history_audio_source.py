#!/usr/bin/env python3
"""Read-only source inventory for history audio: raw markup, player state, media requests."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

URL = "https://mdis.ru/about/history/"
YEARS = [1995,1997,1999,2001,2002,2003,2004,2005,2006,2009,2012,2013,2014,2015,2017]
OUT = Path("qa-artifacts/history-audio-source")
OUT.mkdir(parents=True, exist_ok=True)
MEDIA = re.compile(r"\.(?:mp3|wav|ogg|oga|m4a|aac|flac|opus|webm)(?:[?#]|$)", re.I)
def log(kind, value):
    print(kind + " " + json.dumps(value, ensure_ascii=False), flush=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width":1440,"height":900})
    phase = "load"
    requests = []
    responses = []
    scripts = set()
    def on_request(req):
        if req.resource_type == "script":
            scripts.add(req.url)
        if req.resource_type == "media" or MEDIA.search(req.url):
            item = {"phase":phase,"url":req.url,"type":req.resource_type}
            requests.append(item)
            log("HISTORY_MEDIA_REQUEST",item)
    def on_response(res):
        ctype = res.headers.get("content-type","")
        if res.request.resource_type == "media" or MEDIA.search(res.url) or ctype.startswith("audio/"):
            item = {"phase":phase,"url":res.url,"status":res.status,"content_type":ctype}
            responses.append(item)
            log("HISTORY_MEDIA_RESPONSE",item)
    page.on("request",on_request)
    page.on("response",on_response)
    response = page.goto(URL,wait_until="domcontentloaded",timeout=60000)
    if response is None or response.status != 200 or urlsplit(page.url).hostname not in ("mdis.ru","www.mdis.ru"):
        raise RuntimeError("Source unavailable or unexpected redirect")
    raw = response.body()
    (OUT/"source.html").write_bytes(raw)
    page.wait_for_timeout(3500)
    (OUT/"rendered.html").write_text(page.content(),encoding="utf-8")
    page.screenshot(path=str(OUT/"source-desktop.png"),full_page=True,timeout=30000)
    raw_text=raw.decode("utf-8",errors="replace")
    matches=[line.strip()[:1600] for line in raw_text.splitlines() if re.search(r"wavesurfer|play_history|pause_history|<audio|\.mp3|\.wav|data-(?:audio|file|src|url)",line,re.I)]
    log("HISTORY_RAW_MARKUP",matches[:100])
    inventory=page.evaluate("""() => [...document.querySelectorAll('img')].filter(e => /play_history/i.test(e.getAttribute('src')||'') && !/pause_history/i.test(e.getAttribute('src')||'')).map((e,i) => {let p=e.parentElement, chain=[]; for(let j=0;p&&j<5;j++,p=p.parentElement){chain.push({tag:p.tagName,cls:p.className,id:p.id,html:p.outerHTML.slice(0,2000),text:p.innerText?.slice(0,140)});}return {index:i,src:e.getAttribute('src'),chain};})""")
    log("HISTORY_CONTROLS",inventory)
    controls=page.locator('img[src*="play_history"]:not([src*="pause_history"])')
    n=controls.count()
    log("HISTORY_CONTROL_COUNT",n)
    states=[]
    for i in range(n):
        phase = str(YEARS[i]) if n==len(YEARS) else "control-"+str(i)
        item={"phase":phase,"index":i}
        try:
            control=controls.nth(i)
            control.scroll_into_view_if_needed(timeout=5000)
            control.click(timeout=5000)
            page.wait_for_timeout(700)
            item["state"]=page.evaluate("""() => ({audio:[...document.querySelectorAll('audio,video')].map(e=>({src:e.currentSrc||e.src,paused:e.paused,time:e.currentTime,duration:Number.isFinite(e.duration)?e.duration:null,error:e.error?.code||null})),waves:[...document.querySelectorAll('wave,canvas,[class*="waveform"]')].map(e=>({tag:e.tagName,id:e.id,cls:String(e.className)})).slice(0,80)})""")
        except Exception as exc:
            item["error"]=str(exc)[:500]
        states.append(item)
        log("HISTORY_CONTROL_STATE",item)
    phase="script-inspection"
    for url in sorted(scripts):
        if urlsplit(url).hostname not in ("mdis.ru","www.mdis.ru"):
            continue
        try:
            res=page.request.get(url,timeout=10000)
            body=res.body()
            if len(body)>3_000_000: continue
            src=body.decode("utf-8",errors="replace")
            if re.search(r"play_history|pause_history|wavesurfer|\.mp3|\.wav|AudioContext|new Audio\(",src,re.I):
                filename="script-"+hashlib.sha256(url.encode()).hexdigest()[:12]+".js"
                (OUT/filename).write_bytes(body)
                log("HISTORY_SCRIPT",{"url":url,"file":filename,"snippets":[src[max(0,m.start()-110):m.end()+180] for m in list(re.finditer(r"play_history|pause_history|wavesurfer|\.mp3|\.wav|AudioContext|new Audio\(",src,re.I))[:30]]})
        except Exception as exc:
            log("HISTORY_SCRIPT_ERROR",{"url":url,"error":str(exc)[:300]})
    report={"source":URL,"source_sha256":hashlib.sha256(raw).hexdigest(),"expected_years":YEARS,"controls":inventory,"states":states,"requests":requests,"responses":responses}
    (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    log("HISTORY_SUMMARY",{"controls":n,"media_urls":sorted(set(x["url"] for x in requests+responses)),"successful_control_clicks":sum("error" not in x for x in states)})
    browser.close()
