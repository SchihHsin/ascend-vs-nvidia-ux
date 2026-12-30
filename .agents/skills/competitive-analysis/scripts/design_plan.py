"""Proposed interactions are separate from observed product steps and their scores."""
from html import escape

from ux_metrics import require, words


def validate_plan(plan, label):
    def check(item, fields, path):
        require(isinstance(item, dict), f"{path} 需要一个对象")
        for field in fields:
            require(words(item.get(field)), f"{path}.{field} 需要非空文本")

    def check_fields(item, path):
        fields = item.get("fields", {})
        require(isinstance(fields, dict) and all(words(k) and words(v) for k, v in fields.items()),
                f"{path}.fields 需用非空的字段名和文字值描述示例")

    check(plan, ("strategy", "priority", "reason", "guardrail"), label)
    steps = plan.get("steps")
    require(isinstance(steps, list) and len(steps) >= 2,
            f"{label}.steps 至少需要两个步骤，每步写明状态、操作和反馈")
    for index, step in enumerate(steps):
        path = f"{label}.steps[{index}]"
        check(step, ("state", "action", "feedback"), path)
        check(step, step.keys() & {"button", "result"}, path)
        check_fields(step, path)
    if "demo" in plan:
        demo = plan["demo"]
        check(demo, ("title",), f"{label}.demo")
        if "image" in demo:
            check(demo, ("image",), f"{label}.demo")
        check_fields(demo, f"{label}.demo")


def check_demos(doc):
    """Opt-in check for new, validated reviews; legacy step previews are not demos."""
    def visible(text):
        return " ".join(text.split())

    groups = {}
    for key, row in doc["findings"].items():
        plan = row.get("design", {}).get("plan", {})
        if "demo" not in plan:
            continue
        defaults = plan["demo"].get("fields", {})
        cases = set()
        for step in plan["steps"]:
            # Match proposal.js: each branch starts from the same initial fields.
            fields = {**defaults, **step.get("fields", {})}
            values = tuple(sorted((visible(k), visible(v)) for k, v in fields.items()))
            result = visible(step.get("result", step["feedback"]))
            outcome = (result, visible(step["feedback"]), values)
            cases.add((visible(step.get("button", step["action"])), outcome))
        require(len({outcome for _, outcome in cases}) > 1,
                f"{key} 的 Demo 所有操作都给出相同结果、反馈和字段，请展示不同操作后的实际变化，或移除示意。")
        groups.setdefault(frozenset(cases), []).append(key)
    for keys in groups.values():
        require(len(keys) == 1,
                f"{'、'.join(keys)} 的 Demo 交互重复，请只保留一个主方案，或展示各自不同的操作与反馈。")


def plan_lines(row):
    """Plain-text review preview. Never imply the task has been executed."""
    plan = row.get("design", {}).get("plan")
    if plan:
        yield "设计示意 · 待验证", plan["strategy"]
        yield "优先级与理由", f'{plan["priority"]}：{plan["reason"]}'
        for index, step in enumerate(plan["steps"], 1):
            yield f"拟议步骤 {index}", " → ".join(step[k] for k in ("state", "action", "feedback"))
        yield "同时检查", plan["guardrail"]


def render_flow(steps):
    """Static flow used by the paginated presentation."""
    items = "".join(
        f'<li><span class="plan-state">{escape(step["state"])}</span>'
        f'<strong>{escape(step["action"])}</strong>'
        f'<span class="plan-feedback">{escape(step["feedback"])}</span></li>'
        for step in steps
    )
    return f'<ol class="plan-flow" aria-label="设计示意：每步依次为状态、用户操作和界面反馈">{items}</ol>'


def render_demo(plan, image_html=""):
    """Only the report renderer supplies authorized markup, never the plan itself."""
    def fields(item):
        values = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>"
                         for k, v in item.get("fields", {}).items())
        return f"<dl>{values}</dl>" if values else ""

    demo = plan.get("demo", {})
    first = plan["steps"][0]
    title = escape(demo.get("title", first["state"]))
    mode = "交互模拟" if demo else "步骤预演"
    media = f'<div class="demo-media">{image_html}</div>' if image_html else ""
    start = escape(first.get("button", first["action"]))
    cases = []
    for step in plan["steps"]:
        action = escape(step["action"])
        button = escape(step.get("button", step["action"]))
        result = f'<b class="demo-result">{escape(step["result"])}</b>' if "result" in step else ""
        cases.append(f"""<li>
          <div>
            <b class="demo-state">{escape(step["state"])}</b>
            {f'<span class="demo-instruction">{action}</span>' if button != action else ""}
            <button type="button" class="demo-action">{button}</button>
          </div>
          {fields(step)}
          <div class="demo-expected">{result}<span>{escape(step["feedback"])}</span></div>
        </li>""")
    return f"""<div class="proposal-demo" role="group" aria-label="{title} · {mode}">
        <div class="demo-preview">
          <div class="demo-toolbar"><span>{mode}</span><button type="button" class="demo-reset">重置</button></div>
          <h4{"" if demo else " data-step-state"}>{title}</h4>
          {media}
          <div class="demo-current">{fields(demo)}</div>
          <div class="demo-status">
            <span class="demo-progress">可试 {len(cases)} 项操作</span>
            <output class="demo-response" aria-live="polite" aria-atomic="true">先试试「{start}」</output>
          </div>
        </div>
        <ol class="demo-cases">{"".join(cases)}</ol>
      </div>"""
