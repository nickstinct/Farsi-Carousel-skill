#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Carousel Preview Server
------------------------------
Lightweight HTTP server for interactive in-browser preview of all carousels,
slides, and design system variations.
"""

import http.server
import socketserver
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = BASE_DIR / "dist"


class TabagheGalleryHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(self.render_gallery_index().encode("utf-8"))
            return
        return super().do_GET()

    def render_gallery_index(self):
        carousels = [d.name for d in DIST_DIR.iterdir() if d.is_dir()] if DIST_DIR.exists() else []
        items_html = ""
        for c in sorted(carousels):
            strip_rel = f"/dist/{c}/carousel-preview-strip.png"
            html_rel = f"/dist/{c}/index.html"
            items_html += f"""
            <div class="card">
              <h3>{c}</h3>
              <a href="{html_rel}" target="_blank">
                <img src="{strip_rel}" alt="{c}" style="max-width:100%; border-radius:8px; border:1px solid #333; margin:12px 0;" />
              </a>
              <div style="display:flex; gap:12px; margin-top:8px;">
                <a class="btn" href="{html_rel}" target="_blank">مشاهده اسلایدهای زنده (HTML)</a>
                <a class="btn secondary" href="/dist/{c}/slide-01.png" target="_blank">دانلود تصاویر PNG</a>
              </div>
            </div>
            """

        return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <title>گالری کاروسل‌های استودیو طبقه</title>
  <style>
    body {{ background: #0c0d10; color: #eee; font-family: system-ui, sans-serif; margin: 0; padding: 40px; }}
    h1 {{ color: #ccff00; font-size: 32px; margin-bottom: 8px; }}
    p.lead {{ color: #888; font-size: 18px; margin-bottom: 32px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 32px; }}
    .card {{ background: #16181f; border: 1px solid #282a36; border-radius: 16px; padding: 24px; }}
    .btn {{ display: inline-block; background: #ccff00; color: #111; padding: 8px 18px; border-radius: 8px; text-decoration: none; font-weight: bold; font-size: 14px; }}
    .btn.secondary {{ background: #2b2e3b; color: #fff; }}
  </style>
</head>
<body>
  <h1>استودیو خلاقیت طبقه | پیش‌نمایش کاروسل‌های اینستاگرام</h1>
  <p class="lead">مرور سریع اسلایدهای رندر شده، فونت‌ها و سیستم‌های دیزاین</p>
  <div class="grid">
    {items_html}
  </div>
</body>
</html>
"""


def start_server(port: int = 8080):
    with socketserver.TCPServer(("", port), TabagheGalleryHandler) as httpd:
        print(f"[سرور گالری طبقه] در حال اجرا روی پورت {port}: http://localhost:{port}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nتوقف سرور.")


if __name__ == "__main__":
    p = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    start_server(p)
