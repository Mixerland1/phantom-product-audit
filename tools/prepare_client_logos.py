#!/usr/bin/env python3
"""Conservative display derivatives. Originals are never modified."""
from pathlib import Path
from collections import deque
from PIL import Image, ImageChops
import hashlib, json
CLEAN_PAPER={2,6,7,8,24,28}
KEEP={26,27,29}
EXPECTED={2:(154,104),3:(187,142),5:(128,110),6:(141,84),7:(287,121),8:(222,41),14:(222,38),15:(191,44),16:(159,36),18:(200,30),20:(142,62),21:(150,44),24:(200,55),28:(145,56)}
def display_derivative(source, number):
    im=Image.open(source).convert('RGBA')
    if number in KEEP:return im,None,'original'
    w,h=im.size
    alpha=im.getchannel('A')
    if alpha.getextrema()[0]<16:
        bbox=alpha.point(lambda x:255 if x>=24 else 0).getbbox()
        method='transparent-margin-crop'
    else:
        rgb=im.convert('RGB')
        difference=ImageChops.difference(rgb,Image.new('RGB',rgb.size,'white'))
        threshold=10 if number in {9,10,15} else 20
        mask=difference.convert('L').point(lambda x:255 if x>threshold else 0)
        for band in difference.split():mask=ImageChops.lighter(mask,band.point(lambda x:255 if x>threshold else 0))
        bbox=mask.getbbox();method='white-margin-crop'
        if number in CLEAN_PAPER:
            pixels=im.load();seen=set();q=deque([(x,0) for x in range(w)]+[(x,h-1) for x in range(w)]+[(0,y) for y in range(h)]+[(w-1,y) for y in range(h)])
            while q:
                x,y=q.popleft()
                if (x,y) in seen or not (0<=x<w and 0<=y<h):continue
                seen.add((x,y));r,g,b,a=pixels[x,y]
                if min(r,g,b)<239 or max(r,g,b)-min(r,g,b)>10:continue
                pixels[x,y]=(255,255,255,a)
                q.extend(((x-1,y),(x+1,y),(x,y-1),(x,y+1)))
            method='edge-connected-paper-cleanup-and-crop'
    if bbox:
        x0,y0,x1,y1=bbox; bbox=(max(0,x0-3),max(0,y0-3),min(w,x1+3),min(h,y1+3))
    else:bbox=(0,0,w,h)
    if number not in CLEAN_PAPER and ((bbox[2]-bbox[0])*(bbox[3]-bbox[1])>=w*h*.94):return im,None,'original'
    return im.crop(bbox),bbox,method
def main():
    root=Path(__file__).resolve().parents[1]
    source=json.loads((root/'docs/page-audits/clients/source-manifest.json').read_text())['cards']
    audit_path=root/'docs/page-audits/clients/logo-audit.json'
    audit=json.loads(audit_path.read_text())
    html_path=root/'clients.html';html=html_path.read_text()
    report=[]
    for c,l in zip(source,audit['cards']):
        number=c['number'];original=root/c['logo']['path']
        assert number==l['number']
        assert hashlib.sha256(original.read_bytes()).hexdigest()==c['logo']['sha256']
        if number==27:continue
        im,bbox,method=display_derivative(original,number)
        if bbox is None:
            l.update(status='original-visually-reviewed')
            continue
        assert number in EXPECTED and im.size==EXPECTED[number], (number,im.size)
        target=root/f'assets/clients/{number:02d}/logo/display.webp'
        im.save(target,'WEBP',lossless=True,method=6,exact=True)
        assert Image.open(target).convert('RGBA').tobytes()==im.tobytes()
        path=str(target.relative_to(root))
        l.update(display=path,status=method,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),crop=bbox,size=im.size)
        assert html.count('src="'+c['logo']['path']+'"')==1 or html.count('src="'+path+'"')==1
        html=html.replace('src="'+c['logo']['path']+'"','src="'+path+'"')
        report.append({'number':number,'path':path,'size':im.size,'bytes':target.stat().st_size,'method':method})
    assert {x['number'] for x in report}==set(EXPECTED)
    html_path.write_text(html,encoding='utf-8')
    audit_path.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print("CLIENT_LOGOS_DERIVED "+json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
