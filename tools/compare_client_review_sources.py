#!/usr/bin/env python3
"""Produce a contact sheet and perceptual-neighbour list; never delete originals."""
from pathlib import Path
import json, hashlib
from PIL import Image, ImageOps, ImageDraw, ImageStat, ImageChops
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa-artifacts/clients-qa';OUT.mkdir(parents=True,exist_ok=True)
cards=json.loads((ROOT/'docs/page-audits/clients/source-manifest.json').read_text())['cards']
a=[(f'{c["number"]:02d}-{i+1:02d}',d["path"]) for c in cards for i,d in enumerate(c["documents"])]
b=[(p.stem,str(p.relative_to(ROOT))) for p in sorted((ROOT/'assets/reviews').glob('*.png'))]
assert len(a)==42 and len(b)==6
items=b+a
sheet=Image.new('RGB',(6*220,8*310),'#e9edf2');draw=ImageDraw.Draw(sheet)
def normalized(path):
    im=Image.open(ROOT/path).convert('L')
    return im.resize((64,90),Image.Resampling.LANCZOS)
def difference(x,y):
    return round(ImageStat.Stat(ImageChops.difference(normalized(x),normalized(y))).mean[0],3)
for i,(label,path) in enumerate(items):
    im=Image.open(ROOT/path).convert('RGB');im.thumbnail((206,276),Image.Resampling.LANCZOS)
    x=i%6*220;y=i//6*310
    sheet.paste(im,(x+(220-im.width)//2,y+5))
    draw.text((x+4,y+286),label,fill='black')
sheet.save(OUT/'original-letters-contact-sheet.jpg',quality=92)
report=[{'original':p,'closest':[{'path':q,'mean_pixel_distance':score} for score,q in sorted((difference(p,q),q) for _,q in a)[:3]]} for _,p in b]
(OUT/'review-similarity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('REVIEW_SIMILARITY '+json.dumps(report,ensure_ascii=False))
