#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 docs/logo.svg 生成装到主屏幕用的图标（PWA 的 manifest 会引用它们）。

    python3 scripts/make_icons.py

输出:
    docs/icon-192.png、docs/icon-512.png           普通图标
    docs/icon-maskable-512.png                     带安全边距的图标，系统可以裁成圆形或圆角方形

依赖 playwright: pip install playwright && python3 -m playwright install chromium
脚本把 logo 复制到一个临时目录里，起本地服务渲染，结束时清理。
"""

import functools
import http.server
import os
import shutil
import socketserver
import tempfile
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs")

# 系统可能把图标裁成圆形，所以可裁剪的版本把图案缩到中间 58%，四个角刚好不超出安全区，四周铺上页面底色
PAGE = """<!DOCTYPE html><html><body style="margin:0;background:{bg}">
<img src="logo.svg" style="position:absolute;left:{pad}%;top:{pad}%;width:{size}%;height:{size}%">
</body></html>"""
JOBS = [
    ("icon-192.png", 192, "transparent", 0, 100),
    ("icon-512.png", 512, "transparent", 0, 100),
    ("icon-maskable-512.png", 512, "#f5f6fb", 21, 58),
]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    work = tempfile.mkdtemp(prefix="psw-icons-")
    shutil.copy(os.path.join(OUT, "logo.svg"), work)
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer.request_queue_size = 128       # 浏览器一次并发十几个请求，默认的 5 在机器忙时会丢连接
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=work))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(device_scale_factor=1)
            for name, px, bg, pad, size in JOBS:
                page.set_viewport_size({"width": px, "height": px})
                with open(os.path.join(work, "page.html"), "w", encoding="utf-8") as f:
                    f.write(PAGE.format(bg=bg, pad=pad, size=size))
                page.goto(base + "page.html")
                page.wait_for_function("() => [...document.images].every(i => i.complete && i.naturalWidth > 0)")
                path = os.path.join(OUT, name)
                page.screenshot(path=path, omit_background=(bg == "transparent"))
                print(f"{name}  {os.path.getsize(path) // 1024} KB")
            b.close()
    finally:
        srv.shutdown()
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
