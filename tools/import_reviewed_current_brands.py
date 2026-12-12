#!/usr/bin/env python3
"""One-shot deterministic import of reviewed files from Actions artifact 16627983602.
Run only in the PR255 candidate; no network, no modification of historical assets."""
import hashlib,html,json,re,sys
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"docs/page-audits/clients"
ART=Path(sys.argv[1])
def read(name):return json.loads((BASE/name).read_text())
def write(name,obj):(BASE/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
research=read("logo-source-research.json")
approved=research["currentBrandReview"]["selected"]
assert [c["number"] for c in approved]==[14,23,27]
rev=read("client-status-revision.json")
sites=read("website-audit.json")
logos=read("logo-audit.json")
register=(BASE/"CLIENT_REGISTER.md").read_text()
page=(ROOT/"clients.html").read_text()
changes=[]
for c in approved:
    n=c["number"]; num=f"{n:02d}"
    row=rev["cards"][n-1]; site=sites["cards"][n-1]; old=logos["cards"][n-1]
    assert row["number"]==site["number"]==old["number"]==n
    assert row["status"]==("keep" if n==14 else "rebrand")
    raw=(ART/c["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==c["sha256"]
    if c["ext"]=="svg":
        root=ET.fromstring(raw)
        assert root.tag.endswith("svg")
        for el in root.iter():
            assert el.tag.split("}")[-1] not in {"script","foreignObject","image","iframe","a"}
            for k,v in el.attrib.items():
                assert not k.split("}")[-1].lower().startswith("on")
                if k.split("}")[-1] in {"href","src"}:assert v.startswith("#")
        assert b"<!ENTITY" not in raw
    else:
        import struct
        assert raw[:8]==b"\x89PNG\r\n\x1a\n" and list(struct.unpack(">II",raw[16:24]))==c["size"]
    asset=f"assets/clients/{num}/logo/current-brand.{c['ext']}"
    target=ROOT/asset
    assert not target.exists()
    target.write_bytes(raw)
    logos["cards"][n-1]={"number":n,"original":old["original"],"display":asset,"previousDisplay":old["display"],"status":"current-brand-source-verified","sha256":c["sha256"],"size":c["size"],"sourceUrl":c["source"],"sourceArtifact":16627983602,"note":c["note"],"previousAudit":old}
    old_status=row["status"]
    row["status"]="current-brand-verified";row["public"]=True
    row["reason"]+=" Актуальный логотип визуально проверен 12.12.2026, точный файл из артефакта 16627983602; прежний логотип сохранён."
    row["logoEvidence"]={"path":asset,"source":c["source"],"sha256":c["sha256"],"artifact":16627983602}
    if n==14:row["currentName"]="SberCIB (Сбербанк КИБ)"
    site["catalogueStatus"]=row["status"];site["public"]=True
    assert site["website"] and site["status"]=="confirmed-brand-or-entity"
    name=html.escape(row["currentName"],quote=True)
    href=html.escape(site["website"],quote=True)
    card=f'<article class="client-card" id="client-{num}" data-client="{num}" aria-labelledby="client-name-{num}"><a class="client-tile" href="{href}" target="_blank" rel="noopener noreferrer" aria-label="{name} — официальный сайт (новая вкладка)"><div class="client-logo"><img src="{asset}" alt="" loading="lazy" decoding="async"></div><h2 id="client-name-{num}">{name}</h2></a></article>'
    pat=rf'<article class="client-card" id="client-{num}"[^>]*>.*?</article>'
    if n==14:page,count=re.subn(pat,lambda _:card,page,flags=re.S);assert count==1
    else:
        pos=re.search(r'<article class="client-card" id="client-(\d+)"',page)
        higher=next(m for m in re.finditer(r'<article class="client-card" id="client-(\d+)"',page) if int(m.group(1))>n)
        page=page[:higher.start()]+card+"\n"+page[higher.start():]
    lines=register.splitlines()
    for i,line in enumerate(lines):
        if line.startswith(f"| {num} |"):
            fields=line.split(" | ")
            assert len(fields)==6,(n,fields)
            fields[2]=row["currentName"]
            fields[3]="Актуальный бренд подтверждён (в draft)"
            fields[4]+=" Современный логотип: [источник]("+c["source"]+"), SHA-256 `"+c["sha256"]+"`."
            lines[i]=" | ".join(fields)
            break
    else:raise ValueError("Missing register row")
    register="\n".join(lines)+"\n"
    changes.append({"number":n,"from":old_status,"to":row["status"],"logo":asset,"sha256":c["sha256"]})
rev.setdefault("history",[]).append({"date":"2026-12-12","baseline":"dbbc886f9794a2754aa6571081459857ba426374","changes":changes,"note":"Three visually reviewed current brand assets, exact original bytes."})
assert sum(c["public"] for c in rev["cards"])==19
assert [int(n) for n in re.findall(r'<article class="client-card" id="client-(\d+)"',page)]==[c["number"] for c in rev["cards"] if c["public"]]
for c in rev["cards"]:assert c["public"]==sites["cards"][c["number"]-1]["public"]
register=register.replace("| Оставить в текущем кандидате | 17 |","| Оставить в текущем кандидате (без обновления логотипа) | 16 |\n| Актуальный бренд подтверждён | 3 |").replace("| Обновить бренд (пока скрыты до подтверждения логотипа) | 4 |","| Обновить бренд (пока скрыты до подтверждения логотипа) | 2 |")
register=register.replace("Публичных карточек в draft: 17. Цель после обновления четырёх брендов: 21; возможная 22-я только при подтверждении Овода. Россети и Сбербанк КИБ также требуют проверки актуального логотипа.","Публичных карточек в draft: 19. Цель после обновления оставшихся двух брендов (Росгосстрах Жизнь и ГАРДИЯ): 21; возможная 22-я только при подтверждении Овода. Россети требуют улучшения актуального логотипа; SberCIB, Нила Спрингс и Smartavia подтверждены.")
register+="\n- 12.12.2026: визуально подтверждены и подключены современные логотипы №14, №23, №27; 19 публичных карточек, оригиналы сохранены. Артефакт 16627983602.\n"
(BASE/"CLIENT_REGISTER.md").write_text(register)
(ROOT/"clients.html").write_text(page)
write("client-status-revision.json",rev);write("website-audit.json",sites);write("logo-audit.json",logos)
with (BASE/"2026-12-11-separation.md").open("a") as out:out.write("\nThree exact reviewed assets imported from artifact 16627983602 (14,23,27); 19 cards; remaining 20 and 29 held, 11 logo refresh pending. Original files and reviews unchanged.\n")
print("CURRENT_BRAND_IMPORT PASS 3 exact assets, 19 public cards")
