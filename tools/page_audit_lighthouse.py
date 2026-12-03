#!/usr/bin/env python3
"""Repeatable local Lighthouse baseline, no publishing, no production requests."""
import argparse
import functools
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
METRICS=("largest-contentful-paint","cumulative-layout-shift","first-contentful-paint","speed-index","total-blocking-time","interactive","total-byte-weight")
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_): pass
    def do_POST(self): self.send_error(405)

def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],text=True).strip()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--page",default="")
    parser.add_argument("--request-file",type=Path,required=True)
    parser.add_argument("--expected-sha",required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--lighthouse",type=Path,required=True)
    parser.add_argument("--repeat",type=int,choices=[1,3],default=3)
    args=parser.parse_args()
    request=json.loads(args.request_file.read_text(encoding="utf-8"))
    page=args.page or request["page"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.html",page) or not (ROOT/page).is_file(): parser.error("invalid root page")
    actual=git("rev-parse","HEAD")
    if actual!=args.expected_sha: parser.error("checkout SHA mismatch")
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    chrome=shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
    result={"checkout":actual,"page":page,"blob":git("rev-parse",actual+":"+page),"scope":"loopback only; default OS light; fresh Chrome per run; simulated throttling; not field CWV or production SEO","runs":[],"profiles":{}}
    def write():
        (out/"performance.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    if not chrome:
        result["error"]="Chrome not found";write();raise SystemExit(2)
    result["chrome"]=subprocess.check_output([chrome,"--version"],text=True).strip()
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)+"/"+page
    # Reject outbound requests via a dead local proxy; only the audit server is bypassed.
    flags="--headless --disable-gpu --no-sandbox --proxy-server=http://127.0.0.1:9 --proxy-bypass-list=127.0.0.1;localhost --disable-background-networking"
    try:
        for profile in ("mobile","desktop"):
            for n in range(1,args.repeat+1):
                name=f"{profile}-{n}"
                dest=out/(name+".json")
                row={"profile":profile,"run":n,"status":"BLOCKED"}
                result["runs"].append(row)
                cmd=[str(args.lighthouse.resolve()),url,"--only-categories=performance","--output=json","--output-path="+str(dest),"--quiet","--no-enable-error-reporting","--throttling-method=simulate","--chrome-flags="+flags]
                if profile=="desktop": cmd.append("--preset=desktop")
                try:
                    proc=subprocess.run(cmd,env={**os.environ,"CHROME_PATH":chrome},text=True,capture_output=True,timeout=140)
                    (out/(name+".log")).write_text(proc.stdout+"\n"+proc.stderr,encoding="utf-8")
                    if proc.returncode or not dest.is_file():
                        raise RuntimeError(f"Lighthouse exit {proc.returncode}: {proc.stderr[-500:]}")
                    data=json.loads(dest.read_text(encoding="utf-8"))
                    if data.get("runtimeError"): raise RuntimeError(str(data["runtimeError"]))
                    score=data.get("categories",{}).get("performance",{}).get("score")
                    if score is None: raise RuntimeError("no performance score")
                    audits=data["audits"]
                    metrics={key:audits.get(key,{}).get("numericValue") for key in METRICS}
                    if any(metrics[k] is None for k in ("largest-contentful-paint","cumulative-layout-shift","total-blocking-time")): raise RuntimeError("incomplete metrics")
                    resources=audits.get("network-requests",{}).get("details",{}).get("items",[])
                    top=sorted(resources,key=lambda x:x.get("transferSize",0) or 0,reverse=True)[:5]
                    row.update(status="COMPLETE",lighthouse=data["lighthouseVersion"],score=round(score*100),metrics=metrics,settings=data["configSettings"],warnings=data.get("runWarnings",[]),top_resources=[{"url":x.get("url"),"transferSize":x.get("transferSize"),"resourceSize":x.get("resourceSize")} for x in top])
                except Exception as exc: row["error"]=str(exc)[:700]
                write()
                print("AUDIT_LIGHTHOUSE_CASE "+json.dumps({k:row.get(k) for k in ("profile","run","status","lighthouse","score","metrics","error","top_resources")},ensure_ascii=False),flush=True)
        for profile in ("mobile","desktop"):
            good=[r for r in result["runs"] if r["profile"]==profile and r["status"]=="COMPLETE"]
            result["profiles"][profile]={"completed":len(good),"requested":args.repeat,"median_score":statistics.median(r["score"] for r in good) if good else None,"median_metrics":{k:statistics.median([r["metrics"][k] for r in good if r["metrics"][k] is not None]) for k in METRICS if any(r["metrics"][k] is not None for r in good)}}
    finally:
        server.shutdown();server.server_close();write()
    print("AUDIT_LIGHTHOUSE_SUMMARY "+json.dumps({"checkout":actual,"page":page,"blob":result["blob"],"chrome":result["chrome"],"profiles":result["profiles"],"sha256":hashlib.sha256((out/"performance.json").read_bytes()).hexdigest()},ensure_ascii=False),flush=True)
    if any(v["completed"]!=args.repeat for v in result["profiles"].values()): raise SystemExit(2)
if __name__=="__main__": main()
