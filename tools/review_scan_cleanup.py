from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
cards=json.loads((root/'docs/page-audits/clients/review-sender-register.json').read_text())['cards']
out=root/'docs/page-audits/clients/scan-audit-temp'
out.mkdir(parents=True,exist_ok=True)
report=[]
for j in range(0,len(cards),8):
    sheet=Image.new('RGB',(1120,1620),'#e1e6eb')
    draw=ImageDraw.Draw(sheet)
    for i,c in enumerate(cards[j:j+8]):
        im=ImageOps.exif_transpose(Image.open(root/c['path'])).convert('RGB')
        a=np.array(im)
        bright=a.min(axis=2)>170
        white=np.median(a[bright],axis=0).round(1).tolist()
        report.append({'id':c['id'],'size':list(im.size),'paper_rgb':white})
        im.thumbnail((260,365),Image.Resampling.LANCZOS)
        x=(i%4)*280+10;y=(i//4)*810+10
        # two columns of pages per row? place within 4 x 2 grid, no scaling beyond thumbnails
        y=(i//4)*400+10
        sheet.paste(im,(x+(260-im.width)//2,y+22))
        draw.text((x,y),c['id'],fill='black')
    sheet=sheet.crop((0,0,1120,810))
    sheet.save(out/f'originals-{j//8+1}.jpg',quality=88)
(out/'metrics.json').write_text(json.dumps(report,indent=2))
