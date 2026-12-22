#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地启动英语音标学习网站（只依赖 Python 标准库）。

页面用 fetch 读取 phonetic_words.json，直接双击 index.html（file://）会被浏览器拦截，
所以必须通过 HTTP 访问。

用法:
    python3 scripts/serve.py                 # 8000 端口，并自动打开浏览器
    python3 scripts/serve.py --port 9000     # 指定端口（被占用时自动顺延）
    python3 scripts/serve.py --no-open       # 只启动服务，不开浏览器（无头环境用）
    python3 scripts/serve.py --bind 0.0.0.0  # 允许局域网内其它设备访问
"""

import argparse
import functools
import http.server
import os
import socket
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def port_is_free(port, host="127.0.0.1"):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) != 0


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 本地开发不缓存，改完文件刷新即可看到
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass  # 保持终端输出干净


class Server(http.server.ThreadingHTTPServer):
    # 浏览器打开页面时一次并发十几个请求；默认的监听队列只有 5 个位置，机器忙的时候会丢连接
    request_queue_size = 128


def main():
    parser = argparse.ArgumentParser(description="启动英语音标学习网站本地服务器")
    parser.add_argument("--port", type=int, default=8000, help="端口，默认 8000")
    parser.add_argument("--bind", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    parser.add_argument("--no-open", action="store_true", help="不自动打开浏览器")
    args = parser.parse_args()

    port, tries = args.port, 0
    while not port_is_free(port) and tries < 20:
        port += 1
        tries += 1
    if tries >= 20:
        raise SystemExit(f"{args.port} 起连续 20 个端口都被占用，请用 --port 指定其它端口")

    httpd = Server(
        (args.bind, port), functools.partial(Handler, directory=ROOT)
    )
    print(f"网站目录: {ROOT}", flush=True)
    if port != args.port:
        print(f"端口 {args.port} 已被占用，改用 {port}", flush=True)
    print(f"已启动: http://127.0.0.1:{port}/  (Ctrl+C 停止)", flush=True)
    if not args.no_open:
        webbrowser.open(f"http://127.0.0.1:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
