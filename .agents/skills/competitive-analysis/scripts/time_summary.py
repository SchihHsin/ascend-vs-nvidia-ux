"""按任务汇总计时 CSV，所有区间按 [start, end) 计算，精度为秒。"""

import argparse
import csv
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta


HEADER = ["task", "stage", "kind", "start", "end"]
STAGES = ("接题", "选例", "收集", "对照", "建议", "交付")
KINDS = ("工作", "必要等待", "返工", "排除")
STAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}(?::[0-9]{2})?"
    r"(?:Z|[+-][0-9]{2}:[0-5][0-9])"
)


def timestamp(value, line):
    if STAMP.fullmatch(value):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            pass
    raise ValueError(f"第 {line} 行：时间须含有效日期、时间和时区，如 2026-01-01T09:00:00+08:00")


def read_tasks(path):
    tasks = defaultdict(lambda: defaultdict(Counter))
    with open(path, encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != HEADER:
            raise ValueError("表头必须为 " + ",".join(HEADER))
        for row in rows:
            line = rows.line_num
            if len(row) != len(HEADER) or not all(field.strip() for field in row):
                raise ValueError(f"第 {line} 行：必须有五个非空字段")
            task, stage, kind, start, end = map(str.strip, row)
            if not task.isprintable() or stage not in STAGES or kind not in KINDS:
                raise ValueError(f"第 {line} 行：任务编号、阶段或计时类型无效")
            start, end = timestamp(start, line), timestamp(end, line)
            if end <= start:
                raise ValueError(f"第 {line} 行：结束时间必须晚于开始时间")
            key = "排除" if kind == "排除" else stage
            tasks[task][start][key] += 1
            tasks[task][end][key] -= 1
    if not tasks:
        raise ValueError("没有计时记录")
    return tasks


def summarize(events):
    # 在所有区间边界处切段；每段内活跃记录不变，排除对同一任务的所有阶段生效。
    active, stages = Counter(), Counter()
    within = across = 0
    previous = min(events)
    for now, changes in sorted(events.items()):
        seconds = (now - previous) // timedelta(seconds=1)
        if active and not active["排除"]:
            for stage, count in active.items():
                stages[stage] += seconds
                within += (count - 1) * seconds
            across += (len(active) - 1) * seconds
        active += changes  # Counter 加法自动移除已结束的阶段（计数为零）。
        previous = now
    return stages, within, across


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", metavar="记录.csv")
    args = parser.parse_args()
    try:
        tasks = read_tasks(args.csv)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(f"无法读取计时记录：{error}")
    for task, events in tasks.items():
        stages, within, across = summarize(events)
        print(f"任务 {task}（已剔除排除时段，含必要等待和返工）")
        for stage in STAGES:
            duration = f"{stages[stage]} 秒" if stages[stage] else "未记录"
            print(f"  {stage}：{duration}")
        print(f"  应扣重复量：{within + across} 秒（阶段内已扣 {within} 秒，跨阶段 {across} 秒）")
        if all(stages[stage] for stage in STAGES):
            print(f"  总用时：{sum(stages.values()) - across} 秒")


if __name__ == "__main__":
    main()
