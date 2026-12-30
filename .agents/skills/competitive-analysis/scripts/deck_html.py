"""Bind a verified public Report PPT template to an existing analysis. No network."""
import hashlib
import re
from html import escape as esc
from pathlib import Path

from analysis_record import brief_lines, interpretations, design_details, has_fields
from design_plan import plan_lines, render_flow
from report_html import image_index, source_label
from deck_visual import finding_visual, panel_image, picture, validate_panel, validate_visual
from ux_metrics import assess, criteria, require, rule

# SchihHsin/report-ppt-skill a36cbff394ce616a306777108a9ec22089a59961
TEMPLATE_HASH = "f764d20b1e1850525372a395d893d329dc426a53dad946328d319c224f62cd91"


def public_template(path):
    text = path.read_text(encoding="utf-8")
    require(hashlib.sha256(text.encode()).hexdigest() == TEMPLATE_HASH,
            "模板与指定公开版不一致，请按 visualize.md 取得原始 deck-template.html")
    # Remove demo slides, optional demo loader, unused sample data and online fonts.
    head = text.split('<div id="deck">', 1)[0]
    head = re.sub(r'<link [^>]+>', '', head).replace('url("cover-bg.png")', 'none')
    tail = text.split('</template>', 1)[1]
    tail = tail[:tail.index("// The optional story sample")] + tail[tail.index("const slides="):]
    start = tail.index("const sequenceViews=new WeakMap();") + len("const sequenceViews=new WeakMap();")
    tail = tail[:start] + "\n" + tail[tail.index("/* ===== 纵向 scroll-snap"):]
    return head, tail


def slide(part, title, content, footer="", fid="", index=False):
    attrs = ' data-no-tabs' if index else ''
    extra = " contents-slide" if index else ""
    return f"""<section class="slide s-gray ca{extra}" data-part="{esc(part)}" data-finding="{fid}"{attrs}>
      <div class="head"><div class="head-l"><h2 class="brand"><span class="ttl">{esc(title)}</span></h2></div></div>
      <div class="body-area ca-main">{content}</div>
      <div class="ca-foot">{esc(footer)}</div>
    </section>"""


def pairs(items):
    return "".join(f'<p><b>{esc(k)}</b>{esc(v)}</p>' for k, v in items)


def evidence_view(ref, item, image, originals, synthetic):
    kind = "合成演示" if synthetic else item["kind"]
    location = item["location"]
    if "origin" in item:
        location += " · 同源标识：" + item["origin"]
    if "seconds" in item:
        location += " · 起点 / 动作 / 终点（秒）：" + " / ".join(map(str, item["seconds"]))
    pic = ""
    if image:
        pic = picture(ref, item, image, originals, annotated=True)
        mark = item.get("annotation")
        if mark:
            pic += f'<small>{esc(mark["mode"])} · {esc(mark["label"])}</small>'
    elif item["kind"] in ("截图", "抽帧") or "image_gap" in item:
        pic = '<p>未附图 · ' + esc(item.get("image_gap", "仅可按出处复核")) + '</p>'
    details = ""
    if item["kind"] in ("实操", "视频", "抽帧"):
        details = "<p>" + " → ".join(esc(item[k]) for k in ("before","action","feedback","after")) + "</p>"
    return f"""<article class="ca-source" data-ref="{ref}">
      <h3>{esc(item["product"])} <small>{ref} · {esc(kind)}</small></h3>
      {pic}<p>{esc(item["observed"])}</p>{details}
      <small>{source_label(item["source"])} · {esc(location)} · {esc(item["context"])} · {esc(item["date"])}</small>
    </article>"""


def details(label, title, body):
    return (f'<button class="ca-path" type="button" aria-haspopup="dialog">{esc(label)}</button>'
            f'<dialog class="ca-log" aria-label="{esc(title)}"><header><h2>{esc(title)}</h2>'
            f'<form method="dialog"><button>关闭</button></form></header>{body}</dialog>')


