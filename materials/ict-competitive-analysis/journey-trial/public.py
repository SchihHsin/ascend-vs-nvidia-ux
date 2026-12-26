"""从已归档的 Cisco / NetQ 官方画面还原排查任务，不模拟产品操作。"""
import argparse
import base64
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / "reports/ict-competitive-analysis-compute-ops/b-v2.html"
sys.path.insert(0, str(ROOT / ".agents/skills/competitive-analysis/scripts"))
from report_html import build
from review import read, unique_keys, validate
from ux_metrics import VERSION


def record():
    doc = read(HERE.parent / "compute-ops/review-v2.json")
    scope, findings = doc["scope"], doc["findings"]
    scope.update(
        conditions="RoCEv2 训练变慢 · 只读排查任务 · 分别核对两家官方示例，非连续实操",
        acceptance="区分哪些线索可从图中直接读出，哪些需要补看同一事件的连续操作。",
        journey={"domain": "ops", "stages": [], "cross": []},
    )

    def stage(key, name, question, flow, pain, opportunity):
        row = findings[key]
        paths = {
            doc["evidence"][ref]["product"]: [ref] for ref in row["refs"]
            if doc["evidence"][ref]["kind"] == "截图"
        }
        row["walk"] = {"question": question, "paths": paths}
        scope["journey"]["stages"].append(dict(
            name=name, touchpoints=[key], flow=flow, pain=pain, opportunity=opportunity))

    stage("F1", "确认异常时段", "我看到的读数来自这次训练变慢的时段吗？",
          ["找出异常的起止时间", "核对涉及的主机", "查看采集覆盖时段"],
          "“过去 24 小时”是筛选范围，不是一次异常的起止时间。",
          "进入拓扑和端口详情时保留事件时段，标明哪些时段没采到数据。")
    stage("F2", "核对链路两端", "我怎么确认相连的是哪两个口、谁发出了暂停帧？",
          ["按设备名配对接口", "区分发送与接收", "核对暂停帧增量"],
          "连接的源和目的不代表暂停方向，常规流量也不能替代暂停帧。",
          "把设备、接口和收发读数放在一起，核对同一时段和优先级。")
    stage("F3", "选择排查起点", "我应该先查哪个出口，还缺什么证据？",
          ["区分聚合线下的端口", "查看候选出口的队列", "核对首查理由"],
          "列出端口和缓冲区读数，还不能说明哪个出口值得先查。",
          "从候选端口查看对应队列，分开说明首查理由和待核实项。")

    def unknown(key, condition, missing):
        paths = findings[key]["walk"]["paths"]
        metrics = {
            mid: {p: {"refs": paths[p], "unknown": reason}
                  for p, reason in zip(scope["products"], reasons)}
            for mid, reasons in missing.items()
        }
        findings[key]["assessment"] = dict(
            version=VERSION, domain="ops", condition=condition, metrics=metrics)

    unknown("F1", "需要同一次历史事件的详情，以及进入拓扑和端口后的筛选状态。", {
        "O01": ("时间弹窗显示可用数据范围，缺少单次训练异常的起止和受影响对象。",
                "事件列表显示设备状态变化，未选中本次训练异常。"),
        "O02": ("未记录从异常页进入拓扑和端口后，时间筛选是否保留。",
                "事件页和链路侧栏是不同示例，不能据此判断时段是否自动带入。"),
    })
    findings["F2"]["assessment"] = json.loads(
        (HERE.parent / "experience-metrics/ops-F2.json").read_text(encoding="utf-8"),
        object_pairs_hook=unique_keys)
    unknown("F3", "需要界面给出的首查建议，以及从拓扑进入成员端口再返回的连续记录。", {
        "O07": ("聚合线浮层列出两组连接，未见指向具体出口的首查建议。",
                "选中 swp10s0 不等于系统推荐这个端口。还需查看建议及对应的出口队列。"),
        "O08": ("View all 只说明有列表入口，未记录进入再返回时的端口选择。",
                "链路侧栏和 RoCE 端口卡显示的设备不同，缺少同一端口的往返记录。"),
    })
    validate(doc)
    return doc


def render():
    doc = record()
    archive = ARCHIVE.read_text(encoding="utf-8")
    with TemporaryDirectory() as temp:
        images = []
        for key, item in doc["evidence"].items():
            if item["kind"] != "截图":
                continue
            block = archive.partition(f'<article data-ref="{key}">')[2].partition("</article>")[0]
            data = re.search(r'src="data:image/[^;]+;base64,([^"]+)"', block)
            if not data or f"<b>{item['product']}</b>" not in block:
                raise ValueError(f"无法核对归档画面：{key}")
            path = Path(temp) / key
            path.write_bytes(base64.b64decode(data[1], validate=True))
            images.append(f"{key}={path}")
        return build(
            doc, images,
            "两家都能核对连接两端的设备和接口，NetQ 还把每端的收发统计分开显示。"
            "但这些画面没有给出同一事件的暂停帧增量，不能据此选出首查端口。",
            "官方资料还原 · 非产品实操",
            "三个阶段按值班工程师的排查顺序组织。各图来自不同示例，不能拼成一条操作路径。"
            "要比较操作成本，需在同等权限下从同一事件开始，连续记录进入端口和返回拓扑的过程。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="新 HTML 文件，已有文件不会被覆盖")
    args = parser.parse_args()
    result = render()
    with args.output.open("x", encoding="utf-8") as output:
        output.write(result)
    print(args.output)
