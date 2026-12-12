#!/usr/bin/env python3
"""Read-only network verification of existing and identity-confirmed candidate client URLs."""
import json,re,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-artifacts/client-website-check";OUT.mkdir(parents=True,exist_ok=True)
cards=json.loads((ROOT/"docs/page-audits/clients/website-audit.json").read_text())["cards"]
def check(card):
    url=card.get("website") or card.get("candidateWebsite")
    result={"number":card["number"],"title":card["title"],"url":url,"published":bool(card.get("website"))}
    if not url:return result|{"status":"no-confirmed-url"}
    try:
        scheme=urllib.parse.urlsplit(url).scheme
        owner_http=(card["number"]==6 and url=="http://ttc-es.com/" and card.get("ownerProvidedUrl",{}).get("httpException") is True)
        if scheme!="https" and not owner_http:raise ValueError("expected HTTPS")
        if owner_http:result["ownerHttpException"]=True
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; MDISMigrationLinkCheck/1.0)","Accept":"text/html,application/xhtml+xml","Accept-Language":"ru,en;q=0.8"})
        with urllib.request.urlopen(req,timeout=20) as res:
            raw=res.read(1024*1024)
            final=res.geturl()
            status=res.status
            ct=res.headers.get("Content-Type","")
        soup=BeautifulSoup(raw,"html.parser")
        title=soup.title.get_text(" ",strip=True) if soup.title else ""
        headings=[x.get_text(" ",strip=True) for x in soup.select("h1,h2")[:8]]
        desc=soup.find("meta",attrs={"name":"description"})
        excerpt=re.sub(r"\s+"," ",soup.get_text(" ",strip=True))[:900]
        result.update(status="http-ok" if status==200 and urllib.parse.urlsplit(final).scheme=="https" else "manual-review",http=status,final=final,contentType=ct,pageTitle=title,headings=headings,description=desc.get("content","") if desc else "",excerpt=excerpt)
        if not excerpt.strip() or re.search(r"домен (продается|продаётся)|domain (for sale|expired)|parking|captcha|access denied|проверка браузера|проверка безопасности|проверки безопасности|доступ ограничен|just a moment",title+" "+excerpt,re.I):
            result["status"]="manual-review"
    except Exception as e:
        result.update(status="unreachable-from-runner",error=str(e))
    return result
with ThreadPoolExecutor(max_workers=5) as pool:
    results=list(pool.map(check,cards))
(OUT/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
for item in results:print("CLIENT_WEBSITE_CHECK "+json.dumps(item,ensure_ascii=False),flush=True)
print("CLIENT_WEBSITE_SUMMARY "+json.dumps({"total":len(results),"published":sum(x["published"] for x in results),"httpOk":sum(x["status"]=="http-ok" for x in results),"manualReview":sum(x["status"]=="manual-review" for x in results),"unreachable":sum(x["status"]=="unreachable-from-runner" for x in results),"noUrl":sum(x["status"]=="no-confirmed-url" for x in results)}),flush=True)
