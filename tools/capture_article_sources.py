#!/usr/bin/env python3
"""Read-only download of all article source HTML for owner-authorized migration evidence."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-artifacts" / "article-sources"

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    inventory = (ROOT / "docs/page-audits/articles/2026-12-10-candidate.md").read_text(encoding="utf-8")
    rows = re.findall(r"\|\s*(\d+)\s*\|\s*(https://mdis\.ru/news/[^|\s]+)\s*\|\s*(news-article-[^|\s]+\.html)\s*\|",inventory)
    if len(rows) != 17 or len({x[1] for x in rows}) != 17:
        raise RuntimeError("Source inventory must contain exactly 17 unique URLs")
    report = []
    for n,url,local in rows:
        item = {"number":int(n),"source":url,"local":local}
        try:
            with urlopen(Request(url,headers={"User-Agent":"MDIS-article-migration-audit/1.0"}),timeout=15) as response:
                if urlsplit(response.geturl()).hostname not in ("mdis.ru","www.mdis.ru"):
                    raise RuntimeError("Unexpected redirect")
                data = response.read(4_000_001)
                if len(data)>4_000_000 or response.status!=200:
                    raise RuntimeError("Unexpected size or status")
                if not re.search(rb"<h1(?:\s|>)",data,re.I):
                    raise RuntimeError("Source HTML lacks h1")
                (OUT/f"{int(n):02d}.html").write_bytes(data)
                item.update(ok=True,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        except Exception as exc:
            item.update(ok=False,error=str(exc))
        report.append(item)
        print(json.dumps(item,ensure_ascii=False),flush=True)
    (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return 0 if all(x["ok"] for x in report) else 1

if __name__ == "__main__":
    raise SystemExit(main())
