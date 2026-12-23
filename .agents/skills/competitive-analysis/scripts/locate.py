"""在已获授权的本地 SRT/VTT 字幕中找候选片段，不下载或执行媒体。"""
import argparse
import html
import re
from pathlib import Path


STAMP = r"(?:\d{2,}:)?[0-5]\d:[0-5]\d[,.]\d{3}"
TIMING = re.compile(rf"^({STAMP})\s+-->\s+({STAMP})(?:\s+.*)?$")


def seconds(stamp):
    parts = stamp.replace(",", ".").split(":")
    return sum(float(part) * 60 ** power for power, part in enumerate(reversed(parts)))


def cues(raw):
    for block in re.split(r"\n[ \t]*\n", raw.strip()):
        lines = block.strip().splitlines()
        if lines[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        for index, line in enumerate(lines[:2]):
            match = TIMING.fullmatch(line.strip())
            if match:
                start, end = map(seconds, match.groups())
                body = " ".join(lines[index+1:])
                body = " ".join(html.unescape(re.sub(r"<[^>]*>", "", body)).split())
                if body and start < end:
                    yield start, end, body
                break


def locate(raw, terms, limit):
    terms = {term.casefold().strip() for term in terms}
    if "" in terms:
        raise ValueError("检索词不能为空")
    rows = list(cues(raw))
    if not rows:
        raise ValueError("没有可识别的 SRT 或 WebVTT 字幕时间段")
    candidates = []
    for start, end, body in rows:
        matches = sum(term in body.casefold() for term in terms)
        if matches:
            candidates.append((-matches, start, end, body))
    selected = []
    for _, start, end, body in sorted(candidates):
        if any(start < b and end > a for a, b, _ in selected):
            continue  # 滚动字幕经常在相邻时间段重复。
        selected.append((start, end, body))
        if len(selected) == limit:
            break
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subtitles", type=Path, metavar="字幕文件")
    parser.add_argument("--term", action="append", required=True, help="字面匹配，可重复，中英文均可")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    if not 1 <= args.limit <= 50:
        parser.error("请返回 1–50 个候选片段")
    try:
        results = locate(args.subtitles.read_text(encoding="utf-8-sig"), args.term, args.limit)
    except (ValueError, OSError) as e:
        parser.error(str(e))
    if not results:
        print("字幕未命中；可换外部常用说法或直接核查原片，不能据此排除功能。")
        return
    print("仅为字幕线索，请回看原片确定动作时刻；以下参数用字幕中点预览，不是实测。")
    for start, end, body in results:
        print(f"{start:.3f}–{end:.3f} 秒：{body}")
        print(f"  --start {max(0, start-1):.3f} --action {(start+end)/2:.3f} --end {end:.3f}")


if __name__ == "__main__":
    main()
