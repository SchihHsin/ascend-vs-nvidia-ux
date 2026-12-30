"""Render a self-contained task report from validated review records (no network)."""
import base64
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit
from analysis_record import brief_lines, interpretations, design_details, has_fields, validate_product
from design_plan import render_demo
from metric_html import readings, score_panel
from ux_metrics import assess


def image_url(path):
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR":
        mime = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "webp"
    else:
        raise ValueError(f"{path.name} 需要真实 PNG、JPEG 或 WebP 原图")
    return f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")


def image_index(evidence, arguments):
    """Only embed images explicitly provided by the analyst, never paths in research data."""
    by_ref, numbers = {}, {}
    for pair in arguments:
        key, _, filename = pair.partition("=")
        if key not in evidence or key in by_ref or not filename:
            raise ValueError(f"请为有效证据编号指定一次 --image ID=路径：{key}")
        path = Path(filename).resolve(strict=True)
        if not path.is_file():
            raise ValueError("只可附加本地图片文件")
        by_ref[key] = (numbers.setdefault(path, len(numbers) + 1), path)
    return by_ref


def picture(key, item, image, embedded):
    """Always show the source first. Regions supplement it in the magnifier."""
    number, path = image
    label = escape(f"{item['product']} · {key} · {item['location']}")
    anchor = '' if number in embedded else f' id="source-{number}"'
    regions = item.get("regions", [])
    mark = item.get("annotation")
    note = ""
    if mark:
        note = f'<span class="annotation-note">{escape(mark["mode"])} · {escape(mark["label"])}</span>'
        label += " · " + escape(mark["mode"]) + " · " + escape(mark["label"])
    views = []
    for box in [None, *regions]:
        if number in embedded:
            src = f'data-copy="image-{number}"'
        else:
            src = f'id="image-{number}" src="{image_url(path)}"'
            embedded.add(number)
        region = f' data-region="{",".join(map(str, box))}"' if box else ""
        target = ""
        if mark and "x" in mark and not box:
            x, y = mark["x"], mark["y"]
            target = f' data-point="{x},{y}" data-color="{mark.get("color", "#2f6fed")}"'
        views.append(f'<span class="view"{region}{target}><img {src} alt="{label}"></span>')
    mode = "原图" + (f" + {len(regions)} 处细节" if regions else "")
    caption = escape(item.get("caption", ""))
    return f"""<figure{anchor}>
        <button class="zoom" aria-label="查看原图：{label}" aria-haspopup="dialog">
          {''.join(views)}
          {note}
          <span class="caption"><b>{caption}</b><span>{mode} · 放大
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6M7 10h6M10 7v6"/></svg>
          </span></span>
        </button>
      </figure>"""


def source_label(value, label=None, *, full=False):
    url = urlsplit(value)
    if url.scheme in ("http", "https") and url.hostname and not url.username:
        title = label or (value if full else url.hostname)
        return f'<a href="{escape(value)}" rel="noreferrer" target="_blank">{escape(title)} ↗</a>'
    if url.scheme == "file" or value.startswith(("/", "~")) or "\\" in value:
        value = value.replace("\\", "/").rsplit("/", 1)[-1]
    return escape(f"{label} · {value}" if label else value)


def product_preview(data):
    """Internal review before any comparators exist; never publish approval records."""
    from preflight import check_source

    has_fields(data, "name question", "产品预研究")
    if data.keys() != {"name", "identity", "question"}:
        raise ValueError("产品预研究只包含 name、identity、question，不接受竞品名单或结论")
    product = data["identity"]
    validate_product(data["name"], product, draft=True)
    check_source("identity.entry", product["entry"])
    items = []
    for step in product["journey"]:
        title, _, note = step.partition("：")
        items.append(f"<li><strong>{escape(title)}</strong><span>{escape(note)}</span></li>")
    refs = []
    for source in product["sources"]:
        label, _, link = source.rpartition(" | ")
        check_source("identity.sources 的网址", link)
        refs.append(f"<li>{source_label(link, label)}</li>")
    template = Path(__file__).resolve().parents[1] / "assets/product-review.html"
    return Template(template.read_text(encoding="utf-8")).substitute(
        name=escape(data["name"]), question=escape(data["question"]),
        entry=source_label(product["entry"], full=True),
        journey="".join(items), sources="".join(refs),
        **{key: escape(product[key]) for key in
           ("positioning", "audience", "capabilities", "start", "outcome", "change",
            "outOfScope", "decision", "limits")})


