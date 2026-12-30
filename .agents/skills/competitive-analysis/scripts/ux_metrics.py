"""泛 ICT 体验指标：按任务选项，按证据复算；不联网，不代替读图。"""
import argparse
import json
from functools import lru_cache
from pathlib import Path

VERSION = "0.1"
FOLDER = Path(__file__).resolve().parents[1] / "assets/metrics"
DOMAINS = ("ops", "wireless", "cloud", "developer", "general")
SOURCES = {"画面": {"截图", "抽帧"}, "文档": {"文档"}, "路径": {"实操", "视频"}}
MIN_ITEMS = 3


def require(ok, message):
    if not ok:
        raise ValueError(message)


def words(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values):
    return isinstance(values, list) and all(words(x) for x in values)


@lru_cache(maxsize=1)
def library():
    from review import unique_keys
    groups, catalog = {}, {}
    for key in DOMAINS:
        domain = json.loads((FOLDER / (key + ".json")).read_text(encoding="utf-8"),
                            object_pairs_hook=unique_keys)
        groups[key] = domain
        for spec in domain["metrics"]:
            mid = spec["id"]
            require(mid not in catalog and all(words(spec.get(k)) for k in
                    ("id", "name", "need", "when", "check", "trap", "action"))
                    and spec["layer"] in ("信息", "交互", "视觉")
                    and spec["evidence"] in SOURCES, f"指标定义错误：{mid}")
            if "items" in spec:
                items = spec["items"]
                require(strings(items) and items and len(set(items)) == len(items), mid + " 检查点错误")
            else:
                require(spec["evidence"] == "路径" and 0 <= spec["best"] < spec["worst"]
                        and words(spec["unit"]), mid + " 计数规则错误")
            catalog[mid] = spec
    dimensions = json.loads((FOLDER / "dimensions.json").read_text(encoding="utf-8"),
                            object_pairs_hook=unique_keys)
    for dimension in dimensions:
        for mid in dimension["ids"]:
            require(mid in catalog and "dimension" not in catalog[mid], "体验诉求映射错误：" + mid)
            catalog[mid].update(dimension=dimension["name"], question=dimension["question"])
    require(all("dimension" in m for m in catalog.values()), "存在无体验诉求的指标")
    for key, domain in groups.items():
        local = {s["id"] for s in domain["metrics"]}
        available = local | {s["id"] for s in groups["general"]["metrics"]}
        used = set()
        for step in domain["steps"]:
            ids = step["metrics"]
            require(0 < len(set(ids)) == len(ids) <= 5 and set(ids) <= available,
                    f'{key} 的 {step["name"]} 存在无效指标')
            used.update(ids)
        require(key == "general" or local <= used, key + " 有领域指标未映射到任务")
    return groups, catalog


def rule(spec):
    if "items" in spec:
        return f'满足项数 ÷ {len(spec["items"])} × 100'
    return (f'{spec["best"]} {spec["unit"]}得 100 分，'
            f'{spec["worst"]} {spec["unit"]}及以上得 0 分，中间线性递减')


def observe(spec, record, product, doc, finding):
    label = spec["id"] + " · " + product
    require(isinstance(record, dict), label + " 缺少观察记录")
    refs = record.get("refs")
    require(strings(refs) and refs and len(set(refs)) == len(refs)
            and set(refs) <= set(finding["refs"]), label + " 引用必须属于本判断")
    sources = [doc["evidence"][r] for r in refs]
    require(all(s["product"] == product and s["task"] == finding["task"] for s in sources),
            label + " 不得混合对象或任务")
    if "unknown" in record:
        require(set(record) == {"refs", "unknown"} and words(record["unknown"]),
                label + " 未知需说明原因，不得混入分值")
        return dict(record, score=None)
    kind = spec["evidence"]
    require(all(s["kind"] in SOURCES[kind] for s in sources), label + " 需要" + kind + "证据")
    require(words(record.get("note")), label + " 缺少可复核的观察依据")
    if kind == "路径":
        require(len(refs) == 1 and all(sources[0][k].strip() not in
                {"未知", "不明", "未核实", "未记录", "不详", "无记录", "受阻", "?"}
                for k in ("before", "action", "feedback", "after")),
                label + " 需要一段完整的操作记录")
    if "items" in spec:
        data = record.get("values")
        require(set(record) == {"refs", "note", "values"} and isinstance(data, list)
                and len(data) == len(spec["items"]) and all(type(x) is bool for x in data),
                label + " 每个检查点必须为布尔值；有一项不明则整项记未知")
        score = 100 * sum(data) / len(data)
        raw = f"{sum(data)}/{len(data)}"
    else:
        events = record.get("events")
        low, high = spec["best"], spec["worst"]
        require(set(record) == {"refs", "note", "events"} and strings(events)
                and len(events) >= low, label + " 请按顺序列出实际动作")
        raw = str(len(events)) + " " + spec["unit"]
        score = max(0.0, 100 * (high - len(events)) / (high - low))
    return dict(record, score=score, raw=raw)


