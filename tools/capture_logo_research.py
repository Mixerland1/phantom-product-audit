#!/usr/bin/env python3
"""Read-only, bounded authentic logo candidate retrieval, no auto-promotion."""
import base64,hashlib,io,json,re,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageChops
from bs4 import BeautifulSoup
import cairosvg,fitz
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-artifacts/logo-source-research";OUT.mkdir(parents=True,exist_ok=True)
targets=[{"number":64,"kind":"site","url":"https://kubanenergo.rosseti-yug.ru/","source":"https://kubanenergo.rosseti-yug.ru/"},{"number":64,"kind":"site","url":"https://rosseti-yug.ru/","source":"https://rosseti-yug.ru/"},{"number":64,"kind":"site","url":"https://ar2025.rosseti-yug.ru/ru/0/3/index.html","source":"https://ar2025.rosseti-yug.ru/ru/0/3/index.html"}]
def fetch(url,limit=64*1024*1024):
    req=urllib.request.Request(url,headers={"User-Agent":"MDIS-migration-asset-review/1.0 (public company logo review)"})
    with urllib.request.urlopen(req,timeout=12) as res:
        data=res.read(limit+1);final=res.geturl()
    if len(data)>limit or not final.startswith("https://"):raise ValueError("invalid response")
    return data,final
def render(raw):
    if b"<svg" in raw[:1500]:
        if re.search(rb'<(?:script|foreignObject)\b|<!ENTITY|\b(?:href|src)\s*=\s*["\'](?:https?:|//|file:)',raw,re.I):raise ValueError("unsafe SVG")
        return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=raw,output_width=1000))).convert("RGBA")
    return Image.open(io.BytesIO(raw)).convert("RGBA")
def save(t,im,url,raw,extra={}):
    native=list(im.size)
    bg=Image.new("RGBA",im.size,"white");bg.alpha_composite(im);im=bg.convert("RGB")
    # Crop only white outer margins; keep all marks and text.
    diff=ImageChops.difference(im,Image.new("RGB",im.size,"white")).convert("L").point(lambda x:255 if x>20 else 0)
    box=diff.getbbox()
    if not box:raise ValueError("blank mark")
    im=im.crop(box);im.thumbnail((800,500))
    buf=io.BytesIO();im.save(buf,"PNG",optimize=True);png=buf.getvalue()
    meta={"number":t["number"],"url":url,"source":t["source"],"sha256":hashlib.sha256(png).hexdigest(),"sourceSha256":hashlib.sha256(raw).hexdigest(),"sourceSize":native,"size":list(im.size),"crop":box,**extra}
    (OUT/f'{t["number"]}-{meta["sha256"][:12]}.png').write_bytes(png)
    print("CANDIDATE "+json.dumps(meta,ensure_ascii=False)+" DATA "+base64.b64encode(png).decode(),flush=True)
    return meta
def individual(t):
    try:
        if t["kind"]=="commons":
            f=t["file"];h=hashlib.md5(f.encode()).hexdigest();url=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(f)}'
            raw,final=fetch(url,5*1024*1024);return save(t,render(raw),final,raw,{"kind":"commons"})
        if t["kind"]=="image":
            raw,final=fetch(t["url"],5*1024*1024);return save(t,render(raw),final,raw,{"kind":"image"})
        raw,final=fetch(t["url"],5*1024*1024);soup=BeautifulSoup(raw,"html.parser")
        print("PAGE "+json.dumps({"url":final,"title":soup.title.get_text() if soup.title else "", "images":[{"src":i.get("src"),"alt":i.get("alt"),"class":i.get("class")} for i in soup.select("img[src]")[:40]],"svg":[str(i)[:400] for i in soup.select("header svg, .header svg, [class*=logo] svg")[:8]]},ensure_ascii=False),flush=True)
        for img in soup.select("img[src]")[:40]:
            attr=" ".join(str(img.get(k,"")) for k in ("src","class","alt","title"))
            if not re.search(r"logo|логотип|brand|rosseti|россети|kuban",attr,re.I):continue
            u=urllib.parse.urljoin(final,img["src"])
            try:
                b,f=fetch(u,2*1024*1024);save(t,render(b),f,b,{"kind":"site"})
            except Exception as e:print("IMAGE_ERROR "+str(e),flush=True)
        for svg in soup.select("header svg, .header svg, [class*=logo] svg")[:8]:
            try:
                b=str(svg).replace("viewbox=", "viewBox=").replace("preserveaspectratio=", "preserveAspectRatio=").replace("gradientunits=", "gradientUnits=").replace("gradienttransform=", "gradientTransform=").encode();save(t,render(b),final,b,{"kind":"inline-svg","note":"SVG serialization restores case-sensitive attributes"})
            except Exception as e:print("SVG_ERROR "+str(e),flush=True)
        return {"number":t["number"],"site":final}
    except Exception as e:
        print("SOURCE_ERROR "+json.dumps({"number":t["number"],"error":str(e)},ensure_ascii=False),flush=True)
        return {"number":t["number"],"error":str(e)}
def document(group):
    url=group[0]["url"]
    try:
        raw,final=fetch(url);doc=fitz.open(stream=raw,filetype="pdf")
        result=[]
        for t in group:
            page=doc[t["page"]];r=page.rect;clip=fitz.Rect(*[v*d for v,d in zip(t["clip"],[r.width,r.height,r.width,r.height])])
            pix=page.get_pixmap(matrix=fitz.Matrix(8,8),clip=clip,alpha=False)
            im=Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")
            try:result.append(save(t,im,final,raw,{"kind":"pdf","page":t["page"]+1,"clip":list(clip),"renderScale":8}))
            except Exception as e:print("SOURCE_ERROR "+json.dumps({"number":t["number"],"error":str(e)}),flush=True)
        return result
    except Exception as e:
        for t in group:print("SOURCE_ERROR "+json.dumps({"number":t["number"],"error":str(e)},ensure_ascii=False),flush=True)
        return []
groups={}
for t in targets:
    if t["kind"]=="pdf":groups.setdefault(t["url"],[]).append(t)
with ThreadPoolExecutor(max_workers=4) as ex:
    jobs=[ex.submit(document,g) for g in groups.values()]
    # Sequential Commons requests to avoid concurrent rate limits.
    results=[individual(t) for t in targets if t["kind"]!="pdf"]+[j.result() for j in jobs]
(OUT/"report.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("RESEARCH_COMPLETE",flush=True)
