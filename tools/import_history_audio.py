#!/usr/bin/env python3
"""Download exact source recordings and compute real waveform peaks. No transcoding of stored originals."""
import array, hashlib, json, math, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/history-audio"
SOURCES = json.loads((ROOT / "docs/page-audits/history/audio-sources.json").read_text())
YEARS = [1995,1997,1999,2001,2002,2003,2004,2005,2006,2009,2012,2013,2014,2015,2017]
LIMIT = 20 * 1024 * 1024

def download(url, limit):
    req = Request(url, headers={"User-Agent":"MDIS-history-migration/1.0"})
    with urlopen(req, timeout=30) as res:
        if res.status != 200 or urlsplit(res.geturl()).hostname not in ("mdis.ru","www.mdis.ru") or urlsplit(res.geturl()).scheme != "https":
            raise RuntimeError("Unexpected status or redirect: "+url)
        body = res.read(limit+1)
        if not body or len(body)>limit: raise RuntimeError("Invalid source size: "+url)
        return body, res.headers.get("Content-Type","")
def peaks(path):
    raw = subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(path),"-vn","-ac","1","-ar","8000","-f","s16le","-"],timeout=60)
    data = array.array("h"); data.frombytes(raw)
    if sys.byteorder != "little": data.byteswap()
    if not data or len(data)<256: raise RuntimeError("Empty signal")
    maxima=[max(abs(v) for v in data[i*len(data)//256:(i+1)*len(data)//256]) for i in range(256)]
    top=max(maxima)
    if not top: raise RuntimeError("Silent original")
    return round(len(data)/8000,3),[round(v/top,4) for v in maxima]
def main():
    if [r["year"] for r in SOURCES]!=YEARS or len({r["source"] for r in SOURCES})!=15:
        raise RuntimeError("Invalid source inventory")
    html,_=download("https://mdis.ru/about/history/",4*1024*1024)
    mapping={int(y):u.replace("http://","https://",1) for u,y in re.findall(r'data-file="([^"]+)"\s+data-id="(\d{4})"',html.decode("utf-8",errors="replace"))}
    if mapping != {r["year"]:r["source"] for r in SOURCES}:
        raise RuntimeError("Source mapping changed: "+str(mapping))
    OUT.mkdir(parents=True,exist_ok=True)
    records=[]
    for row in SOURCES:
        year=row["year"]; url=row["source"]
        if not re.fullmatch(r"https://mdis\.ru/upload/iblock/[0-9a-f]{3}/[0-9a-f]{32}\.mp3",url) or row["file"]!=str(year)+".mp3": raise RuntimeError("Invalid source")
        data,ctype=download(url,LIMIT)
        if not (ctype.startswith("audio/") or ctype.startswith("application/octet-stream")): raise RuntimeError("Unexpected content type: "+ctype)
        path=OUT/row["file"]; path.write_bytes(data)
        duration,values=peaks(path)
        rec={**row,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"duration":duration,"peaks":values}
        records.append(rec);print("HISTORY_ORIGINAL "+json.dumps({k:v for k,v in rec.items() if k!="peaks"}),flush=True)
    manifest={"schema":1,"source_page":"https://mdis.ru/about/history/","source_html_sha256":hashlib.sha256(html).hexdigest(),"waveform":"256 normalized absolute peak bins from decoded mono PCM at 8000 Hz; originals unchanged","tracks":records}
    (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    print("HISTORY_ORIGINALS "+json.dumps({"count":len(records),"bytes":sum(r["bytes"] for r in records)}))
if __name__=="__main__":main()
