#!/usr/bin/env python3
"""เสิร์ฟ codecraft/ เป็น static site สำหรับดูตัวอย่างในเบราว์เซอร์

    python3 scripts/serve_codecraft.py --port 8000

bind 0.0.0.0 ให้เข้าถึงได้จาก preview/proxy ภายนอก และไม่บล็อก host ใด ๆ
(เว็บใช้ relative path ทั้งหมด จึงต้องเสิร์ฟโดยมี codecraft/ เป็น root)
"""

from __future__ import annotations

import argparse
import functools
import http.server
import socketserver
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "codecraft"


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        # dev เท่านั้น: ห้าม cache เพื่อให้เห็นการแก้ไขทันที
        self.send_header("Cache-Control", "no-store")
        self.send_header("Service-Worker-Allowed", "/")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        print("%s - %s" % (self.address_string(), fmt % args))


def main() -> int:
    parser = argparse.ArgumentParser(description="static server สำหรับ codecraft/")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="0.0.0.0")
    args = parser.parse_args()

    handler = functools.partial(Handler, directory=str(SITE))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer((args.host, args.port), handler) as httpd:
        print(f"codecraft -> http://{args.host}:{args.port}/  (root: {SITE})")
        httpd.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
