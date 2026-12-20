#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验音标数据与媒体资源是否一致。

检查三件事：
  1. index.html 里的每个音标按钮都能在 phonetic_words.json 里找到数据，并且有发音文件
  2. phonetic_words.json 里的每个例词都是纯字母单词，并且有对应的 words-voice/word-<单词>.mp3
  3. 没有重复例词；未被引用的音频文件只给警告

最后一行输出 OK 且退出码为 0 才算通过。

用法:
    python3 scripts/validate_data.py            # 校验当前仓库
    python3 scripts/validate_data.py <目录>     # 校验指定目录
"""

import json
import os
import re
import sys

WORD_RE = re.compile(r"[A-Za-z]+")
BUTTON_RE = re.compile(r"/d(\d+)\.html")


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
    errors, warnings = [], []

    data_path = os.path.join(root, "phonetic_words.json")
    html_path = os.path.join(root, "index.html")
    if not os.path.exists(data_path):
        sys.exit(f"找不到 {data_path}")
    if not os.path.exists(html_path):
        sys.exit(f"找不到 {html_path}")
    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)
    with open(html_path, encoding="utf-8") as f:
        button_ids = sorted({int(n) for n in BUTTON_RE.findall(f.read())})

    if not button_ids:
        errors.append("index.html 里没有找到音标按钮（链接形如 …/d1.html）")
    for n in button_ids:
        if str(n) not in data:
            errors.append(f'phonetic_words.json 缺少键 "{n}"（index.html 中有 d{n}.html 按钮）')
        has_audio = any(
            os.path.exists(os.path.join(root, d, f"phonetic-{n}.{ext}"))
            for d, ext in (("video", "mp4"), ("audio", "mp3"))
        )
        if not has_audio:
            errors.append(f"音标 {n} 没有发音文件（video/phonetic-{n}.mp4 或 audio/phonetic-{n}.mp3）")

    total_words = 0
    for key in sorted(data, key=lambda k: int(k)):
        words = data[key]
        if not isinstance(words, list) or not words:
            errors.append(f'"{key}" 的值必须是例词数组')
            continue
        total_words += len(words)
        if len(set(words)) != len(words):
            errors.append(f'"{key}" 中有重复例词')
        if int(key) not in button_ids:
            warnings.append(f'phonetic_words.json 的键 "{key}" 在 index.html 里没有对应按钮')
        for word in words:
            if not WORD_RE.fullmatch(word):
                errors.append(f'"{key}": "{word}" 不是纯字母单词（例词即文件名，不能用下划线或数字）')
            if not os.path.exists(os.path.join(root, "words-voice", f"word-{word}.mp3")):
                errors.append(f'"{key}": 例词 "{word}" 缺少 words-voice/word-{word}.mp3')

    referenced = {f"word-{w}.mp3" for words in data.values() for w in words}
    voice_dir = os.path.join(root, "words-voice")
    if os.path.isdir(voice_dir):
        for name in sorted(os.listdir(voice_dir)):
            if not name.endswith(".mp3") or name in referenced:
                continue
            # 带下划线的是音标自身发音的原始文件（如 word-long_vowel_i.mp3），站点不引用，属于正常保留
            if not WORD_RE.fullmatch(name[len("word-"):-len(".mp3")]):
                continue
            warnings.append(f"words-voice/{name} 没有被任何例词引用")

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    if errors:
        print(f"FAILED: {len(button_ids)} 个音标 · {total_words} 个例词 · {len(errors)} 个错误")
        sys.exit(1)
    print(f"OK: {len(button_ids)} 个音标 · {total_words} 个例词 · 无错误")


if __name__ == "__main__":
    main()
