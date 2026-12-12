#!/usr/bin/env python3
"""Read-only partner evidence retrieval. No publication or automatic identity approval."""
import json,hashlib,io,re,urllib.request,urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-partner-evidence";OUT.mkdir(exist_ok=True)
manifest=json.loads((ROOT/"docs/page-audits/partners/source-register.json").read_text())
def fetch(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":"MDIS-migration-audit/1.0"})
    with urllib.request.urlopen(req,timeout=18) as res:
        data=res.read(limit+1);final=res.geturl();status=res.status
    if len(data)>limit:raise ValueError("response exceeds bound")
    return data,final,status
def asset(row):
    id,url=row["id"],row["url"]; folder=OUT/id;folder.mkdir(exist_ok=True)
    results=[]
    candidate=re.sub(r"/resize_cache/iblock/([^/]+)/[^/]+/",r"/iblock/\1/",url)
    for variant,link in [("published",url)]+([("possible-original",candidate)] if candidate!=url else []):
        try:
            raw,final,status=fetch(link,12*1024*1024)
            assert urllib.parse.urlsplit(final).hostname in {"mdis.ru","www.mdis.ru"}
            im=Image.open(io.BytesIO(raw));im.verify()
            im=Image.open(io.BytesIO(raw));ext={"JPEG":"jpg","PNG":"png","WEBP":"webp","GIF":"gif"}.get(im.format)
            assert ext
            dest=folder/(variant+"."+ext);dest.write_bytes(raw)
            results.append({"variant":variant,"url":link,"final":final,"file":str(dest.relative_to(OUT)),"size":list(im.size),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
        except Exception as e:results.append({"variant":variant,"url":link,"error":str(e)})
    return {"id":id,"assets":results}
def website(p):
    links=[]
    for url in dict.fromkeys(x for x in [p["oldUrl"],p["newUrl"]] if x):
        try:
            if "://" not in url:url="https://"+url
            req=urllib.request.Request(url,headers={"User-Agent":"MDIS-migration-audit/1.0"})
            with urllib.request.urlopen(req,timeout=15) as res:
                raw=res.read(192*1024);final=res.geturl();code=res.status
                charset=res.headers.get_content_charset() or "utf-8"
            try:html=raw.decode(charset,errors="replace")
            except LookupError:html=raw.decode("utf-8",errors="replace")
            title=re.search(r"<title[^>]*>(.*?)</title>",html,re.I|re.S)
            links.append({"url":url,"final":final,"status":code,"title":re.sub(r"\s+"," ",title[1]).strip()[:250] if title else None,"identity":"manual-review-required"})
        except Exception as e:links.append({"url":url,"error":str(e),"identity":"manual-review-required"})
    return {"id":p["id"],"name":p["name"],"links":links}
rows=[{"id":p["id"],"url":p["logoUrl"]} for p in manifest["partners"]]+manifest["documents"]
with ThreadPoolExecutor(max_workers=6) as pool:
    assets=list(pool.map(asset,rows))
    sites=list(pool.map(website,manifest["partners"]))
try:
    raw,final,status=fetch(manifest["extraDocument"]["url"],12*1024*1024)
    assert raw.startswith(b"%PDF-") and urllib.parse.urlsplit(final).hostname in {"mdis.ru","www.mdis.ru"}
    (OUT/"microsoft-certificate.pdf").write_bytes(raw)
    pdf={"url":final,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
except Exception as e:pdf={"error":str(e)}
report={"source":manifest["source"],"baseSha":manifest["baseSha"],"assets":assets,"sites":sites,"microsoftCertificate":pdf}
(OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
for item in assets: print("PARTNER_ASSET "+json.dumps(item,ensure_ascii=False),flush=True)
for item in sites: print("PARTNER_SITE "+json.dumps(item,ensure_ascii=False),flush=True)
print("PARTNER_SUMMARY "+json.dumps({"rows":len(sites),"assetRows":len(assets),"retrieved":sum("file" in a for r in assets for a in r["assets"]),"pdf":pdf},ensure_ascii=False),flush=True)
