#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在真实的浏览器里把页面走一遍：加载、悬停、点选、详情面板、筛选、搜索、键盘、主题、窄屏、记忆设置、
测验模式、离线缓存。

用法:
    python3 tests/smoke.py                 # 用 Chromium
    python3 tests/smoke.py --browser webkit
    python3 tests/smoke.py --headed        # 弹出窗口，肉眼看着跑
    python3 tests/smoke.py --keep-open     # 跑完不关浏览器
    python3 tests/smoke.py --url https://example.github.io/phonetic-learning/   # 测线上站点
    python3 tests/smoke.py --url https://example.github.io/phonetic-learning/ --direct   # 同上，但不走代理
依赖: pip install playwright && python3 -m playwright install chromium

无头浏览器通常不执行自动播放策略，所以这里注入一层假的：页面被点击或按键之前，play() 一律拒绝，
用来验证「点按任意位置开启声音」这条路径。
"""

import argparse
import functools
import http.server
import json
import math
import os
import re
import socketserver
import sys
import threading
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import datalib  # noqa: E402  只依赖标准库；用它核对测验的题目

DATA = datalib.load()

# 右上角的 GitHub 按钮：页面空闲时会向 GitHub 查一次星标数（全站唯一的站外请求）。
# 测本地站点时不去碰真的 GitHub：CI 的机器匿名额度不稳，结果会时好时坏；页面归 Service Worker 管之后，Playwright 的网络拦截
# 在 WebKit 里也不生效。所以把页面里的 fetch 换掉，只接管发往 GitHub 接口的请求，别的请求照常。
# 测线上站点（--url）时不换，真的查一次，再和页面显示的对一对。
#   __starsCalls()     页面请求过的地址；页面自己放弃了的请求记下等了多久
#   __starsRelease()   让扣着不回的请求现在就回
FAKE_STARS = """
(() => {
  const real = window.fetch;
  const answer = @@BODY@@ || { stargazers_count: 1234 };
  const status = @@STATUS@@;
  const hold = @@HOLD@@;
  const calls = [];
  window.__starsRelease = () => { calls.forEach(c => c.reply()); };
  window.__starsCalls = () => calls.map(c => ({ url: c.url, gaveUp: !!c.gaveUp, waited: c.gaveUp ? Math.round(c.gaveUp - c.at) : null }));
  window.fetch = function (input, init) {
    const url = typeof input === 'string' ? input : input.url;
    if (!url.startsWith('https://api.github.com/')) return real.apply(this, arguments);
    return new Promise((resolve, reject) => {
      const call = { url, at: performance.now(), gaveUp: 0, reply: null };
      calls.push(call);
      const signal = init && init.signal;
      if (signal) signal.addEventListener('abort', () => { call.gaveUp = performance.now();
                                   reject(new DOMException('The operation was aborted.', 'AbortError')); }, { once: true });
      call.reply = () => setTimeout(() => resolve(new Response(typeof answer === 'string' ? answer : JSON.stringify(answer), { status })), 30);
      if (!hold) call.reply();
    });
  };
})();
"""
GITHUB_API = "https://api.github.com/repos/boommanpro/phonetic-learning"
GITHUB_LINK = "https://github.com/boommanpro/phonetic-learning"
MOCK_STARS = 1234
with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as _f:
    BAKED_STARS = int(re.search(r'data-stars="(\d+)"', _f.read()).group(1))     # 发布时写进页面的那个数
LIVE = False                                   # 测的是不是线上站点
COUNT, WANT = MOCK_STARS, "1.2k"               # 页面最终应当显示的星标数和它的写法；线上查不到真实数字时 WANT 是 None

# 假的浏览器策略 + 播放记录。
#   __live()  此刻正在出声的媒体文件（静音的口型视频不算）
#   __rate()  和 __live() 对应的播放速度
#   __log()   真正持续播放过的文件，按开始时间排列；play() 之后马上暂停的不算（那是解锁用的）
#   __plays   play() 一共被调用了多少次
FAKE_POLICY = """
(() => {
  let locked = true;
  const unlock = () => { locked = false; };
  for (const t of ['pointerdown', 'keydown', 'touchend']) document.addEventListener(t, unlock, true);
  const seen = new Set();
  const log = [];
  const name = a => (a.currentSrc || a.src || '').split('/').pop();
  const sounding = () => [...seen].filter(a => !a.paused && !a.ended && !a.muted);
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    const a = this;
    seen.add(a);
    window.__plays = (window.__plays || 0) + 1;
    if (locked) { window.__blocked = (window.__blocked || 0) + 1;
                  return Promise.reject(new DOMException('fake policy', 'NotAllowedError')); }
    const mine = (a.__plays = (a.__plays || 0) + 1);
    setTimeout(() => { if (!a.paused && a.__plays === mine) log.push(name(a)); }, 150);
    return play.call(a);
  };
  window.__live = () => sounding().map(name);
  window.__rate = () => sounding().map(a => a.playbackRate);
  window.__log = () => log.slice();
  window.__reset = () => { log.length = 0; };
})();
"""

VIDEO_OK = """() => !!document.createElement('video').canPlayType('video/mp4; codecs="avc1.42E01E, mp4a.40.2"')"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        # 只在测试里存在的「新版本」sw.js：内容和 sw.js 相同，只是版本号不同、只缓存首页。
        # 用它验证「后台装好新版本时提示刷新」。不往仓库里放任何文件。
        if self.path.split("?")[0] != "/__sw_update.js":
            return super().do_GET()
        with open(os.path.join(ROOT, "sw.js"), encoding="utf-8") as f:
            body = f.read()
        start = body.index("const SHELL_FILES = [")
        body = body[:start] + "const SHELL_FILES = ['./'];" + body[body.index("];", start) + 2:]
        body = re.sub(r"const VERSION = '[^']*';", "const VERSION = 'test-update';", body)
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/javascript; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def serve(port=0):
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer.request_queue_size = 128       # 浏览器一次并发十几个请求，默认的 5 在机器忙时会丢连接
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def stop(srv):
    srv.shutdown()
    srv.server_close()          # 监听端口也要关掉，否则新连接会被接受却没人应答


class Checks:
    def __init__(self):
        self.failed = 0

    def ok(self, name, detail=""):
        print(f"ok    {name}" + (f"  · {detail}" if detail else ""), flush=True)

    def fail(self, name, detail=""):
        self.failed += 1
        print(f"FAIL  {name}" + (f"  · {detail}" if detail else ""), flush=True)

    def that(self, cond, name, detail=""):
        (self.ok if cond else self.fail)(name, detail)

    def skip(self, name, why):
        print(f"skip  {name}  · {why}", flush=True)


def search_hits(q):
    """和 js/search.js 同一套规则，算出某个关键词应当命中哪些音标（按相关度排好）。"""
    data = json.load(open(os.path.join(ROOT, "data", "symbols.json"), encoding="utf-8"))
    q = q.strip().lower().replace("/", "").replace(" ", "").replace(":", "ː")

    def rank(s):
        if s["symbol"] == q:
            return 0
        if q in s["symbol"]:
            return 1
        return 2 if any(q in w for w in s["words"]) else 9

    ranked = sorted(((rank(s), s["id"]) for s in data["symbols"]), key=lambda t: t[0])
    return [i for r, i in ranked if r < 9]


def category_ids(cat):
    return next(c["symbols"] for c in DATA["categories"] if c["id"] == cat)


