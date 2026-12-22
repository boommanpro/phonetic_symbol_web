#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 data/symbols.json 与媒体、文档是否一致。

检查这些事：
  1. 48 个音标编号连续、各归一个分类，例词是纯字母单词且不重复
  2. 每个例词都有音标标注，标注能拆成 48 个音标里的字符，并且包含它所属的音标
  3. 易混对指向真实存在的音标
  4. 音频（MP3 和 WebM 各一份）和口型视频都在
  5. sw.js 里要预先缓存的文件清单和仓库里的文件一致，manifest 引用的图标都在
  6. README 和 references/ 里的生成表格与数据一致

最后一行输出 OK 且退出码为 0 才算通过。

用法:
    python3 scripts/validate_data.py
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datalib  # noqa: E402
import sync_docs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORD_RE = re.compile(r"[A-Za-z]+")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")      # 说明文字必须含中文，防止把例词列表错填进要点


def check_offline():
    """sw.js 的 SHELL_FILES、manifest 的图标都要和仓库里的文件对得上。"""
    out = []
    sw = os.path.join(ROOT, "sw.js")
    if not os.path.exists(sw):
        return ["缺少 sw.js"]
    with open(sw, encoding="utf-8") as f:
        text = f.read()
    start = text.index("const SHELL_FILES = [")
    listed = re.findall(r"'([^']+)'", text[start:text.index("];", start)])
    for name in listed:
        target = ROOT if name == "./" else os.path.join(ROOT, name)
        if not os.path.exists(target):
            out.append(f"sw.js 要缓存的 {name} 不存在")
            continue
        if name == "./" and not os.path.exists(os.path.join(ROOT, "index.html")):
            out.append("缺少 index.html")
    must = ["index.html", "manifest.webmanifest", "data/symbols.json"]
    for folder, ext in (("js", ".js"), ("css", ".css"), ("fonts", ".woff2")):
        must += [f"{folder}/{n}" for n in sorted(os.listdir(os.path.join(ROOT, folder))) if n.endswith(ext)]
    for name in must:
        if name != "index.html" and name not in listed:
            out.append(f"sw.js 的 SHELL_FILES 漏了 {name}，断网时会缺这个文件")
    with open(os.path.join(ROOT, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = json.load(f)
    for icon in manifest.get("icons", []):
        if not os.path.exists(os.path.join(ROOT, icon["src"])):
            out.append(f"manifest 引用的 {icon['src']} 不存在")
    if manifest.get("start_url") != "./" or manifest.get("scope") != "./":
        out.append('manifest 的 start_url 和 scope 必须是 "./"，站点可能部署在子目录下')
    return out


def check_github_button():
    """右上角 GitHub 按钮里的星标数要前后一致：data-stars、显示的数字、aria-label 是同一个数。"""
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        html = f.read()
    tag = re.search(r'<a class="gh"[^>]*>', html)
    shown = re.search(r"<b data-star-count>(\d+)</b>", html)
    label = re.search(r'aria-label="在 GitHub 上查看或加星标（目前 (\d+) 个星）"', html)
    values = [m and m.group(1) for m in (re.search(r'data-stars="(\d+)"', tag.group(0)) if tag else None, shown, label)]
    if len(set(values)) != 1 or None in values:
        return [f"index.html 右上角 GitHub 按钮的星标数不一致（{values}），运行 python3 scripts/bake_stars.py 重新写入"]
    return []


def main():
    errors, warnings = [], []
    data = datalib.load()
    symbols = data["symbols"]
    by_id = {s["id"]: s for s in symbols}

    if sorted(by_id) != list(range(1, 49)):
        errors.append("音标编号必须是 1 到 48，且不能重复")
    if [s["id"] for s in symbols] != sorted(by_id):
        errors.append("symbols 需要按编号升序排列")

    # 分类
    placed = [n for c in data["categories"] for n in c["symbols"]]
    if sorted(placed) != list(range(1, 49)):
        errors.append("每个音标必须恰好属于一个分类（现在分类里一共出现 " + f"{len(placed)} 次）")
    for c in data["categories"]:
        if not c["symbols"]:
            errors.append(f'分类 "{c["id"]}" 是空的')
        for n in c["symbols"]:
            if n not in by_id:
                errors.append(f'分类 "{c["id"]}" 引用了不存在的音标 {n}')

    # 音标与例词
    total = 0
    for s in symbols:
        n = s["id"]
        if not s.get("symbol") or "/" in s["symbol"]:
            errors.append(f"音标 {n} 的 symbol 不能为空，也不能带斜杠")
        words = s["words"]
        if not words:
            errors.append(f"音标 {n} 没有例词")
        if len(set(words)) != len(words):
            errors.append(f"音标 {n} 的例词有重复")
        for field, label in (("tip", "发音要点"), ("mistake", "常见错误")):
            text = s.get(field) or ""
            if not text:
                errors.append(f"音标 {n} 缺少{label}")
            elif not CJK_RE.search(text) or "," in text and all(w in text for w in words):
                errors.append(f"音标 {n} 的{label}填的不是说明文字: {text!r}")
        total += len(words)
        for w in words:
            if not WORD_RE.fullmatch(w):
                errors.append(f'音标 {n}: 例词 "{w}" 不是纯字母单词（例词就是音频文件名）')
        for ext in ("mp3", "webm"):
            if not os.path.exists(os.path.join(ROOT, "audio", f"phonetic-{n}.{ext}")):
                errors.append(f"缺少 audio/phonetic-{n}.{ext}")
        if not os.path.exists(os.path.join(ROOT, "video", f"phonetic-{n}.mp4")):
            errors.append(f"缺少 video/phonetic-{n}.mp4")

    # 例词音标
    used = datalib.unique_words(data)
    trans = data["transcriptions"]
    for w in used:
        if w not in trans:
            errors.append(f'例词 "{w}" 没有音标标注')
            continue
        try:
            tokens = datalib.parse_ipa(trans[w], data)
        except ValueError as e:
            errors.append(str(e))
            continue
        owners = [s["id"] for s in symbols if w in s["words"]]
        for n in owners:
            if by_id[n]["symbol"] not in tokens:
                errors.append(f'例词 "{w}" 标为 /{trans[w]}/，里面没有音标 {by_id[n]["symbol"]}（第 {n} 个）')
    for w in trans:
        if w not in used:
            warnings.append(f'音标标注里的 "{w}" 没有被任何例词使用')

    # 易混对
    for p in data["pairs"]:
        if p["a"] not in by_id or p["b"] not in by_id or p["a"] == p["b"]:
            errors.append(f'易混对 {p["a"]}–{p["b"]} 不合法')
        if not p.get("aDesc") or not p.get("bDesc"):
            errors.append(f'易混对 {p["a"]}–{p["b"]} 缺少说明')
    without = [by_id[n]["symbol"] for n in by_id if datalib.partner_of(data, n) is None]
    if without:
        print(f"INFO  没有设置易混对比的音标: {' '.join('/' + x + '/' for x in without)}")

    # 多余的音频
    referenced = {f"phonetic-{n}.{e}" for n in by_id for e in ("mp3", "webm")} | {f"word-{w}.{e}" for w in used for e in ("mp3", "webm")}
    audio_dir = os.path.join(ROOT, "audio")
    for name in sorted(os.listdir(audio_dir)) if os.path.isdir(audio_dir) else []:
        if name not in referenced:
            warnings.append(f"audio/{name} 没有被引用")

    # 离线缓存：sw.js 里的清单必须覆盖页面外壳的全部文件，否则断网时会缺文件
    errors += check_offline()

    # 右上角的 GitHub 按钮：写进页面的星标数前后要一致
    errors += check_github_button()

    # 文档
    errors += sync_docs.outdated(ROOT, data)

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    if errors:
        print(f"FAILED: {len(errors)} 个错误")
        sys.exit(1)
    audio = sum(os.path.getsize(os.path.join(audio_dir, f)) for f in os.listdir(audio_dir))
    print(f"OK: {len(symbols)} 个音标 · {total} 条例词（{len(used)} 个不重复）· {len(data['pairs'])} 组易混对 · "
          f"音频 {audio / 1024:.0f} KB · 文档已同步")


if __name__ == "__main__":
    main()
