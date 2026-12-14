#!/usr/bin/env python3
"""Read-only, bounded retrieval of candidate authentic logo assets, never auto-promote."""
import hashlib,io,json,re,urllib.parse,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from PIL import Image,ImageDraw
import cairosvg,fitz
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-artifacts/logo-source-research";OUT.mkdir(parents=True,exist_ok=True)
BASE=ROOT/"docs/page-audits/clients"
SOURCE_MANIFEST=json.loads((BASE/"logo-source-research.json").read_text())
SOURCES=SOURCE_MANIFEST.get(SOURCE_MANIFEST.get("activeResearchPhase","currentBrandCandidates")) or SOURCE_MANIFEST["candidates"]
logos=json.loads((BASE/"logo-audit.json").read_text())["cards"]
def fetch(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":"MDIS-migration-asset-review/1.0"})
    with urllib.request.urlopen(req,timeout=18) as res:
        data=res.read(limit+1);final=res.geturl()
    if len(data)>limit or urllib.parse.urlsplit(final).scheme!="https":raise ValueError("invalid or oversized response")
    return data,final
def svg_preview(raw):
    # Reject active/external content; use renderer in default safe mode.
    if re.search(rb'<(?:script|foreignObject)\b|<!ENTITY|\b(?:href|src)\s*=\s*["\'](?:https?:|//|file:)',raw,re.I):raise ValueError("unsafe SVG")
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=raw,output_width=1000))).convert("RGBA")
def save_candidate(number,tag,url,raw,folder):
    ext=Path(urllib.parse.urlsplit(url).path).suffix.lower()
    if ext==".svg" or raw.lstrip().startswith(b"<svg") or b"<svg" in raw[:500]:
        preview=svg_preview(raw);ext=".svg"
    else:
        preview=Image.open(io.BytesIO(raw));preview.verify()
        preview=Image.open(io.BytesIO(raw)).convert("RGBA")
        ext={"PNG":".png","JPEG":".jpg","WEBP":".webp","GIF":".gif"}.get(Image.open(io.BytesIO(raw)).format)
        if not ext:raise ValueError("unsupported raster")
    stem=f"{number:02d}-{tag}";asset=folder/(stem+ext);asset.write_bytes(raw)
    preview.save(folder/(stem+"-preview.png"))
    return {"file":str(asset.relative_to(OUT)),"preview":str((folder/(stem+"-preview.png")).relative_to(OUT)),"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"size":list(preview.size),"bytes":len(raw)}
def process(c):
    n=c["number"];folder=OUT/f"{n:02d}"/c.get("id","historical");folder.mkdir(parents=True,exist_ok=True)
    out={"number":n,"id":c.get("id","historical"),"phase":c.get("phase","historical"),"source":c["source"],"note":c["note"],"candidates":[]}
    try:
        if c["kind"]=="positive-raster":
            src=ROOT/logos[n-1]["original"]
            im=Image.open(src).convert("RGB")
            blue_pixels=[(r,g,b) for r,g,b in im.getdata() if b>r+35 and b>g+15]
            assert len(blue_pixels)>im.width*im.height*0.25
            from collections import Counter
            bucket=Counter(tuple((v//8)*8 for v in pix) for pix in blue_pixels).most_common(1)[0][0]
            colors=[pix for pix in blue_pixels if tuple((v//8)*8 for v in pix)==bucket]
            blue=tuple(round(sum(p[i] for p in colors)/len(colors)) for i in range(3))
            delta=tuple(255-v for v in blue);den=sum(v*v for v in delta)
            # Original blue->white foreground coverage; map it onto white->same blue.
            # Only crop if blue rectangle covers nearly the entire original.
            mask=Image.new("L",im.size)
            mask.putdata([255 if b>r+35 and b>g+15 else 0 for r,g,b in im.getdata()])
            box=mask.getbbox();assert box and (box[2]-box[0])>=im.width*0.9 and (box[3]-box[1])>=im.height*0.9
            positive=Image.new("RGB",im.size)
            def swap(p):
                t=max(0,min(1,sum((p[i]-blue[i])*delta[i] for i in range(3))/den))
                if t<0.035:t=0
                if t>0.965:t=1
                return tuple(round(255-t*d) for d in delta)
            positive.putdata([swap(p) for p in im.getdata()])
            positive=positive.crop(box)
            asset=folder/f"{n:02d}-positive.png";positive.save(asset)
            out["candidates"].append({"file":str(asset.relative_to(OUT)),"preview":str(asset.relative_to(OUT)),"url":str(src.relative_to(ROOT)),"sha256":hashlib.sha256(asset.read_bytes()).hexdigest(),"size":list(positive.size),"sourceSha256":hashlib.sha256(src.read_bytes()).hexdigest(),"sourceSize":list(im.size),"blue":list(blue),"crop":list(box),"note":"Positive color mapping from original pixels, no native resolution gain."})
            print("LOGO_SOURCE "+json.dumps(out,ensure_ascii=False),flush=True);return out
        raw,final=fetch(c["url"],c.get("maxBytes",12*1024*1024 if c["kind"] in {"pdf","pdf-crop","pdf-page"} else 3*1024*1024))
        if c["kind"] in {"svg","image"}:
            out["candidates"].append(save_candidate(n,"source",final,raw,folder))
        elif c["kind"]=="pdf-page":
            doc=fitz.open(stream=raw,filetype="pdf");page=doc[c["page"]]
            asset=folder/"full-page.png";page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(str(asset))
            (folder/"source.pdf").write_bytes(raw)
            (folder/"page-geometry.json").write_text(json.dumps({"rect":list(page.rect),"blocks":page.get_text("blocks"),"drawings":[list(x["rect"]) for x in page.get_drawings()]},ensure_ascii=False,indent=2))
            out["candidates"].append({"file":str(asset.relative_to(OUT)),"preview":str(asset.relative_to(OUT)),"url":final,"sha256":hashlib.sha256(asset.read_bytes()).hexdigest(),"size":list(Image.open(asset).size),"sourcePdfSha256":hashlib.sha256(raw).hexdigest(),"page":c["page"]+1,"note":"Full page for visual crop approval; not a publishable logo."})
        elif c["kind"]=="pdf-crop":
            doc=fitz.open(stream=raw,filetype="pdf");page=doc[c["page"]]
            rect=page.rect;clip=fitz.Rect(*[v*d for v,d in zip(c["clip"],[rect.width,rect.height,rect.width,rect.height])])
            page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(str(folder/"full-page.png"))
            pix=page.get_pixmap(matrix=fitz.Matrix(5,5),clip=clip,alpha=False)
            asset=folder/f"{n:02d}-document-crop.png";pix.save(str(asset))
            (folder/"source.pdf").write_bytes(raw)
            out["candidates"].append({"file":str(asset.relative_to(OUT)),"preview":str(asset.relative_to(OUT)),"url":final,"sha256":hashlib.sha256(asset.read_bytes()).hexdigest(),"size":[pix.width,pix.height],"bytes":asset.stat().st_size,"sourcePdfSha256":hashlib.sha256(raw).hexdigest(),"page":c["page"]+1,"clip":list(clip),"renderScale":5,"fullPage":str((folder/"full-page.png").relative_to(OUT)),"note":"Document crop candidate, not native raster master; inspect actual paths/images and page before promotion."})
        elif c["kind"]=="pdf":
            doc=fitz.open(stream=raw,filetype="pdf");page=doc[2]
            p=folder/"brandbook-page-3.png";page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),alpha=False).save(str(p))
            (folder/"brandbook.pdf").write_bytes(raw)
            out["candidates"].append({"file":str((folder/"brandbook.pdf").relative_to(OUT)),"preview":str(p.relative_to(OUT)),"url":final,"sha256":hashlib.sha256(raw).hexdigest(),"page":3})
        else:
            soup=BeautifulSoup(raw,"html.parser")
            hits=[]
            for img in soup.select("img[src], img[data-src], source[srcset]"):
                attrs=" ".join(str(img.get(k,"")) for k in ("src","data-src","srcset","class","alt","id"))
                if not re.search(r"logo|логотип|brand|gardia|gardi|гардия|росгосстрах|rosseti|россети|1721e8f2",attrs,re.I):continue
                src=img.get("data-src") or img.get("src") or img.get("srcset","").split(",")[0].split(" ")[0]
                u=urllib.parse.urljoin(final,src)
                if urllib.parse.urlsplit(u).scheme=="https" and u not in hits:hits.append(u)
            for svg in soup.select("a[class*='logo'] svg, [class*='logo'] > svg, svg[class*='logo'], header svg")[:12]:
                try:
                    rawsvg=str(svg).encode()
                    if b"xmlns=" not in rawsvg:rawsvg=rawsvg.replace(b"<svg",b'<svg xmlns="http://www.w3.org/2000/svg"',1)
                    out["candidates"].append(save_candidate(n,f"inline-{len(out['candidates'])+1}",final,rawsvg,folder))
                except Exception as e:out.setdefault("assetErrors",[]).append({"url":final,"error":str(e)})
            for pos,u in enumerate(hits[:12]):
                try:
                    data,f=fetch(u,2*1024*1024)
                    out["candidates"].append(save_candidate(n,f"image-{pos+1}",f,data,folder))
                except Exception as e:out.setdefault("assetErrors",[]).append({"url":u,"error":str(e)})
    except Exception as e:out["error"]=str(e)
    print("LOGO_SOURCE "+json.dumps(out,ensure_ascii=False),flush=True);return out

# Scoped follow-up: candidates for additional clients confirmed in MDIS publications.
import base64
targets=SOURCE_MANIFEST["additionalClientResearch"]["targets"]
def candidate_png(n,raw,url,label):
    if b"<svg" in raw[:500]:
        try: im=svg_preview(raw)
        except Exception as e: raise ValueError(f"svg: {e}")
    else:
        im=Image.open(io.BytesIO(raw)).convert("RGBA")
    if min(im.size)<12:raise ValueError("too small")
    native=list(im.size)
    im.thumbnail((1000,500))
    bg=Image.new("RGBA",im.size,"white");bg.alpha_composite(im)
    im=bg.convert("RGB")
    # Keep the actual source geometry; no logo redrawing.
    buf=io.BytesIO();im.save(buf,format="PNG",optimize=True);png=buf.getvalue()
    meta={"number":n,"url":url,"label":label,"sourceSha256":hashlib.sha256(raw).hexdigest(),"sha256":hashlib.sha256(png).hexdigest(),"sourceSize":native,"size":list(im.size)}
    # Print bounded image data to permit visual review in connector; all images are public.
    print("CANDIDATE "+json.dumps(meta,ensure_ascii=False)+" DATA "+base64.b64encode(png).decode("ascii"),flush=True)
    (OUT/f"{n}-{hashlib.sha256(png).hexdigest()[:12]}.png").write_bytes(png)
    return meta
def discover(t):
    n=t["number"]; found=[]; errors=[]
    if n in (39,40):
        if n==40:return {"number":n,"note":"shared page with 39"}
        try:
            raw,url=fetch(t["urls"][0],64*1024*1024);doc=fitz.open(stream=raw,filetype="pdf");page=doc[6]
            pix=page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False)
            png=pix.tobytes("png")
            # Full page needed for exact branch crop bounds.
            meta={"number":39,"url":url,"page":7,"rect":list(page.rect),"sourcePdfSha256":hashlib.sha256(raw).hexdigest()}
            print("BRANCH_PAGE "+json.dumps(meta)+" DATA "+base64.b64encode(png).decode(),flush=True)
            (OUT/"branch-full.png").write_bytes(png)
        except Exception as e:errors.append(str(e))
        return {"number":n,"errors":errors}
    for page in t["urls"]:
        try:
            raw,final=fetch(page,5*1024*1024);soup=BeautifulSoup(raw,"html.parser")
            assets=[]
            for img in soup.select("img[src], img[data-src], img[srcset], object[data], embed[src]"):
                attrs=" ".join(str(img.get(k,"")) for k in ("src","data-src","srcset","class","alt","id","title"))
                parent=" ".join(str(img.parent.get(k,"")) for k in ("id","class","title")) if img.parent and hasattr(img.parent,"get") else ""
                if not re.search(r"logo|логотип|brand|rosenergoatom|росэнергоатом|rosneft|mosenergo|gazprom|raiffeisen|sber|dvgk|дгк|rzd|атомстрой|tsniimash",attrs+" "+parent,re.I):continue
                if n==36 and "nts-ees.ru" in final and not re.search(r"росэнергоатом|rosenergoatom|реа",attrs,re.I):continue
                src=img.get("data-src") or img.get("src") or img.get("data") or img.get("srcset","").split(",")[0].split(" ")[0]
                u=urllib.parse.urljoin(final,src)
                if u.startswith("https://") and u not in assets:assets.append(u)
            for svg in soup.select("a[class*='logo'] svg, [class*='logo'] > svg, svg[class*='logo'], header svg, a[aria-label*='логотип'] svg")[:8]:
                try:
                    ss=str(svg)
                    if "xmlns=" not in ss:ss=ss.replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"',1)
                    if "<use" in ss:
                        # External sprite or inline symbol.
                        use=svg.find("use");ref=use.get("href") or use.get("xlink:href") if use else None
                        if ref and "#" in ref:
                            src,frag=ref.split("#",1)
                            source=soup
                            if src:
                                raw2,_=fetch(urllib.parse.urljoin(final,src),4*1024*1024);source=BeautifulSoup(raw2,"xml")
                            sym=source.find(id=frag)
                            if sym:
                                ss='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+str(sym.get("viewBox") or svg.get("viewBox") or "0 0 300 100")+'">'+''.join(map(str,sym.contents))+'</svg>'
                    found.append(candidate_png(n,ss.encode(),final,"inline-svg"))
                except Exception as e:errors.append(str(e))
                if len(found)>=3:break
            for u in assets[:10]:
                if len(found)>=4:break
                try:
                    b,f=fetch(u,3*1024*1024);found.append(candidate_png(n,b,f,"image"))
                except Exception as e:errors.append(str(e))
            if found:break
        except Exception as e:errors.append(str(e))
    return {"number":n,"found":found,"errors":errors[:12]}
with ThreadPoolExecutor(max_workers=6) as ex: report=list(ex.map(discover,targets))
(OUT/"additional-clients.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
for item in report:print("ADDITIONAL_CLIENT_RESULT "+json.dumps(item,ensure_ascii=False),flush=True)