def symbol_of(n):
    return DATA["symbols"][n - 1]["symbol"]


def sounds_in(word):
    return datalib.parse_ipa(DATA["transcriptions"][word], DATA)


def fmt_stars(n):
    """和 js/stars.js 的 formatStars 是同一套写法：999 以内写全，1000 以上写成 1.2k。"""
    return str(n) if n < 1000 else f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"


def github_stars(direct=False):
    """真的向 GitHub 查一次星标数，只在做线上验证时用。查不到（没网、匿名额度用完）就返回 None。"""
    try:
        import certifi
        import ssl
        ca = ssl.create_default_context(cafile=certifi.where())      # python.org 的 Python 在 macOS 上没有系统证书
    except Exception:
        ca = None
    try:
        req = urllib.request.Request(GITHUB_API, headers={"Accept": "application/vnd.github+json", "User-Agent": "phonetic-learning-smoke"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ca)) if direct else None
        with (opener.open(req, timeout=15) if opener else urllib.request.urlopen(req, timeout=15, context=ca)) as res:
            return json.load(res)["stargazers_count"]
    except Exception as e:
        print(f"INFO  没查到 GitHub 上的星标数（{e}），这一遍只验证按钮显示的是一个数字")
        return None


def fake_stars(ctx, body=None, status=200, hold=False):
    """把页面里查星标数的请求接管过来（见 FAKE_STARS）：body 是回答的内容，hold=True 是扣着不回、等页面自己放弃。"""
    ctx.add_init_script(FAKE_STARS.replace("@@BODY@@", json.dumps(body)).replace("@@STATUS@@", str(status))
                        .replace("@@HOLD@@", "true" if hold else "false"))


def stars_text(page):
    return page.locator("[data-star-count]").inner_text()


def is_count(text):
    return bool(re.fullmatch(r"\d+(\.\d)?k?", text))


def watch(page, console, prefix=""):
    def note(m):                                         # 带上出错资源的地址，不然「Failed to load resource」不知道说的是哪个文件
        where = f" @ {m.location['url']}" if m.location.get("url") else ""
        console.append(f"{prefix}{m.type}: {m.text}{where}")
    page.on("console", lambda m: note(m) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: console.append(f"{prefix}pageerror: {e}"))


def no_scroll(page):
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def wait_video_loop(page, sel):
    """口型视频先带声音播一遍，播完后转成无声循环；等到进入循环为止。"""
    page.wait_for_function("s => { const v = document.querySelector(s); return !!v && v.loop && v.muted && !v.paused; }", arg=sel, timeout=20000)


def wait_quiet(page):
    page.wait_for_function("() => window.__live().length === 0", timeout=8000)


