#!/usr/bin/env python3
"""Offline regression for the Windows installer payload and history media delivery."""
import base64
import gzip
import hashlib
import json
import re
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
installer = (ROOT / "tools/install_phantom_sync.ps1").read_text(encoding="utf-8")
compressed = re.search(r"\$Compressed=@'\s*(.*?)\s*'@", installer, re.S).group(1)
expected = re.search(r"\$ExpectedHash='([0-9a-f]{64})'", installer).group(1)
payload = gzip.decompress(base64.b64decode(re.sub(r"\s", "", compressed)))
assert hashlib.sha256(payload).hexdigest() == expected
ns = {"__name__": "phantom_sync_test"}
exec(compile(payload, "phantom_sync.py", "exec"), ns)
assert ns["SCRIPT_VERSION"] == "1.1.0"

manifest = json.loads((ROOT / "assets/history-audio/manifest.json").read_text())
tracks = [f"assets/history-audio/{track['file']}" for track in manifest["tracks"]]
assert len(tracks) == len(set(tracks)) == 15
html = (ROOT / "history.html").read_text()
assert set(re.findall(r'<audio\b[^>]*\bsrc="([^"]+)"', html)) == set(tracks)
assert all(ns["is_site"](name) and (ROOT / name).is_file() for name in tracks)
assert not ns["is_site"]("tools/hidden.mp3")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    names = ["history.html", "assets/history-audio.js", "assets/history-audio/manifest.json", *tracks]
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(name.encode())
    site = {name: {} for name in names}
    seen = []
    def get_http(url):
        name = url.split("/mdis-preview/", 1)[1]
        seen.append(name)
        return (root / name).read_bytes()
    with patch.dict(ns, {"get_http": get_http, "log": lambda _: None}):
        ns["verify_http"](site, root)
    assert set(seen) == set(names)
    with patch.dict(ns, {"get_http": lambda url: b"wrong" if url.endswith("1995.mp3") else get_http(url)}):
        try:
            ns["verify_http"](site, root)
        except RuntimeError as error:
            assert "1995.mp3" in str(error)
        else:
            raise AssertionError("An invalid MP3 HTTP checksum must prevent success")
    page = root / "history.html"
    page.write_text('<!doctype html><html><meta name="robots" content="noindex, nofollow"><h1>History</h1><audio src="assets/history-audio/1995.mp3"></audio></html>', encoding="utf-8")
    try:
        ns["validate_web_content"]({"history.html": {}}, {"history.html": page})
    except RuntimeError as error:
        assert "1995.mp3" in str(error)
    else:
        raise AssertionError("Missing MP3 must fail preflight")

print("PHANTOM_SYNC_INSTALLER PASS: 15 selected MP3s, HTTP hash checks, missing/corrupt audio rejection")
