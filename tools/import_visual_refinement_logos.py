#!/usr/bin/env python3
"""Import only visually approved logo refinements from pinned research artifact."""
import hashlib,io,json,re,sys
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"docs/page-audits/clients"
ART=Path(sys.argv[1])
def read(n):return json.loads((BASE/n).read_text())
def write(n,x):(BASE/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def sha(b):return hashlib.sha256(b).hexdigest()
rev=read("client-status-revision.json"); sites=read("website-audit.json"); logos=read("logo-audit.json"); research=read("logo-source-research.json")
plan=research["visualRefinementReview"]
assert [c["number"] for c in plan["selected"]]==[1,2,26]
assert sum(c["public"] for c in rev["cards"])==25 and sum(c["status"]=="archive" for c in rev["cards"])==6
page=(ROOT/"clients.html").read_text(); register=(BASE/"CLIENT_REGISTER.md").read_text()
assert "duration:1680" in (ROOT/"assets/clients-logo-motion.js").read_text()
assert "flex:0 0 calc((100% - 48px)/5)" in page
changes=[]
for c in plan["selected"]:
    n=c["number"]; num=f"{n:02d}"
    raw=(ART/c["file"]).read_bytes()
    assert sha(raw)==c["sha256"]
    source_hash=sha(raw); size=c["size"]; extra={}
    if c["ext"]=="svg":
        root=ET.fromstring(raw);assert root.tag.endswith("svg") and root.attrib.get("viewBox")=="0 0 400 280"
        assert b"<!ENTITY" not in raw and b"<!DOCTYPE" not in raw
        for e in root.iter():
            assert e.tag.split("}")[-1] in {"svg","g","defs","linearGradient","path","rect","stop"}
            for k,v in e.attrib.items():
                k=k.split("}")[-1].lower()
                assert not k.startswith("on")
                if k in {"href","src"}:assert v.startswith("#")
                if "url(" in v.lower():assert re.fullmatch(r"url\(#[\w-]+\)",v)
    else:
        im=Image.open(io.BytesIO(raw));im.verify()
        im=Image.open(io.BytesIO(raw));assert list(im.size)==size
        if n==1:
            assert im.mode=="RGBA" and list(im.getbbox())==c["crop"]
            source_asset=f"assets/clients/{num}/logo/refinement-source.png"
            assert not (ROOT/source_asset).exists();(ROOT/source_asset).write_bytes(raw)
            im=im.crop(tuple(c["crop"]));assert list(im.size)==c["cropSize"] and sha(im.tobytes())==c["cropPixelSha256"]
            buf=io.BytesIO();im.save(buf,format="PNG");raw=buf.getvalue();size=list(im.size)
            extra={"sourceAsset":source_asset,"crop":c["crop"],"cropPixelSha256":c["cropPixelSha256"]}
        else:assert im.format=="JPEG"
    asset=f"assets/clients/{num}/logo/refined-brand.{c['ext']}"
    target=ROOT/asset;assert not target.exists();target.write_bytes(raw)
    old=logos["cards"][n-1]
    logos["cards"][n-1]={"number":n,"original":old["original"],"display":asset,"previousDisplay":old["display"],"sha256":sha(raw),"size":size,"status":"authentic-higher-quality-source-verified","sourceUrl":c["source"],"sourcePage":c["sourcePage"],"sourceSha256":source_hash,"sourceSize":c["size"],"sourceArtifact":16635838818,"note":c["note"],**extra,"previousAudit":old}
    row=rev["cards"][n-1];assert row["public"] and row["status"]=="keep"
    row["logoEvidence"]={"path":asset,"source":c["source"],"sha256":sha(raw),"sourceSha256":source_hash,"artifact":16635838818,**extra}
    row["reason"]+=" "+c["note"];row["evidence"].append(c["sourcePage"])
    pattern=rf'<article class="client-card" id="client-{num}"[^>]*>.*?</article>'
    def patch(m):
        return re.sub(r'(<img src=")[^"]+(")(?: style="--logo-source-width:[^"]+")?',lambda v:v[1]+asset+v[2],m[0],count=1)
    page,count=re.subn(pattern,patch,page,flags=re.S);assert count==1
    lines=register.splitlines();pos=next(i for i,line in enumerate(lines) if line.startswith(f"| {num} |"))
    fields=lines[pos].split(" | ");assert len(fields)==6
    fields[4]+=" Улучшенный оригинальный знак: [источник]("+c["source"]+"), SHA-256 "+sha(raw)+". "+c["note"]
    lines[pos]=" | ".join(fields);register="\n".join(lines)+"\n"
    changes.append({"number":n,"asset":asset,"sha256":sha(raw),"size":size})
assert [int(n) for n in re.findall(r'<article class="client-card" id="client-(\d+)"',page)]==[c["number"] for c in rev["cards"] if c["public"]]
assert sum(c["public"] and bool(c["website"]) for c in sites["cards"])==25
rev.setdefault("history",[]).append({"date":"2026-12-12","note":"Owner visual refinement: improved original logos 01/02/26, no catalogue membership change","changes":changes})
research["visualRefinementReview"]["importedAssets"]=changes
note="\n\n## Визуальная доработка №46 после просмотра владельцем\nЛоготипы №01 (официальный PNG, прозрачные поля удалены, 712×412), №02 (подлинный SVG партнёра), №26 (официальный синий знак на белом, 448×257) подключены. Поворот 1,68 с, desktop 5×5, tablet сбалансированные последние ряды 3+2. Все 25 клиентов и 42 документа сохранены. Источники и SHA-256 в logo-audit.json. Проверки перед коммитом обязательны.\n"
register+=note
for f in ("2026-12-11-separation.md","CANDIDATE_CLOSEOUT_2026-12-12.md"):
    with (BASE/f).open("a") as out:out.write(note)
(BASE/"CLIENT_REGISTER.md").write_text(register);(ROOT/"clients.html").write_text(page)
write("client-status-revision.json",rev);write("logo-audit.json",logos);write("logo-source-research.json",research)
print("VISUAL_REFINEMENT_ASSETS",json.dumps(changes,ensure_ascii=False),flush=True)