def desktop(c, browser, url, origin, console, external):
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    ctx.add_init_script(FAKE_POLICY)
    if not LIVE:                                           # 查星标数的请求先扣着，看页面刚打开时显示的是哪一个数
        fake_stars(ctx, hold=True)
    page = ctx.new_page()
    watch(page, console)
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith(origin) else None)
    answered = {}                                         # 线上站点：GitHub 的接口实际答了什么
    page.on("response", lambda r: answered.setdefault(r.url, r.status) if r.url.startswith("https://api.github.com/") else None)

    live = lambda: page.evaluate("window.__live()")
    plays = lambda: page.evaluate("window.__plays || 0")
    toast_on = lambda: page.evaluate("!!document.querySelector('.toast.is-on')")
    text = lambda sel: page.locator(sel).inner_text()
    has_class = lambda sel, cls: cls in (page.locator(sel).get_attribute("class") or "")
    shown = lambda: page.evaluate("[...document.querySelectorAll('.card')].filter(b => !b.hidden && !b.classList.contains('is-dim')).map(b => Number(b.dataset.id))")
    hidden_n = lambda: page.evaluate("[...document.querySelectorAll('.card')].filter(b => b.hidden).length")
    panel_id = lambda: page.evaluate("document.querySelector('#panel .detail')?.dataset.id || ''")
    pressed = lambda sel: page.get_attribute(sel, "aria-pressed") == "true"

    page.goto(url)
    try:
        page.wait_for_selector(".card", timeout=45000)
    except Exception:
        # 加载不出来时把控制台和页面状态打出来，免得只剩一个超时
        c.fail("页面加载出来", " ; ".join(console[:3]) + " | " + page.evaluate("document.getElementById('chart').innerHTML.slice(0, 80)"))
        raise
    page.evaluate("document.fonts.ready")
    video_ok = page.evaluate(VIDEO_OK)
    print(f"浏览器 {browser.browser_type.name} · 口型视频（H.264）{'可以' if video_ok else '不能'}播放")

    # ---- 加载
    cards = page.locator(".card").count()
    c.that(cards == 48, "48 个音标全部渲染", f"{cards} 个")
    c.that(page.locator("#chart section").count() == 5, "分为 5 个类别")
    words = text(".card[data-id='8'] .words")
    c.that(all(w in words for w in ("mass", "ant", "lamb")), "卡片上直接印着例词", words)
    others = [u for u in external if not u.startswith(origin) and u != GITHUB_API]
    c.that(not others, "除了向 GitHub 查星标数，没有别的站外请求",
           ", ".join(u.split('/')[2] for u in others)[:80])

    # ---- 右上角的 GitHub 按钮：标志、指向仓库的链接、星标数
    gh = page.locator(".topbar .gh")
    c.that(gh.count() == 1 and gh.get_attribute("href") == GITHUB_LINK and gh.locator("svg.gh-mark path").count() == 1
           and gh.locator("svg.gh-mark").get_attribute("viewBox") == "0 0 16 16", "右上角是 GitHub 的标志，链到仓库")
    calls = lambda: page.evaluate("window.__starsCalls ? window.__starsCalls() : []")
    if not LIVE:                                          # 请求还扣着，数字只能是发布时写进页面的那一个
        c.that(stars_text(page) == fmt_stars(BAKED_STARS), "一打开就显示发布时写入的星标数", stars_text(page))
    for _ in range(60):                                   # 等页面挑空闲的时候把请求发出来
        if calls() or GITHUB_API in external:
            break
        page.wait_for_timeout(100)
    asked = [x["url"] for x in calls()] or [u for u in external if "api.github.com" in u]
    c.that(asked == [GITHUB_API], "页面空闲后向 GitHub 的接口查了一次星标数，地址是对的", str(asked))
    if LIVE and WANT:
        for _ in range(150):                              # 等接口回应，网络慢的时候要好几秒
            if GITHUB_API in answered:
                break
            page.wait_for_timeout(100)
        got = answered.get(GITHUB_API)
        c.that(got == 200, "线上站点真的从 GitHub 查到了星标数",
               "" if got == 200 else f"GitHub 的接口{'答的是 ' + str(got) if got else '没有回应'}。浏览器跟着系统代理走的时候，代理出口的匿名额度"
                                     "（每个 IP 每小时 60 次）可能用完了：稍后再试，或者加 --direct（只对 Chromium 生效）")
    if not LIVE:
        page.evaluate("window.__starsRelease()")
    if WANT:
        try:
            page.wait_for_function("t => document.querySelector('[data-star-count]').textContent === t", arg=WANT, timeout=20000)
        except Exception:
            pass
        c.that(stars_text(page) == WANT and f"目前 {COUNT} 个星" in (gh.get_attribute("aria-label") or ""),
               "星标数打开页面后自动更新，读屏文字也跟着换", f"{stars_text(page)} · {gh.get_attribute('aria-label')}")
    else:
        c.that(is_count(stars_text(page)), "右上角显示着星标数", stars_text(page))
    c.that(page.evaluate("document.fonts.check('700 16px IPA', '/θæʃɪː/')"), "音标字体子集已加载")
    sym = text(".card[data-id='1'] .sym")
    c.that(sym == "/iː/", "长音用标准音标字符 ː", sym)
    c.that(page.locator("#panel .welcome").count() == 1, "右侧面板是欢迎说明")
    c.that(page.locator("video").count() == 0, "没有点开之前不去取视频")
    c.that(text("[data-chip='diph']") == "0/8" and text("#masteredCount") == "0", "分类进度和总进度从 0 开始")
    c.that(page.locator(".card[tabindex='0']").count() == 1, "音标表里只有一个 Tab 停靠点")
    c.that(page.locator(".card[aria-label]").count() == 48, "每张卡片都有给读屏软件的名字")

    # ---- 开启声音之前
    c.that(toast_on(), "开场显示轻提示而不是遮罩弹窗")
    c.that(not page.evaluate("document.getElementById('sheet').open"), "没有遮罩弹窗")
    page.locator(".card[data-id='8']").hover()
    page.wait_for_timeout(400)
    c.that(plays() == 0, "点击之前悬停不会尝试播放", f"play() 调用 {plays()} 次")
    c.that(panel_id() == "8" and page.locator("#panel .vid-ph").count() == 1 and page.locator("#panel video").count() == 0,
           "悬停时面板预览这个音标，视频位置只是占位")
    page.mouse.move(2, 2)
    page.wait_for_timeout(300)
    c.that(page.locator("#panel .welcome").count() == 1, "还没有选中时，移开就回到欢迎说明")

    # ---- 点击任意位置之后
    page.mouse.click(5, 5)
    page.wait_for_timeout(150)
    c.that(not toast_on(), "点击任意位置后提示消失")
    page.locator(".card[data-id='8']").hover()
    page.wait_for_timeout(900)
    c.that(live() == ["phonetic-8.webm"], "悬停后循环播放", str(live()))
    c.that(has_class(".card[data-id='8']", "is-hover"), "悬停的卡片高亮")
    page.mouse.move(2, 2)
    page.wait_for_timeout(500)
    c.that(live() == [], "移开后停止", str(live()))

    # ---- 点选 + 详情面板
    page.locator(".card[data-id='8']").click()
    page.wait_for_timeout(200)
    c.that(pressed(".card[data-id='8']"), "点一下就选中，卡片记住选中状态")
    c.that(panel_id() == "8", "面板显示选中的音标")
    src = page.evaluate("document.querySelector('#panel video')?.getAttribute('src') || ''")
    c.that(src.endswith("video/phonetic-8.mp4"), "点开后加载这个音标的口型视频", src)
    if video_ok:
        c.that(live() == ["phonetic-8.mp4"], "口型视频先带声音播一遍", str(live()))
        wait_video_loop(page, "#panel video")
        c.ok("播完一遍后转成无声循环")
    else:
        c.skip("口型视频播放", "这个浏览器不支持 H.264")
    tip = text("#panel .note.tip")
    c.that("口" in tip, "详情里有发音要点", tip[:24] + "…")
    c.that("中文母语者" in text("#panel .note.warn"), "详情里有常见错误")
    c.that(page.locator("#panel .pair .pc").count() == 2, "详情里有易混对比")
    chip = text("#panel .wchip[data-word='mass']").replace("\n", " ")
    c.that(chip == "mass /mæs/", "例词旁边印着音标", chip)

    page.locator("#panel .wchip[data-word='ant']").click()
    page.wait_for_timeout(350)
    c.that(live() == ["word-ant.webm"], "点例词读单词", str(live()))
    wait_quiet(page)
    c.that(live() == [], "单词读完就停", str(live()))

    # ---- 慢速
    page.locator("#panel [data-act='slow']").click()
    c.that(pressed("#panel [data-act='slow']"), "可以打开慢速播放")
    page.locator("#panel .wchip[data-word='mass']").click()
    page.wait_for_timeout(350)
    rate = page.evaluate("window.__rate()")
    c.that(rate and abs(rate[0] - 0.75) < 0.01, "慢速是 0.75 倍速", str(rate))
    wait_quiet(page)
    page.locator("#panel [data-act='slow']").click()
    c.that(not pressed("#panel [data-act='slow']"), "再点一下关掉慢速")

    # ---- 交替播放：当前音标和易混的 /e/ 轮流读
    page.evaluate("window.__reset()")
    page.locator("#panel [data-act='alt']").click()
    page.wait_for_function("() => window.__log().length >= 4", timeout=25000)
    c.that(page.evaluate("window.__log()") == ["phonetic-8.webm", "phonetic-7.webm", "phonetic-8.webm", "phonetic-7.webm"],
           "当前音标和 /e/ 轮流读", str(page.evaluate("window.__log()")))
    wait_quiet(page)

    # ---- 易混对比里点另一个音标 = 切换过去
    page.locator("#panel .pc[data-symbol='7']").click()
    page.wait_for_timeout(200)
    c.that(panel_id() == "7" and pressed(".card[data-id='7']") and not pressed(".card[data-id='8']"),
           "点易混对比里的另一个音标，切换过去")

    # ---- 放大视频
    page.locator("#panel .vexp").click()
    c.that(page.locator("#panel .hero.is-large").count() == 1, "口型视频可以放大")
    page.locator("#panel .vexp").click()
    c.that(page.locator("#panel .hero.is-large").count() == 0, "再点一下还原")

    # ---- 已掌握
    page.locator("#panel .mark .yes").click()
    c.that(has_class(".card[data-id='7']", "is-ok"), "标记已掌握后卡片打勾")
    c.that(text("#masteredCount") == "1" and text("[data-chip='short']") == "1/7", "进度跟着变",
           f"已掌握 {text('#masteredCount')} · 短元音 {text('[data-chip=short]')}")
    ring = 2 * math.pi * 12 / 48
    c.that((page.get_attribute("#ringFg", "stroke-dasharray") or "").startswith(f"{ring:.2f} "), "进度环走了 1/48")
    c.that(text("[data-count='short']") == "7 个音标 · 已掌握 1", "分类标题里写着进度", text("[data-count='short']"))
    page.locator("#panel .mark .no").click()
    c.that(page.locator(".card.is-ok").count() == 0 and text("#masteredCount") == "0", "可以改回「还不熟」")

    # ---- 筛选
    for i in (7, 8):                                  # 把 /e/ 和 /æ/ 标成已掌握
        page.locator(f".card[data-id='{i}']").click()
        page.wait_for_timeout(150)
        page.locator("#panel .mark .yes").click()
    c.that(text("#masteredCount") == "2", "掌握两个音标后计数是 2", text("#masteredCount"))
    page.locator("#onlyBtn").click()
    c.that(pressed("#onlyBtn") and hidden_n() == 2, "「只看未掌握」藏起已掌握的音标", f"隐藏 {hidden_n()} 个")
    page.locator("#onlyBtn").click()
    c.that(hidden_n() == 0, "再点一下全部显示")
    page.once("dialog", lambda d: d.accept())
    page.locator("#resetBtn").click()
    c.that(text("#masteredCount") == "0" and page.locator(".card.is-ok").count() == 0, "「清空」重置全部进度")
    c.that(page.locator("#resetBtn").is_hidden(), "没有进度时不显示「清空」")
    for i in (7, 8):                                  # 接下来的步骤要用到这两个进度
        page.locator(f".card[data-id='{i}']").click()
        page.wait_for_timeout(150)
        page.locator("#panel .mark .yes").click()
    page.locator(".chip[data-cat='diph']").click()
    diph = category_ids("diph")
    sections = page.evaluate("[...document.querySelectorAll('#chart section')].filter(s => !s.hidden).length")
    c.that(shown() == diph and sections == 1, "按分类筛选只留下双元音", f"{len(shown())} 个")
    page.locator("#search").fill("th")
    hits = search_hits("th")
    c.that(shown() == hits, "搜索时不受分类筛选影响，结果按相关度排", f"{shown()}，应为 {hits}")
    page.locator("#search").fill("")
    c.that(shown() == diph, "清空搜索后回到分类筛选")
    page.locator(".chip[data-cat='diph']").click()
    c.that(shown() == list(range(1, 49)), "再点一下取消分类筛选")

    # ---- 搜索
    page.locator("#search").fill("/i:")
    one = search_hits("/i:")
    c.that(text("#desktopSearch .count") == f"{len(one)} 个结果", "输入 /i: 也能找到长元音 /iː/", text("#desktopSearch .count"))
    page.locator("#search").press("Enter")
    page.wait_for_timeout(200)
    c.that(pressed(f".card[data-id='{one[0]}']"), "回车选中第一个结果")
    page.locator("#search").fill("zzz")
    c.that(text("#desktopSearch .count") == "没有匹配的音标" and page.locator("#empty:not([hidden])").count() == 1, "搜不到时给出提示")
    page.locator("#search").press("Escape")
    c.that(page.input_value("#search") == "" and page.locator("#empty:not([hidden])").count() == 0 and len(shown()) == 48,
           "Esc 清空搜索，卡片恢复")
    c.that(page.evaluate("document.activeElement.id") != "search", "Esc 之后离开搜索框")

    # ---- 快捷键
    page.keyboard.press("ControlOrMeta+k")
    c.that(page.evaluate("document.activeElement.id") == "search", "Ctrl+K 直接到搜索框")
    page.keyboard.press("Escape")
    page.locator(".card[data-id='3']").focus()
    page.keyboard.press("/")
    c.that(page.evaluate("document.activeElement.id") == "search", "/ 直接到搜索框")
    page.keyboard.press("Escape")

    # ---- 键盘在音标之间移动
    page.locator(".card[data-id='3']").focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(150)
    c.that(pressed(".card[data-id='3']"), "键盘 Enter 选中")
    page.keyboard.press("ArrowRight")
    pos = page.evaluate("[document.activeElement.dataset.id, document.activeElement.tabIndex]")
    c.that(pos == ["4", 0], "右方向键移到下一个音标", str(pos))
    page.keyboard.press("ArrowDown")
    below = page.evaluate("""() => { const a = document.activeElement, b = document.querySelector('.card[data-id="4"]');
        return [a.dataset.id, a.offsetLeft === b.offsetLeft, a.offsetTop > b.offsetTop]; }""")
    c.that(below[1] and below[2], "下方向键移到下一行同一个位置", f"id {below[0]}")
    page.keyboard.press("End")
    c.that(page.evaluate("document.activeElement.dataset.id") == "48", "End 到最后一个音标")
    page.keyboard.press("Home")
    c.that(page.evaluate("document.activeElement.dataset.id") == "1", "Home 到第一个音标")
    c.that(page.locator(".card[tabindex='0']").count() == 1, "移动后仍然只有一个 Tab 停靠点")

    # ---- 深色模式
    bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
    page.locator("#themeToggle").click()
    c.that(page.evaluate("document.documentElement.dataset.theme") == "dark"
           and page.evaluate("getComputedStyle(document.body).backgroundColor") != bg, "切到深色模式")
    c.that(page.evaluate("JSON.parse(localStorage.getItem('psw.theme'))") == "dark", "主题记在本机")
    page.locator("#themeToggle").click()
    c.that(page.evaluate("!document.documentElement.dataset.theme"), "再点一下回到浅色")

    # ---- 刷新后还记得：深色、慢速、已掌握
    page.locator(".card[data-id='1']").click()
    page.wait_for_timeout(150)
    page.locator("#panel [data-act='slow']").click()
    page.locator("#themeToggle").click()
    page.reload()
    page.wait_for_selector(".card")
    c.that(page.evaluate("document.documentElement.dataset.theme") == "dark", "刷新后还是深色模式")
    ok = page.evaluate("[...document.querySelectorAll('.card.is-ok')].map(b => Number(b.dataset.id))")
    c.that(sorted(ok) == [7, 8] and text("#masteredCount") == "2", "刷新后还记得已掌握的音标", str(ok))
    page.locator(".card[data-id='1']").click()
    page.wait_for_timeout(150)
    c.that(pressed("#panel [data-act='slow']"), "刷新后还是慢速")

    # ---- 同一个页面变窄：右侧面板收起，底部面板接管
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(400)
    c.that(no_scroll(page), "手机宽度下没有横向滚动", f"scrollWidth {page.evaluate('document.documentElement.scrollWidth')}")
    c.that(page.evaluate("getComputedStyle(document.getElementById('panel')).display") == "none", "手机宽度下不显示右侧面板")
    sheet_shows = lambda: page.evaluate("document.getElementById('sheet').open && document.querySelector('#sheet .detail')?.dataset.id")
    c.that(sheet_shows() == "1", "变窄时选中的音标改用底部面板显示")
    page.set_viewport_size({"width": 1440, "height": 1000})
    page.wait_for_timeout(400)
    c.that(not page.evaluate("document.getElementById('sheet').open"), "变宽后底部面板收起")
    # ---- 测验模式
    def question():
        return page.evaluate("""() => { const o = document.querySelector('.opts');
            const opts = [...o.querySelectorAll('.opt')];
            return { type: o.dataset.qtype, answer: Number(o.dataset.answer), word: o.dataset.word,
                     ids: opts.map(b => Number(b.dataset.id)), words: opts.map(b => b.dataset.word),
                     meta: document.querySelector('#qcard .qmeta').textContent }; }""")

    def right_index(q):
        if q["type"] == "which":
            sym = symbol_of(q["answer"])
            return [sym in sounds_in(w) for w in q["words"]].index(True)
        return q["ids"].index(q["answer"])

    def well_formed(q):
        # 四个选项互不相同，而且正确答案只有一个
        if q["type"] == "word":
            inside = sounds_in(q["word"])
            return len(set(q["ids"])) == 4 and sum(symbol_of(i) in inside for i in q["ids"]) == 1
        if q["type"] == "which":
            sym = symbol_of(q["answer"])
            return len(set(q["words"])) == 4 and sum(sym in sounds_in(w) for w in q["words"]) == 1
        return len(set(q["ids"])) == 4 and q["answer"] in q["ids"]

    def play_round(questions, pick=right_index):
        """把当前这一轮做完，pick(q) 返回要选的选项序号；每一题顺便核对出题是否规范。"""
        for _ in range(120):
            if page.locator(".qresult").count():
                return True
            if page.locator("#qcard .opt[aria-disabled='true']").count() == 0:
                q = question()
                questions.append(q)
                page.keyboard.press(str(pick(q) + 1))
                page.wait_for_timeout(120)
            if page.locator("#qcard .next").count():
                page.keyboard.press("Enter")             # 焦点在「下一题」上
                page.wait_for_timeout(120)
        return False

    meta = lambda: text("#qcard .qmeta")

    page.evaluate("window.__reset()")
    page.locator(".seg [data-mode='quiz']").click()
    page.wait_for_selector(".opts")
    c.that(page.evaluate("!document.getElementById('quiz').hidden && document.getElementById('layout').hidden"
                         " && document.getElementById('filterbar').hidden && document.getElementById('desktopSearch').hidden"),
           "切到测验：题卡出现，音标表、分类标签和搜索框收起")
    c.that(page.evaluate("location.hash") == "#quiz", "地址栏带上 #quiz，可以直接进测验")
    c.that(page.locator("#qcard .qtype [aria-pressed='true']").count() == 3 and meta().startswith("第 1 / 10"),
           "默认三种题型都出，每轮 10 题", meta().replace("\n", " "))
    page.wait_for_timeout(400)
    q1 = question()
    c.that(well_formed(q1), "四个选项互不相同，答案只有一个", f"{q1['type']} · 第 {q1['answer']} 个音标")
    want = f"word-{q1['word']}.webm" if q1["type"] == "word" else f"phonetic-{q1['answer']}.webm"
    c.that(page.evaluate("window.__log()")[:1] == [want], "题目一出就放一遍要听的音", str(page.evaluate("window.__log()")[:2]))
    c.that(page.evaluate("document.activeElement.classList.contains('bigplay')"), "焦点在大播放键上")

    # 第一题故意答错
    page.keyboard.press(str((right_index(q1) + 1) % 4 + 1))
    page.wait_for_timeout(200)
    c.that(page.locator("#qcard .opt.ok").count() == 1 and page.locator("#qcard .opt.no").count() == 1,
           "用数字键作答：答错时正确的标绿、选错的标红")
    exp = text("#qcard .explain")
    c.that("正确答案" in exp and "已记入错题" in exp, "答错立即讲解，并说明会再出现", exp[:30].replace("\n", " "))
    c.that(page.evaluate("document.activeElement.classList.contains('next')"), "焦点落到「下一题」上")
    c.that(page.locator("#qcard .opt[aria-disabled='true']").count() == 4, "答完后选项不能再改")
    page.keyboard.press("Space")
    page.wait_for_timeout(200)
    c.that(meta().startswith("第 2 /") and page.locator("#qcard .opt[aria-disabled='true']").count() == 0, "空格键到下一题")
    page.evaluate("window.__reset()")
    page.keyboard.press("Space")                          # 焦点在大播放键上
    page.wait_for_timeout(400)
    c.that(len(page.evaluate("window.__log()")) == 1 and meta().startswith("第 2 /"), "没作答时空格键是「再听一次」")

    # 其余的题全部答对，做完这一轮
    seen = [q1]
    c.that(play_round(seen), "做完出现成绩页")
    main_q = [q for q in seen if q["meta"].startswith("第")]
    again = [q for q in seen if "错题重做" in q["meta"]]
    c.that(len(main_q) == 10 and len(again) == 1 and again[0]["answer"] == q1["answer"], "第一遍答错的音标在本轮末尾再出现一次",
           f"{len(main_q)} 题，重做 {len(again)} 题")
    c.that(all(well_formed(q) for q in seen), "这一轮每一题都只有一个正确答案")
    c.that(text(".rscore b") == "9" and text(".rscore span") == "/ 10", "成绩只算第一遍：9 / 10", text(".rscore b") + text(".rscore span"))
    c.that(page.locator(".wronglist .pc").count() == 1 and "重做时答对了" in text(".wronglist"), "成绩页列出第一遍答错的音标，并写着重做时答对了")
    stat = [page.locator("#qside .stat div").nth(i).inner_text().replace("\n", " ") for i in range(3)]
    c.that(stat == ["9 答对", "1 答错", "90% 正确率"], "侧栏的本轮成绩也只算第一遍", str(stat))
    saved = page.evaluate("JSON.parse(localStorage.getItem('psw.quiz'))")
    c.that(saved["stats"]["answered"] == 11 and saved["stats"]["correct"] == 10 and [int(k) for k in saved["stats"]["wrong"]] == [q1["answer"]],
           "今日练习的题数和错题记在本机", f"answered {saved['stats']['answered']} · correct {saved['stats']['correct']}")

    # 只练这些错题：一个音标，三种题型各一道
    page.locator(".rbtns [data-act='retry']").click()
    page.wait_for_timeout(200)
    c.that(meta().startswith("第 1 / 3"), "「只练这些错题」：一个音标三种题型各出一道", meta().replace("\n", " "))
    redone = []
    c.that(play_round(redone) and sorted(q["type"] for q in redone) == ["symbol", "which", "word"]
           and all(q["answer"] == q1["answer"] for q in redone), "每一题都是那个音标", str([q["type"] for q in redone]))
    c.that(text(".rscore b") == "3" and page.locator(".rbtns [data-act='retry']").count() == 0, "全对的一轮不再有错题可练")
    page.locator(".rbtns [data-act='learn']").click()
    page.wait_for_timeout(200)
    c.that(page.evaluate("!document.getElementById('layout').hidden && document.getElementById('quiz').hidden && location.hash === ''"),
           "「回到学习」回到音标表")

    # 讲解里的链接：直接跳到学习页的那个音标
    page.locator(".seg [data-mode='quiz']").click()
    page.wait_for_selector(".opts")
    qx = question()
    page.keyboard.press(str((right_index(qx) + 1) % 4 + 1))
    page.wait_for_timeout(150)
    page.locator("#qcard .explain [data-act='learn']").click()
    page.wait_for_timeout(250)
    c.that(page.evaluate("!document.getElementById('layout').hidden") and panel_id() == str(qx["answer"]) and pressed(f".card[data-id='{qx['answer']}']"),
           "讲解里的链接跳到学习页的那个音标")

    # 设置：范围、题数、只出未掌握、题型、只练错题
    page.locator(".seg [data-mode='quiz']").click()
    page.wait_for_selector(".opts")
    page.locator("#qside [data-scope='all']").click()
    page.wait_for_timeout(150)
    first = question()["answer"]
    c.that(first == q1["answer"], "新的一轮里，答错过的音标最先出现", f"先出的是第 {first} 个，答错的是第 {q1['answer']} 个")
    vowels = category_ids("long") + category_ids("short") + category_ids("diph")
    page.locator("#qside [data-scope='vowel']").click()
    page.wait_for_timeout(150)
    c.that(meta().startswith("第 1 / 10") and pressed("#qside [data-scope='vowel']"), "练习范围换成「元音」后重新出一轮")
    qs = []
    for _ in range(3):
        qs.append(question())
        page.keyboard.press(str(right_index(qs[-1]) + 1))
        page.wait_for_timeout(120)
        page.keyboard.press("Enter")
        page.wait_for_timeout(120)
    c.that(all(q["answer"] in vowels for q in qs), "这一轮的题都出自元音", str([q["answer"] for q in qs]))
    page.locator("#qside [data-count='20']").click()
    page.wait_for_timeout(150)
    c.that(meta().startswith("第 1 / 20") and pressed("#qside [data-count='20']"), "每轮题数可以改成 20")
    page.locator("#qside [data-act='only-new']").click()
    page.wait_for_timeout(150)
    c.that(page.get_attribute("#qside [data-act='only-new']", "aria-checked") == "true", "打开「只出未掌握的音标」")
    qs = []
    for _ in range(3):
        qs.append(question())
        page.keyboard.press(str(right_index(qs[-1]) + 1))
        page.wait_for_timeout(120)
        page.keyboard.press("Enter")
        page.wait_for_timeout(120)
    c.that(all(q["answer"] not in (7, 8) for q in qs), "已掌握的 /e/ 和 /æ/ 不再出现", str([q["answer"] for q in qs]))

    page.locator("#qcard [data-type='word']").click()
    page.wait_for_timeout(150)
    c.that(not pressed("#qcard [data-type='word']") and meta().startswith("第 1 /"), "可以只练其中几种题型")
    page.locator("#qcard [data-type='which']").click()
    page.wait_for_timeout(120)
    page.locator("#qcard [data-type='symbol']").click()
    page.wait_for_timeout(150)
    c.that(pressed("#qcard [data-type='symbol']") and not pressed("#qcard [data-type='which']"), "只剩一种题型时再点也不会关掉")
    page.evaluate("window.__reset()")
    qs = []
    for _ in range(3):
        qs.append(question())
        page.keyboard.press(str(right_index(qs[-1]) + 1))
        page.wait_for_timeout(120)
        page.keyboard.press("Enter")
        page.wait_for_timeout(120)
    c.that({q["type"] for q in qs} == {"symbol"}, "这一轮只出「听音选音标」", str([q["type"] for q in qs]))

    page.locator("#qside [data-scope='wrong']").click()
    page.wait_for_timeout(150)
    wrong_ids = {int(k) for k in page.evaluate("Object.keys(JSON.parse(localStorage.getItem('psw.quiz')).stats.wrong)")}
    c.that(pressed("#qside [data-scope='wrong']") and wrong_ids == {q1["answer"]}, "「只练错题」按本机记下的错题出题", f"{sorted(wrong_ids)}")
    qs = []
    c.that(play_round(qs) and [q["answer"] for q in qs] == [q1["answer"]], "只练错题时每一题都是错过的音标",
           f"{[q['answer'] for q in qs]}")
    page.locator("#qside [data-act='clear-wrong']").click()
    page.wait_for_timeout(150)
    c.that(page.evaluate("Object.keys(JSON.parse(localStorage.getItem('psw.quiz')).stats.wrong).length") == 0
           and "只练错题 0" in text("#qside [data-scope='wrong']").replace("\n", " "), "错题可以清空")

    # 刷新后还在测验页，设置都还在
    page.reload()
    page.wait_for_selector(".opts")
    c.that(pressed("#qside [data-count='20']") and page.get_attribute("#qside [data-act='only-new']", "aria-checked") == "true"
           and pressed("#qcard [data-type='symbol']") and not pressed("#qcard [data-type='word']"), "刷新后还在测验页，设置都还在")
    page.locator(".seg [data-mode='learn']").click()
    page.wait_for_timeout(150)

    ctx.close()


