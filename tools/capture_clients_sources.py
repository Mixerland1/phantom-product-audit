#!/usr/bin/env python3
"""Read-only inventory of original client cards, details and assets."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,urlopen
import hashlib,json,re
from bs4 import BeautifulSoup
URL="https://mdis.ru/about/clients/"
OUT=Path("qa-artifacts/clients-source")
OUT.mkdir(parents=True,exist_ok=True)
HOSTS={"mdis.ru","www.mdis.ru"}
def fetch(url,limit=20*1024*1024):
    p=urlsplit(url)
    if p.scheme!="https" or p.hostname not in HOSTS:raise ValueError("Unexpected URL "+url)
    with urlopen(Request(url,headers={"User-Agent":"MDIS-client-migration-audit/1.0"}),timeout=30) as resp:
        if resp.status!=200 or urlsplit(resp.geturl()).hostname not in HOSTS:raise ValueError("Unexpected response "+url)
        b=resp.read(limit+1)
        if not b or len(b)>limit:raise ValueError("Invalid size "+url)
        return b,resp.headers.get("Content-Type","")
def absolute(url,base=URL):
    return urljoin(base,url).replace("http://mdis.ru/","https://mdis.ru/",1).replace("http://www.mdis.ru/","https://www.mdis.ru/",1)
def image_info(img,base):
    return {k:img.get(k) for k in ("alt","src","data-src","srcset","data-original") if img.get(k) is not None}|{"url":absolute(img.get("data-src") or img.get("data-original") or img.get("src") or "",base)}
def source_asset(info,folder):
    url=info["url"]
    if urlsplit(url).hostname not in HOSTS or not urlsplit(url).path.startswith(("/upload/","/local/")):return info|{"downloaded":False,"reason":"not an original site asset path"}
    b,ctype=fetch(url)
    if not (ctype.startswith("image/") or ctype.startswith("application/octet-stream")):raise ValueError("Unexpected image type "+ctype)
    suffix=Path(urlsplit(url).path).suffix.lower()
    if suffix not in {".jpg",".jpeg",".png",".gif",".webp",".svg",".bmp",".avif"}:raise ValueError("Unexpected image suffix "+suffix)
    digest=hashlib.sha256(b).hexdigest()
    filename=folder/(digest[:20]+suffix);filename.parent.mkdir(parents=True,exist_ok=True);filename.write_bytes(b)
    return info|{"downloaded":True,"bytes":len(b),"sha256":digest,"file":str(filename.relative_to(OUT)),"content_type":ctype}
def detail(item):
    try:
        body,_=fetch(item["detail_url"],4*1024*1024)
        folder=OUT/f'{item["number"]:02d}';folder.mkdir(exist_ok=True)
        (folder/"detail.html").write_bytes(body)
        soup=BeautifulSoup(body,"html.parser")
        h1=soup.find("h1")
        if not h1:raise ValueError("No detail h1")
        # Save exact heading container and its next two ancestor candidates;
        # later editor inspects actual structure, not inferred empty text.
        scopes=[]
        node=h1
        for _ in range(5):
            if node is None or node.name in ("body","html","[document]"):break
            scopes.append({"tag":node.name,"class":node.get("class"),"id":node.get("id"),"text":node.get_text(" ",strip=True)[:6000],"images":[image_info(i,item["detail_url"]) for i in node.select("img")],"links":[{"text":a.get_text(" ",strip=True),"url":absolute(a.get("href",""),item["detail_url"])} for a in node.select("a[href]")]})
            node=node.parent
        # Independently list all uploaded images/docs; raw HTML remains the truth.
        uploads=[image_info(i,item["detail_url"]) for i in soup.select("img") if "/upload/" in (i.get("data-src") or i.get("src") or "")]
        upload_assets=[]
        for i in uploads:
            upload_assets.append(source_asset(i,folder/"detail-assets"))
        logo=source_asset(item["logo"],folder/"logo")
        result=item|{"ok":True,"title":h1.get_text(" ",strip=True),"source_sha256":hashlib.sha256(body).hexdigest(),"logo":logo,"scopes":scopes,"detail_uploads":upload_assets}
    except Exception as exc:result=item|{"ok":False,"error":str(exc)}
    print("CLIENT_SOURCE "+json.dumps({k:v for k,v in result.items() if k!="scopes"}|{"scopes":[{"tag":s["tag"],"class":s["class"],"text":s["text"][:1500],"images":s["images"][:8]} for s in result.get("scopes",[])]},ensure_ascii=False),flush=True)
    return result
def main():
    raw,_=fetch(URL,4*1024*1024);(OUT/"index.html").write_bytes(raw)
    soup=BeautifulSoup(raw,"html.parser")
    links=[a for a in soup.select("a[href]") if a.get_text(" ",strip=True).lower()=="подробнее" and re.fullmatch(r"/about/clients/[^/]+/?",urlsplit(absolute(a["href"])).path)]
    if len(links)!=31:raise ValueError("Expected 31 original client links, found "+str(len(links)))
    inventory=[]
    for number,a in enumerate(links,1):
        parent=a.parent
        candidates=[]
        while parent is not None and parent.name not in ("body","html"):
            imgs=parent.select("img")
            details=[x for x in parent.select("a[href]") if x.get_text(" ",strip=True).lower()=="подробнее"]
            if len(imgs)==1 and len(details)==1:
                candidates=imgs;break
            parent=parent.parent
        if len(candidates)!=1:raise ValueError("Cannot identify unique card logo "+str(number)+" "+a["href"])
        inventory.append({"number":number,"detail_url":absolute(a["href"]),"logo":image_info(candidates[0],URL),"card_class":parent.get("class"),"card_html":str(parent)})
    if len({x["detail_url"] for x in inventory})!=31:raise ValueError("Duplicate detail routes")
    with ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(detail,inventory))
    report={"source":URL,"source_sha256":hashlib.sha256(raw).hexdigest(),"count":len(records),"cards":records}
    (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print("CLIENT_SOURCE_SUMMARY "+json.dumps({"count":len(records),"ok":sum(x["ok"] for x in records),"logos":sum(x["logo"].get("downloaded",False) for x in records),"detail_uploads":sum(len(x.get("detail_uploads",[])) for x in records)}))
    return 0 if all(x["ok"] and x["logo"].get("downloaded") for x in records) else 1
if __name__=="__main__":raise SystemExit(main())
