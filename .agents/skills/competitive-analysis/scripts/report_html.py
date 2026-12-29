"""Render a self-contained task report from validated review records (no network)."""
import base64
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit
from analysis_record import brief_lines, interpretations, design_details
from design_plan import render_flow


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
    """Show one or more details of the same source. Keep one original per file."""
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
    for box in regions or [None]:
        if number in embedded:
            src = f'data-copy="image-{number}"'
        else:
            src = f'id="image-{number}" src="{image_url(path)}"'
            embedded.add(number)
        region = f' data-region="{",".join(map(str, box))}"' if box else ""
        target = ""
        if mark and "x" in mark:
            x, y = mark["x"], mark["y"]
            if not box or (box[0] <= x < box[0]+box[2] and box[1] <= y < box[1]+box[3]):
                target = f' data-point="{x},{y}" data-color="{mark.get("color", "#2f6fed")}"'
        views.append(f'<span class="view"{region}{target}><img {src} alt="{label}"></span>')
    mode = "原图" if not regions else ("局部" if len(regions) == 1 else f"{len(regions)} 处局部")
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


def source_label(value):
    url = urlsplit(value)
    if url.scheme in ("http", "https") and url.hostname and not url.username:
        return f'<a href="{escape(value)}" rel="noreferrer" target="_blank">{escape(url.hostname)} ↗</a>'
    if url.scheme == "file" or value.startswith(("/", "~")) or "\\" in value:
        value = value.replace("\\", "/").rsplit("/", 1)[-1]
    return escape(value)


def observation(key, item, images, embedded, walking=False):
    loc = escape(item["location"])
    visual = ""
    if key in images:
        visual = picture(key, item, images[key], embedded)
    elif item["kind"] in ("截图", "抽帧") or "regions" in item or "image_gap" in item or "annotation" in item:
        reason = escape(item.get("image_gap", "本报告未附原图，请按下方出处核对。"))
        visual = f'<p class="gap-note">未附图 · {reason}</p>'
    note = ""
    if walking and item["kind"] in ("视频", "实操"):
        note = f'<p class="sequence">{escape(item["feedback"])}</p>'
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
      {visual}<p>{escape(item['observed'])}</p>{note}
      <div class="meta"><span>{loc}</span><br>{source_label(item['source'])} · {detail}</div>
    </article>"""


def comparison(row, evidence, images, embedded, products=()):
    primary, documents = [], []
    path_ids = {k for ids in row.get("walk", {}).get("paths", {}).values() for k in ids}
    columns = {p: [] for p in products} if "walk" in row else {}
    for key in row["refs"]:
        item = evidence[key]
        card = observation(key, item, images, embedded, key in path_ids)
        if item["kind"] == "文档" and key not in images and "image_gap" not in item:
            documents.append(card)
        elif columns:
            columns[item["product"]].append((key not in images, card))
        else:
            primary.append(card)
    for group in columns.values():
        if group:
            cards = "".join(card for _, card in sorted(group, key=lambda v: v[0]))
            primary.append(f'<div class="jrn-column">{cards}</div>')
    body = f'<div class="facts">{"".join(primary)}</div>' if primary else ""
    if "image_gap" in row:
        body += f'<p class="gap-note"><b>画面限制</b>　{escape(row["image_gap"])}</p>'
    if documents:
        # If documents are the only evidence, don't hide the actual comparison.
        opened = "" if primary else " open"
        body += (f'<details class="docs"{opened}><summary>文档依据 · {len(documents)} 条</summary>'
                 f'{"".join(documents)}</details>')
    return body


def brief_panel(scope):
    if "brief" not in scope:
        return ""
    body = "".join(f"<p>{escape(line)}</p>" for line in brief_lines(scope))
    return f'<section class="brief"><h2>对标依据与边界</h2>{body}</section>'


def analysis_panel(row):
    content = "".join(f"<p><b>{escape(label)}</b>　{escape(value)}</p>"
                      for label, value in interpretations(row))
    return f'<div class="interpretation">{content}</div>' if content else ""


def proposed_plan(key, plan):
    return f"""<div class="design-plan" id="plan-{key}">
            <div class="plan-heading">
              <span>设计示意 · 待验证</span>
              <h3>{escape(plan["strategy"])}</h3>
            </div>
            <p>建议优先级：<b>{escape(plan["priority"])}</b>。{escape(plan["reason"])}</p>
            {render_flow(plan["steps"])}
          </div>"""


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
    nav, parts, highlights = [], [], []
    styles = ""
    order = doc["findings"]
    if "journey" in scope:
        from journey_html import overview, path_panel
        intro, points = overview(doc, bool(index))
        order = points
        parts.append(intro)
        nav.append('<a href="#journey">用户旅程</a>')
        if any("assessment" in row for row in doc["findings"].values()):
            nav.append('<a href="#heatmap">触点热力图</a>')
        styles = template.with_name("journey.css").read_text(encoding="utf-8")
    for n, key in enumerate(order, 1):
        row = doc["findings"][key]
        text = {k: escape(v) for k, v in row.items() if isinstance(v, str)}
        nav.append(f'<a href="#finding-{key}">{text["task"]}</a>')
        highlights.append(f'<a href="#finding-{key}"><span>{text["task"]} · {text["status"]}</span>'
                          f'<strong>{text["claim"]}</strong></a>')
        extra = [f'<p class="alt">{label}：{escape(value)}</p>' for label, value in design_details(row)]
        plan = row.get("design", {}).get("plan")
        if plan:
            extra.append(f'<p class="alt">同时检查：{escape(plan["guardrail"])}</p>')
        refs = path_panel(doc, key, points[key]) if "journey" in scope else ""
        refs += comparison(row, evidence, index, embedded, scope["products"])
        if "assessment" in row:
            from metric_html import score_panel
            refs += score_panel(doc, row, key)
        parts.append(f"""
        <section id="finding-{key}">
          <header><span class="number">{n:02}</span><h2>{text['task']}</h2>
            <small>{key} · {text['status']}</small></header>
          <p class="claim">{text['claim']}</p>
          {analysis_panel(row)}
          {refs}
          {proposed_plan(key, plan) if plan else ""}
          <div class="decision">
            <div><h3>对用户的影响</h3><p>{text['impact']}</p></div>
            <div><h3>设计建议</h3>{''.join(extra[:1])}<p><strong>{text['advice']}</strong></p>
              <p>适用条件：{text['condition']}</p>{''.join(extra[1:3])}
              <p class="alt">备选：{text['fallback']}</p></div>
            <div><h3>如何验证</h3><p>{text['verify']}</p>{''.join(extra[3:])}</div>
          </div>
        </section>""")
    excluded = "、".join(scope["exclude"])
    return Template(template.read_text(encoding="utf-8")).substitute(
        metric_styles=(template.with_name("metrics.css").read_text(encoding="utf-8")
                       if any("assessment" in row for row in doc["findings"].values()) else "") + styles,
        title=escape(scope["decision"]), names=escape(" × ".join(scope["products"])),
        role=escape(scope["role"]), conditions=escape(scope["conditions"]),
        edition=escape(edition), summary=escape(summary), notes=escape(notes), nav="".join(nav),
        findings="".join(parts), brief=brief_panel(scope), highlights="".join(highlights),
        excluded=escape("不含：" + excluded if excluded else ""),
        acceptance=escape(scope["acceptance"]))
