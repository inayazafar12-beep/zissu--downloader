#!/usr/bin/env python3
"""Zissu Downloader — Instagram / Facebook / TikTok public video downloader.

Run:  pip install -r requirements.txt && python3 server.py
Then open http://localhost:8000
Only public videos work. Download only videos you own or have permission for.
"""
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# Allow running with yt-dlp installed in a local folder (used on Muse VM)
for p in (Path.home() / "workspace/tools/pylibs",):
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

import yt_dlp  # noqa: E402

HERE = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8000"))
INSECURE = os.environ.get("INSECURE_SSL") == "1"  # only for proxied dev VMs

ALLOWED_HOSTS = (
    "instagram.com", "facebook.com", "fb.watch", "fb.com",
    "tiktok.com",
)


def platform_of(url: str):
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    if host.endswith("instagram.com"):
        return "Instagram"
    if host.endswith(("facebook.com", "fb.watch", "fb.com")):
        return "Facebook"
    if host.endswith("tiktok.com"):
        return "TikTok"
    return None


def extract(url: str):
    opts = {
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "nocheckcertificate": INSECURE,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        # TikTok CDN returns 403 without the session cookies from extraction.
        info["_cookiejar"] = ydl.cookiejar
        return info


def clean_formats(info):
    """MP4 formats with both video+audio, best first, deduped by height/label."""
    out, seen = [], set()
    fmts = [f for f in info.get("formats", []) if f.get("url")]
    # Combined audio+video only: drop explicit video-only (DASH, no sound)
    # and audio-only formats. Unknown codecs (Instagram progressive) pass.
    pool = [f for f in fmts if f.get("ext") == "mp4"
            and f.get("vcodec") != "none" and f.get("acodec") != "none"]
    pool = pool or [f for f in fmts if f.get("ext") == "mp4"] or fmts

    def quality(f):
        w, h = f.get("width"), f.get("height")
        if w and h:
            return min(w, h)  # vertical video: 720x1280 is "720p"
        fid = str(f.get("format_id", "")).lower()
        if fid == "hd":
            return 720
        if fid == "sd":
            return 360
        return h or w or 0

    def sort_key(f):
        fid = str(f.get("format_id", ""))
        return (quality(f), int(fid) if fid.isdigit() else 0, f.get("tbr") or 0)

    pool.sort(key=sort_key, reverse=True)
    for i, f in enumerate(pool):
        q = quality(f)
        fid = str(f.get("format_id", "")).upper()
        if fid in ("SD", "HD"):
            label = fid + " Quality"
        elif f.get("width") and f.get("height"):
            label = f"{q}p" + (" HD" if q >= 720 else "")
        elif i == 0:
            label = "Best Quality (HD)"
        else:
            label = "Standard Quality"
        if label in seen:
            continue
        seen.add(label)
        size = f.get("filesize") or f.get("filesize_approx")
        out.append({
            "format_id": str(f.get("format_id")),
            "label": label,
            "ext": f.get("ext") or "mp4",
            "size_mb": round(size / 1048576, 1) if size else None,
        })
        if len(out) >= 4:
            break
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            data = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif parsed.path in ("/icon.png", "/favicon.ico"):
            data = (HERE / "icon.png").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif parsed.path == "/robots.txt":
            body = b"User-agent: *\nAllow: /\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/api/download":
            self.handle_download(urllib.parse.parse_qs(parsed.query))
        elif parsed.path == "/health":
            self.send_json(200, {"ok": True})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/info":
            return self.send_json(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            url = (json.loads(self.rfile.read(length) or b"{}").get("url") or "").strip()
        except Exception:
            return self.send_json(400, {"error": "Invalid request."})
        platform = platform_of(url)
        if not platform:
            return self.send_json(400, {"error": "Paste an Instagram, Facebook or TikTok link only."})
        try:
            info = extract(url)
        except Exception as e:
            msg = str(e).lower()
            if any(k in msg for k in ("login", "private", "not available", "age")):
                err = "This video is private or needs a login. Only public videos can be downloaded."
            else:
                err = "Video not found. Check the link and try again."
            return self.send_json(422, {"error": err})
        formats = clean_formats(info)
        if not formats:
            return self.send_json(422, {"error": "No downloadable video found at this link."})
        self.send_json(200, {
            "platform": platform,
            "title": info.get("title") or f"{platform} Video",
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "uploader": info.get("uploader"),
            "formats": formats,
        })

    def handle_download(self, qs):
        url = (qs.get("url") or [""])[0]
        format_id = (qs.get("format_id") or [""])[0]
        platform = platform_of(url)
        if not platform:
            return self.send_json(400, {"error": "Invalid link."})
        try:
            info = extract(url)
            fmt = next((f for f in info.get("formats", [])
                        if str(f.get("format_id")) == format_id and f.get("url")), None)
            if not fmt:
                fmts = clean_formats(info)
                fmt = next((f for f in info.get("formats", [])
                            if str(f.get("format_id")) == fmts[0]["format_id"]), None)
            if not fmt:
                return self.send_json(422, {"error": "Video format not found."})
            headers = dict(fmt.get("http_headers") or {})
            headers.setdefault("User-Agent", "Mozilla/5.0")
            if platform == "TikTok":
                headers.setdefault("Referer", "https://www.tiktok.com/")
            req = urllib.request.Request(fmt["url"], headers=headers)
            ctx = ssl._create_unverified_context() if INSECURE else ssl.create_default_context()
            opener = urllib.request.build_opener(
                urllib.request.HTTPCookieProcessor(info.get("_cookiejar")),
                urllib.request.HTTPSHandler(context=ctx),
            )
            upstream = opener.open(req, timeout=60)
        except Exception:
            return self.send_json(502, {"error": "Download failed. Please try again."})
        title = re.sub(r"[^A-Za-z0-9 _-]", "", info.get("title") or "video")[:50].strip() or "video"
        filename = f"{platform.lower()}-{title}.mp4"
        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        disposition = "inline" if (qs.get("inline") or [""])[0] == "1" else "attachment"
        self.send_header("Content-Disposition", f'{disposition}; filename="{filename}"')
        length = upstream.headers.get("Content-Length")
        if length:
            self.send_header("Content-Length", length)
        self.end_headers()
        try:
            while True:
                chunk = upstream.read(262144)
                if not chunk:
                    break
                self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    print(f"Zissu Downloader chal raha hai: http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
