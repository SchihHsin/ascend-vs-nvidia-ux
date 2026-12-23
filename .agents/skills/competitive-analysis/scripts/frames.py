#!/usr/bin/env python3
"""从已获授权的本地视频抽取三个时间点，生成可复核的截图清单。"""

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit


ROLES = ("start", "action", "end")
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,flv,asf,mpeg,mpegts,ogg"


def seconds(value):
    """FFmpeg 的时间定位精度为微秒。"""
    if re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,6})?", value):
        return float(value)
    if re.fullmatch(r"[0-9]{2,6}:[0-5][0-9]:[0-5][0-9](?:\.[0-9]{1,6})?", value):
        h, m, s = value.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    raise argparse.ArgumentTypeError("请用非负秒数或 HH:MM:SS.s，小数最多 6 位")


def source_label(value):
    label = value.strip()
    try:
        url = urlsplit(label)
    except ValueError:
        raise argparse.ArgumentTypeError("来源 URL 格式无效") from None
    if (url.scheme in ("http", "https") and url.hostname and url.username is None
            and not re.search(r"\s|\\", label)):
        return label
    if (not label or url.scheme == "file" or "://" in label or "\\" in label
            or re.search(r"(?:^|[\s:：])(?:~|[A-Za-z]:)?/", label)):
        raise argparse.ArgumentTypeError("来源仅填写公开标题或无凭据的 HTTP(S) URL，请勿填写本地路径")
    return label


def extract(ffmpeg, video, timestamp, output):
    # 只允许普通视频容器和本地文件协议，禁止播放器清单引用其他资源。
    # 将 PNG 写入已独占创建的文件，路径中的 % 不会被解释为序列号。
    command = [
        ffmpeg, "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file", "-format_whitelist", FORMATS,
        "-ss", f"{timestamp:.6f}", "-i", str(video.absolute()),
        "-map", "0:V:0", "-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "pipe:1",
    ]
    try:
        subprocess.run(command, stdout=output, stderr=subprocess.DEVNULL, check=True)
    except subprocess.CalledProcessError:
        raise ValueError(f"无法在 {timestamp:g} 秒抽帧，请检查视频格式、视频轨和时间范围") from None
    # 超出片尾时，FFmpeg 可能没有输出却返回成功。
    if output.tell() == 0:
        raise ValueError(f"{timestamp:g} 秒没有可用视频帧，请检查是否已到片尾")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, metavar="VIDEO", help="本地 MP4、MOV、WebM、MKV 等视频")
    for role in ROLES:
        parser.add_argument("--" + role, required=True, type=seconds, help="秒数或 HH:MM:SS.s")
    parser.add_argument("--out", required=True, type=Path, help="新目录（父目录须已存在）")
    parser.add_argument("--source", type=source_label, help="公开 URL 或标题；仅作记录，不会访问")
    args = parser.parse_args()
    times = [getattr(args, role) for role in ROLES]
    if not times[0] < times[1] < times[2]:
        parser.error("时间必须严格递增：start < action < end")
    if not args.video.is_file():
        parser.error("VIDEO 必须是已获授权的普通本地视频文件")
    ffmpeg = shutil.which(os.environ.get("FFMPEG_BINARY", "ffmpeg"))
    if not ffmpeg:
        parser.error("未找到 ffmpeg，请安装 FFmpeg 或设置 FFMPEG_BINARY 指向可执行文件")

    manifest = {
        "video": args.video.name,
        "source": args.source or args.video.name,
        "frames": [],
        "limitations": "时间为从视频起点算起的请求秒数，实际帧时间可能有偏差。抽帧不等于连续实测。",
    }
    try:
        with ExitStack() as rollback:
            args.out.mkdir()
            rollback.callback(args.out.rmdir)
            for role, timestamp in zip(ROLES, times):
                path = args.out / (role + ".png")
                with path.open("xb") as output:
                    rollback.callback(path.unlink)
                    extract(ffmpeg, args.video, timestamp, output)
                manifest["frames"].append({
                    "role": role, "requested_seconds": timestamp, "path": path.name,
                })
            path = args.out / "manifest.json"
            with path.open("x", encoding="utf-8") as output:
                rollback.callback(path.unlink)
                json.dump(manifest, output, ensure_ascii=False, indent=2)
                output.write("\n")
            rollback.pop_all()
    except FileExistsError:
        parser.error("输出位置已存在，请指定新目录，不能覆盖")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("已生成 start.png、action.png、end.png 和 manifest.json")


if __name__ == "__main__":
    main()