def metric_pages(doc, row):
    if "assessment" not in row:
        return
    specs, data = criteria(doc, row), assess(doc, row)
    scores = data["totals"]
    totals = "　".join(f"{esc(p)} {s:.1f}" for p, s in scores.items()) if scores else "不汇总"
    header = (f'<p class="ca-lead">共同可测 {data["common"]}/{data["applicable"]}　·　'
              f'等权均分：{totals}</p><p>{esc(row["assessment"]["condition"])}</p>')
    blocks = []
    for mid, results in data["results"].items():
        spec = specs[mid]
        title = esc(spec["dimension"] + " · " + spec["name"])
        cells = []
        for name, result in results.items():
            value = result["score"]
            display = "未知" if value is None else f"{value:.1f} 分"
            raw = result.get("raw", "")
            note = result.get("unknown") or result["note"]
            refs = "、".join(result["refs"])
            cells.append(f'<div>{esc(name)} <strong>{display}</strong> {esc(raw)}<br>'
                         f'{esc(note)} <small>{esc(refs)}</small></div>')
        items = "；".join(spec.get("items", []))
        blocks.append(f'<div class="ca-score"><div><b>{title}</b><br>{esc(items)}'
                      f'<small>{esc(rule(spec))}</small></div>{"".join(cells)}</div>')
    blocks.extend(f'<p>{esc(specs[mid]["name"])} · 不适用：{esc(note)}</p>'
                  for mid, note in data["excluded"].items())
    yield header + '<div class="ca-measures">' + "".join(blocks) + '</div>'


def storyline(story, rows, default_order):
    """The agent curates messages. Only original finding IDs can bring evidence into the deck."""
    if story is None:
        return {key: {} for key in default_order}
    has_fields(story, "audience decision takeaway", "汇报提纲")
    require("main" in story and story.keys() <= {"audience", "decision", "takeaway", "main", "cover", "scores"},
            "提纲需要 audience、decision、takeaway、main")
    require(story.get("scores", "inline") in ("inline", "compare"), "scores 仅支持 inline 或 compare")
    require(isinstance(story["main"], list) and story["main"], "汇报主线不能为空")
    chosen, titles = {}, set()
    for item in story["main"]:
        has_fields(item, "id headline relevance", "汇报主线")
        key = item["id"]
        require(item.keys() <= {"id", "headline", "relevance", "visual", "action", "check", "proposal"},
                "汇报判断含未知字段；用 visual 选图，不更改 refs")
        require(item.get("proposal", "show") in ("show", "summary"), "proposal 仅支持 show 或 summary")
        for field in item.keys() & {"action", "check"}:
            has_fields(item, field, key)
        require(key in rows and key not in chosen, "汇报判断编号重复或不存在：" + key)
        title = item["headline"].strip()
        require(title not in titles, "主线标题重复，请合并同一判断或写明不同发现：" + title)
        titles.add(title)
        if "visual" in item:
            validate_visual(item["visual"], rows[key], key)
        chosen[key] = item
    if "cover" in story:
        validate_panel(story["cover"], {r for key in chosen for r in rows[key]["refs"]}, "封面")
    return chosen


def plan_pages(key, row, foot):
    plan = row.get("design", {}).get("plan")
    if not plan:
        return
    steps = plan["steps"]
    for i in range(0, len(steps), 3):
        title = "交互方案" if len(steps) <= 3 else f"交互方案 · {i+1}–{min(i+3, len(steps))}"
        content = (f'<p class="ca-lead">{esc(plan["strategy"])}</p>'
                   + render_flow(steps[i:i+3])
                   + '<div class="ca-list">' + pairs([
                       ("优先级", plan["priority"] + " · " + plan["reason"]),
                       ("同时检查", plan["guardrail"])]) + '</div>')
        yield slide("设计方案", title + " · " + row["task"], content, "设计示意 · 待验证 · " + foot, key)


def appendix_entry(doc, key, index, originals):
    row = doc["findings"][key]
    task = row["task"]
    links = []
    for product in doc["scope"]["products"]:
        refs = [r for r in row["refs"] if doc["evidence"][r]["product"] == product]
        if refs:
            sources = "".join(evidence_view(r, doc["evidence"][r], index.get(r), originals,
                                            doc.get("synthetic")) for r in refs)
            links.append(details(f"{product} · {len(refs)}", task + " / " + product, sources))
    if "assessment" in row:
        links.append(details("评分明细", task + " / 计分依据", "".join(metric_pages(doc, row))))
    analysis = [("原始判断", row["claim"]), ("可能影响", row["impact"]),
                *interpretations(row, doc["scope"]), ("建议", row["advice"]),
                ("适用条件", row["condition"]), ("备选", row["fallback"]),
                *design_details(row), *plan_lines(row), ("验证方式", row["verify"])]
    links.append(details("分析与建议", task, '<div class="ca-list">' + pairs(analysis) + '</div>'))
    return (f'<div class="ca-file" data-finding="{key}"><div><b>{esc(task)}</b>'
            f'<p>{esc(row["claim"])}</p></div><div class="ca-tools">{"".join(links)}</div></div>')


