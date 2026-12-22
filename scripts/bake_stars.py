#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把仓库当前的星标数写进 index.html 右上角的 GitHub 按钮。

    python3 scripts/bake_stars.py                 # 匿名向 GitHub 查，每个 IP 每小时最多 60 次
    GITHUB_TOKEN=$(gh auth token) python3 scripts/bake_stars.py   # 被限流（403）时带上令牌再查，不受次数限制

部署时 Actions 自带令牌，不受次数限制。

页面一打开先显示这个数字，空闲之后 js/stars.js 再向 GitHub 查最新的。
查不到就保持原样，也不算失败：部署不能因为这一个数字停下来。
"""

import json
import os
import re
import ssl
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "index.html")
# 三处写的是同一个数字：按钮的 data-stars、显示出来的数字、读屏用的 aria-label
SPOTS = [
    r'(<a\s+class="gh"[^>]*?\bdata-stars=")\d+(")',
    r"(<b data-star-count>)\d+(</b>)",
    r'(aria-label="在 GitHub 上查看或加星标（目前 )\d+( 个星）")',
]


def repo_of(html):
    m = re.search(r'<a\s+class="gh"[^>]*?href="https://github\.com/([^"/]+/[^"/"]+)/?"', html)
    if not m:
        sys.exit('index.html 里找不到右上角的 GitHub 链接（<a class="gh" href="https://github.com/…">）')
    return m.group(1)


def ca_bundle():
    """python.org 的 Python 在 macOS 上没有系统证书（报 CERTIFICATE_VERIFY_FAILED）；装了 certifi 就用它，没有就用系统的。"""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return None


def fetch_stars(repo, token=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "phonetic-symbol-web"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=15, context=ca_bundle()) as res:
        stars = json.load(res)["stargazers_count"]
    if not isinstance(stars, int):                      # 接口换了样子就不写，免得把 None 写进页面
        raise ValueError(f"GitHub 接口返回的 stargazers_count 不是数字：{stars!r}")
    return stars


def bake(html, stars):
    for pattern in SPOTS:
        html, n = re.subn(pattern, lambda m: m.group(1) + str(stars) + m.group(2), html, count=1)
        if n != 1:
            sys.exit(f"index.html 里的 GitHub 按钮和预期的不一样，没找到：{pattern}")
    return html


def main():
    with open(PAGE, encoding="utf-8") as f:
        html = f.read()
    try:
        stars = fetch_stars(repo_of(html), os.environ.get("GITHUB_TOKEN"))
    except Exception as e:                              # 没网、被限流、接口临时不通
        hint = "；匿名额度用完了，带上令牌再跑一次：GITHUB_TOKEN=$(gh auth token) python3 scripts/bake_stars.py" if "403" in str(e) else ""
        print(f"没查到星标数（{e}），index.html 里保持原来的数字{hint}")
        return
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(bake(html, stars))
    print(f"index.html 右上角的星标数：{stars}")


if __name__ == "__main__":
    main()
