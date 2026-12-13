"""Trim visually confirmed blank horizontal strips from gallery-only letter copies.
Run from the repository root with Pillow and NumPy. Existing clean scans and originals
are immutable; the fullscreen viewer must keep using the pre-trim display source.
"""
import base64, hashlib, json, sys
from pathlib import Path
from PIL import Image
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/page-audits/clients'
DEST=ROOT/'assets/reviews/gallery'
# Half-open pixel row ranges in the visually inspected, SHA-pinned display copies.
# Removing interior paper strips moves all later content together without redrawing it.
PLAN={
    'letter-centre':[(0,20),(1012,1024)],
    'review-client-07':[(795,835)],
    'review-client-11':[(0,15),(1369,1385)],
    'review-client-11-document-3':[(1365,1399)],
    'review-client-12':[(665,725)],
    'review-client-12-document-2':[(1265,1305)],
    'review-client-18':[(722,794)],
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def process(c):
    src=ROOT/c['display']
    assert sha(src)==c['display_sha256'],c['id']
    a=np.asarray(Image.open(src).convert('RGB'))
    h,w=a.shape[:2];assert [w,h]==c['display_size'],c['id']
    keep=np.ones(h,dtype=bool);metrics=[]
    for lo,hi in PLAN[c['id']]:
        assert 0<=lo<hi<=h and keep[lo:hi].all(),(c['id'],lo,hi)
        s=a[lo:hi]
        # Independent guard against deleting visible text, stamps, signature ink or artwork.
        suspicious=(s.min(axis=2)<160)|((s.max(axis=2)-s.min(axis=2))>65)
        fraction=float(suspicious.mean())
        assert fraction<=.0005,(c['id'],lo,hi,fraction)
        metrics.append(round(fraction,8))
        keep[lo:hi]=False
    b=a[keep]
    assert b.shape[0]<h and b.shape[1]==w
    dst=DEST/(c['id']+'.webp')
    if '--verify' not in sys.argv:
        dst.parent.mkdir(parents=True,exist_ok=True)
        Image.fromarray(b).save(dst,format='WEBP',lossless=True,method=4)
    assert np.array_equal(np.asarray(Image.open(dst).convert('RGB')),b),c['id']
    return {'id':c['id'],'source_display':c['display'],'source_sha256':sha(src),'source_size':[w,h],
            'gallery':dst.relative_to(ROOT).as_posix(),'gallery_sha256':sha(dst),'gallery_size':[w,b.shape[0]],
            'removed_rows':PLAN[c['id']],'suspicious_pixel_fraction':metrics}
cards=json.loads((BASE/'review-scan-cleanup.json').read_text())['cards']
records=[process(c) for c in cards if c['id'] in PLAN]
assert len(records)==len(PLAN)
manifest={'schema':1,'source_revision':'66493e6098102a1f1669b76955e89b31b8ae4a65','cards':records}
path=BASE/'review-gallery-trim.json'
if '--verify' in sys.argv:
    assert json.loads(path.read_text())==manifest
else:
    path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('GALLERY_TRIM_PASS',len(records))
if '--emit' in sys.argv:
    print('TRIM_MANIFEST '+json.dumps(manifest,separators=(',',':')),flush=True)
    for c in records:
        enc=base64.b64encode((ROOT/c['gallery']).read_bytes()).decode()
        for i in range(0,len(enc),8000):print('TRIM64 '+c['id']+' '+enc[i:i+8000],flush=True)
