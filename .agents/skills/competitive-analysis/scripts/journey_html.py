"""Render the journey, child paths and heatmap from the same checked observations."""
from html import escape as esc

from journey import profile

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
    n = len(stages)
    series = []
    for i, p in enumerate(products):
        color = COLORS[i % len(COLORS)]
        series.append(f'<span style="color:{color}">{esc(p)}</span>')
    legend = '<div class="jrn-legend">' + "".join(series) + '</div>'
    if not any(s["totals"] for s in stages):
        return '<div class="jrn-empty">没有可汇总的阶段分。下方热力图列出可比的单项分和证据缺口。</div>'
    lines, labels = [], []
    for j, s in enumerate(stages):
        if not s["totals"]:
            labels.append(f'<span class="jrn-unknown" style="left:{(j+.5)*100/n}%">未汇总</span>')
            continue
        for i, p in enumerate(products):
            color = COLORS[i % len(COLORS)]
            v = s["totals"][p]
            x, y = (j + .5)*100/n, 100-v
            if j and stages[j-1]["totals"]:
                last = 100 - stages[j-1]["totals"][p]
                dash = ' stroke-dasharray="6 4"' if i % 2 else ""
                lines.append(f'<line x1="{x-100/n}%" x2="{x}%" y1="{last}%" y2="{y}%" '
                             f'stroke="{color}" stroke-width="2.5"{dash}/>')
            labels.append(f'<i class="jrn-dot" style="top:{y}%;left:{x}%;background:{color};'
                          f'width:{14 if i%2==0 else 8}px" title="{esc(p)} · {num(v)}"></i>')
    return (f'{legend}<div class="jrn-plot"><div class="jrn-scale">'
            '<span>100</span><span>50</span><span>0</span></div>'
            f'<svg width="100%" height="100%" aria-hidden="true">{"".join(lines)}</svg>'
            f'{"".join(labels)}</div>')


def row(label, cells, kind, span=False):
    content = "".join(f'<div class="jrn-{kind}">{cell}</div>' for cell in cells)
    return f'<div class="jrn-grid{" full" if span else ""}"><b class="jrn-rl">{label}</b>{content}</div>'


def stage_map(doc, result):
    products = doc["scope"]["products"]
    stages = doc["scope"]["journey"]["stages"]
    quantified = any("assessment" in v for v in doc["findings"].values())
    heads, links, flows, pains, opportunities = [], [], [], [], []
    for i, (stage, data) in enumerate(zip(stages, result["stages"]), 1):
        keys = stage["touchpoints"]
        score = scores(data["totals"], products) if quantified else ""
        heads.append(f'<div class="jrn-ph" style="--acc:{ACCENTS[(i-1)%len(ACCENTS)]}">'
                     f'<div class="pn">STAGE {i:02}</div><div class="pt">{esc(stage["name"])}</div>'
                     f'<span class="ptm">{score}</span></div>')
        touch = "".join(f'<a class="jrn-touch" href="#finding-{k}">{esc(doc["findings"][k]["task"])} ↗</a>'
                        for k in keys)
        if len(keys) > 1:
            touch += f'<a class="jrn-jump" href="#child-{i}">展开子旅程 · {len(keys)} 步 ↓</a>'
        links.append(touch)
        flows.append('<div class="jrn-flow">' + '<span class="jrn-arr">↓</span>'.join(
            f'<div class="jrn-node">{esc(x)}</div>' for x in stage["flow"]) + '</div>')
        pains.append(esc(stage["pain"]))
        opportunities.append(esc(stage["opportunity"]))
    return (f'<div class="jrn-scroll" tabindex="0" aria-label="按阶段横向浏览"><div class="jrn-wrap" style="--jc:{len(stages)}">'
            + row("阶段", heads, "pw") + row("触点", links, "tc") + row("行为", flows, "fc")
            + (row("任务支持度", [curve(result["stages"], products)], "ec", True) if quantified else "")
            + row("痛点", pains, "pc") + row("机会点", opportunities, "oc") + '</div></div>')


def route_text(doc, ids):
    items = [doc["evidence"][k] for k in ids]
    if all(item["kind"] in ("实操", "视频") for item in items):
        return " → ".join(esc(item["action"]) for item in items)
    return "；".join(f'{esc(item["kind"])}：{esc(item["location"])}' for item in items)


def children(doc, result):
    blocks = []
    products = doc["scope"]["products"]
    for i, stage in enumerate(result["stages"], 1):
        keys = stage["touchpoints"]
        if len(keys) < 2:
            continue
        tiles = []
        for j, key in enumerate(keys, 1):
            f, point = doc["findings"][key], result["points"][key]
            cards = []
            for p in products:
                path = route_text(doc, f["walk"]["paths"][p])
                value = " · " + num(point["totals"][p]) if point["totals"] else ""
                cards.append(f'<div><b>{esc(p)}{value}</b>　{point["modes"][p]}<br>{path}</div>')
            tiles.append(f'<a href="#finding-{key}"><b>{i}.{j}　{esc(f["task"])} ↗</b>'
                         f'<p>{esc(f["walk"]["question"])}</p>{"".join(cards)}</a>')
        blocks.append(f'<details id="child-{i}" class="jrn-child"><summary>子旅程 · {esc(stage["name"])}'
                      f'　{len(keys)} 步</summary><div>{"".join(tiles)}</div></details>')
    if blocks:
        blocks.append("""<script>
function revealJourney(){
  const child=document.getElementById(location.hash.slice(1));
  if(child?.matches('.jrn-child'))child.open=true;
}
addEventListener("hashchange",revealJourney);
document.querySelectorAll(".jrn-jump").forEach(a=>a.onclick=()=>{document.getElementById(a.hash.slice(1)).open=true});
revealJourney();
</script>""")
    return "".join(blocks)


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


def overview(doc, has_images):
    result = profile(doc)
    n = len(result["points"]) - len(result["cross"])
    total = sum(s["scored"] for s in result["stages"])
    plan = doc["scope"].get("rubric")
    intro = ""
    if plan:
        from rubric import DIMENSIONS
        active = {k for step in plan["steps"].values() for k in step["checks"]}
        axes = "、".join(d["name"] for k, d in DIMENSIONS.items() if k in active)
        intro = f'<p class="jrn-info">任务目标：{esc(plan["goal"])}</p>'
        if axes:
            intro += f'<p class="jrn-info">本次评估：{axes}。点击下方触点，查看该步的完成标准、评分和证据。</p>'
    score_count = note = matrix = ""
    if any("assessment" in v for v in doc["findings"].values()):
        score_count = f" · {total} 个有综合分"
        note = '<p class="jrn-info">阶段分取全部所属触点的等权均值。任一触点缺分，阶段留空，曲线不跨缺口连线。贯穿项单列。</p>'
        matrix = heatmap(doc, result, has_images)
    return (f'<section id="journey"><header><h2>用户旅程</h2><small>{len(result["stages"])} 个阶段 · '
            f'{n} 个主线触点{score_count}</small></header>{intro}{stage_map(doc, result)}'
            f'{note}{children(doc, result)}</section>{matrix}'), result["points"]


def path_panel(doc, key, point):
    f = doc["findings"][key]
    rows = []
    for p in doc["scope"]["products"]:
        links = []
        for k in f["walk"]["paths"][p]:
            e = doc["evidence"][k]
            if e["kind"] in ("实操", "视频"):
                body = " → ".join(esc(e[x]) for x in ("before", "action", "after"))
            else:
                body = esc(e["location"])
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
