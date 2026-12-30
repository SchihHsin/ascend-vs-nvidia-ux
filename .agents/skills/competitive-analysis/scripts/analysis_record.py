"""Business alignment and traceability checks, shared by both delivery modes."""
from contextvars import ContextVar
from ux_metrics import require, words, strings
from rubric import DIMENSIONS
from design_plan import validate_plan

LEVELS = ("战略层", "范围层", "结构层", "框架层", "表现层")
TARGETS = ("直接竞品", "替代方案", "业务流程", "设计做法", "行业规范", "自身现状")
DIRECT_EVIDENCE = {"实操", "视频", "截图", "文档", "抽帧"}
REHEARSAL = ContextVar("rehearsal", default=None)


def has_fields(data, keys, label):
    require(isinstance(data, dict) and all(words(data.get(k)) for k in keys.split()),
            f"{label} 需要非空文本：{keys}")


def validate_product(name, identity, *, draft=False):
    """A supplied entry identifies the product, not approval of the research."""
    statuses = ("用户指定", "用户确认", "待确认") if draft else ("用户指定", "用户确认")
    receipts = REHEARSAL.get()
    if receipts is not None and not draft:
        require(name in receipts and receipts[name] == identity, f"{name} 与演练答复不一致")
        statuses = ("演练确认",)
    require(isinstance(identity, dict) and identity.get("status") in statuses,
            f"{name} 尚未核实我方产品。请让用户确认入口和改版对象，模拟确认无效。")
    keys = "entry positioning audience capabilities start outcome change outOfScope decision limits"
    if not draft:
        require(words(identity.get("confirmation")),
                f"{name} 缺少用户对产品预研究的确认。先用 --product 展示产品页，核对后再选对标对象。")
        keys += " basis confirmation"
    has_fields(identity, keys, name + " 的产品预研究")
    require(identity["start"].strip() != identity["entry"].strip()
            and identity["change"].strip() != identity["outOfScope"].strip(),
            f"{name} 请区分资料地址与实际起点、改动与不改的部分")
    placeholders = ("未知", "待定", "待确认", "未确认", "待核实", "模拟确认", "无", "-")
    for field in keys.split():
        require(identity[field].strip() not in placeholders,
                f"{name} 的 identity.{field} 尚未明确，请先核对产品预研究")
    for field in ("journey", "sources"):
        values = identity.get(field)
        require(strings(values) and values and len(set(values)) == len(values)
                and all(v == v.strip() and v not in placeholders for v in values),
                f"{name} 的 identity.{field} 需要非空、无重复的文字列表")


def validate_identity(name, target, decision):
    if target["type"] != "自身现状":
        require("identity" not in target, f"{name} 不是自身现状，不能绑定我方产品身份")
        return
    identity = target.get("identity")
    validate_product(name, identity)
    require(identity["decision"] == decision, f"{name} 的业务问题与产品预研究不一致，请重新确认")


def own_entries(scope):
    """Extract confirmed sources from a validated brief; legacy records may lack one."""
    targets = scope.get("brief", {}).get("targets", {})
    return {name: target["identity"]["entry"] for name, target in targets.items()
            if target["type"] == "自身现状"}


def brief_lines(scope):
    """Check the proposed scope before collection; never infer user approval."""
    brief = scope.get("brief")
    has_fields(brief, "background signal basis", "scope.brief")
    targets = brief.get("targets")
    require(isinstance(targets, dict) and targets.keys() == set(scope["products"]),
            "预研究对标对象须与已选名单一致；排除项留在跟踪表")
    if REHEARSAL.get() is not None:
        require(set(REHEARSAL.get()) == {k for k, v in targets.items()
                if isinstance(v, dict) and v.get("type") == "自身现状"}, "演练答复与自身产品名单不一致")
    lines = [f'业务背景：{brief["background"]}', f'初步线索：{brief["signal"]}（{brief["basis"]}）']
    for name in scope["products"]:
        t = targets[name]
        has_fields(t, "type match limit", name)
        require(t["type"] in TARGETS, f"{name} 请选择对标类型：{'、'.join(TARGETS)}")
        validate_identity(name, t, scope["decision"])
        lines.append(f'{name}（{t["type"]}）：{t["match"]}；边界：{t["limit"]}')
    return lines


