#!/usr/bin/env python3
"""One-shot deterministic import of reviewed files from Actions artifact 16628929123.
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
approved=research["secondRoundReview"]["selected"]
assert [c["number"] for c in approved]==[11,20,29]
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
    assert row["status"]==("keep" if n==11 else "rebrand")
    raw=(ART/c["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==c["sha256"]
    if "sourcePdf" in c:assert hashlib.sha256((ART/c["sourcePdf"]).read_bytes()).hexdigest()==c["sourcePdfSha256"]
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
    logos["cards"][n-1]={"number":n,"original":old["original"],"display":asset,"previousDisplay":old["display"],"status":"current-brand-source-verified","sha256":c["sha256"],"size":c["size"],"sourceUrl":c["source"],"sourceArtifact":16628929123,"note":c["note"],"previousAudit":old}

    if n==11:
        for branch_no in (9,10):
            b=logos["cards"][branch_no-1]
            prior=b.copy()
            b.clear()
            b.update({"number":branch_no,"original":prior["original"],"display":asset,"previousDisplay":prior["display"],"status":"verified-parent-mark-for-separate-branch","sha256":c["sha256"],"size":c["size"],"sourceUrl":c["source"],"sourceArtifact":16628929123,"note":"Official parent mark; separate branch caption, not branch-specific lockup.","previousAudit":prior})
            pat_branch=rf'<article class="client-card" id="client-{branch_no:02d}"[^>]*>.*?</article>'
            def replace_branch(m):
                return re.sub(r'(<img src=")[^"]+(")(?: style="--logo-source-width:[^"]+")?',lambda a:a[1]+asset+a[2],m[0],count=1)
            page,count=re.subn(pat_branch,replace_branch,page,flags=re.S)
            assert count==1
            rev["cards"][branch_no-1]["reason"]+=" Обновлён общий знак головной компании из официального брендбука; отдельная подпись филиала сохранена."
            rev["cards"][branch_no-1]["logoEvidence"]={"path":asset,"source":c["source"],"sha256":c["sha256"],"artifact":16628929123,"scope":"parent-mark-only"}
            register="\n".join(line.replace("Временно используется знак группы, требуется сверка фирменного блока филиала.","Используется подтверждённый знак группы; отдельный фирменный блок филиала не найден.") if line.startswith(f"| {branch_no:02d} |") else line for line in register.split("\n"))

    old_status=row["status"]
    row["status"]="current-brand-verified";row["public"]=True
    row["reason"]+=" Логотип визуально проверен 12.12.2026; прежний сохранён. "+c["note"]
    row["logoEvidence"]={"path":asset,"source":c["source"],"sha256":c["sha256"],"artifact":16628929123}
    site["catalogueStatus"]=row["status"];site["public"]=True
    assert site["website"] and site["status"]=="confirmed-brand-or-entity"
    name=html.escape(row["currentName"],quote=True)
    href=html.escape(site["website"],quote=True)
    card=f'<article class="client-card" id="client-{num}" data-client="{num}" aria-labelledby="client-name-{num}"><a class="client-tile" href="{href}" target="_blank" rel="noopener noreferrer" aria-label="{name} — официальный сайт (новая вкладка)"><div class="client-logo"><img src="{asset}" alt="" loading="lazy" decoding="async"></div><h2 id="client-name-{num}">{name}</h2></a></article>'
    pat=rf'<article class="client-card" id="client-{num}"[^>]*>.*?</article>'
    if n==11:page,count=re.subn(pat,lambda _:card,page,flags=re.S);assert count==1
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
rev.setdefault("history",[]).append({"date":"2026-12-12","baseline":"023565aecc436d6b971ca33fdd347c250d0c2b70","changes":changes,"note":"Three visually reviewed current brand assets, exact original bytes."})
assert sum(c["public"] for c in rev["cards"])==25
assert [int(n) for n in re.findall(r'<article class="client-card" id="client-(\d+)"',page)]==[c["number"] for c in rev["cards"] if c["public"]]
for c in rev["cards"]:assert c["public"]==sites["cards"][c["number"]-1]["public"]
register=register.replace("| Оставить в текущем кандидате (без подтверждённой замены логотипа) | 20 |","| Оставить в текущем кандидате (без подтверждённой замены логотипа) | 19 |").replace("| Актуальный бренд подтверждён | 3 |","| Актуальный бренд подтверждён | 6 |").replace("| Обновить бренд (пока скрыты до подтверждения логотипа) | 2 |","| Обновить бренд (пока скрыты до подтверждения логотипа) | 0 |")
register=register.replace("Публичных карточек в draft: 23. Цель после обновления оставшихся двух брендов (Росгосстрах Жизнь и ГАРДИЯ): 25; возможная 26-я только при подтверждении Овода.","Публичных карточек в draft: 25. Цель достигнута; возможная 26-я только при подтверждении Овода.").replace("Россети требуют улучшения актуального логотипа; SberCIB, Нила Спрингс и Smartavia подтверждены.","Шесть новых логотипов подключены. МЭС Центра и МЭС Сибири используют подтверждённый общий знак группы с отдельными подписями; индивидуальные фирменные блоки не найдены. ГАРДИЯ и Росгосстрах Жизнь: источник знака и ограничения отражены в реестре.")
register+="\n- 12.12.2026: подключены №11, №20, №29; 25 отдельных клиентских карточек. Артефакт 16628929123. Филиалы №09/10 используют обновлённый знак головной компании.\n"
(BASE/"CLIENT_REGISTER.md").write_text(register)
(ROOT/"clients.html").write_text(page)
write("client-status-revision.json",rev);write("website-audit.json",sites);write("logo-audit.json",logos)
with (BASE/"2026-12-11-separation.md").open("a") as out:out.write("\nThree reviewed assets imported from artifact 16628929123 (11,20,29); 25 cards; shared parent mark for 09/10, separate cards preserved. Original files and reviews unchanged.\n")
print("CURRENT_BRAND_IMPORT PASS 3 exact assets, 25 public cards")