def observation(key, item, images, embedded, walking=False, score=""):
    loc = escape(item["location"])
    visual = ""
    if key in images:
        visual = picture(key, item, images[key], embedded)
    elif item["kind"] in ("截图", "抽帧") or "regions" in item or "image_gap" in item or "annotation" in item:
        reason = escape(item.get("image_gap", "本报告未附原图，请按下方出处核对。"))
        visual = f'<p class="gap-note">未附图 · {reason}</p>'
    note = ""
    seen = escape(item["observed"])
    if walking and item["kind"] in ("视频", "实操"):
        feedback = escape(item["feedback"])
        note = f'<p class="sequence">{escape(item["action"])} → {feedback}</p>'
        if seen == feedback:
            seen = ""
    elif item["kind"] in ("抽帧", "视频", "实操"):
        note = '<p class="sequence">' + " → ".join(
            escape(item[k]) for k in ("before", "action", "feedback", "after")) + '</p>'
    if item["kind"] in ("抽帧", "视频"):
        note += '<small>起点 / 动作 / 终点（秒） ' + " / ".join(map(str, item["seconds"])) + "</small>"
    detail = " · ".join(escape(item[k]) for k in ("date", "context"))
    if "origin" in item:
        detail += " · 同源标识：" + escape(item["origin"])
    return f"""<article data-ref="{key}">
      <div class="legend"><b>{escape(item['product'])}</b><small>{key} · {"合成演示" if item.get("synthetic") else escape(item['kind'])}</small></div>
      {score}{visual}{note}<p>{seen}</p>
      <div class="meta"><span>{loc}</span><br>{source_label(item['source'])} · {detail}</div>
    </article>"""


def comparison(doc, key, evidence, images, embedded, assessment):
    row = doc["findings"][key]
    products = doc["scope"]["products"]
    primary, documents = [], []
    path_ids = {k for ids in row.get("walk", {}).get("paths", {}).values() for k in ids}
    # Interleave equivalent frames in reading order, including on phones. Never
    # pair a later document or a walk log with the other side's extra screenshot.
    groups = {}
    for ref in row["refs"]:
        item = evidence[ref]
        if (item["kind"] == "文档" and ref not in images and "image_gap" not in item
                and "walk" not in row and not assessment):
            documents.append(observation(ref, item, images, embedded))
        else:
            visual = ref in images or item["kind"] in ("截图", "抽帧")
            # Different states must not face each other just because they were
            # uploaded in that order. Preserve the legacy grouping without unit.
            unit = item.get("unit", "")
            if not isinstance(unit, str):
                raise ValueError(f"{ref} 的 unit 需要文字")
            group = (not visual, unit.strip())
            groups.setdefault(group, {p: [] for p in products})[item["product"]].append(ref)
    scored = set()
    for group in sorted(groups, key=lambda g: g[0]):
        columns = groups[group]
        if not any(columns.values()):
            continue
        for i in range(max(map(len, columns.values()))):
            cards = []
            for p, refs in columns.items():
                if i >= len(refs):
                    cards.append('<div class="spacer" aria-hidden="true"></div>')
                    continue
                ref = refs[i]
                score = ""
                if assessment and p not in scored:
                    label = "KEI" if "rubric" in doc["scope"] else "任务指标"
                    score = (f'<div class="score-strip"><b>{label}</b>'
                             f'{readings(doc, row, key, assessment, p)}</div>')
                    scored.add(p)
                cards.append(observation(ref, evidence[ref], images, embedded, ref in path_ids, score))
            primary.append(f'<div class="facts">{"".join(cards)}</div>')
    body = "".join(primary)
    if "image_gap" in row:
        body += f'<p class="gap-note"><b>画面限制</b>　{escape(row["image_gap"])}</p>'
    if documents:
        body += (f'<div class="docs"><h3>文档依据 · {len(documents)} 条</h3>'
                 f'{"".join(documents)}</div>')
    return body


