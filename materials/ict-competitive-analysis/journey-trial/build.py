"""用本次核过图的操作记录生成独立 HTML。原始截图由 replay.cjs 提供。"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / ".agents/skills/competitive-analysis/scripts"))
from review import validate
from report_html import build
from ux_metrics import VERSION

PRODUCTS = ["原型 A", "原型 B"]
STAGES = [
    dict(name="核对第一跳", touchpoints=["F1"],
         flow=["从 B 的 H2 出口打开详情", "核对 B 发与 S 收的帧数"],
         pain="叶 B 有两个相关端口。队列峰值和暂停帧来自不同的口。",
         opportunity="在出口详情里直接标明另一个口连接谁、发出了多少帧。"),
    dict(name="沿暂停方向回查", touchpoints=["F2", "F3"],
         flow=["查 S 发、A 收是否相符", "再看 H1 有没有收到"],
         pain="原型 B 的两个详情入口都指向来路。继续排查要在拓扑上重找两次。",
         opportunity="保留回看入口，同时给出下一跳。到缺测端时明确说明缺哪一侧。"),
    dict(name="返回出口复核", touchpoints=["F4"],
         flow=["回到 B 面向 H2 的口", "查队列峰值与待核实项"],
         pain="两版都只能从详情回看相邻段，无法直接返回最初的出口。",
         opportunity="保留“回到首查出口”入口，同时恢复原时段、优先级和队列。"),
]
POINTS = [
    dict(task="B → S · 对上第一组收发数",
         question="B 的哪个口发了暂停帧？S 收到了吗？",
         claim="两版都能从出口详情直达 B → S。B 发出 32 帧，S 收到 32 帧。",
         impact="不用离开详情区就能分清两个口，避免把面向 H2 的出口当作暂停帧发送口。",
         condition="同一设备上的两个口都有异常线索时", advice="在入口上写明端口朝向和收发方向。",
         fallback="如果另一端没有纳管，只显示已采到的发送值。",
         verify="从出口出发，请工程师指出具体发送口，并说出接收端的数值。"),
    dict(task="S → A · 追到相邻一跳",
         question="S 收到暂停帧后，面向 A 的口也在发吗？",
         claim="原型 A 能继续查 S → A；原型 B 的详情只提供返回出口的入口，需在拓扑上选 S → A。",
         impact="两版都是一次点击。差别在于能否沿当前详情继续，不能据此断言操作更慢。",
         condition="排查要沿暂停方向继续时", advice="把“继续查 S → A”和“返回 B 出口”分成两个入口。",
         fallback="空间不足时，在拓扑上突出下一段，保留已查标记。",
         verify="给出相同起点，记录首次选择是否命中 S → A、是否需要重新查找。"),
    dict(task="A → H1 · 识别未采数据",
         question="A 发出了 5 帧，我能确认 H1 收到了吗？",
         claim="原型 A 可直接进入 A → H1，原型 B 需重新选段。两版都标明 H1 未采，不能把未采当作 0。",
         impact="只能确认 A 发了 5 帧，不能断定 H1 收到或停发。沿途两个数值相等的区段也不能证明因果。",
         condition="接收端没有记录时", advice="标明缺失的一端，提供同一时段和优先级的补查入口。",
         fallback="没有权限时，保留单端标记并说明需向谁申请数据。",
         verify="请工程师说明已知和未知，核对是否有人把 H1 未采误判为未收到。"),
    dict(task="B → H2 · 回看出口队列",
         question="回到最初的出口，峰值 88% 足以判断拥塞吗？",
         claim="两版都要在拓扑上重新定位 B → H2。88% 是队列峰值，只能用来确定排查起点。",
         impact="详情里的回看按钮只到 S → A。若要验证出口是否持续拥塞，还缺队列映射和时序。",
         condition="走到路径末端时", advice="提供“回到首查出口”，并列出待核对的映射和持续时间。",
         fallback="首查对象不确定时，提供带端口名的最近查看记录。",
         verify="从 H1 缺测处开始，记录是否返回正确端口，能否指出还缺哪两项证据。"),
]
READINGS = ["B 发 32 帧，S 收 32 帧", "S 发 9 帧，A 收 9 帧",
            "A 发 5 帧，H1 未采", "B 面向 H2 的出口队列峰值 88%"]


def record(folder):
    rows = json.loads((folder / "trace.json").read_text(encoding="utf-8"))
    if rows != json.loads((HERE / "trace.json").read_text(encoding="utf-8")):
        raise ValueError("操作记录改变，请重新核图和判读")
    data = {r["id"]: r for r in rows}
    evidence, findings, images = {}, {}, []
    doc = dict(scope=dict(
        decision="排查训练变慢，能从当前端口一路查下去吗？",
        role="值班网络工程师",
        conditions="两份本地交互原型 · 同一分钟的模拟读数 · 优先级 3 · 仅只读走查",
        acceptance="从 B 的出口开始，核对三段暂停帧后回到原出口；区分已知读数和未采数据。",
        products=PRODUCTS, tasks=[p["task"] for p in POINTS],
        exclude=["真实设备或商用产品实测", "真实用户耗时", "Skill 版本排名", "故障定因"],
        journey=dict(domain="ops", stages=STAGES, cross=[])), evidence=evidence, findings=findings)
    for i, point in enumerate(POINTS, 1):
        paths, refs = {}, []
        metrics = {mid: {} for mid in ("G03", "G04", "G11")}
        for code, product in zip("AB", PRODUCTS):
            key = code + str(i)
            entry = data[key]
            shot = key + "img"
            paths[product] = [key]
            refs.extend([key, shot])
            images.append(f'{shot}={folder / entry["screenshot"]}')
            common = dict(product=product, task=point["task"], source=entry["source"],
                          date="2026-12-27", context="本地原型 · Chrome 1440 × 960")
            direct = entry["action"].startswith("点击详情")
            target = entry["after"]
            caption = READINGS[i - 1]
            observed = "详情区唯一入口是「" + entry["beforeNext"] + "」。"
            observed += "可直接查到目标。" if direct else "本次改从上方拓扑选择目标。"
            evidence[key] = dict(common, kind="实操", location=entry["before"] + " 详情区",
                                 observed=observed, **{k: entry[k] for k in ("before", "action", "feedback", "after")})
            evidence[shot] = dict(common, kind="截图", location=target + " · 操作后",
                                  caption=caption, observed="当前选中 " + target + "。详情中的入口为「" + entry["next"] + "」。")
            measure = "出口队列占用峰值，单位为 %。" if i == 4 else "PFC 暂停帧增量，单位为帧。"
            metrics["G03"][product] = dict(refs=[shot], values=[True]*4, note=caption + "。页首标明同一分钟。" + measure)
            metrics["G04"][product] = dict(refs=[key], events=[entry["action"]], note="本步到达指定详情，无额外点击。")
            metrics["G11"][product] = dict(refs=[key], values=[direct], note=observed)
        findings[f"F{i}"] = dict({k: v for k, v in point.items() if k != "question"},
                                   status="操作实测", refs=refs, walk=dict(question=point["question"], paths=paths),
                                   assessment=dict(domain="ops", version=VERSION, metrics=metrics,
                                       condition="从上一步详情出发，优先使用详情内的入口。核对指定读数、实际点击数和能否直达。"
                                                 "时段按原型标注的同一分钟核对，不代表真实事件时间。"))
    validate(doc)
    return doc, images


def render(doc, images):
    counts = {p: sum(row["assessment"]["metrics"]["G11"][p]["values"][0]
                     for row in doc["findings"].values()) for p in PRODUCTS}
    return build(doc, images,
                 f"两版都点了 4 次。原型 A 有 {counts['原型 A']} 步能从详情直接继续，原型 B 只有 {counts['原型 B']} 步。"
                 "差别在于是否要回到拓扑重新找端口。",
                 "计算运维 · AI 连续走查",
                 "仅评估这条指定路径。分差来自详情入口是否指向下一目标，不代表排查耗时、诊断正确率或真实用户偏好。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="replay.cjs 的输出目录")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--record", type=Path, help="可选：另存供复算的 review JSON")
    args = parser.parse_args()
    doc, images = record(args.folder)
    html = render(doc, images)
    if args.record:
        with args.record.open("x", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
    with args.output.open("x", encoding="utf-8") as f:
        f.write(html)
