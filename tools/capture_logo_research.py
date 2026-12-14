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
with ThreadPoolExecutor(max_workers=4) as ex:report=list(ex.map(process,SOURCES))
(OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
# Contact sheet gives actual source pixels, not inferred matches.
pairs=[]
for row in report:
    n=row["number"]
    if n > len(logos):
        # New entries have no historic original; source page is the comparison reference.
        for candidate in row["candidates"]:
            import base64
            asset=OUT/candidate["file"]
            print('NEW_CLIENT_LOGO '+str(n)+' '+base64.b64encode(asset.read_bytes()).decode('ascii'),flush=True)
        continue
    original_path=ROOT/logos[n-1]["display"]
    original=svg_preview(original_path.read_bytes()) if original_path.suffix.lower()==".svg" else Image.open(original_path).convert("RGBA")
    for candidate in row["candidates"]:
        pairs.append((n,original,Image.open(OUT/candidate["preview"]).convert("RGBA"),candidate["preview"]))
if pairs:
    sheet=Image.new("RGB",(900,180*len(pairs)),"#eee");draw=ImageDraw.Draw(sheet)
    for i,(n,original,candidate,label) in enumerate(pairs):
        for j,im in enumerate((original,candidate)):
            im=im.copy();im.thumbnail((420,140));bg=Image.new("RGBA",im.size,"white");bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB"),(j*450+(450-im.width)//2,i*180+24))
        draw.text((8,i*180+4),f"{n:02d} original",fill="black")
        draw.text((458,i*180+4),label,fill="black")
    sheet.save(OUT/"source-comparison.jpg",quality=94)
print("LOGO_RESEARCH_SUMMARY "+json.dumps({"targets":len(SOURCES),"retrieved":sum(len(r["candidates"]) for r in report),"targetsWithCandidates":sum(bool(r["candidates"]) for r in report)}),flush=True)