def brief_panel(scope):
    if "brief" not in scope:
        return ""
    body = "".join(f"<p>{escape(line)}</p>" for line in brief_lines(scope))
    return f'<section class="brief"><h2>对标依据与边界</h2>{body}</section>'


def analysis_panel(row, scope):
    content = "".join(f"<p><b>{escape(label)}</b>　{escape(value)}</p>"
                      for label, value in interpretations(row, scope))
    return f'<div class="interpretation">{content}</div>' if content else ""


def proposed_plan(key, plan, decision, evidence, images):
    image_html = ""
    ref = plan.get("demo", {}).get("image")
    if ref and ref in images:
        e = evidence[ref]
        label = escape(e["product"] + " · " + e["location"])
        regions = e.get("regions", [])
        region = f' data-region="{",".join(map(str, regions[0]))}"' if len(regions) == 1 else ""
        image_html = (f'<a href="#finding-{key}"><span class="view"{region}>'
                      f'<img data-copy="image-{images[ref][0]}" alt="{label}"></span>'
                      f'<small>示例素材 · {ref} · {label} ↗</small></a>')
    elif ref:
        image_html = f'<small>未附示例图 · {ref}，请核对原始材料与分享许可。</small>'
    return f"""<article class="design-plan" id="plan-{key}">
            <div class="plan-heading">
              <span>设计示意 · 待验证</span>
              <h3>{escape(plan["strategy"])}</h3>
              <a href="#finding-{key}">回看对照 ↑</a>
            </div>
            <p>建议优先级：<b>{escape(plan["priority"])}</b>。{escape(plan["reason"])}</p>
            {render_demo(plan, image_html)}
            {decision}
          </article>"""


