#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读写 data/symbols.json 的小工具，供校验、文档同步和抓取脚本共用（只依赖标准库）。

保存时每种条目占一行，方便直接编辑和看 diff。
"""

import json
import os

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "symbols.json")


def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(data, path=DATA_PATH):
    """按固定版式写回：一个音标、一对易混、一个例词音标各占一行。"""
    lines = ["{", '  "schema": 1,', '  "categories": [']
    lines += ["    " + json.dumps(c, ensure_ascii=False) + ("," if i < len(data["categories"]) - 1 else "")
              for i, c in enumerate(data["categories"])]
    lines += ["  ],", '  "symbols": [']
    lines += ["    " + json.dumps(s, ensure_ascii=False) + ("," if i < len(data["symbols"]) - 1 else "")
              for i, s in enumerate(data["symbols"])]
    lines += ["  ],", '  "pairs": [']
    lines += ["    " + json.dumps(p, ensure_ascii=False) + ("," if i < len(data["pairs"]) - 1 else "")
              for i, p in enumerate(data["pairs"])]
    lines += ["  ],", '  "transcriptions": {']
    items = sorted(data["transcriptions"].items())
    lines += ["    " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
              + ("," if i < len(items) - 1 else "") for i, (k, v) in enumerate(items)]
    lines += ["  }", "}", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def unique_words(data):
    """按音标顺序去重后的例词列表。"""
    seen, out = set(), []
    for s in data["symbols"]:
        for w in s["words"]:
            if w not in seen:
                seen.add(w)
                out.append(w)
    return out


def token_list(data):
    """48 个音标字符串，长的在前，这样 tʃ 不会被拆成 t + ʃ。"""
    return sorted((s["symbol"] for s in data["symbols"]), key=len, reverse=True)


def parse_ipa(ipa, data):
    """把一个例词的音标拆成音标列表；遇到不认识的字符就报错。"""
    tokens, rest = token_list(data), ipa
    out = []
    while rest:
        hit = next((t for t in tokens if rest.startswith(t)), None)
        if not hit:
            raise ValueError(f"音标 {ipa!r} 在 {rest!r} 处无法识别")
        out.append(hit)
        rest = rest[len(hit):]
    return out


if __name__ == "__main__":
    d = load()
    save(d)          # 用固定版式重写一遍
    print(f"formatted {DATA_PATH}")
