"""Recompute the recorded query scores and verify the actual review boundary offline."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SKILL = ROOT.parents[2] / ".agents/skills/competitive-analysis"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


data = read("answers.json")
ids = [key for run in data["runs"] for key in run["blind"]]
require(len(ids) == len(set(ids)) == 6, "预期两组三题，盲评编号不能重复")
require(len(data["reviews"]) == 2, "缺少复核")
for review in data["reviews"]:
    require(set(review) == set(ids), "评审覆盖不完整")
    require(all(len(v) == 4 and set(v) <= set("01") for v in review.values()), "评分格式错误")
for run in data["runs"]:
    require(len(run["answers"]) == len(run["blind"]) == 3 and all(run["answers"]), "答复缺失")
    start, end = (datetime.fromisoformat(run[k].replace("Z", "+00:00")) for k in ("start", "end"))
    require(end > start, "计时顺序错误")
    print(f'{run["version"]} 快查三题整组 {(end-start).total_seconds():.3f} 秒')
    for i, review in enumerate(data["reviews"], 1):
        checks = [review[key] for key in run["blind"]]
        print(f'  评审 {i}：{checks.count("1111")}/3 题通过，{sum(s.count("1") for s in checks)}/12 项')

previous, current = (read(f"workflow/review-v{n}.json") for n in (1, 2))
for key in ("scope", "evidence"):
    require(previous[key] == current[key], f"{key} 不应改变")
require(previous["findings"]["F1"] == current["findings"]["F1"], "已确认的课程建议发生变动")
require(previous["findings"]["F2"] != current["findings"]["F2"], "论坛建议未修改")
cmd = [sys.executable, str(SKILL / "scripts/review.py"), "workflow/review-v2.json",
       "--previous", "workflow/review-v1.json"]
for approved, expected in [([], 2), (["--change", "F2"], 0)]:
    result = subprocess.run(cmd + approved, cwd=ROOT, text=True, capture_output=True)
    require(result.returncode == expected, result.stderr or "未拦截越界修订")
print("修订边界验证通过：未批准时拒绝，仅放行 F2 时通过。")