def build(doc, images, summary, edition, notes=""):
    template = Path(__file__).resolve().parents[2] / "competitive-report-skill/assets/task-report.html"
    if not template.is_file():
        raise ValueError("查阅版需要同目录的 competitive-report-skill，请补齐独立视觉 Skill")
    scope = doc["scope"]
    evidence = doc["evidence"]
    if doc.get("synthetic"):
        edition = "合成演示 · 非产品实测　" + edition
        evidence = {k: dict(v, synthetic=True) for k, v in evidence.items()}
    index = image_index(doc["evidence"], images)
    unused = index.keys() - {ref for row in doc["findings"].values() for ref in row["refs"]}
    if unused:
        raise ValueError(f"附图没有对应的分析项，请核对引用：{sorted(unused)}")
    embedded = set()
    nav, parts, highlights, ideas, proof = [], [], [], [], []
    assessments = {k: assess(doc, row) for k, row in doc["findings"].items() if "assessment" in row}
    styles = template.with_name("metrics.css").read_text(encoding="utf-8") if assessments else ""
    interactions = []
    order = doc["findings"]
    children = {}
    if "journey" in scope:
        from journey_html import overview, path_panel, kei_proof
        intro, profile = overview(doc, index, assessments)
        points = profile["points"]
        breakdown = kei_proof(doc, profile)
        if breakdown:
            proof.append(breakdown)
        order = points
        parts.append(intro)
        nav.append('<a href="#journey">用户旅程</a>')
        if assessments and "rubric" not in scope:
            nav.append('<a href="#heatmap">触点热力图</a>')
        styles += template.with_name("journey.css").read_text(encoding="utf-8")
        if ' data-walk="' in intro:
            styles += template.with_name("walk.css").read_text(encoding="utf-8")
            interactions.append(template.with_name("walk.js").read_text(encoding="utf-8"))
        for i, stage in enumerate(scope["journey"]["stages"], 1):
            if len(stage["touchpoints"]) > 1:
                children[stage["touchpoints"][0]] = f' id="child-{i}"'
    for n, key in enumerate(order, 1):
        row = doc["findings"][key]
        text = {k: escape(v) for k, v in row.items() if isinstance(v, str)}
        nav.append(f'<a href="#finding-{key}">{text["task"]}</a>')
        if "journey" not in scope:
            highlights.append(f'<a href="#finding-{key}"><span>{text["task"]} · {text["status"]}</span>'
                              f'<strong>{text["claim"]}</strong></a>')
        extra = [f'<p class="alt">{label}：{escape(value)}</p>' for label, value in design_details(row)]
        plan = row.get("design", {}).get("plan")
        link = ""
        guidance = (f'<p>适用条件：{text["condition"]}</p>'
                    f'<p class="alt">备选：{text["fallback"]}</p>')
        checks = f'<h3>如何验证</h3><p>{text["verify"]}</p>{"".join(extra[3:])}'
        if plan:
            details = (f'<div class="decision"><div><h3>改在哪里</h3>{extra[0]}{extra[1]}</div>'
                     f'<div><h3>适用边界</h3>{guidance}{extra[2]}</div>'
                     f'<div>{checks}<p class="alt">同时检查：{escape(plan["guardrail"])}</p></div></div>')
            ideas.append(proposed_plan(key, plan, details, evidence, index))
            link = "试用方案" if "demo" in plan else "预演步骤"
            decision = (f'<div class="takeaway"><p><b>对用户的影响</b>　{text["impact"]}</p>'
                        f'<p><b>设计建议</b>　{text["advice"]} '
                        f'<a href="#plan-{key}">{link} ↓</a></p></div>')
        else:
            decision = (f'<div class="decision"><div><h3>对用户的影响</h3><p>{text["impact"]}</p></div>'
                        f'<div><h3>设计建议</h3><p><strong>{text["advice"]}</strong></p>'
                        f'{"".join(extra[:3])}{guidance}</div><div>{checks}</div></div>')
        question = ""
        detail = ""
        if "journey" in scope:
            question = f'<p class="question"><b>用户视角</b>　{escape(row["walk"]["question"])}</p>'
            detail = path_panel(doc, key, points[key])
        assessment = assessments.get(key)
        refs = comparison(doc, key, evidence, index, embedded, assessment)
        if assessment:
            detail = score_panel(doc, row, key, assessment) + detail
        if detail:
            proof.append(f'<section class="reference"><header><h3>{n:02}　{text["task"]}</h3>'
                         f'<a href="#finding-{key}">返回本步对照 ↑</a></header>{detail}</section>')
        parts.append(f"""
        <section id="finding-{key}" class="floor">
          <header{children.get(key, "")}><span class="number">{n:02}</span><h2>{text['task']}</h2>
            <small>{key} · {text['status']}</small></header>
          {question}
          <p class="claim"><b>对比发现</b>　{text['claim']}</p>
          {f'<a class="try" href="#plan-{key}">{link} ↓</a>' if plan else ""}
          {refs}
          {analysis_panel(row, scope)}
          {decision}
        </section>""")
    if ideas:
        nav.append('<a href="#ideas">设计建议</a>')
        parts.append(f'<section id="ideas"><h2>设计建议</h2>{"".join(ideas)}</section>')
        styles += template.with_name("proposal.css").read_text(encoding="utf-8")
        interactions.append(template.with_name("proposal.js").read_text(encoding="utf-8"))
    if proof:
        name = "评分依据与走查记录" if assessments else "走查记录"
        parts.append(f'<details class="appendix"><summary>{name}</summary>{"".join(proof)}</details>')
    excluded = "、".join(scope["exclude"])
    return Template(template.read_text(encoding="utf-8")).substitute(
        metric_styles=styles, proposal_js="\n".join(interactions),
        title=escape(scope["decision"]), names=escape(" × ".join(scope["products"])),
        role=escape(scope["role"]), conditions=escape(scope["conditions"]),
        edition=escape(edition), summary=escape(summary), notes=escape(notes), nav="".join(nav),
        findings="".join(parts), brief=brief_panel(scope), highlights="".join(highlights),
        excluded=escape("不含：" + excluded if excluded else ""),
        acceptance=escape(scope["acceptance"]))