def missing_files(page, kind):
    """页脚的计数没到头时，看看缓存里到底缺哪些文件（kind 是 'audio' 或 'video'）。"""
    try:
        if kind == "video":
            names = [f"video/phonetic-{s['id']}.mp4" for s in DATA["symbols"]]
            wanted = names
        else:
            names = [f"audio/phonetic-{s['id']}" for s in DATA["symbols"]] + [f"audio/word-{w}" for w in datalib.unique_words(DATA)]
            wanted = [f"{n}.{ext}" for n in names for ext in ("webm", "mp3")]      # 浏览器用哪一种格式，缓存的就是哪一种
        got = page.evaluate("async urls => (await Promise.all(urls.map(async u => (await caches.match(u)) ? u : null))).filter(Boolean)", wanted)
        have = {g.rsplit('.', 1)[0] for g in got}
        return [n for n in names if n not in have]
    except Exception as err:                            # 页面已经不行了，就把原因留下
        return [f"查不出来（{err}）"]


def offline(c, browser, server, url, origin, console, external):
    """离线可用：Service Worker 预先缓存页面外壳，页脚可以把发音和口型视频全部备好，之后服务器不通也能用。"""
    name = browser.browser_type.name
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    ctx.add_init_script(FAKE_POLICY)
    if not LIVE:
        fake_stars(ctx)
    page = ctx.new_page()
    watch(page, console, "离线 ")
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith(origin) else None)
    page.goto(url)
    page.wait_for_selector(".card")
    page.evaluate("document.fonts.ready")
    video_ok = page.evaluate(VIDEO_OK)
    live = lambda: page.evaluate("window.__live()")

    if not page.evaluate("'serviceWorker' in navigator && 'caches' in window"):
        c.skip("离线可用", "这个浏览器不支持 Service Worker")
        ctx.close()
        return
    page.wait_for_function("() => !!navigator.serviceWorker.controller", timeout=20000)
    keys = page.evaluate("caches.keys()")
    c.that(any(k.startswith("shell-") for k in keys), "Service Worker 已经接管页面", str(keys))
    shell = page.evaluate("Promise.all(['css/style.css', 'js/app.js', 'data/symbols.json', 'fonts/noto-ipa-latin.woff2', 'manifest.webmanifest']"
                          ".map(u => caches.match(u).then(r => !!r)))")
    c.that(all(shell), "页面外壳已经预先缓存好", str(shell))
    man = page.evaluate("fetch('manifest.webmanifest').then(r => r.json())")
    c.that(page.locator("link[rel='manifest']").count() == 1 and man.get("display") == "standalone" and len(man.get("icons", [])) == 3,
           "有可以装到主屏幕的 manifest")
    for kind, el, button, total in (("发音", "[data-offstatus='audio']", "[data-offline='audio']", 48 + len(datalib.unique_words(DATA))),
                                    ("口型视频", "[data-offstatus='video']", "[data-offline='video']", 48)):
        limit = 90000 if server else 300000          # 测线上站点走的是真实网络，慢得多
        page.locator(button).click()
        try:
            page.wait_for_function('([button, el, total]) => !document.querySelector(button).disabled'
                                   ' && document.querySelector(el).textContent.endsWith(`${total} / ${total}`)', arg=[button, el, total], timeout=limit)
        except Exception:
            detail = f"缓存里缺：{missing_files(page, 'video' if kind == '口型视频' else 'audio')}"
            try:
                detail = f"{limit // 1000} 秒内只到「{page.locator(el).inner_text()}」，提示是「{page.locator('.toast').inner_text()}」，{detail}"
            except Exception:
                pass                                   # 页面已经不行了，只报缺了哪些
            c.fail(f"「缓存全部{kind}」把它们都备好", detail)
            continue
        c.that(page.locator(el).inner_text() == f"已缓存 {total} / {total}", f"「缓存全部{kind}」把它们都备好", page.locator(el).inner_text())

    # 断网：测本地站点时把服务真的停掉；测线上站点时只能模拟，而 Playwright 的 WebKit 模拟不了
    if server:
        stop(server["srv"])
    elif name == "chromium":
        ctx.set_offline(True)
    else:
        c.skip("断网后刷新", "Playwright 的 WebKit 不能模拟断网，线上站点也不能停")
        ctx.close()
        return
    try:
        page.reload()
        page.wait_for_selector(".card", timeout=20000)
        c.that(page.locator(".card").count() == 48, "断网后刷新，页面照常打开")
        c.that(is_count(stars_text(page)), "断网后右上角仍有星标数", stars_text(page))
        page.mouse.click(5, 5)
        page.locator(".card[data-id='8']").hover()
        page.wait_for_timeout(900)
        c.that(live() == ["phonetic-8.webm"], "断网后悬停照样有声音", str(live()))
        page.mouse.move(2, 2)
        if video_ok:
            page.locator(".card[data-id='8']").click()
            page.wait_for_timeout(500)
            c.that(live() == ["phonetic-8.mp4"], "断网后口型视频照样能播", str(live()))
            page.wait_for_function("() => { const v = document.querySelector('#panel video'); return v && v.muted && v.loop; }", timeout=20000)
        page.evaluate("window.__reset()")
        page.locator(".seg [data-mode='quiz']").click()
        page.wait_for_selector(".opts")
        page.wait_for_timeout(400)
        c.that(len(page.evaluate("window.__log()")) == 1, "断网也能测验", str(page.evaluate("window.__log()")))
    finally:
        if server:
            server["srv"] = serve(server["port"])
        else:
            ctx.set_offline(False)

    # 页面开着的时候装好了新版本：只提示，点了「刷新」才换
    if server:
        page.evaluate("navigator.serviceWorker.register('__sw_update.js', { scope: './' })")
        page.wait_for_selector(".toast.has-action", timeout=20000)
        c.that("有新版本" in page.locator(".toast").inner_text() and page.locator(".toastact").inner_text() == "刷新",
               "后台装好新版本时只提示，不替用户刷新")
        # 记下还挂着的请求：万一刷新卡住，报错里能看出卡在哪个文件上
        inflight = set()
        page.on("request", lambda r: inflight.add(r.url))
        page.on("requestfinished", lambda r: inflight.discard(r.url))
        page.on("requestfailed", lambda r: inflight.discard(r.url))
        try:
            page.locator(".toastact").click(timeout=15000)
            page.wait_for_load_state(timeout=15000)
            page.wait_for_selector(".card", state="attached", timeout=15000)        # 地址还带着 #quiz，卡片是藏着的，在就行
            reloaded = page.locator(".card").count() == 48
        except Exception:
            reloaded = False                                       # 测试用的 sw.js 只缓存了首页，刷新时每个文件都要过一遍刚重启的本地服务器
        c.that(reloaded, "点「刷新」后换成新版本", "" if reloaded else f"刷新没有在 15 秒内完成，还挂着的请求：{sorted(inflight)[:6]}")
        # 等后台的预取和重新注册都做完再关：页面加载到一半就关，被掐断的请求会在控制台留下报错
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
    ctx.close()