def criteria(doc, finding):
    """新旅程使用任务自带的口径，历史记录仍使用原版指标库。"""
    plan = finding["assessment"]
    if "rubric" in doc["scope"]:
        from rubric import TASK_VERSION, VERSION as method, specs
        rubric = doc["scope"]["rubric"]
        require(isinstance(plan, dict) and plan.keys() == {"version", "step", "condition", "metrics"}
                and plan["version"] in (method, TASK_VERSION) and plan["version"] == rubric["version"]
                and words(plan["step"]) and words(plan["condition"]),
                "评分版本须与计划一致，并指定步骤、共同条件及逐维度结果")
        step = rubric["steps"].get(plan["step"])
        require(step and step["task"] == finding["task"], "判断与计划不一致")
        definitions = specs(step, rubric["version"])
        require(isinstance(plan["metrics"], dict) and plan["metrics"]
                and plan["metrics"].keys() == definitions.keys(), "不得增删已定维度，缺证据请记未知")
        return definitions
    groups, catalog = library()
    require(isinstance(plan, dict) and set(plan) == {"version", "domain", "condition", "metrics"}
            and plan.get("version") == VERSION and plan.get("domain") in DOMAINS
            and words(plan.get("condition")), "需指定正确的指标版本、领域和共同取证条件")
    rows = plan["metrics"]
    valid = {s["id"] for key in ("general", plan["domain"]) for s in groups[key]["metrics"]}
    require(isinstance(rows, dict) and 1 <= len(rows) <= 5 and rows.keys() <= valid,
            "请在该领域或通用库选择 1–5 项指标")
    return {mid: catalog[mid] for mid in rows}


def assess(doc, finding):
    """检查一条判断。只对全部适用项均有共同证据的任务作等权汇总。"""
    from rubric import TASK_VERSION
    specs = criteria(doc, finding)
    rows = finding["assessment"]["metrics"]
    products = doc["scope"]["products"]
    results, excluded, common = {}, {}, 0
    for mid, row in rows.items():
        require(isinstance(row, dict), mid + " 记录无效")
        if set(row) == {"exclude"}:
            require("rubric" not in doc["scope"], mid + " 计划内维度不能事后剔除，需重审计划")
            require(words(row["exclude"]), mid + " 不适用需说明共同原因")
            excluded[mid] = row["exclude"]
            continue
        require(set(row) == set(products), mid + " 必须逐一列出所有对象")
        result = {p: observe(specs[mid], row[p], p, doc, finding) for p in products}
        results[mid] = result
        if all(v["score"] is not None for v in result.values()):
            common += 1
    totals = None
    minimum = 1 if finding["assessment"]["version"] == TASK_VERSION else MIN_ITEMS
    if common == len(results) and common >= minimum:
        totals = {p: sum(r[p]["score"] for r in results.values()) / common for p in products}
    return dict(common=common, applicable=len(results), results=results, excluded=excluded, totals=totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--domain", choices=DOMAINS, help="列出该领域的旅程或推荐项")
    select.add_argument("--record", help="复算 review JSON 中的所有 assessment")
    parser.add_argument("--rehearsal", help="演练记录对应的独立业务答复 JSON")
    parser.add_argument("--step", type=int, help="从 1 开始；developer 仅查上手引导内的 5 步，完整主线用 journey.py")
    args = parser.parse_args()
    try:
        require(not args.rehearsal or args.record, "演练复核需要 --record")
        groups, catalog = library()
        if args.record:
            from review import read_for_metrics
            require(args.step is None, "按步骤查询需指定 --domain")
            doc = read_for_metrics(args.record, args.rehearsal)
            output = {k: assess(doc, v) for k, v in doc["findings"].items() if "assessment" in v}
            require(output, "记录中没有 assessment")
        else:
            group = groups[args.domain]
            output = {k: v for k, v in group.items() if k != "metrics"}
            if args.step is not None:
                require(1 <= args.step <= len(group["steps"]), "旅程序号无效")
                step = group["steps"][args.step - 1]
                output["steps"] = [step]
                output["metrics"] = [catalog[mid] for mid in step["metrics"]]
            elif args.domain == "general":
                output = group
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
