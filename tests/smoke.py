#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在真实的浏览器里把页面走一遍：加载、悬停、点选、详情面板、筛选、搜索、键盘、主题、窄屏、记忆设置。

用法:
    python3 tests/smoke.py                 # 用 Chromium
    python3 tests/smoke.py --browser webkit
    python3 tests/smoke.py --headed        # 弹出窗口，肉眼看着跑
    python3 tests/smoke.py --keep-open     # 跑完不关浏览器
    python3 tests/smoke.py --url https://example.github.io/phonetic_symbol_web/   # 测线上站点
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
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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
    data = json.load(open(os.path.join(ROOT, "data", "symbols.json"), encoding="utf-8"))
    return next(c["symbols"] for c in data["categories"] if c["id"] == cat)


def watch(page, console, prefix=""):
    page.on("console", lambda m: console.append(f"{prefix}{m.type}: {m.text}") if m.type in ("error", "warning") else None)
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
    page = ctx.new_page()
    watch(page, console)
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith(origin) else None)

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
    page.wait_for_selector(".card")
    page.evaluate("document.fonts.ready")
    video_ok = page.evaluate(VIDEO_OK)
    print(f"浏览器 {browser.browser_type.name} · 口型视频（H.264）{'可以' if video_ok else '不能'}播放")

    # ---- 加载
    cards = page.locator(".card").count()
    c.that(cards == 48, "48 个音标全部渲染", f"{cards} 个")
    c.that(page.locator("#chart section").count() == 5, "分为 5 个类别")
    words = text(".card[data-id='8'] .words")
    c.that(all(w in words for w in ("mass", "ant", "lamb")), "卡片上直接印着例词", words)
    c.that(all(u.startswith(origin) for u in external), "没有任何外部请求",
           ", ".join(u.split('/')[2] for u in external if not u.startswith(origin))[:80])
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
    c.that(panel_id() == "1", "变宽后回到右侧面板显示")
    ctx.close()


def mobile(c, browser, url, origin, console, external):
    # 带触摸的手机，系统是深色模式
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True,
                              color_scheme="dark")
    ctx.add_init_script(FAKE_POLICY)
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
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chromium", choices=("chromium", "webkit"))
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--keep-open", action="store_true", help="跑完不关浏览器，方便手动检查")
    ap.add_argument("--url", help="不起新的服务，直接测试这个地址，比如线上站点")
    args = ap.parse_args()

    srv, url = (None, args.url) if args.url else serve()
    origin = url if url.endswith("/") else url + "/"
    c = Checks()
    console, external = [], []
    with sync_playwright() as p:
        browser = getattr(p, args.browser).launch(headless=not args.headed)
        desktop(c, browser, url, origin, console, external)
        mobile(c, browser, url, origin, console, external)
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
