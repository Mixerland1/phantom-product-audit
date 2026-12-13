"""Download only explicitly inventoried MДИС partner logo assets."""
import json, pathlib, urllib.request, io, hashlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "docs/page-audits/partners/logo-sources.json").read_text(encoding="utf-8"))
for item in manifest["items"]:
    url = item["source_logo"]
    assert url.startswith("https://mdis.ru/upload/")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        assert response.geturl().startswith("https://mdis.ru/upload/")
        data = response.read(8 * 1024 * 1024 + 1)
    assert 0 < len(data) <= 8 * 1024 * 1024
    with Image.open(io.BytesIO(data)) as img:
        assert img.format in ("PNG", "JPEG")
        assert min(img.size) > 0
        img.verify()
    dest = ROOT / item["local_logo"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(item["id"], len(data), hashlib.sha256(data).hexdigest())
