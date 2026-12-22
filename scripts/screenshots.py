#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 README 用的截图，输出到 docs/。

    python3 scripts/screenshots.py               # 默认 Chromium
    python3 scripts/screenshots.py --browser webkit

依赖 playwright: pip install playwright && python3 -m playwright install chromium
脚本自己起一个本地服务，不需要另外开。

输出:
    docs/screenshot.png          桌面 · 浅色 · 选中 /æ/，右侧是详情面板
    docs/screenshot-dark.png     桌面 · 深色
    docs/screenshot-quiz.png     桌面 · 测验模式，答错一题后的讲解
    docs/screenshot-mobile.png   手机 · 底部详情面板
"""

import argparse
import functools
import http.server
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs")

# 截图里带一点学习进度（已掌握 7 个），否则进度环和打勾都看不到
SAMPLE_PROGRESS = "[1, 2, 3, 4, 5, 6, 7]"
FRAME_READY = "() => { const v = document.querySelector('video'); return !!v && v.readyState >= 2; }"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer.request_queue_size = 128       # 浏览器一次并发十几个请求，默认的 5 在机器忙时会丢连接
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def open_page(browser, url, **context):
    ctx = browser.new_context(**context)
    ctx.add_init_script(f"try {{ localStorage.setItem('psw.mastered', '{SAMPLE_PROGRESS}'); }} catch (e) {{}}")
    page = ctx.new_page()
    page.goto(url)
    page.wait_for_selector(".card")
    page.evaluate("document.fonts.ready")
    return ctx, page


def shot(page, name):
    path = os.path.join(OUT, name)
    page.screenshot(path=path)
    print(f"{name}  {os.path.getsize(path) // 1024} KB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chromium", choices=("chromium", "webkit"))
    args = ap.parse_args()
    srv, url = serve()
    with sync_playwright() as p:
        b = getattr(p, args.browser).launch()

        # 桌面：点选 /æ/，右侧面板显示详情，口型视频正在播
        ctx, pg = open_page(b, url, viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
        pg.locator(".card[data-id='8']").click()
        pg.wait_for_function(FRAME_READY, timeout=15000)
        pg.wait_for_timeout(900)
        shot(pg, "screenshot.png")

        # 桌面：深色
        pg.locator("#themeToggle").click()
        pg.wait_for_timeout(300)
        shot(pg, "screenshot-dark.png")
        ctx.close()

        # 桌面：测验模式，故意答错一题，显示讲解
        ctx, q = open_page(b, url, viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
        q.locator(".seg [data-mode='quiz']").click()
        q.wait_for_selector(".opts")
        for _ in range(80):                          # 等第一题是「听音选音标」
            if q.get_attribute(".opts", "data-qtype") == "symbol":
                break
            q.locator(".scope [data-scope='all']").click()     # 再点一次当前范围 = 重新出一轮
            q.wait_for_timeout(60)
        answer = q.get_attribute(".opts", "data-answer")
        ids = q.evaluate("[...document.querySelectorAll('.opt')].map(b => b.dataset.id)")
        wrong = next(i for i, v in enumerate(ids) if v != answer)
        q.locator(f".opt[data-i='{wrong}']").click()
        q.wait_for_timeout(500)
        shot(q, "screenshot-quiz.png")
        ctx.close()

        # 手机：点按 /æ/，从底部弹出详情
        ctx, m = open_page(b, url, viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        m.tap(".card[data-id='8']")
        m.wait_for_function(FRAME_READY, timeout=15000)
        m.wait_for_timeout(600)
        shot(m, "screenshot-mobile.png")
        ctx.close()
        b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