def mobile(c, browser, url, origin, console, external):
    # 带触摸的手机，系统是深色模式
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True,
                              color_scheme="dark")
    ctx.add_init_script(FAKE_POLICY)
    if not LIVE:
        fake_stars(ctx)
    m = ctx.new_page()
    watch(m, console, "手机 ")
    m.on("request", lambda r: external.append(r.url) if not r.url.startswith(origin) else None)
    m.goto(url)
    m.wait_for_selector(".card")
    m.evaluate("document.fonts.ready")
    video_ok = m.evaluate(VIDEO_OK)

    live = lambda: m.evaluate("window.__live()")
    sheet_open = lambda: m.evaluate("document.getElementById('sheet').open")
    sheet_id = lambda: m.evaluate("document.querySelector('#sheet .detail')?.dataset.id || ''")

    c.that(m.evaluate("document.documentElement.dataset.theme") == "dark", "系统是深色时页面默认就是深色")
    c.that(no_scroll(m), "手机上没有横向滚动", f"scrollWidth {m.evaluate('document.documentElement.scrollWidth')}")
    m.tap("#themeToggle")
    c.that(m.evaluate("!document.documentElement.dataset.theme")
           and m.evaluate("JSON.parse(localStorage.getItem('psw.theme'))") == "light", "手动切到浅色后记住选择")
    c.that(m.locator(".topbar .gh").is_visible() and is_count(stars_text(m)), "手机上右上角也有 GitHub 按钮和星标数", stars_text(m))

    m.tap(".card[data-id='8']")
    m.wait_for_timeout(300)
    c.that(sheet_open() and sheet_id() == "8", "触屏点按弹出底部面板")
    if video_ok:
        c.that(live() == ["phonetic-8.mp4"], "触屏点按后口型视频带声音播放", str(live()))
        wait_video_loop(m, "#sheet video")
    m.tap("#sheet .wchip[data-word='mass']")
    m.wait_for_timeout(350)
    c.that(live() == ["word-mass.webm"], "底部面板里点例词读单词", str(live()))
    wait_quiet(m)

    m.tap("#sheet [data-act='close']")
    m.wait_for_timeout(200)
    c.that(not sheet_open(), "点关闭按钮收起底部面板")
    c.that(m.evaluate("document.activeElement.dataset.id") == "8", "收起后焦点回到那张卡片")

    m.tap(".card[data-id='8']")
    m.wait_for_timeout(450)
    box = m.locator("#sheet .grab").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    m.mouse.move(x, y)
    m.mouse.down()
    m.mouse.move(x, y + 90, steps=6)
    m.mouse.up()
    m.wait_for_timeout(200)
    c.that(not sheet_open(), "按住顶部的小横条往下拉，收起底部面板")

    m.tap(".card[data-id='7']")
    m.wait_for_timeout(300)
    m.mouse.click(5, 5)
    m.wait_for_timeout(200)
    c.that(not sheet_open(), "点面板以外的空白处，收起底部面板")

    m.tap(".card[data-id='7']")
    m.wait_for_timeout(300)
    m.keyboard.press("Escape")
    m.wait_for_timeout(200)
    c.that(not sheet_open(), "Esc 收起底部面板")

    m.tap("#searchToggle")
    c.that(m.evaluate("document.getElementById('desktopSearch').classList.contains('is-on') && document.activeElement.id === 'search'"),
           "点放大镜展开搜索框并聚焦")
    m.locator("#search").fill("θ")
    theta = search_hits("θ")
    n = m.locator(".card:not(.is-dim):not([hidden])").count()
    c.that(n == len(theta), "手机上也能搜索", f"{n} 个结果")
    m.locator("#search").press("Enter")
    m.wait_for_timeout(300)
    c.that(sheet_open() and sheet_id() == str(theta[0]), "回车后打开第一个结果")
    c.that(not m.evaluate("document.getElementById('desktopSearch').classList.contains('is-on')"), "选中后搜索框收起")

    # ---- 手机上的测验
    m.tap("#sheet [data-act='close']")                      # 先收起上一步弹出的底部面板
    m.wait_for_timeout(250)
    m.tap(".seg [data-mode='quiz']")
    m.wait_for_selector(".opts")
    c.that(m.evaluate("document.querySelector('.seg').getBoundingClientRect().right <= window.innerWidth") and no_scroll(m),
           "手机顶栏放得下「学习 | 测验」，没有横向滚动", f"scrollWidth {m.evaluate('document.documentElement.scrollWidth')}")
    c.that(len(m.evaluate("getComputedStyle(document.querySelector('.opts')).gridTemplateColumns.split(' ')")) == 2, "选项排成两列")
    c.that(m.locator("#qcard .ghost.kbd").is_hidden(), "触屏上不显示键盘提示")
    mq = m.evaluate("() => { const o = document.querySelector('.opts'); return { type: o.dataset.qtype, answer: Number(o.dataset.answer) }; }")
    if mq["type"] == "which":
        sym = symbol_of(mq["answer"])
        picks = [i for i, w in enumerate(m.evaluate("[...document.querySelectorAll('.opt')].map(b => b.dataset.word)")) if sym not in sounds_in(w)]
    else:
        picks = [i for i, n in enumerate(m.evaluate("[...document.querySelectorAll('.opt')].map(b => Number(b.dataset.id))")) if n != mq["answer"]]
    m.tap(f"#qcard .opt[data-i='{picks[0]}']")
    m.wait_for_timeout(200)
    c.that(m.locator("#qcard .opt.no").count() == 1 and m.locator("#qcard .explain").count() == 1, "点选项作答，答错有讲解")
    m.tap("#qcard .next")
    m.wait_for_timeout(250)
    c.that(m.locator("#qcard .qmeta").inner_text().startswith("第 2"), "点「下一题」继续")
    m.tap("#qside [data-scope='consonant']")
    m.wait_for_timeout(250)
    c.that(m.locator("#qcard .qmeta").inner_text().startswith("第 1"), "手机上也能改练习范围（设置在题卡下面）")
    m.tap(".seg [data-mode='learn']")
    m.wait_for_timeout(200)
    c.that(m.evaluate("!document.getElementById('layout').hidden") and m.locator(".card").count() == 48, "回到学习")
    ctx.close()

    # 360 像素宽的安卓机：顶栏仍然是一行，GitHub 按钮在最右边
    narrow = browser.new_context(viewport={"width": 360, "height": 740}, device_scale_factor=2, has_touch=True, is_mobile=True)
    if not LIVE:
        fake_stars(narrow)
    n = narrow.new_page()
    watch(n, console, "窄屏 ")
    n.goto(url)
    n.wait_for_selector(".card")
    bar = n.evaluate("() => { const b = document.querySelector('.topbar').getBoundingClientRect(), g = document.querySelector('.gh').getBoundingClientRect();"
                     "return { barH: Math.round(b.height), ghRight: Math.round(g.right), ghBottom: Math.round(g.bottom), vw: innerWidth }; }")
    c.that(no_scroll(n) and bar["barH"] < 70 and bar["ghBottom"] <= bar["barH"] and bar["ghRight"] <= bar["vw"],
           "360 像素宽的手机上顶栏还是一行，GitHub 按钮放得下", str(bar))
    narrow.close()


