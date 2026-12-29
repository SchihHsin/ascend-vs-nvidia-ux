"""Render the journey, child paths and heatmap from the same checked observations."""
from html import escape as esc

from journey import flow_paths, profile

COLORS = ("#5656C4", "#157A88", "#3a5dad", "#9152a0", "#866013")
ACCENTS = ("#5858c2", "#5169bd", "#417ca2", "#247c8e")


def num(value):
    return "—" if value is None else f"{value:.1f}".removesuffix(".0")


def scores(totals, products):
    if totals is None:
        return "未汇总"
    return "".join(f"<span>{esc(p)} {num(totals[p])}</span>" for p in products)


def curve(stages, products):
    """Only draw adjacent known points. Use a fixed 0–100 scale, never a mood estimate."""
    n = sum(len(s["touchpoints"]) for s in stages)
    series = []
    for i, p in enumerate(products):
        color = COLORS[i % len(COLORS)]
        series.append(f'<span style="color:{color}">{esc(p)}</span>')
    legend = '<div class="jrn-legend">' + "".join(series) + '</div>'
    if not any(s["totals"] for s in stages):
        return '<div class="jrn-empty">没有可汇总的阶段分。下方热力图列出可比的单项分和证据缺口。</div>'
    lines, labels = [], []
    start = last_x = 0
    for j, s in enumerate(stages):
        span = len(s["touchpoints"])
        x = (start + span / 2) * 100 / n
        start += span
        if not s["totals"]:
            labels.append(f'<span class="jrn-unknown" style="left:{x}%">未汇总</span>')
            continue
        for i, p in enumerate(products):
            color = COLORS[i % len(COLORS)]
            v = s["totals"][p]
            y = 100-v
            if j and stages[j-1]["totals"]:
                last = 100 - stages[j-1]["totals"][p]
                dash = ' stroke-dasharray="6 4"' if i % 2 else ""
                lines.append(f'<line x1="{last_x}%" x2="{x}%" y1="{last}%" y2="{y}%" '
                             f'stroke="{color}" stroke-width="2.5"{dash}/>')
            labels.append(f'<i class="jrn-dot" style="top:{y}%;left:{x}%;background:{color};'
                          f'width:{14 if i%2==0 else 8}px" title="{esc(p)} · {num(v)}"></i>')
        last_x = x
    return (f'{legend}<div class="jrn-plot"><div class="jrn-scale">'
            '<span>100</span><span>50</span><span>0</span></div>'
            f'<svg width="100%" height="100%" aria-hidden="true">{"".join(lines)}</svg>'
            f'{"".join(labels)}</div>')


def task_summary(doc, result):
    """Main-line checkpoints, not an average of products or dimensions."""
    from rubric import checkpoint_summary
    counts = checkpoint_summary(doc, result)
    if not counts:
        return ""
    known, planned = counts["known"], counts["planned"]
    if not known:
        return (f'<p class="jrn-info">主线共 {planned} 个检查项，暂无各方都可核实的项目，'
                '不计算满足率。</p>')
    measured = [k for stage in result["stages"] for k in stage["touchpoints"]
                if any(all("values" in item for item in group.values())
                       for group in doc["findings"][k].get("assessment", {}).get("metrics", {}).values())]
    if len(measured) == 1:
        task = esc(doc["findings"][measured[0]]["task"])
        return (f'<p class="jrn-info">仅「{task}」有共同可测的检查项（{known} / {planned} 项）。'
                '只看这一步的结果，不作整程比较。</p>')
    bars = []
    for i, (name, passed) in enumerate(counts["passed"].items()):
        rate = f"{100 * passed / known:.1f}%"
        bars.append(f'<div class="coverage-item" style="--product:{COLORS[i % len(COLORS)]}">'
                    f'<b>{esc(name)}</b><span class="scale"><i style="width:{rate}"></i></span>'
                    f'<strong>{rate}</strong><span>{passed} / {known} 项</span></div>')
    scope = f'各方共同可测 {known} / {planned} 项。' if known != planned else ""
    return (f'<div class="coverage"><div><h3>本次任务的检查项满足率</h3>'
            f'<p>{scope}按各方都能核实的检查项统计，不含操作次数。'
            '不代表用户完成率或产品总分。</p></div>'
            f'<div class="coverage-data">{"".join(bars)}</div></div>')