def validate_analysis(key, row, evidence, scope):
    """Legacy records can opt into each extension separately."""
    full = "brief" in scope
    if full or "crosscheck" in row:
        check = row.get("crosscheck")
        has_fields(check, "state note", key + ".crosscheck")
        state = check["state"]
        require(state in ("交叉印证", "互补", "单源", "冲突", "不足"), key + " 核对状态不明确")
        if state in ("冲突", "不足"):
            require(row["status"] in ("假设", "证据不足"), key + " 未解决的冲突或缺口不能作确定判断")
        if state == "交叉印证":
            # A screenshot of a walk and the walk itself are one origin.
            origins = {name: set() for name in scope["products"]}
            for ref in row["refs"]:
                e = evidence[ref]
                group = origins[e["product"]]
                if e["kind"] in DIRECT_EVIDENCE:
                    has_fields(e, "origin", ref)
                    group.add(e["origin"].strip())
            require(all(len(group) >= 2 for group in origins.values()),
                    key + " 交叉印证需每个对象至少两个独立来源，其他情况请注明单源或互补")
    if full or "layers" in row:
        layers = row.get("layers")
        require(isinstance(layers, dict) and layers and layers.keys() <= set(LEVELS),
                key + " 请选择有依据的分析层次：" + "、".join(LEVELS))
        for name, layer in layers.items():
            has_fields(layer, "why", key + name)
            refs = layer.get("refs")
            require(strings(refs) and refs and len(set(refs)) == len(refs)
                    and set(refs) <= set(row["refs"]), key + name + " 只能引用本判断的证据")
            if "metrics" in layer:
                mids = layer["metrics"]
                require(strings(mids) and mids and len(set(mids)) == len(mids)
                        and set(mids) <= row.get("assessment", {}).get("metrics", {}).keys(),
                        key + name + " 引用了本步未评价的指标")
                for mid in mids:
                    readings = row["assessment"]["metrics"][mid]
                    require("exclude" not in readings and all(
                        "unknown" not in reading and set(reading["refs"]) <= set(refs)
                        for reading in readings.values()), key + name + " 请引用该指标各方依据，未知项不可解释分差")
    if full or "design" in row:
        has_fields(row.get("design"), "where borrow limit baseline signal", key + ".design")
        if "plan" in row["design"]:
            validate_plan(row["design"]["plan"], key + ".design.plan")
            image = row["design"]["plan"].get("demo", {}).get("image")
            if image is not None:
                require(image in row["refs"] and evidence[image]["kind"] in ("截图", "抽帧"),
                        key + " 的示例图必须来自本项引用的截图或抽帧")


def interpretations(row, scope):
    """Readable labels; values are plain text, never trusted HTML."""
    if "crosscheck" in row:
        check = row["crosscheck"]
        yield "来源核对 · " + check["state"], check["note"]
    step = row.get("assessment", {}).get("step")
    checks = scope.get("rubric", {}).get("steps", {}).get(step, {}).get("checks", {})
    for name, layer in row.get("layers", {}).items():
        labels = [checks.get(m, {}).get("dimension") or DIMENSIONS.get(m, {}).get("name", m)
                  for m in layer.get("metrics", [])]
        title = " · ".join([name, *labels])
        yield title, layer["why"] + "（" + "、".join(layer["refs"]) + "）"


def design_details(row):
    if "design" in row:
        detail = row["design"]
        yield "改动位置", detail["where"]
        yield "可借鉴", detail["borrow"]
        yield "不可照搬", detail["limit"]
        yield "对照基准", detail["baseline"]
        yield "观察信号", detail["signal"]