def github_failures(c, browser, url):
    """GitHub 查不到星标数时（被限流、返回的不像数据、一直不回）：按钮留着原来的数字，页面也不出错。只在测本地站点时跑。"""
    def open_ctx(body=None, status=200, hold=False):
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        fake_stars(ctx, body, status, hold)
        page, own = ctx.new_page(), []
        watch(page, own)
        page.goto(url)
        page.wait_for_selector(".card")
        return ctx, page, own

    for name, body, status in (("被限流", '{"message":"API rate limit exceeded"}', 403), ("返回的不是数据", "<html>oops</html>", 200),
                               ("数据里没有星标数", '{"ok": true}', 200)):
        ctx, page, own = open_ctx(body, status)
        try:
            page.wait_for_function("() => window.__starsCalls().length === 1", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(200)
        c.that(stars_text(page) == fmt_stars(BAKED_STARS), f"GitHub {name}时，按钮留着原来的数字", stars_text(page))
        c.that(not own, f"GitHub {name}时，页面没有报错", "; ".join(own)[:160])
        ctx.close()

    # 一直不回：页面等 6 秒左右就放弃，数字不变
    ctx, page, own = open_ctx(hold=True)
    try:
        page.wait_for_function("() => window.__starsCalls()[0]?.gaveUp", timeout=20000)
    except Exception:
        pass
    call = (page.evaluate("window.__starsCalls()") or [{}])[0]
    c.that(call.get("gaveUp") and 5500 <= call["waited"] <= 9000 and stars_text(page) == fmt_stars(BAKED_STARS),
           "GitHub 一直不回时，页面等 6 秒左右就放弃，数字不变", f"{stars_text(page)} · 等了 {call.get('waited')} 毫秒")
    c.that(not own, "GitHub 一直不回时，页面没有报错", "; ".join(own)[:160])
    ctx.close()

    # 数字的写法和 GitHub 一样：1000 以上写成 1.2k
    for n, shown in ((999, "999"), (1000, "1k"), (1200, "1.2k"), (12000, "12k")):
        ctx, page, own = open_ctx({"stargazers_count": n})
        try:
            page.wait_for_function("t => document.querySelector('[data-star-count]').textContent === t", arg=shown, timeout=15000)
        except Exception:
            pass
        c.that(stars_text(page) == shown, f"星标数 {n} 显示成「{shown}」", stars_text(page))
        ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chromium", choices=("chromium", "webkit"))
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--keep-open", action="store_true", help="跑完不关浏览器，方便手动检查")
    ap.add_argument("--url", help="不起新的服务，直接测试这个地址，比如线上站点")
    ap.add_argument("--direct", action="store_true", help="浏览器和这个脚本都不走代理，直接连（代理出口的 GitHub 匿名额度用完时用）")
    args = ap.parse_args()

    global LIVE, COUNT, WANT
    server = None
    if args.url:
        url = args.url
        LIVE = True
        COUNT = github_stars(direct=args.direct)
        WANT = fmt_stars(COUNT) if COUNT else None
    else:
        srv = serve()
        server = {"srv": srv, "port": srv.server_address[1]}
        url = f"http://127.0.0.1:{server['port']}/"
    origin = url if url.endswith("/") else url + "/"
    c = Checks()
    console, external = [], []
    with sync_playwright() as p:
        extra = {}
        if args.direct and args.browser == "chromium":
            extra["args"] = ["--no-proxy-server"]           # WebKit 没有对应的办法，只能跟着系统代理走
        browser = getattr(p, args.browser).launch(headless=not args.headed, **extra)
        desktop(c, browser, url, origin, console, external)
        mobile(c, browser, url, origin, console, external)
        offline(c, browser, server, url, origin, console, external)
        if not LIVE:
            github_failures(c, browser, url)
        if LIVE:                               # 线上这一遍里 GitHub 的接口可能没答上来（本地网络、匿名额度用完），按钮会保持原来的数字
            noise = [x for x in console if GITHUB_API in x and "pageerror" not in x]
            if noise:
                print(f"INFO  GitHub 的接口在线上这一遍里没答上来，按钮保持原来的数字：{noise[0][:160]}")
            console = [x for x in console if x not in noise]
        c.that(not console, "控制台没有报错和警告", "; ".join(console[:3]))
        if args.keep_open:
            input("按回车关闭浏览器…")
        browser.close()
    if server:
        stop(server["srv"])
    print(f"\n{'PASS' if not c.failed else 'FAILED'}: {c.failed} 项未通过 · {url}")
    sys.exit(1 if c.failed else 0)


if __name__ == "__main__":
    main()