def screen(doc, key, product, images):
    """Reference the authorized original in its finding, never the crop or a substitute."""
    evidence = doc["evidence"]
    finding = doc["findings"][key]
    selected = [r for r in finding["refs"] if r in images and evidence[r]["product"] == product]
    if not selected:
        return f'<a class="no-shot" href="#finding-{key}">未附图 · 查看依据 ↘</a>'
    ref = selected[0]
    item = evidence[ref]
    label = esc(item.get("caption") or item["location"])
    return (f'<button type="button" class="snap" data-target="finding-{key}" data-shot="{ref}" '
            f'aria-label="{esc(product)} · {label} · 放大原图" aria-haspopup="dialog">'
            f'<img data-copy="image-{images[ref][0]}" alt="{label}"><span>{label}</span></button>')


def stage_map(doc, result, images, assessments):
    """One column per touchpoint. Preserve the approved stage grouping above it."""
    from metric_html import readings
    stages = doc["scope"]["journey"]["stages"]
    products = doc["scope"]["products"]
    keys = [key for stage in stages for key in stage["touchpoints"]]
    findings = doc["findings"]
    modern = "rubric" in doc["scope"]
    rows = []

    def add(label, kind, cells, grouped=False):
        spans = [len(s["touchpoints"]) for s in stages] if grouped else [1] * len(keys)
        body = "".join(f'<div class="jrn-{kind}{" grouped" if span > 1 else ""}" style="grid-column:span {span}">{cell}</div>'
                       for span, cell in zip(spans, cells))
        rows.append(f'<div class="jrn-grid"><b class="jrn-rl">{label}</b>{body}</div>')

    heads = []
    for i, stage in enumerate(stages, 1):
        totals = result["stages"][i-1]["totals"]
        value = f'<span class="ptm">{scores(totals, products)}</span>' if totals and not modern else ""
        child = (f'<a class="jrn-jump" href="#child-{i}">查看 {len(stage["touchpoints"])} 步 ↓</a>'
                 if len(stage["touchpoints"]) > 1 else "")
        heads.append(f'<div class="jrn-ph" style="--acc:{ACCENTS[(i-1)%len(ACCENTS)]}">'
                     f'<span class="pt">{esc(stage["name"])}</span>{value}{child}</div>')
    add("阶段", "pw", heads, True)
    add("用户步骤", "tc", [
        f'<a class="jrn-touch" href="#finding-{key}"><small>{i:02}</small>{esc(findings[key]["task"])} ↘</a>'
        for i, key in enumerate(keys, 1)])
    if images:
        for i, p in enumerate(products):
            add(f'<span style="color:{COLORS[i % len(COLORS)]}">{esc(p)}</span>', "screen",
                [screen(doc, key, p, images) for key in keys])
    paths = [flow_paths(stage) for stage in stages]
    # Keep one shared row for existing records. If any stage branches, line up
    # each product across all stages, including the shared portions of its path.
    separate = any(None not in group for group in paths)
    for i, p in enumerate(products if separate else [None]):
        label = "用户行为"
        if p is not None:
            label += f'<br><span style="color:{COLORS[i % len(COLORS)]}">{esc(p)}</span>'
        add(label, "fc", [
            '<div class="jrn-flow">' + '<span class="jrn-arr">↓</span>'.join(
                f'<div class="jrn-node">{esc(x)}</div>' for x in group[p if p in group else None]) + '</div>'
            for group in paths], True)
    if modern and any(k in assessments for k in keys):
        for i, p in enumerate(products):
            add(f'KEI<br><span style="color:{COLORS[i % len(COLORS)]}">{esc(p)}</span>', "checks",
                [readings(doc, findings[k], k, assessments[k], p, compact=True)
                 if k in assessments else "仅定性" for k in keys])
    if not modern and any(s["totals"] for s in result["stages"]):
        # The legacy plot has one point per stage, even when their touchpoint counts differ.
        rows.append('<div class="jrn-grid"><b class="jrn-rl">任务支持度</b><div class="jrn-ec">'
                    + curve(result["stages"], products) + '</div></div>')
    add("痛点", "pc", [esc(s["pain"]) for s in stages], True)
    add("机会点", "oc", [esc(s["opportunity"]) for s in stages], True)
    return (f'<div class="jrn-scroll" tabindex="0" aria-label="按步骤横向浏览">'
            f'<div class="jrn-wrap" style="--jc:{len(keys)}">{"".join(rows)}</div></div>')


