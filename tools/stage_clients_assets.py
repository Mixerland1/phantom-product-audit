#!/usr/bin/env python3
"""Stage only byte-identical captured client originals, pinned to the audited inventory."""
import hashlib,json,shutil
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"qa-artifacts/clients-source"
manifest=json.loads((ROOT/"docs/page-audits/clients/source-manifest.json").read_text())
report=json.loads((SRC/"report.json").read_text())
assert len(report["cards"])==len(manifest["cards"])==31
paths=set()
for a,b in zip(report["cards"],manifest["cards"]):
    assert a["number"]==b["number"] and a["title"]==b["title"] and a["detail_url"]==b["source"]
    detail=BeautifulSoup((SRC/f'{a["number"]:02d}'/"detail.html").read_bytes(),"html.parser").select_one(".page-content")
    assert detail is not None and not detail.get_text(" ",strip=True)
    assert len(detail.select("img"))==len(b["documents"])
    current=[a["logo"],*a["detail_uploads"]]
    expected=[b["logo"],*b["documents"]]
    assert len(current)==len(expected)
    for x,y in zip(current,expected):
        assert y["source"]==x["url"] and y["path"]=="assets/clients/"+x["file"] and y["sha256"]==x["sha256"]
        raw=(SRC/x["file"]).read_bytes()
        assert len(raw)==y["bytes"] and hashlib.sha256(raw).hexdigest()==y["sha256"]
        dest=ROOT/y["path"];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);paths.add(y["path"])
assert len(paths)==73
print("CLIENT_ORIGINALS PASS 31 logos + 42 original documents",flush=True)
