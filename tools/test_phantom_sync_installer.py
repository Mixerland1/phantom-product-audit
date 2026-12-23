#!/usr/bin/env python3
"""Offline regression for the Windows installer payload and complete public asset delivery."""
import base64
import gzip
import hashlib
import http.server
import socket
import threading
import json
import re
import tempfile
import subprocess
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
assert ns["SCRIPT_VERSION"] == "1.2.1"

manifest = json.loads((ROOT / "assets/history-audio/manifest.json").read_text())
tracks = [f"assets/history-audio/{track['file']}" for track in manifest["tracks"]]
assert len(tracks) == len(set(tracks)) == 15
html = (ROOT / "history.html").read_text()
assert set(re.findall(r'<audio\b[^>]*\bsrc="([^"]+)"', html)) == set(tracks)
assert all(ns["is_site"](name) and (ROOT / name).is_file() for name in tracks)
assert not ns["is_site"]("tools/hidden.mp3")

# Validate the entire tracked checkout with the actual embedded loader and
# actual preflight, not just a synthetic audio fixture. No network calls.
tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"]).decode("utf-8").split("\0")
tree = [{"path": name, "type": "blob", "size": (ROOT / name).stat().st_size}
        for name in tracked if name and (ROOT / name).is_file()]
def mock_fetch(url):
    if "/branches/" in url:
        return {"commit": {"sha": "offline-test"}}
    return {"truncated": False, "tree": tree}
with patch.dict(ns, {"fetch_json": mock_fetch}):
    _, full_site, full_docs = ns["load_tree"]()
ns["validate_web_content"](full_site, {name: ROOT / name for name in full_site})
# The normal updater overwrites the retired ASR product URL rather than leaving stale content.
assert "phantom-asr.html" in full_site
redirect = (ROOT / "phantom-asr.html").read_text(encoding="utf-8")
assert 'content="0; url=dispatcher-recording.html#asr"' in redirect
assert 'id="asr"' in (ROOT / "dispatcher-recording.html").read_text(encoding="utf-8")
support = sorted(name for name in full_site if ns["is_support_download"](name))
assert len(support) >= 21
assert all(any(name.endswith(ext) for name in support) for ext in (".rar", ".zip", ".doc", ".docx"))
assert "assets/support/support-phantom-2/ac503ee2bb08cfee9be9795d499e50fe.rar" in support
assert not ns["is_site"]("assets/private.zip")
assert not ns["is_site"]("tools/private.docx")
assert not ns["is_site"]("assets/support/unsafe.exe")
assert set(tracks).issubset(full_site)
# The size exception is restricted to downloads; otherwise preserve the prior cap.
oversize = {"path": "assets/private.png", "type": "blob", "size": 26 * 1024 * 1024}
with patch.dict(ns, {"fetch_json": lambda url: {"commit": {"sha": "offline-test"}} if "/branches/" in url else {"truncated": False, "tree": tree + [oversize]}}):
    try:
        ns["load_tree"]()
    except RuntimeError as error:
        assert oversize["path"] in str(error)
    else:
        raise AssertionError("Oversize non-support file must fail")
print(f"FULL_SYNC_PREFLIGHT PASS: {len(full_site)} site files, {len(full_docs)} docs, {len(support)} support downloads")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    names = ["history.html", "assets/history-audio.js", "assets/history-audio/manifest.json", *tracks, *support]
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
    with patch.dict(ns, {"get_http": lambda url: b"wrong" if url.endswith(".rar") else get_http(url)}):
        try:
            ns["verify_http"](site, root)
        except RuntimeError as error:
            assert ".rar" in str(error)
        else:
            raise AssertionError("An invalid archive HTTP checksum must prevent success")
    page = root / "history.html"
    page.write_text('<!doctype html><html><meta name="robots" content="noindex, nofollow"><h1>History</h1><audio src="assets/history-audio/1995.mp3"></audio></html>', encoding="utf-8")
    try:
        ns["validate_web_content"]({"history.html": {}}, {"history.html": page})
    except RuntimeError as error:
        assert "1995.mp3" in str(error)
    else:
        raise AssertionError("Missing MP3 must fail preflight")

print("PHANTOM_SYNC_INSTALLER PASS: 15 selected MP3s, HTTP hash checks, missing/corrupt audio and archive rejection")

# Exercise actual HTTP framing and connection resets on loopback, without external network.
requests = {}
body = b'{"complete": true}'
class BrokenResponse(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        count = requests.get(self.path, 0) + 1
        requests[self.path] = count
        if self.path == "/missing":
            self.send_error(404)
            return
        if self.path == "/unavailable" and count == 1:
            self.send_error(503)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.path == "/always-truncated" or count == 1 and self.path != "/unavailable":
            self.wfile.write(body[:3])
            self.wfile.flush()
            self.connection.shutdown(socket.SHUT_WR)
        else:
            self.wfile.write(body)

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), BrokenResponse)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
base = f"http://127.0.0.1:{server.server_port}"
logs = []
try:
    with patch.dict(ns, {"log": logs.append}), patch("time.sleep"):
        assert ns["fetch_json"](base + "/json") == {"complete": True}
        assert ns["fetch_bytes"](base + "/asset") == body
        assert ns["get_http"](base + "/preview") == body
        assert ns["fetch_bytes"](base + "/unavailable") == body
        for path, attempts in (("/always-truncated", 5), ("/missing", 1)):
            try:
                ns["fetch_bytes"](base + path)
            except RuntimeError as error:
                assert path in str(error)
            else:
                raise AssertionError("Failed HTTP must not return success")
            assert requests[path] == attempts
    assert all(requests[path] == 2 for path in ("/json", "/asset", "/preview", "/unavailable"))
    assert any("HTTP RETRY" in line and "/asset" in line for line in logs)
finally:
    server.shutdown()
    server.server_close()
    thread.join()
print("HTTP_RETRY PASS: real truncated responses, JSON/raw/preview recovery, 503 recovery, 5-attempt exhaustion, immediate 404")
