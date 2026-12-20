#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 data/symbols.json 里的表格同步到 README 和 references/。

每个文件里用成对的注释标出生成区，例如:

    <!-- symbols:start -->
    …
    <!-- symbols:end -->

用法:
    python3 scripts/sync_docs.py            # 重写所有生成区
    python3 scripts/sync_docs.py --check    # 只检查，有过期的就返回 1
生成区之外的内容不受影响。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datalib  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = re.compile(r"<!-- ([\w-]+):start -->.*?<!-- \1:end -->", re.S)


def partner_of(data, n):
    """这个音标最容易被混淆的另一个音标，以及两者差在哪；没有就返回 None。"""
    for p in data["pairs"]:
        if p["a"] == n:
            return p["b"], p["aDesc"], p["bDesc"]
        if p["b"] == n:
            return p["a"], p["bDesc"], p["aDesc"]
    return None


datalib.partner_of = partner_of


def fmt(s):
    return "/" + s + "/"


def category_rows(data, lang):
    out, by_id = [], {s["id"]: s for s in data["symbols"]}
    for c in data["categories"]:
        names = " ".join(fmt(by_id[n]["symbol"]) for n in c["symbols"])
        out.append(f"| {c['nameEn'] if lang == 'en' else c['name']} | {len(c['symbols'])} | {names} |")
    return "\n".join(out)


def guide_rows(data, group):
    out, cat_of = [], {n: c["name"] for c in data["categories"] for n in c["symbols"]}
    for s in data["symbols"]:
        c = next(x for x in data["categories"] if s["id"] in x["symbols"])
        if c["group"] != group:
            continue
        out.append(f"| {s['id']} | {fmt(s['symbol'])} | {', '.join(s['words'])} | {s['tip']} | {s['mistake']} |")
    return "\n".join(out)


def blocks(data):
    by_id = {s["id"]: s for s in data["symbols"]}
    cat_of = {n: c["name"] for c in data["categories"] for n in c["symbols"]}
    used = datalib.unique_words(data)

    pairs = []
    for p in data["pairs"]:
        a, b = by_id[p["a"]], by_id[p["b"]]
        pairs.append(f"| {fmt(a['symbol'])} – {fmt(b['symbol'])} | {fmt(a['symbol'])} {p['aDesc']}；{fmt(b['symbol'])} {p['bDesc']} | "
                     f"{', '.join(a['words'])} 对 {', '.join(b['words'])} |")

    words = []
    for w in used:
        owners = [fmt(s["symbol"]) for s in data["symbols"] if w in s["words"]]
        words.append(f"| {w} | {fmt(data['transcriptions'][w])} | {' '.join(owners)} |")

    model = []
    for s in data["symbols"]:
        model.append(f"| {s['id']} | {fmt(s['symbol'])} | {cat_of[s['id']]} | {', '.join(s['words'])} | "
                     f"{', '.join(fmt(data['transcriptions'][w]) for w in s['words'])} | "
                     f"`audio/phonetic-{s['id']}.mp3` `.webm` | `video/phonetic-{s['id']}.mp4` |")

    return {
        "symbols": ("| 分类 | 数量 | 音标 |\n| --- | --- | --- |\n" + category_rows(data, "zh"), "zh"),
        "symbols-en": ("| Group | Count | Symbols |\n| --- | --- | --- |\n" + category_rows(data, "en"), "en"),
        "guide-vowels": ("| # | 音标 | 例词 | 发音要点 | 中文母语者常犯的错 |\n| --- | --- | --- | --- | --- |\n"
                         + guide_rows(data, "元音"), None),
        "guide-consonants": ("| # | 音标 | 例词 | 发音要点 | 中文母语者常犯的错 |\n| --- | --- | --- | --- | --- |\n"
                             + guide_rows(data, "辅音"), None),
        "guide-pairs": ("| 一对 | 差别在哪 | 用哪些例词检验 |\n| --- | --- | --- |\n" + "\n".join(pairs), None),
        "guide-words": ("| 例词 | 音标 | 出现在哪些音标下 |\n| --- | --- | --- |\n" + "\n".join(words), None),
        "data-model": ("| # | 音标 | 分类 | 例词 | 例词的音标 | 发音 | 口型视频 |\n| --- | --- | --- | --- | --- | --- | --- |\n"
                       + "\n".join(model), None),
    }


def render(text, data):
    """返回 (新文本, 被替换的生成区名字)。"""
    table = blocks(data)
    names = []

    def sub(m):
        names.append(m.group(1))
        return f"<!-- {m.group(1)}:start -->\n{table[m.group(1)][0]}\n<!-- {m.group(1)}:end -->"

    return BLOCK.sub(sub, text), names


def outdated(root, data):
    """返回过期文件的错误描述列表；给 validate_data.py 用。"""
    out = []
    for rel in ("README.md", "README-En.md", "references/symbol-guide.md", "references/data-model.md"):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            out.append(f"缺少 {rel}")
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if not BLOCK.search(text):
            out.append(f"{rel} 里没有生成区，无法同步")
            continue
        new, _ = render(text, data)
        if new != text:
            out.append(f"{rel} 的生成表格与 data/symbols.json 不一致，运行 python3 scripts/sync_docs.py")
    return out


def main():
    argv = sys.argv[1:]
    check = "--check" in argv
    data = datalib.load()
    status = 0
    for rel in ("README.md", "README-En.md", "references/symbol-guide.md", "references/data-model.md"):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            print(f"跳过 {rel}（不存在）")
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if not BLOCK.search(text):
            print(f"跳过 {rel}（没有生成区）")
            continue
        new, names = render(text, data)
        if new == text:
            print(f"已是最新  {rel}（{', '.join(names)}）")
            continue
        if check:
            print(f"已过期    {rel}（{', '.join(names)}）")
            status = 1
            continue
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"已更新    {rel}（{', '.join(names)}）")
    sys.exit(status)


if __name__ == "__main__":
    main()
