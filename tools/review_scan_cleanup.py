"""Produce non-destructive display copies of visually reviewed client letters.

Original scans, original hrefs, sender captions and letterhead artwork remain unchanged.
Run from the repository root with Pillow and NumPy.
"""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import json, hashlib, re, sys
import numpy as np
root=Path(__file__).resolve().parents[1]
base=root/'docs/page-audits/clients'
cards=json.loads((base/'review-sender-register.json').read_text())['cards']
dest=root/'assets/reviews/clean'
dest.mkdir(parents=True,exist_ok=True)
# Pixels from the exact source dimensions; (left,top,right,bottom) margins.
# Only blank scanner margins or foreign sheet edges; not letterhead borders.
crop={
 'letter-centre':(0,0,9,0),
 'letter-ural':(0,32,0,0),
 'letter-northwest':(0,0,0,8),
 'letter-volga':(0,24,0,0),
 'review-client-02':(0,9,0,0),
 'review-client-07':(12,0,0,0),
 'review-client-11':(15,0,0,15),
 'review-client-11-document-2':(0,0,0,11),
 'review-client-11-document-3':(0,0,7,0),
 'review-client-11-document-4':(0,14,5,0),
 'review-client-11-document-6':(0,0,0,12),
 'review-client-12':(10,0,0,5),
 'review-client-14':(3,0,0,15),
 'review-client-18':(0,0,46,6),
 'review-client-27':(0,0,0,46),
}
# global paper normalization, or local uneven illumination compensation;
# gamma below is a mild midtone darkening without a hard black/white threshold.
tone={
 'review-client-02':('none',1.18),
 'review-client-07':('none',1.10),
 'review-client-11-document-5':('none',1.08),
 'review-client-11-document-6':('global',1.08),
 'review-client-12':('local',1.16),
 'review-client-14':('local',1.04),
 'review-client-16':('none',1.28),
 'review-client-17':('global',1.06),
 'review-client-18':('global',1.07),
 'review-client-22':('none',1.12),
 'review-client-31':('none',1.13),
}
def paper(a):
    bright=a.min(axis=2)>170
    return np.median(a[bright],axis=0) if bright.any() else np.array([255,255,255])
