#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 README 用的截图，输出到 docs/。

    python3 scripts/screenshots.py               # 默认 Chromium
    python3 scripts/screenshots.py --browser webkit

依赖 playwright: pip install playwright && python3 -m playwright install chromium
脚本自己起一个本地服务，不需要另外开。
"""

import argparse
import functools
import http.server
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chromium", choices=("chromium", "webkit"))
    args = ap.parse_args()
    srv, url = serve()
    with sync_playwright() as p:
        b = getattr(p, args.browser).launch()

        # 桌面：悬停 /æ/，例词弹出、正在循环播放
        pg = b.new_page(viewport={"width": 1280, "height": 850}, device_scale_factor=2)
        pg.goto(url)
        pg.wait_for_selector(".btn-phonetic")
        pg.evaluate("document.fonts.ready")
        pg.mouse.click(4, 4)                       # 先解锁声音，提示消失
        pg.locator(".btn-phonetic[data-id='8']").hover()
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(ROOT, "docs", "screenshot.png"))
        pg.close()

        # 手机：点开详情
        ctx = b.new_context(viewport={"width": 390, "height": 780}, device_scale_factor=2, has_touch=True, is_mobile=True)
        m = ctx.new_page()
        m.goto(url)
        m.wait_for_selector(".btn-phonetic")
        m.evaluate("document.fonts.ready")
        m.tap(".btn-phonetic[data-id='8']")
        m.wait_for_timeout(150)
        m.evaluate("""() => { const b = document.querySelector(".btn-phonetic[data-id='8']"); b.dispatchEvent(new MouseEvent('dblclick', {bubbles: true})); }""")
        m.wait_for_timeout(500)
        m.screenshot(path=os.path.join(ROOT, "docs", "screenshot-mobile.png"))
        ctx.close()
        b.close()
    srv.shutdown()
    for name in ("screenshot.png", "screenshot-mobile.png"):
        path = os.path.join(ROOT, "docs", name)
        print(f"{name}  {os.path.getsize(path) // 1024} KB")


if __name__ == "__main__":
    main()
