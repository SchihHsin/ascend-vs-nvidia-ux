"""生成角色走查计划；校验逐触点证据并计算旅程剖面。"""
import argparse
import json
import math
import sys
from pathlib import Path

from rubric import TASK_VERSION
from ux_metrics import DOMAINS, assess, library, require, strings, words

ACTION_TYPES = {"查阅": "read", "选择": "pick", "改道": "turn", "回退": "back", "受阻": "stop"}


def plan(domain):
    """按具体任务缩放；这里只推荐问题与证据，不推断结果。"""
    groups, catalog = library()
    group = groups[domain]
    stages = [dict(name=s["name"], touchpoints=[s]) for s in group["steps"]]
    goal = group["goal"]
    if domain == "developer":
        goal = "从开发入口到写出、跑通第一个自定义算子，再找到后续支持。"
        stages = []
        for name, question, ids in [
            ("落地·找入口·选型", "我该从哪里进入算子开发？", ["G01", "G04", "G02"]),
            ("上手引导", None, []),
            ("配环境·拿 Toolkit", "我能为本机找到匹配版本并装好吗？", ["G01", "G04", "G06"]),
            ("动手写·查文档", "写核函数时，我能查到参数和用法吗？", ["G01", "G02", "G05"]),
            ("编译跑通", "我写的算子是否构建成功并通过结果校验？", ["D06", "G04", "G06"]),
            ("调试·求助", "失败时，我能找到报错位置和求助入口吗？", ["D07", "G08", "G01"]),
            ("进阶·跟生态", "从当前项目能找到可复用的进阶样例吗？", ["G01", "G04", "G05"]),
        ]:
            points = [dict(name=name, question=question, metrics=ids)] if question else group["steps"]
            stages.append(dict(name=name, touchpoints=points))
    ids = dict.fromkeys(i for s in stages for t in s["touchpoints"] for i in t["metrics"])
    return dict(domain=domain, role=group["role"], goal=goal, stages=stages,
                evidence={i: catalog[i]["name"] + " · " + catalog[i]["evidence"] for i in ids})


def walk_point(doc, key, domain, previous):
    row = doc["findings"][key]
    walk = row.get("walk")
    products = doc["scope"]["products"]
    require(isinstance(walk, dict) and words(walk.get("question"))
            and isinstance(walk.get("paths"), dict) and set(walk["paths"]) == set(products),
            key + " 需逐产品给出用户问题和路径")
    evidence = doc["evidence"]
    modes = {}
    for product, path in walk["paths"].items():
        label = key + " · " + product
        require(strings(path) and path and len(path) == len(set(path))
                and set(path) <= set(row["refs"])
                and all(evidence[k]["product"] == product for k in path),
                label + " 需按顺序引用该产品在本触点的证据")
        kinds = {evidence[k]["kind"] for k in path}
        live = kinds in ({"实操"}, {"视频"})
        require(live or not kinds.intersection({"实操", "视频"}), label + " 不得拼接实操、视频与资料")
        mode = next(iter(kinds)) if live else ("受阻" if kinds <= {"受阻", "未找到"} else "资料还原")
        modes[product] = "合成演示" if doc.get("synthetic") else mode
        if live:
            for ref in path:
                item = evidence[ref]
                if product in previous:
                    prev = previous[product]
                    require(prev is not None and prev["kind"] == mode
                            and prev["after"].strip() == item["before"].strip(),
                            label + " 起点与上一步不连续，请拆分独立走查")
                    if mode == "视频":
                        require(prev["source"] == item["source"]
                                and prev["seconds"][-1] <= item["seconds"][0],
                                label + " 录像来源或时间顺序不一致")
                previous[product] = item
        else:
            previous[product] = None
        require(row["status"] != "操作实测" or mode == "实操", label + " 资料不能标为实测")
    metrics = {"common": 0, "applicable": 0, "totals": None}
    if "assessment" in row:
        if "rubric" not in doc["scope"]:
            require(row["assessment"]["domain"] == domain, key + " 指标与旅程领域不一致")
        result = assess(doc, row)
        for readings in result["results"].values():
            for product, reading in readings.items():
                if reading["score"] is not None:
                    for ref in reading["refs"]:
                        if evidence[ref]["kind"] in ("视频", "实操"):
                            require(ref in walk["paths"][product], key + " 路径指标必须来自本次走查")
        metrics = {k: result[k] for k in metrics}
    comparable = {}
    if metrics["common"] and metrics["totals"] is None:
        for mid, readings in result["results"].items():
            if all(v["score"] is not None for v in readings.values()):
                comparable[mid] = {p: obs["score"] for p, obs in readings.items()}
    return dict(metrics, modes=modes, comparable=comparable)


def flow_paths(stage):
    """A list describes the common path; a product map keeps divergent paths separate."""
    flow = stage.get("flow")
    return flow if isinstance(flow, dict) else {None: flow}