def correct(im,mode,gamma):
    a=np.asarray(im).astype(np.float32)
    if mode=='global':
        bg=paper(a)
        # Keep a little paper texture; multiply RGB without desaturating ink.
        a=a*np.minimum(1.13,250/np.maximum(bg,1))
    elif mode=='local':
        # Low-frequency background estimation using robust bright percentiles,
        # not inpainting or replacing any letters, seals, or signatures.
        h,w=a.shape[:2]; ny=max(4,round(h/95)); nx=max(4,round(w/95))
        bg=np.empty((ny,nx,3),np.uint8)
        fallback=paper(a)
        for y in range(ny):
            for x in range(nx):
                cell=a[y*h//ny:(y+1)*h//ny,x*w//nx:(x+1)*w//nx]
                v=cell[cell.min(axis=2)>180]
                bg[y,x]=np.percentile(v,70,axis=0) if len(v)>20 else fallback
        smooth=np.asarray(Image.fromarray(bg).resize((w,h),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(radius=25))).astype(np.float32)
        # Preserve dark pixels and strong colors; adjust illumination smoothly.
        gain=np.clip(251/np.maximum(smooth,1),0.98,1.20)
        a=a*gain
    if mode=='local':
        # Neutralize residual pale color cast only on bright, low-chroma paper.
        lo=a.min(axis=2); hi=a.max(axis=2)
        weight=np.clip((lo-200)/32,0,1)*np.clip((45-(hi-lo))/25,0,1)
        a=a+(hi[...,None]-a)*weight[...,None]*0.92
    if gamma!=1:
        a=255*np.power(np.clip(a/255,0,1),gamma)
    return Image.fromarray(np.rint(np.clip(a,0,255)).astype(np.uint8))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
report=[]; htmlpath=root/'reviews.html'; html=htmlpath.read_text()
preview='--preview' in sys.argv
temp=base/'scan-audit-temp'
if preview: temp.mkdir(exist_ok=True)
pairs=[]
for c in cards:
    id=c['id']; original=root/c['path']
    im=ImageOps.exif_transpose(Image.open(original)).convert('RGB'); w,h=im.size
    margins=crop.get(id,(0,0,0,0)); mode,gamma=tone.get(id,('none',1))
    display=c['path']; changed=any(margins) or mode!='none' or gamma!=1
    processed=im
    if changed:
        l,t,r,b=margins; assert l+r<w*.12 and t+b<h*.12
        processed=correct(im.crop((l,t,w-r,h-b)),mode,gamma)
        display=f'assets/reviews/clean/{id}.webp'
        processed.save(root/display,format='WEBP',lossless=True,method=4)
        assert np.array_equal(np.asarray(processed),np.asarray(Image.open(root/display).convert('RGB')))
        pairs.append((id,im,processed))
    # Replace only the thumbnail source, never the original anchor.
    pattern=rf'(<article class="review-card" id="{re.escape(id)}"[^>]*>.*?<img src=")[^"]+(")'
    html,n=re.subn(pattern,lambda m:m.group(1)+display+m.group(2),html,count=1,flags=re.S);assert n==1,id
    report.append({'id':id,'original':c['path'],'original_sha256':sha(original),'display':display,'display_sha256':sha(root/display),'source_size':[w,h],'display_size':list(processed.size),'crop_ltrb':list(margins),'paper_rgb_before':paper(np.asarray(im)).round(1).tolist(),'paper_rgb_after':paper(np.asarray(processed)).round(1).tolist(),'tone':mode,'gamma':gamma,'decision':'cleaned' if changed else 'retain original'})
html=html.replace('assets/clients-viewer.js?v=20261212-direct-letters','assets/clients-viewer.js?v=20261213-clean-scans')
htmlpath.write_text(html)
(base/'review-scan-cleanup.json').write_text(json.dumps({'schema':1,'source_revision':'5f8781c8d9f3596552780cc6aae0fdbca8852164','cards':report},ensure_ascii=False,indent=2)+'\n')
viewer=root/'assets/clients-viewer.js';v=viewer.read_text()
v=v.replace("image.alt=link.querySelector('img').alt;image.src=src;","image.alt=link.querySelector('img').alt;image.src=link.querySelector('img').getAttribute('src')||src;")
viewer.write_text(v)
test=root/'tools/clients_candidate_qa.py';q=test.read_text()
q=q.replace('assert letters.evaluate_all("es=>es.every(e=>e.getAttribute(\'href\')===e.querySelector(\'img\').getAttribute(\'src\'))")','assert letters.evaluate_all("es=>es.map(e=>e.querySelector(\'img\').getAttribute(\'src\'))")==[c["display"] for c in json.loads((base/"review-scan-cleanup.json").read_text())["cards"]]')
q=q.replace('==active_letter.get_attribute("href")','==active_letter.locator("img").get_attribute("src")')
q=q.replace('assert image.get_attribute("src")==doc and','assert image.get_attribute("src")==trigger.locator("img").get_attribute("src") and')
q=q.replace('viewer.locator("img").get_attribute("src")==letters.nth(1).get_attribute("href")','viewer.locator("img").get_attribute("src")==letters.nth(1).locator("img").get_attribute("src")')
q=q.replace('viewer.locator("img").get_attribute("src")==doc','viewer.locator("img").get_attribute("src")==trigger.locator("img").get_attribute("src")')
test.write_text(q)
# Contact sheets for the human visual comparison; never ship these on the site.
for start in (range(0,len(pairs),4) if preview else ()):
    sheet=Image.new('RGB',(1400,1040),'#e1e6eb');draw=ImageDraw.Draw(sheet)
    for i,(id,before,after) in enumerate(pairs[start:start+4]):
        x=i%2*700;y=i//2*520
        draw.text((x+10,y+8),id+'  BEFORE / AFTER',fill='black')
        for k,img in enumerate((before,after)):
            a=img.copy();a.thumbnail((330,485),Image.Resampling.LANCZOS)
            sheet.paste(a,(x+10+k*345+(330-a.width)//2,y+25))
    sheet.save(temp/f'compare-{start//4+1}.jpg',quality=90)
print(f'42 originals inspected; generated {len(pairs)} derivative copies; original hashes recorded.')
