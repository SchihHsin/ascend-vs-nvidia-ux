"""Render a finding's validated observations next to the evidence."""
from html import escape as esc

from rubric import TASK_VERSION
from ux_metrics import assess, criteria, MIN_ITEMS, rule


def value_view(spec, product, obs):
    refs = " · ".join(esc(r) for r in obs["refs"])
    if obs["score"] is None:
        score, detail = "未知", esc(obs["unknown"])
    else:
        score = f'{obs["score"]:g}' if obs["score"].is_integer() else f'{obs["score"]:.1f}'
        score = f'{obs["raw"]} · {score} 分'
        if "values" in obs:
            trace = "　".join(("✓ " if yes else "✗ ") + esc(point)
                              for point, yes in zip(spec["items"], obs["values"]))
        else:
            trace = " → ".join(map(esc, obs["events"])) or "全程在同一工具"
        detail = esc(obs["note"]) + f'<br><small>{trace}</small>'
    return (f'<div class="reading"><b>{esc(product)}</b> <small>{refs}</small>'
            f'<strong>{score}</strong><p>{detail}</p></div>')


def readings(doc, finding, key, result, product, compact=False):
    """Visible summary; a deep link is only needed for the arithmetic and raw proof."""
    catalog = criteria(doc, finding)
    cells = []
    total = result["totals"]
    if total:
        cells.append(f'<span class="composite">本步综合 <b>{total[product]:.1f} 分</b></span>')
    for mid, group in result["results"].items():
        obs = group[product]
        label = esc(catalog[mid]["name"])
        if obs["score"] is None:
            value = "未知"
        elif compact:
            value = obs["raw"]
        else:
            value = f'{obs["score"]:.1f}'.removesuffix(".0") + " 分"
        cells.append(f'<span>{label} <b>{value}</b></span>')
    if not cells:
        return '<small>无适用项</small>'
    return (f'<a class="step-readings" href="#score-{key}" '
            f'title="查看{esc(product)}的评分依据">{"".join(cells)}</a>')


def score_panel(doc, finding, key=None, result=None):
    catalog = criteria(doc, finding)
    version = finding["assessment"]["version"]
    result = result or assess(doc, finding)
    common, applicable = result["common"], result["applicable"]
    count = f"{common}/{applicable}" if applicable else "无适用项"
    totals = result["totals"]
    summary = (f"适用指标不少于 {MIN_ITEMS} 项且均可比较时才计算均分。本次不汇总。"
               if totals is None else "本任务等权均分：" + "　".join(
                   f"{esc(p)} {n:.1f}" for p, n in totals.items()))
    heading = "任务指标"
    if "rubric" in doc["scope"]:
        heading = "关键体验指标（KEI）· 维度评分"
        if totals is not None:
            summary = "触点分（维度等权）：" + "　".join(
                f"{esc(p)} {n:.1f}" for p, n in totals.items()) + "。"
        elif version == TASK_VERSION:
            summary = "有计划内维度缺少共同证据，不计算触点分。"
        else:
            summary = f"至少 {MIN_ITEMS} 个维度且全部可比才计算触点分。本次不汇总。"
    lines = []
    for mid, row in result["results"].items():
        spec = catalog[mid]
        cells = "".join(value_view(spec, p, obs) for p, obs in row.items())
        title = f'{mid}　{esc(spec["name"])}'
        detail = spec["evidence"]
        if "layer" in spec:
            detail = f'{spec["layer"]} · {spec["dimension"]} · {detail}'
        else:
            title = f'{esc(spec["dimension"])}　{esc(spec["name"])}'
            if "items" in spec and any(x["score"] is None for x in row.values()):
                detail += "<br>检查点：" + "；".join(map(esc, spec["items"]))
        lines.append(f"""<div class="metric">
          <div><b>{title}</b><br><small>{detail}<br>{rule(spec)}</small></div>
          <div class="answers">{cells}</div></div>""")
    for mid, note in result["excluded"].items():
        lines.append(f'<p>{mid}　{esc(catalog[mid]["name"])} · 不适用：{esc(note)}</p>')
    anchor = f' id="score-{key}"' if key else ""
    return f"""<div class="assessment"{anchor}>
      <div class="legend"><b>{heading} · v{version} 试行</b><b>共同可测 {count}</b></div>
      <p>{esc(finding["assessment"]["condition"])}</p>
      {''.join(lines)}<small>{summary} 分数只反映指定证据对当前任务的支持，不代表用户满意度。</small>
    </div>"""
