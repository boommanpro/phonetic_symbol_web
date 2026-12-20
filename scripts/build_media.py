#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 raw/ 里的原始下载转成站点实际发布的文件。

    raw/video/phonetic-N.mp4          → audio/phonetic-N.mp3   悬停播放用，兼容性最好
                                       audio/phonetic-N.webm   同一段声音的 Opus 版，体积更小
                                       video/phonetic-N.mp4    640 像素宽的口型视频，点开详情时才加载
    raw/words/word-<单词>.mp3|.aac    → audio/word-<单词>.mp3 和 .webm

两件事让所有音频听起来一样响：源素材各条之间相差最多 26 dB，这里统一把平均音量对齐到 -22 dB，
再用限幅器压住峰值。只处理 data/symbols.json 里引用到的例词。

用法:
    python3 scripts/build_media.py                 # raw/ 和输出都在仓库目录里
    python3 scripts/build_media.py --raw 其它目录 --only video
需要 ffmpeg。原始素材不入库（见 .gitignore），需要时从 v1.1.0 及更早的标签取回。
"""

import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datalib  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_MEAN_DB = -22.0      # 每条音频的平均音量目标
PEAK_CEILING = 0.708        # 限幅器上限，约 -3 dB，给有损编码的过冲留余量


def run(args):
    """运行外部命令，返回 (stdout, stderr)。"""
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}\n{p.stderr.decode('utf-8', 'replace')[-600:]}")
    return p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def channels_of(path):
    out, _ = run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                  "-of", "csv=p=0", path])
    return int(out.strip())


def mono_filter(channels):
    """把下混写死在滤镜链最前面。

    不能只靠 -ac 1：ffmpeg 在浮点路径里会把下混放到滤镜之后，并改用另一个系数，
    结果比整型路径响 3 dB，限幅器的上限也因此失效。
    """
    if channels == 1:
        return "pan=mono|c0=c0"
    if channels == 2:
        return "pan=mono|c0=0.5*c0+0.5*c1"
    raise RuntimeError(f"不支持的声道数: {channels}")


def measure(path):
    """返回 (平均音量 dB, 峰值 dB)，按下混后的单声道测量。"""
    _, log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                  mono_filter(channels_of(path)) + ",volumedetect", "-f", "null", "-"])
    mean = re.search(r"mean_volume: (-?[\d.]+)", log)
    peak = re.search(r"max_volume: (-?[\d.]+)", log)
    if not mean or not peak:
        raise RuntimeError(f"无法测量音量: {path}")
    return float(mean.group(1)), float(peak.group(1))


def loudness_filter(src, mean):
    """先下混，再对齐平均音量，最后用限幅器压住峰值。"""
    return (mono_filter(channels_of(src)) + f",volume={TARGET_MEAN_DB - mean:.1f}dB,"
            + f"alimiter=limit={PEAK_CEILING}:attack=5:release=80:level=disabled")


def encode(src, dst, af, extra):
    tmp = dst + ".tmp" + os.path.splitext(dst)[1]
    run(["ffmpeg", "-y", "-hide_banner", "-nostats", "-nostdin", "-i", src, "-af", af] + extra + [tmp])
    os.replace(tmp, dst)


def symbol_jobs(raw, root, only):
    """每个音标三个输出，共用同一个增益值。"""
    jobs = []
    for n in range(1, 49):
        video = os.path.join(raw, "video", f"phonetic-{n}.mp4")
        src = video if os.path.exists(video) else next(
            (os.path.join(raw, "audio", f"phonetic-{n}{ext}") for ext in (".mp3", ".aac")
             if os.path.exists(os.path.join(raw, "audio", f"phonetic-{n}{ext}"))), None)
        if not src:
            print(f"缺少 raw/video/phonetic-{n}.mp4（或 raw/audio/ 下的音频），跳过")
            continue
        mean, _ = measure(src)
        af = loudness_filter(src, mean)
        a_out = os.path.join(root, "audio")
        v_out = os.path.join(root, "video")
        if only in ("all", "audio"):
            jobs.append((src, os.path.join(a_out, f"phonetic-{n}.mp3"), af,
                         ["-vn", "-c:a", "libmp3lame", "-b:a", "48k", "-ac", "1", "-ar", "44100"]))
            jobs.append((src, os.path.join(a_out, f"phonetic-{n}.webm"), af,
                         ["-vn", "-c:a", "libopus", "-b:a", "32k", "-ac", "1", "-f", "webm"]))
        if only in ("all", "video") and src == video:
            jobs.append((src, os.path.join(v_out, f"phonetic-{n}.mp4"), af,
                         ["-vf", "scale=640:-2", "-c:v", "libx264", "-crf", "28", "-preset", "slow",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "48k", "-ac", "1", "-movflags", "+faststart"]))
    return jobs


def word_jobs(raw, root, data):
    jobs = []
    for word in datalib.unique_words(data):
        src = next((os.path.join(raw, "words", f"word-{word}{ext}") for ext in (".mp3", ".aac")
                    if os.path.exists(os.path.join(raw, "words", f"word-{word}{ext}"))), None)
        if not src:
            print(f"缺少 raw/words/word-{word}.*，跳过")
            continue
        mean, _ = measure(src)
        af = loudness_filter(src, mean)
        out = os.path.join(root, "audio")
        jobs.append((src, os.path.join(out, f"word-{word}.mp3"), af,
                     ["-vn", "-c:a", "libmp3lame", "-b:a", "48k", "-ac", "1", "-ar", "44100"]))
        jobs.append((src, os.path.join(out, f"word-{word}.webm"), af,
                     ["-vn", "-c:a", "libopus", "-b:a", "32k", "-ac", "1", "-f", "webm"]))
    return jobs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", default=os.path.join(ROOT, "raw"), help="原始素材目录")
    ap.add_argument("--only", choices=("all", "audio", "video"), default="all")
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    os.makedirs(os.path.join(ROOT, "audio"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "video"), exist_ok=True)

    jobs = symbol_jobs(args.raw, ROOT, args.only)
    if args.only in ("all", "audio"):
        jobs += word_jobs(args.raw, ROOT, datalib.load())
    if not jobs:
        sys.exit("没有可处理的文件")

    def work(job):
        src, dst, af, extra = job
        encode(src, dst, af, extra)
        return dst

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        done = list(pool.map(work, jobs))
    total = sum(os.path.getsize(p) for p in done)
    print(f"OK: 生成 {len(done)} 个文件，共 {total / 1024:.0f} KB")
    for sub in ("audio", "video"):
        d = os.path.join(ROOT, sub)
        size = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))
        print(f"  {sub}/  {size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