def batches(items, count):
    for i in range(0, len(items), count):
        suffix = f" · {i+1}–{min(i+count, len(items))}" if len(items) > count else ""
        yield suffix, items[i:i+count]


def score_line(doc, keys, journey):
    """Always state the denominator. A single selected step is not a journey."""
    cross = set(journey["cross"]) if journey else set()
    main = [k for k in keys if k not in cross]
    if not any("assessment" in doc["findings"][k] for k in main):
        return ""
    scored = sum("assessment" in doc["findings"][k] and
                 assess(doc, doc["findings"][k])["totals"] is not None for k in main)
    totals = journey.get("totals") if journey and set(main) == set(doc["findings"]) - cross else None
    result = "不计算整程总分"
    if totals:
        result = "整程总分：" + "　".join(f"{p} {v:.1f}" for p, v in totals.items())
        if len(totals) > 1 and len({f"{v:.1f}" for v in totals.values()}) == 1:
            result += "（同分，不据此排序）"
    elif scored < len(main):
        result += "（部分步骤未达到计分条件）"
    return f'<p class="ca-reading">任务支持度 · 所选主线 {scored}/{len(main)} 步可计分。{esc(result)}</p>'


def step_line(doc, row):
    result = assess(doc, row)
    label = "KEI 试评" if "rubric" in doc["scope"] else "任务指标"
    if result["totals"]:
        detail = "　".join(f"{p} {v:.1f} 分" for p, v in result["totals"].items())
    else:
        detail = "本步不计分"
        if result["common"] < result["applicable"]:
            detail += "，证据不足的指标不按零分计算"
    return (f'<p class="ca-reading">{label} · 本步 {result["common"]}/{result["applicable"]} 项可比'
            f'　{esc(detail)}</p>')