def check_actions(doc, stage):
    """Stage notes and display actions never enter the scoring data."""
    paths = flow_paths(stage)
    label = stage["name"] + " 的 flow"
    require(paths.keys() == {None} or paths.keys() == set(doc["scope"]["products"]),
            label + " 需给出共用路径或按全部产品分别列出行为")
    refs = {ref for key in stage["touchpoints"] for ref in doc["findings"][key]["refs"]}
    for product, actions in paths.items():
        require(isinstance(actions, list) and actions, label + " 需有用户行为")
        for action in actions:
            if words(action):
                continue  # Legacy text has no inferred interaction type or screenshot.
            require(isinstance(action, dict) and action.keys() <= {"text", "kind", "focus", "frames"}
                    and words(action.get("text")) and words(action.get("kind"))
                    and action["kind"] in ACTION_TYPES, label + " 需要动作文字及有效类型")
            if "focus" in action:
                require(words(action["focus"]) and action["focus"] in action["text"],
                        label + " 高亮文字必须是动作原文的一部分")
            frames = action.get("frames", [])
            require(isinstance(frames, list), label + " 的 frames 应为画面列表")
            for frame in frames:
                require(isinstance(frame, dict) and frame.keys() <= {"ref", "note", "box", "crop", "opens", "previousBox"}
                        and words(frame.get("ref")) and frame["ref"] in refs,
                        label + " 的画面需引用本阶段证据")
                item = doc["evidence"][frame["ref"]]
                require(product is None or item["product"] == product, label + " 不可引用其他产品的画面")
                require(item["kind"] in ("截图", "抽帧", "实操", "视频"), label + " 需要真实画面依据")
                if "note" in frame:
                    require(words(frame["note"]), label + " 画面说明不能为空")
                if "opens" in frame:
                    require(type(frame["opens"]) is bool and "box" in frame, label + " 标明入口时需给出位置框")
                if "previousBox" in frame:
                    require("box" in frame and action["kind"] in ("回退", "改道"), label + " 仅在改选时标出原入口")
                for field in ("crop", "box", "previousBox"):
                    if field in frame:
                        rect = frame[field]
                        require(isinstance(rect, list) and len(rect) == 4
                                and all(type(x) in (int, float) and 0 <= x < math.inf for x in rect)
                                and min(rect[2:]) > 0, label + " 坐标需为 [左,上,宽,高]")
                        if field != "crop" and "crop" in frame:
                            x, y, w, h = rect
                            l, t, width, height = frame["crop"]
                            require(x >= l and y >= t and x+w <= l+width and y+h <= t+height,
                                    label + " 标注框必须位于展示区域内")


def check_flow_depth(doc):
    """非阻断复核提醒，不能按节点数推断证据完整性或操作次数。"""
    short = []
    for stage in doc["scope"].get("journey", {}).get("stages", []):
        for product, actions in flow_paths(stage).items():
            if len(actions) < 4:
                label = stage["name"] + (f" · {product}" if product else "")
                short.append(f"{label}（{len(actions)} 条）")
    if short:
        print("请对照证据复核较短的用户行为：" + "、".join(short)
              + "。检查是否省略选择、判断、绕路、回退或受阻；确实较短时按原样保留，不补造。", file=sys.stderr)


def profile(doc):
    """要求结论一一归属，顺序来自旅程，不按 JSON 对象的存储顺序。"""
    scope = doc["scope"]
    route = scope.get("journey")
    require(isinstance(route, dict) and ("rubric" in scope or route.get("domain") in DOMAINS)
            and isinstance(route.get("stages"), list) and route["stages"], "缺少旅程计划或阶段")
    stages, points, previous = [], {}, {}
    cross = route.get("cross", [])
    require(strings(cross), "贯穿触点需列出编号")
    for s in route["stages"]:
        require(isinstance(s, dict) and words(s.get("name"))
                and strings(s.get("touchpoints")) and s["touchpoints"], "阶段需有名称和触点")
        for field in ("pain", "opportunity"):
            value = s.get(field)
            require(words(value) or strings(value), f'{s["name"]} 的 {field} 需为文字或分条列表')
        keys = s["touchpoints"]
        for key in keys:
            require(key in doc["findings"] and key not in points, "未知或重复触点：" + key)
            points[key] = walk_point(doc, key, route.get("domain"), previous)
        check_actions(doc, s)
        scored = [points[k]["totals"] for k in keys if points[k]["totals"] is not None]
        totals = None
        if len(scored) == len(keys):
            totals = {p: sum(t[p] for t in scored) / len(keys) for p in scope["products"]}
        stages.append(dict(name=s["name"], touchpoints=keys, scored=len(scored), totals=totals))
    for key in cross:
        require(key in doc["findings"] and key not in points, "未知或重复贯穿触点：" + key)
        points[key] = walk_point(doc, key, route.get("domain"), {})
    require(points.keys() == doc["findings"].keys(), "请让每个判断都归属一个触点")
    if "order" in scope.get("rubric", {}):
        require(scope["rubric"]["order"] == list(points), "实际顺序与已确认计划不一致")
    result = dict(stages=stages, points=points, cross=cross)
    if scope.get("rubric", {}).get("version") == TASK_VERSION:
        result["totals"] = None
        if all(s["totals"] for s in stages):
            result["totals"] = {p: sum(s["totals"][p] for s in stages) / len(stages)
                                for p in scope["products"]}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", choices=[k for k in DOMAINS if k != "general"], help="仅查旧版案例")
    parser.add_argument("--plan", type=Path, help="预检任务计划；与 --record 同用时核对原计划")
    parser.add_argument("--record", help="含 scope.journey 的 review JSON")
    parser.add_argument("--rehearsal", help="演练记录对应的独立业务答复 JSON")
    args = parser.parse_args()
    try:
        from review import read_for_metrics, unique_keys
        require(not args.rehearsal or args.record, "演练复核需要 --record")
        from rubric import DIMENSIONS, preview
        require(not args.domain or not (args.record or args.plan), "查案例和验证任务请分开")
        output = plan(args.domain) if args.domain else DIMENSIONS
        if args.plan:
            approved = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
            output = preview(approved)
        if args.record:
            doc = read_for_metrics(args.record, args.rehearsal)
            if args.plan:
                require(doc["scope"].get("rubric") == approved, "报告口径与原计划不一致")
            output = profile(doc)
            check_flow_depth(doc)
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
