"""A proposed interface, separate from the observations and scoring slides."""
from html import escape

from design_plan import render_demo


def proposal(key, row, foot, preview=""):
    """Only the deck's authorized image renderer may supply preview markup."""
    plan = row["design"]["plan"]
    demo = render_demo(plan, preview if plan["demo"].get("image") else "")
    return f"""<section class="slide s-glow ca ca-proposal" data-part="设计方案" data-finding="{escape(key)}">
      <div class="glow"></div><div class="glow-white"></div>
      <div class="chrome"><span>设计方案 · {escape(key)}　{escape(row["task"])}</span>
        <span>交互示意 · 待验证，非产品现状</span></div>
      <div class="inner stack">
        <div class="stack-head">
          <h1 class="h-title">{escape(plan["strategy"])}</h1>
          <p class="body"><b>验证边界　</b>{escape(plan["guardrail"])}</p>
        </div>
        <div class="shot">{demo}</div>
        <div class="ca-foot">{escape(foot)}</div>
      </div>
    </section>"""
