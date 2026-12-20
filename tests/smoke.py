#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在真实的浏览器里把页面走一遍：加载、悬停播放、点按、详情、窄屏、离线。

用法:
    python3 tests/smoke.py                 # 用 Chromium
    python3 tests/smoke.py --browser webkit
    python3 tests/smoke.py --headed        # 弹出窗口，肉眼看着跑
    python3 tests/smoke.py --url https://example.github.io/phonetic_symbol_web/   # 测线上站点
依赖: pip install playwright && python3 -m playwright install chromium

无头浏览器通常不执行自动播放策略，所以这里注入一层假的：页面被点击或按键之前，play() 一律拒绝，
用来验证「点按任意位置开启声音」这条路径。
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

# 假的浏览器策略 + 播放记录。__live() 返回此刻真正在出声的媒体元素。
FAKE_POLICY = """
(() => {
  let locked = true;
  const unlock = () => { locked = false; };
  for (const t of ['pointerdown', 'keydown', 'touchend']) document.addEventListener(t, unlock, true);
  window.__seen = new Set();
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    window.__plays = (window.__plays || 0);
    window.__seen.add(this);
    if (locked) { window.__plays += 1; window.__blocked = (window.__blocked || 0) + 1;
                  return Promise.reject(new DOMException('fake policy', 'NotAllowedError')); }
    window.__plays += 1;
    return play.call(this);
  };
  window.__live = () => [...window.__seen].filter(a => !a.paused && !a.ended).map(a => (a.currentSrc || a.src).split('/').pop());
})();
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


class Checks:
    def __init__(self):
        self.failed = 0

    def ok(self, name, detail=""):
        print(f"ok    {name}" + (f"  · {detail}" if detail else ""))

    def fail(self, name, detail=""):
        self.failed += 1
        print(f"FAIL  {name}" + (f"  · {detail}" if detail else ""))

    def that(self, cond, name, detail=""):
        (self.ok if cond else self.fail)(name, detail)


def wait_stable(page, ms=1200):
    page.wait_for_timeout(ms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chromium", choices=("chromium", "webkit"))
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--keep-open", action="store_true", help="跑完不关浏览器，方便手动检查")
    ap.add_argument("--url", help="不起新的服务，直接测试这个地址，比如线上站点")
    args = ap.parse_args()

    srv, url = (None, args.url) if args.url else serve()
    c = Checks()
    with sync_playwright() as p:
        browser = getattr(p, args.browser).launch(headless=not args.headed)
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        ctx.add_init_script(FAKE_POLICY)
        page = ctx.new_page()
        console, external = [], []
        page.on("console", lambda m: console.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith(url) else None)
        if args.url:
            external.clear()

        page.goto(url)
        page.wait_for_selector(".btn-phonetic")

        live = lambda: page.evaluate("window.__live()")
        plays = lambda: page.evaluate("window.__plays || 0")
        toast_on = lambda: page.evaluate("!!document.querySelector('.toast.is-on')")

        # ---- 加载
        cards = page.locator(".btn-phonetic").count()
        c.that(cards == 48, "48 个音标全部渲染", f"{cards} 个")
        c.that(page.locator("#chart section").count() == 5, "分为 5 个类别")
        origin = url if url.endswith("/") else url + "/"
        c.that(all(u.startswith(origin) for u in external), "没有任何外部请求",
               ", ".join(u.split('/')[2] for u in external if not u.startswith(origin))[:80])
        c.that(page.evaluate("document.fonts.check('700 16px IPA', '/θæʃɪː/')"), "音标字体子集已加载")
        sym = page.locator(".btn-phonetic[data-id='1']").inner_text()
        c.that(sym == "/iː/", "长音用标准音标字符 ː", sym)
        c.that("yyybabc" not in page.content() and "yyybabc" not in open(os.path.join(ROOT, "js", "learn.js"), encoding="utf-8").read(),
               "不再链接到外站")

        # ---- 开启声音之前
        c.that(toast_on(), "开场显示轻提示而不是遮罩弹窗")
        c.that(page.locator("#audioPopup, .overlay").count() == 0, "没有遮罩弹窗")
        page.locator(".btn-phonetic[data-id='8']").hover()
        wait_stable(page, 400)
        c.that(plays() == 0, "点击之前悬停不会尝试播放", f"play() 调用 {plays()} 次")
        words = page.locator(".word-tooltip").inner_text()
        c.that(all(w in words for w in ("mass", "ant", "lamb")), "悬停显示例词", words.replace("\n", " "))

        # ---- 点击任意位置之后
        page.mouse.click(5, 5)
        page.wait_for_timeout(150)
        c.that(not toast_on(), "点击任意位置后提示消失")
        page.locator(".btn-phonetic[data-id='8']").hover()
        page.wait_for_timeout(900)
        c.that(live() == ["phonetic-8.webm"], "悬停后循环播放", str(live()))
        page.mouse.move(2, 2)
        page.wait_for_timeout(500)
        c.that(live() == [], "移开后停止", str(live()))

        page.locator(".btn-phonetic[data-id='8']").click()
        page.wait_for_timeout(300)
        c.that(live() == ["phonetic-8.webm"], "点一下读一遍", str(live()))
        page.wait_for_timeout(3200)
        c.that(live() == [], "只读一遍，不循环", str(live()))

        # ---- 详情
        page.locator(".btn-phonetic[data-id='27']").dblclick()
        page.wait_for_timeout(300)
        c.that(page.evaluate("document.getElementById('detail').open"), "双击打开站内详情")
        tip = page.locator("#detail .note.tip").inner_text()
        c.that("齿" in tip, "详情里有发音要点", tip[:24] + "…")
        c.that(page.locator("#detail .pair").count() == 1, "详情里有易混对比")
        page.locator("#detail [data-word='think']").click()
        page.wait_for_timeout(300)
        c.that(live() == ["word-think.webm"], "点例词读单词", str(live()))
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        c.that(not page.evaluate("document.getElementById('detail').open"), "Esc 关闭详情")
        c.that(live() == [], "关闭详情后停止播放", str(live()))

        # ---- 键盘
        page.locator(".btn-phonetic[data-id='3']").focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        c.that(live() == ["phonetic-3.webm"], "键盘 Enter 播放", str(live()))
        page.keyboard.press("Shift+Enter")
        page.wait_for_timeout(300)
        c.that(page.evaluate("document.querySelector('#detail .detail-big').textContent.trim()") == "/ɑː/", "Shift+Enter 打开详情")
        page.keyboard.press("Escape")

        # ---- 窄屏（带触摸的独立上下文）
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(300)
        c.that(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "手机宽度下没有横向滚动",
               f"scrollWidth {page.evaluate('document.documentElement.scrollWidth')}")
        mctx = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        mctx.add_init_script(FAKE_POLICY)
        m = mctx.new_page()
        m.on("console", lambda msg: console.append(f"mobile {msg.type}: {msg.text}") if msg.type in ("error", "warning") else None)
        m.on("request", lambda r: external.append(r.url) if not r.url.startswith(origin) else None)
        m.on("pageerror", lambda e: console.append(f"mobile pageerror: {e}"))
        m.goto(url)
        m.wait_for_selector(".btn-phonetic")
        m.tap(".btn-phonetic[data-id='8']")
        m.wait_for_timeout(300)
        mlive = lambda: m.evaluate("window.__live()")
        c.that(mlive() == ["phonetic-8.webm"], "触屏点按读一遍", str(mlive()))
        m.wait_for_timeout(3200)
        c.that(mlive() == [], "触屏点按只读一遍", str(mlive()))
        mctx.close()

        # ---- 控制台
        c.that(not console, "控制台没有报错和警告", "; ".join(console[:3]))
        if args.keep_open:
            input("按回车关闭浏览器…")
        browser.close()
    if srv:
        srv.shutdown()
    print(f"\n{'PASS' if not c.failed else 'FAILED'}: {c.failed} 项未通过 · {url}")
    sys.exit(1 if c.failed else 0)


if __name__ == "__main__":
    main()
