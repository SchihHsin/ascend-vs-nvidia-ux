"""Proposed interactions are separate from observed product steps and their scores."""
from html import escape

from ux_metrics import require, words


def validate_plan(plan, label):
    def check(item, fields, path):
        require(isinstance(item, dict), f"{path} 需要一个对象")
        for field in fields:
            require(words(item.get(field)), f"{path}.{field} 需要非空文本")

    check(plan, ("strategy", "priority", "reason", "guardrail"), label)
    steps = plan.get("steps")
    require(isinstance(steps, list) and len(steps) >= 2,
            f"{label}.steps 至少需要两个步骤，每步写明状态、操作和反馈")
    for index, step in enumerate(steps):
        check(step, ("state", "action", "feedback"), f"{label}.steps[{index}]")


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
    """HTML shared by the two independent report layouts."""
    items = "".join(
        f'<li><span class="plan-state">{escape(step["state"])}</span>'
        f'<strong>{escape(step["action"])}</strong>'
        f'<span class="plan-feedback">{escape(step["feedback"])}</span></li>'
        for step in steps
    )
    return f'<ol class="plan-flow" aria-label="设计示意：每步依次为状态、用户操作和界面反馈">{items}</ol>'
