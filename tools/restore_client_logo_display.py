#!/usr/bin/env python3
"""Conservative display restoration; preserve historical source pixels and geometry."""
import hashlib,json,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'qa-artifacts/clients-qa';OUT.mkdir(parents=True,exist_ok=True)
AUDIT=ROOT/'docs/page-audits/clients/logo-audit.json'
HTML=ROOT/'clients.html'
# Individually selected by inspection of side-by-side 2x previews.
STRENGTH={"4":70,"6":75,"7":65,"8":70,"11":65,"12":55,"13":55,"14":65,"15":55,"18":80,"20":60,"22":65,"23":55,"24":65,"25":70,"26":65,"28":70,"30":55}
STRENGTH={int(n):v for n,v in STRENGTH.items()}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    audit=json.loads(AUDIT.read_text())
    source=json.loads((ROOT/'docs/page-audits/clients/source-manifest.json').read_text())['cards']
    html=HTML.read_text()
    sheet=Image.new('RGB',(800,len(STRENGTH)*166),'#eceff2');draw=ImageDraw.Draw(sheet)
    count=0
    for card in audit['cards']:
        n=card['number']
        if n not in STRENGTH:continue
        original=ROOT/card['original']
        assert sha(original)==source[n-1]['logo']['sha256']
        # Idempotent: always use the reviewed, pre-restoration asset.
        prev=card.get('restorationSource',card['display'])
        src=ROOT/prev
        expected=card.get('restorationSourceSha256',card.get('sha256',source[n-1]['logo']['sha256']))
        assert sha(src)==expected,(n,src)
        im=Image.open(src).convert('RGBA')
        w,h=im.size
        white=Image.new('RGBA',im.size,'white');white.alpha_composite(im)
        base=white.convert('RGB')
        # 2x output grid; no claim of newly recovered native details.
        enlarged=base.resize((w*2,h*2),Image.Resampling.LANCZOS)
        restored=enlarged.filter(ImageFilter.UnsharpMask(radius=1.25,percent=STRENGTH[n],threshold=3))
        target=ROOT/f'assets/clients/{n:02d}/logo/display-restored.webp'
        restored.save(target,'WEBP',lossless=True,method=6,exact=True)
        assert Image.open(target).convert('RGB').tobytes()==restored.tobytes()
        path=target.relative_to(ROOT).as_posix()
        # Cap rendering at the pre-restoration intrinsic dimensions.
        token=f'src="{prev}"'
        replacement=f'src="{path}" style="--logo-source-width:{w}px;--logo-source-height:{h}px"'
        if token in html:
            assert html.count(token)==1
            html=html.replace(token,replacement)
        else:assert replacement in html
        card.update(display=path,status='conservative-raster-display-restoration',
                    sha256=sha(target),size=[w*2,h*2],restorationSource=prev,
                    restorationSourceSha256=expected,restorationSourceSize=[w,h],
                    restorationMethod={'scale':2,'resampling':'Lanczos','unsharpRadius':1.25,'percent':STRENGTH[n],'threshold':3},
                    note='Display enhancement from original pixels, not a higher-resolution original. White composition matches logo tile. Native source density reported separately.')
        for j,pic in enumerate((enlarged,restored)):
            pic=pic.copy();pic.thumbnail((350,140),Image.Resampling.LANCZOS)
            draw.rectangle((j*400+5,count*166+19,j*400+395,count*166+161),fill='white')
            sheet.paste(pic,(j*400+(400-pic.width)//2,count*166+19+(140-pic.height)//2))
            draw.text((j*400+6,count*166+3),f'{n:02d} '+('restored' if j else 'reviewed source, same display size'),fill='black')
        count+=1
    assert count==len(STRENGTH)
    old='max-width:100%;max-height:70px;object-fit:contain;transform-origin:center center'
    new='max-width:min(100%,var(--logo-source-width,100%));max-height:min(70px,var(--logo-source-height,70px));object-fit:contain;transform-origin:center center'
    assert old in html or new in html
    html=html.replace(old,new)
    HTML.write_text(html,encoding='utf-8')
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    sheet.save(OUT/'logo-restoration-before-after.png')
    print(f'LOGO_RESTORATION PASS {count} lossless display variants; original files unchanged; native source cap retained',flush=True)
if __name__=='__main__':main()