def build_deck(doc, images, summary, edition, notes, template, focus, story=None):
    from deck_scores import score_slides
    from deck_proposal import proposal

    head, tail = public_template(template)
    scope, rows = doc["scope"], doc["findings"]
    journey = None
    if "journey" in scope:
        from journey import profile
        journey = profile(doc)
    order = list(journey["points"] if journey else rows)
    focus = focus or []
    require(not (story is not None and (focus or summary)), "汇报提纲不能与另行选例或摘要混用")
    require(len(set(focus)) == len(focus) and set(focus) <= rows.keys(), "汇报判断编号重复或不存在")
    selected = storyline(story, rows, focus or order)
    index = image_index(doc["evidence"], images)
    require(index.keys() <= {r for row in rows.values() for r in row["refs"]}, "存在未引用的附图")
    originals = {}
    boundary = " · ".join(filter(None, [
        "合成演示 · 非产品实测" if doc.get("synthetic") else "", edition]))
    intro = [("分析对象", " × ".join(scope["products"])), ("角色", scope["role"]),
             ("判断标准", scope["acceptance"])]
    if scope["exclude"]:
        intro.append(("不含", "、".join(scope["exclude"])))
    if notes:
        intro.append(("证据与限制", notes))
    first = rows[next(iter(selected))]
    prompt = story["decision"] if story else scope["decision"]
    takeaway = story["takeaway"] if story else summary or first["claim"]
    audience = story["audience"] if story else scope["role"]
    cover = ""
    if story and "cover" in story:
        cover = panel_image(story["cover"], doc["evidence"], index, originals)
    compare_scores = story and story.get("scores") == "compare"
    scores = "" if compare_scores else score_line(doc, selected, journey)
    intro_body = (f'<div class="ca-intro"><div><p class="ca-audience">{esc(audience)}</p>'
                  f'<p class="ca-lead">{esc(takeaway)}</p>'
                  f'<p class="ca-objects">{esc(" × ".join(scope["products"]))}</p>'
                  f'<p>{esc(notes)}</p>{scores}</div>{cover}</div>')
    slides = [slide("决策摘要", prompt, intro_body,
                    " · ".join(filter(None, [boundary, scope["conditions"]])))]
    findings, proposals, actions, archive = [], [], [], []
    for key, message in selected.items():
        row = rows[key]
        foot = " · ".join(filter(None, [row["status"], boundary]))
        limits = []
        if row.get("image_gap"):
            limits.append("画面限制：" + row["image_gap"])
        if "crosscheck" in row and row["crosscheck"]["state"] in ("冲突", "不足", "单源"):
            limits.append(row["crosscheck"]["note"])
        content = finding_visual(doc, row, message, index, originals)
        relevance = message.get("relevance", row["impact"])
        content += f'<p class="ca-take">{esc(relevance)}</p>'
        if not compare_scores and "assessment" in row:
            content += step_line(doc, row)
        findings.append(slide("关键发现", message.get("headline", row["task"]),
                              content, " · ".join([*limits, foot]), key))
        plan = row.get("design", {}).get("plan", {}) if message.get("proposal") != "summary" else {}
        if "demo" in plan and len(plan["steps"]) <= 6:
            preview = ""
            if "image" in plan["demo"]:
                ref = plan["demo"]["image"]
                require(ref in index, f"{key} 的方案图 {ref} 缺少 --image 授权")
                item = doc["evidence"][ref]
                regions = item.get("regions", [])
                preview = picture(ref, item, index[ref], originals, regions[0] if len(regions) == 1 else None)
            proposals.append(proposal(key, row, boundary, preview))
        elif plan:
            proposals.extend(plan_pages(key, row, foot))
        action = message.get("action", row["advice"])
        check = message.get("check", row["verify"])
        actions.append(f'<li data-finding="{key}"><h3>{esc(row["task"])}</h3>'
                       f'<strong>{esc(action)}</strong><p>{esc(check)}</p></li>')
        archive.append(appendix_entry(doc, key, index, originals))
    if compare_scores:
        findings.extend(score_slides(doc, selected, journey, slide, boundary))
    for suffix, group in batches(actions, 3):
        body = ('<div class="ca-decisions"><div><span>用户任务</span><span>建议</span>'
                '<span>怎样验证</span></div><ul>' + "".join(group) + '</ul></div>')
        proposals.append(slide("设计方案", "改动取舍与验证方式" + suffix, body,
                               " · ".join(filter(None, ["待验证", boundary]))))
    info = f'<p class="ca-claim">{esc(scope["decision"])}</p><div class="ca-list">{pairs(intro)}</div>'
    if "brief" in scope:
        info += '<div class="ca-list">' + "".join(f'<p>{esc(line)}</p>' for line in brief_lines(scope)) + '</div>'
    scope_link = details("研究范围与判断标准", "研究范围与判断标准", info)
    appendix = []
    for suffix, group in batches(archive, 4):
        body = ('<div class="ca-index"><div class="ca-file-lead">按任务查阅原图、操作和出处'
                + scope_link + '</div>' + "".join(group) + '</div>')
        appendix.append(slide("备查依据", "证据索引" + suffix, body, boundary))
    links = [("决策摘要", "Decision", "这次要决定什么", "建议与适用范围", 0),
             ("关键发现", "Findings", "判断依据是什么", "关键任务与证据对照", 2),
             ("设计方案", "Design", "具体怎么改", "建议、限制与验证方式", 2 + len(findings)),
             ("备查依据", "Evidence", "如何复核", "研究范围与分析明细", 2 + len(findings) + len(proposals))]
    toc = "".join(f'<button class="directory-card" data-page="{i}"><span class="directory-no">0{n}</span>'
                  f'<span class="directory-name">{label}</span><span class="directory-en">{en}</span>'
                  f'<span class="directory-items"><span>{copy}</span></span>'
                  f'<span class="directory-note">{note}</span></button>'
                  for n, (label, en, copy, note, i) in enumerate(links, 1))
    slides.append(slide("决策摘要", "目录", f'<div class="contents-directory contents-4">{toc}</div>', index=True))
    assets = Path(__file__).resolve().parents[1] / "assets"
    extra = "".join((assets / f"deck-{part}.html").read_text(encoding="utf-8")
                    for part in ("bridge", "scores", "proposal"))
    head = head.replace("汇报 PPT 模板", esc(prompt))
    return (head + '<div id="deck">' + "".join(slides + findings + proposals + appendix) +
            '</div><div hidden>' + "".join(originals.values()) + '</div>' + extra + tail)
