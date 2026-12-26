"""在相同的本地原型记录上演示 v0.2。复用已核对的读数，不覆盖历史分数。"""
import argparse
import json
from pathlib import Path

from build import HERE, record
from report_html import build
from review import unique_keys, validate


def replay(folder):
    doc, images = record(folder)
    plan = json.loads((HERE / "method-plan.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique_keys)
    scope = doc["scope"]
    scope["rubric"] = plan
    del scope["journey"]["domain"]
    shots = {row["id"]: row for row in json.loads((folder / "trace.json").read_text(encoding="utf-8"))}
    for key, row in doc["findings"].items():
        old = row.pop("assessment")["metrics"]
        readings = {}
        feedback = {}
        for product in scope["products"]:
            photo = old["G03"][product]["refs"][0]
            source = old["G04"][product]["refs"][0]
            trace = shots[source]
            # 两端、缺测和出口判读按本次八张截图核对，最后一步还需查看详情的核验建议。
            note = doc["evidence"][photo]["caption"] + "。"
            if key == "F4":
                note += "详情要求核对优先级 3 的队列映射和峰值持续时间。"
            readings[product] = dict(refs=[photo], values=[True, True], note=note)
            # replay.cjs 的 inspect 同时断言选中态和标题，任一不符则没有合格的本次记录。
            feedback[product] = dict(refs=[source], values=[True, True], note=trace["feedback"])
        row["assessment"] = dict(
            version=plan["version"], step=key,
            condition="从当前端口详情出发，优先使用详情内的入口。操作数与是否需要回总图找入口分开评价。",
            metrics=dict(understand=readings, effort=old["G04"], continuity=old["G11"], feedback=feedback))
    validate(doc)
    return doc, images


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="replay.cjs 的输出目录")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--record", type=Path)
    args = parser.parse_args()
    doc, images = replay(args.folder)
    report = build(doc, images,
                   "两版都点了 4 次。原型 A 只需回拓扑找 1 次，原型 B 要找 3 次。差别在于能否直接查下一跳。",
                   "通用评估 v0.2 · 本地原型走查复算",
                   "本例用既有原型走查记录演示四个适用维度，不是新一轮用户实验。每步按不同业务读数检查理解所需信息，"
                   "并核对实际操作数、任务连续性和选中反馈。未评估初次发现入口或故障恢复，也未测量真实排查时间。")
    if args.record:
        with args.record.open("x", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
    with args.output.open("x", encoding="utf-8") as f:
        f.write(report)
