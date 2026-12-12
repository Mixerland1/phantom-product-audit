#!/usr/bin/env python3
"""Final owner-approved logos; exact pinned PDF, approved public PNG, no SVG active content."""
import hashlib,io,json,re,sys,urllib.request,urllib.parse
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"docs/page-audits/clients"
ART=Path(sys.argv[1])
def read(n):return json.loads((BASE/n).read_text())
def write(n,x):(BASE/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def sha(b):return hashlib.sha256(b).hexdigest()
rev=read("client-status-revision.json"); sites=read("website-audit.json"); logos=read("logo-audit.json"); research=read("logo-source-research.json"); plan=research["finalOwnerLogoReview"]
assert sum(c["public"] for c in rev["cards"])==25
assert sum(c["status"]=="archive" for c in rev["cards"])==6
assert all(c["status"] not in {"hold","merge"} for c in rev["cards"])
pdf=(ART/"09/rosseti-branch-brandbook-2025/source.pdf").read_bytes()
assert sha(pdf)==plan["pdfSha256"]
doc=fitz.open(stream=pdf,filetype="pdf"); p=doc[6]
assert len(p.get_images())==0 and len(p.get_drawings())==227
page=(ROOT/"clients.html").read_text(); register=(BASE/"CLIENT_REGISTER.md").read_text()
changes=[]
assets=[]
for c in plan["branchCrops"]:
    pix=p.get_pixmap(matrix=fitz.Matrix(c["scale"],c["scale"]),clip=fitz.Rect(*c["clip"]),alpha=False)
    assert [pix.width,pix.height]==c["size"]
    assets.append((c["number"],pix.tobytes("png"),c["size"],research["branchCandidates"][0]["source"],"Official 2025 brandbook p.7, vector-rendered exact branch-specific lockup; visual crop approved.",{"sourcePdfSha256":plan["pdfSha256"],"clip":c["clip"],"renderScale":c["scale"]}))
url=plan["rgslThumbnail"]
req=urllib.request.Request(url,headers={"User-Agent":"MDIS-migration-asset-review/1.0"})
with urllib.request.urlopen(req,timeout=25) as res:
    assert urllib.parse.urlsplit(res.geturl()).hostname in {"thumb.wikimedia.org","upload.wikimedia.org"}
    raw=res.read(3*1024*1024+1)
assert len(raw)<=3*1024*1024 and raw.startswith(b"\x89PNG\r\n\x1a\n")
im=Image.open(io.BytesIO(raw)); im.verify()
im=Image.open(io.BytesIO(raw)).convert("RGBA")
v=plan["rgslValidation"]
w,h=im.size
assert v["minWidth"]<=w<=v["maxWidth"] and v["aspectMin"]<=w/h<=v["aspectMax"], ("unexpected PNG dimensions",im.size)
mask=Image.new("L",im.size)
mask.putdata([255 if a>128 and r>g*1.6 and r>b*1.6 else 0 for r,g,b,a in im.getdata()])
bbox=mask.getbbox()
assert bbox and bbox[2]-bbox[0]>=w*0.95 and bbox[3]-bbox[1]>=h*0.95
grid=mask.crop(bbox).resize(tuple(v["maskGrid"]),Image.Resampling.BOX)
fingerprint="".join("1" if p>=128 else "0" for p in grid.getdata())
expected=v["maskFingerprint"]
assert len(fingerprint)==len(expected)==384
mismatches=sum(x!=y for x,y in zip(fingerprint,expected))
assert mismatches<=v["maxMaskMismatches"], ("owner reference contour mismatch",mismatches)
plan["rgslActualResponse"]={"size":list(im.size),"sha256":sha(raw),"maskMismatches":mismatches}
print("RGS_REFERENCE_MATCH",json.dumps(plan["rgslActualResponse"]),flush=True)
# Verify red/transparent wordmark rather than a wrong asset or security page.
small=im.resize((384,54)); ink=[(r,g,b,a) for r,g,b,a in small.getdata() if a>128 and min(r,g,b)<200]
assert len(ink)>1000 and sum(r>g*1.6 and r>b*1.6 for r,g,b,a in ink)>len(ink)*0.95
assets.append((20,raw,list(im.size),url,"Owner-approved red RGS Life wordmark; Wikimedia PNG rendering of the supplied 2018 SVG, actual dimensions and owner-reference silhouette verified. Original SVG rejected by safety gate; no active SVG published.",{"sourceFilePage":research["insurerOwnerReferences"]["wikipedia"]["page"]}))
for n,raw,size,source,note,extra in assets:
    num=f"{n:02d}"; asset=f"assets/clients/{num}/logo/owner-final-brand.png"; target=ROOT/asset
    assert not target.exists();target.write_bytes(raw)
    old=logos["cards"][n-1]
    logos["cards"][n-1]={"number":n,"original":old["original"],"display":asset,"previousDisplay":old["display"],"sha256":sha(raw),"size":size,"status":"owner-final-source-verified","sourceUrl":source,"note":note,**extra,"previousAudit":old}
    row=rev["cards"][n-1];assert row["public"]
    row["logoEvidence"]={"path":asset,"source":source,"sha256":sha(raw),**extra};row["reason"]+=" "+note
    pattern=rf'<article class="client-card" id="client-{num}"[^>]*>.*?</article>'
    def patch(m):
        return re.sub(r'(<img src=")[^"]+(")(?: style="--logo-source-width:[^"]+")?',lambda v:v[1]+asset+v[2],m[0],count=1)
    page,count=re.subn(pattern,patch,page,flags=re.S);assert count==1
    lines=register.splitlines();pos=next(i for i,line in enumerate(lines) if line.startswith(f"| {num} |"))
    fields=lines[pos].split(" | ");assert len(fields)==6
    fields[4]+=" Итоговый знак: [источник]("+source+"), SHA-256 "+sha(raw)+". "+note
    lines[pos]=" | ".join(fields);register="\n".join(lines)+"\n"
    changes.append({"number":n,"asset":asset,"sha256":sha(raw),"size":size,"source":source})
assert [int(n) for n in re.findall(r'<article class="client-card" id="client-(\d+)"',page)]==[c["number"] for c in rev["cards"] if c["public"]]
assert sum(c["public"] and bool(c["website"]) for c in sites["cards"])==25
rev.setdefault("history",[]).append({"date":"2026-12-12","note":"Final owner logo corrections; no catalogue membership change","changes":changes})
research["finalOwnerLogoReview"]["importedAssets"]=changes
register=register.replace("МЭС Центра и МЭС Сибири используют подтверждённый общий знак группы с отдельными подписями; индивидуальные фирменные блоки не найдены.","МЭС Центра и МЭС Сибири используют точные индивидуальные фирменные блоки из официального брендбука 2025. РГС Жизнь использует красный знак, подтверждённый владельцем.")
note="\n\n## Итоговые логотипы владельца\nПодключены точные блоки МЭС Центра и МЭС Сибири (брендбук 2025, стр. 7), красный РГС Жизнь (PNG из указанного SVG, исходный SVG не прошёл safety gate). ГАРДИЯ оставлена векторной по подтверждённому референсу. 25 карточек, 25 ссылок, 6 archive, 0 hold. Исторические файлы неизменны. Контрольные суммы в logo-audit.json. Проверки перед коммитом обязательны.\n"
register+=note
for f in ("2026-12-11-separation.md","CANDIDATE_CLOSEOUT_2026-12-12.md"):
    with (BASE/f).open("a") as out:out.write(note)
(BASE/"CLIENT_REGISTER.md").write_text(register);(ROOT/"clients.html").write_text(page)
write("client-status-revision.json",rev);write("logo-audit.json",logos);write("logo-source-research.json",research)
print("FINAL_OWNER_LOGOS",json.dumps(changes,ensure_ascii=False),flush=True)
