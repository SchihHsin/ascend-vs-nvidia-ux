"""旅程任务自带的检查项。业务内容由分析者提出，评分规则由程序固定。"""
import re

from ux_metrics import library, require, strings, words

VERSION = "0.2"  # 既有六维样例仍按此版本复算
TASK_VERSION = "0.3"
DIMENSIONS = {
    "discover": {"name": "可发现性", "question": "在当前界面能找到指向目标的入口吗？"},
    "understand": {"name": "认知成本", "question": "不另查资料，能辨认当前对象、读数和适用条件吗？"},
    "effort": {"name": "操作效率", "question": "到达指定状态需要多少次操作或工具切换？"},
    "continuity": {"name": "任务连续性", "question": "继续下一步时，是否保留了任务对象和必要条件？"},
    "feedback": {"name": "反馈明确性", "question": "操作后能核对生效对象和结果吗？"},
    "recovery": {"name": "容错与恢复", "question": "遇到错误后，能定位原因并回到可继续的状态吗？"},
}
COUNTERS = {"actions": "G04", "switches": "G05"}


def specs(step, version=VERSION):
    """把一个触点的检查项转成现有取证和复算引擎使用的格式。"""
    checks = step["checks"]
    require(isinstance(checks, dict), "checks 需按维度列出检查项")
    result = {}
    used = set()
    labels = {v["name"] for v in DIMENSIONS.values()}
    for key, check in checks.items():
        require(words(key) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key)
                and isinstance(check, dict) and words(check.get("name")), "需有有效维度键和具体检查项名称")
        fields = {"name", "evidence", "items"}
        if key in DIMENSIONS:
            dimension = DIMENSIONS[key]["name"]
        else:
            require(version == TASK_VERSION and words(check.get("dimension")),
                    f"{key} 自定义维度需使用 v0.3 并填写 dimension")
            dimension = check["dimension"].strip()
            require(dimension not in labels, f"{dimension} 已有对应维度，请合并检查点")
            labels.add(dimension)
            fields.add("dimension")
        source = check.get("evidence")
        allowed = ("路径",) if key in ("effort", "continuity") else ("画面", "路径", "文档")
        require(source in allowed, dimension + " 需要" + "或".join(allowed) + "证据")
        spec = dict(id=key, name=check["name"], evidence=source, dimension=dimension)
        if key == "effort":
            require(check.keys() == {"name", "evidence", "count"}
                    and check["count"] in tuple(COUNTERS), "操作效率按实际操作或工具切换计数")
            anchor = library()[1][COUNTERS[check["count"]]]
            spec.update({k: anchor[k] for k in ("best", "worst", "unit")})
        else:
            items = check.get("items")
            require(check.keys() == fields and strings(items) and items,
                    dimension + " 需要可逐项判断的检查点")
            normalized = {v.strip() for v in items}
            require(len(normalized) == len(items) and not used.intersection(normalized),
                    "同一触点不可重复计算同一检查点")
            used.update(normalized)
            spec["items"] = items
        result[key] = spec
    return result


def validate_plan(plan):
    """独立检查取证前的计划；不接收评分或预判。"""
    required = {"version", "role", "goal", "steps"}
    require(isinstance(plan, dict) and plan.get("version") in (VERSION, TASK_VERSION),
            "需指定计划版本 0.2 或 0.3")
    dynamic = plan["version"] == TASK_VERSION
    if dynamic:
        model = plan.get("model")
        require(isinstance(model, dict) and model.keys() == {"name", "reason"}
                and words(model["name"]) and words(model["reason"]),
                "v0.3 请说明所选评价模型及其适用于本次设计决策的理由")
        required.add("model")
    require(required <= plan.keys()
            and plan.keys() <= required | {"conditions", "products", "order"}
            and words(plan["role"]) and words(plan["goal"])
            and isinstance(plan["steps"], dict) and plan["steps"], "需要角色、目标和逐步计划")
    if "conditions" in plan:
        require(words(plan["conditions"]), "请明确共同起点与限制")
    for field in ("products", "order"):
        if field in plan:
            keys = plan[field]
            require(strings(keys) and keys and len(set(keys)) == len(keys), field + " 不能重复或留空")
    if "order" in plan:
        require(set(plan["order"]) == plan["steps"].keys(), "顺序须覆盖全部触点（贯穿项放最后）")
    for fid, step in plan["steps"].items():
        keys = {"task", "success", "checks"}
        if dynamic and isinstance(step, dict) and step.get("checks") == {}:
            require(words(step.get("qualitativeReason")), f"{fid} 仅定性需说明具体原因")
            keys.add("qualitativeReason")
        require(isinstance(fid, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", fid)
                and isinstance(step, dict) and step.keys() == keys
                and words(step["task"]) and words(step["success"]), f"{fid} 需要任务、完成标准和检查项")
        specs(step, plan["version"])


def validate_scope(doc):
    scope = doc["scope"]
    plan = scope["rubric"]
    validate_plan(plan)
    require("journey" in scope, "任务计划还需要 scope.journey 和每步实际路径")
    for field in ("role", "conditions", "products"):
        require(field not in plan or plan[field] == scope[field], field + " 与已定计划不一致")
    require(plan["steps"].keys() == doc["findings"].keys(), "实际触点与计划不一致")
    for key, row in doc["findings"].items():
        step = plan["steps"][key]
        require(isinstance(row, dict) and step["task"] == row.get("task"), key + " 任务不匹配")
        if step["checks"]:
            require(isinstance(row.get("assessment"), dict) and row["assessment"].get("step") == key,
                    key + " 必须逐一记录本步检查结果")
        else:
            require("assessment" not in row, key + " 计划仅定性，不得添加分数")


def checkpoint_summary(doc, result):
    """已校验旅程的主线布尔检查项计数，不改变触点和阶段的等权评分。"""
    plan = doc["scope"].get("rubric")
    if not plan or plan["version"] not in (VERSION, TASK_VERSION):
        return None
    passed = dict.fromkeys(doc["scope"]["products"], 0)
    planned = known = 0
    for stage in result["stages"]:  # 贯穿项单列，不参与主线统计
        for key in stage["touchpoints"]:
            for dimension, check in plan["steps"][key]["checks"].items():
                if "items" not in check:  # 排除操作次数和切换次数
                    continue
                size = len(check["items"])
                planned += size
                readings = doc["findings"][key]["assessment"]["metrics"][dimension]
                if any("values" not in readings[p] for p in passed):
                    continue  # 任一方未知，整组检查点都不能进入共同分母
                known += size
                for product in passed:
                    passed[product] += sum(readings[product]["values"])
    return dict(passed=passed, known=known, planned=planned) if planned else None


def preview(plan):
    """只给方案与证据要求，绝不代填实测结果。"""
    from ux_metrics import rule
    validate_plan(plan)
    outline = []
    for fid in plan.get("order", plan["steps"]):
        step = plan["steps"][fid]
        criteria = [{**s, "rule": rule(s)} for s in specs(step, plan["version"]).values()]
        outline.append({"step": fid, **step, "checks": criteria})
    return {**plan, "steps": outline}