def heatmap(doc, result, has_images):
    from ux_metrics import criteria
    products = doc["scope"]["products"]
    columns = "".join(f'<th>{esc(p)}</th>' for p in products)
    rows = []
    groups = [(s["name"], s["touchpoints"]) for s in result["stages"]]
    if result["cross"]:
        groups.append(("贯穿 · 单列", result["cross"]))
    for name, keys in groups:
        for j, key in enumerate(keys):
            f = doc["findings"][key]
            point = result["points"][key]
            catalog = criteria(doc, f) if point["comparable"] else {}
            cells = []
            for p in products:
                v = (point["totals"] or {}).get(p)
                shade = "na" if v is None else "low" if v < 66 else "mid" if v < 80 else "high"
                extra = "".join(f'<small>单项 · {esc(catalog[mid]["name"])} {num(pair[p])}</small>'
                                for mid, pair in point["comparable"].items())
                value = f"{num(v)}{extra}"
                if "assessment" in f:
                    value = f'<a href="#score-{key}" aria-label="查看{esc(p)}评分依据">{value}</a>'
                cells.append(f'<td class="{shade}">{value}</td>')
            count = f'{point["common"]}/{point["applicable"]}' if point["applicable"] else "不计分"
            group = "" if j else f'<th rowspan="{len(keys)}">{esc(name)}</th>'
            path = " · ".join(dict.fromkeys(point["modes"].values()))
            rows.append(f'<tr>{group}<td><a href="#finding-{key}">{esc(f["task"])} ↗</a></td>'
                        f'<td>{path}</td><td>{count}</td>{"".join(cells)}</tr>')
    contents = "原图和打分依据" if has_images else "记录和打分依据"
    return f"""<section id="heatmap"><h2>触点热力图</h2>
        <p class="jrn-info">点击触点查看{contents}。共同可测为双方均有证据的指标数 / 适用指标数。横线表示未汇总，不是零分。</p>
        <div class="jrn-scroll" tabindex="0"><table><thead><tr><th>阶段</th><th>触点</th>
        <th>路径依据</th><th>共同可测</th>{columns}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
        <small>色阶仅用于定位：低于 66、66 至不足 80、80 至 100。分数反映任务支持程度，不代表满意度或用时。</small></section>"""


def overview(doc, images, assessments):
    result = profile(doc)
    n = len(result["points"]) - len(result["cross"])
    plan = doc["scope"].get("rubric")
    goal = f'<p class="jrn-info">{esc(plan["goal"])}</p>' if plan else ""
    note = matrix = summary = ""
    if assessments:
        if plan:
            summary = f'<div id="heatmap">{task_summary(doc, result)}</div>'
            note = ('KEI 试评：每项显示满足数 / 检查数，操作数单列。'
                    '点击数值查看评分依据。未知不计零分。')
        else:
            matrix = heatmap(doc, result, bool(images))
        if not plan and any(s["totals"] for s in result["stages"]):
            note += " 阶段分取全部所属触点的等权均值。"
    if result["cross"]:
        links = "　".join(f'<a href="#finding-{k}">{esc(doc["findings"][k]["task"])} ↘</a>'
                         for k in result["cross"])
        note += f' 贯穿项单列：{links}'
    return (f'<section id="journey"><header><h2>用户旅程</h2><small>{len(result["stages"])} 个阶段 · '
            f'{n} 个主线触点</small></header>{goal}{summary}{stage_map(doc, result, images, assessments)}'
            f'<p class="jrn-info">{note}</p></section>{matrix}'), result["points"]


def path_panel(doc, key, point):
    f = doc["findings"][key]
    rows = []
    for p in doc["scope"]["products"]:
        links = []
        path = f["walk"]["paths"][p]
        for k in path:
            e = doc["evidence"][k]
            if e["kind"] in ("实操", "视频"):
                body = " → ".join(esc(e[x]) for x in ("before", "action", "after"))
            else:
                body = "；".join(esc(doc["evidence"][r]["kind"] + "：" +
                                     doc["evidence"][r]["location"]) for r in path)
                links.append(f'<div>{point["modes"][p]} · {body}</div>')
                break
            kind = "合成演示" if doc.get("synthetic") else e["kind"]
            links.append(f'<div><small>{k} · {esc(kind)}</small>　{body}</div>')
        score = f' · {num(point["totals"][p])} 分' if point["totals"] else ''
        rows.append(f'<div><b>{esc(p)}{score}</b>{"".join(links)}</div>')
    plan = doc["scope"].get("rubric")
    target = ""
    if plan:
        success = plan["steps"][key]["success"]
        target = f'<p class="jrn-info">完成标准：{esc(success)}</p>'
    return (f'<strong>{esc(f["walk"]["question"])}</strong>{target}'
            f'<div class="jrn-path">{"".join(rows)}</div>')
