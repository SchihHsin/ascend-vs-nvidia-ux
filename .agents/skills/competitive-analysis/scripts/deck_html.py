"""Bind a verified public Report PPT template to an existing analysis. No network."""
import hashlib
import re
from html import escape as esc
from pathlib import Path

from analysis_record import brief_lines, interpretations, design_details, has_fields
from design_plan import render_flow
from report_html import image_index, image_url, source_label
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


def evidence_view(ref, item, image, originals, synthetic, operations=""):
    kind = "合成演示" if synthetic else item["kind"]
    location = item["location"]
    if "origin" in item:
        location += " · 同源标识：" + item["origin"]
    if "seconds" in item:
        location += " · 起点 / 动作 / 终点（秒）：" + " / ".join(map(str, item["seconds"]))
    pic = ""
    if image:
        n, path = image
        if n not in originals:
            originals[n] = f'<img id="ca-img-{n}" alt="" src="{image_url(path)}">'
        mark = item.get("annotation", {})
        boxes = item.get("regions", [])
        attrs = f'data-original="{n}"'
        if boxes:
            attrs += ' data-boxes="' + ';'.join(','.join(map(str, b)) for b in boxes) + '"'
        if "x" in mark:
            attrs += f' data-point="{mark["x"]},{mark["y"]}" data-color="{mark.get("color", "#2f6fed")}"'
        caption = (mark["mode"] + " · " + mark["label"]) if mark else item.get("caption", location)
        pic = (f'<button class="ca-pic" type="button" {attrs} aria-label="查看原图：{esc(location)}">'
               f'<span class="ca-region"></span><span>{esc(caption)} · 查看原图</span></button>')
    elif item["kind"] in ("截图", "抽帧") or "image_gap" in item:
        pic = '<p>未附图 · ' + esc(item.get("image_gap", "仅可按出处复核")) + '</p>'
    details = ""
    if item["kind"] in ("实操", "视频", "抽帧"):
        details = "<p>" + " → ".join(esc(item[k]) for k in ("before","action","feedback","after")) + "</p>"
    if operations:
        operations = ('<button class="ca-path" aria-haspopup="dialog">查看本步操作</button>'
                      '<dialog class="ca-log"><form method="dialog"><button>关闭</button></form>'
                      + operations + '</dialog>')
    return f"""<article class="ca-source" data-ref="{ref}">
      {operations}<h3>{esc(item["product"])} <small>{ref} · {esc(kind)}</small></h3>
      {pic}<p>{esc(item["observed"])}</p>{details}
      <small>{source_label(item["source"])} · {esc(location)} · {esc(item["context"])} · {esc(item["date"])}</small>
    </article>"""


def evidence_pages(doc, row, index, originals):
    # Pair visual evidence first. Preserve the object order, even for partial comparisons.
    groups, logs = {}, {}
    for p in doc["scope"]["products"]:
        group = [r for r in row["refs"] if doc["evidence"][r]["product"] == p]
        # Attach the actual walk to the same product and step, not to an inferred click.
        pictures = [r for r in group if r in index]
        path = row.get("walk", {}).get("paths", {}).get(p, [])
        if (pictures and path and not set(path).intersection(index)
                and all(doc["evidence"][r]["kind"] in ("实操", "视频") for r in path)):
            logs[pictures[0]] = "".join(evidence_view(r, doc["evidence"][r], None, originals,
                                                       doc.get("synthetic")) for r in path)
            group = [r for r in group if r not in path]
        if group:
            groups[p] = sorted(group, key=lambda r: r not in index)
    for i in range(max(map(len, groups.values()))):
        refs = [group[i] for group in groups.values() if i < len(group)]
        for j in range(0, len(refs), 2):
            cards = [evidence_view(r, doc["evidence"][r], index.get(r), originals,
                                   doc.get("synthetic"), logs.get(r, ""))
                     for r in refs[j:j+2]]
            yield '<div class="ca-grid">' + "".join(cards) + '</div>'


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
    per_page = 4 if len(blocks) == 4 else 3
    for i in range(0, len(blocks), per_page):
        yield header + '<div class="ca-measures">' + "".join(blocks[i:i+per_page]) + '</div>'


def storyline(story, rows, default_order):
    """The agent curates messages. Only original finding IDs can bring evidence into the deck."""
    if story is None:
        return {key: {} for key in default_order}
    has_fields(story, "audience decision takeaway", "汇报提纲")
    require(story.keys() == {"audience", "decision", "takeaway", "main"},
            "提纲需要 audience、decision、takeaway、main")
    require(isinstance(story["main"], list) and story["main"], "汇报主线不能为空")
    chosen = {}
    for item in story["main"]:
        has_fields(item, "id headline relevance", "汇报主线")
        key = item["id"]
        require(item.keys() == {"id", "headline", "relevance"}, "每项仅填写 id、headline、relevance")
        require(key in rows and key not in chosen, "汇报判断编号重复或不存在：" + key)
        chosen[key] = item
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


def build_deck(doc, images, summary, edition, notes, template, focus, story=None):
    head, tail = public_template(template)
    scope, rows = doc["scope"], doc["findings"]
    if "journey" in scope:
        from journey import profile
        order = list(profile(doc)["points"])
    else:
        order = list(rows)
    focus = focus or []
    require(not (story is not None and (focus or summary)), "汇报提纲不能与另行选例或摘要混用")
    require(len(set(focus)) == len(focus) and set(focus) <= rows.keys(), "汇报判断编号重复或不存在")
    selected = storyline(story, rows, focus or order)
    index = image_index(doc["evidence"], images)
    require(index.keys() <= {r for row in rows.values() for r in row["refs"]}, "存在未引用的附图")
    originals = {}
    boundary = " · ".join(filter(None, [
        "合成演示 · 非产品实测" if doc.get("synthetic") else "", edition, scope["conditions"]]))
    intro = [("分析对象", " × ".join(scope["products"])), ("角色", scope["role"]),
             ("判断标准", scope["acceptance"])]
    if scope["exclude"]:
        intro.append(("不含", "、".join(scope["exclude"])))
    if notes:
        intro.append(("证据与限制", notes))
    first = rows[next(iter(selected))]
    prompt = story["decision"] if story else scope["decision"]
    takeaway = story["takeaway"] if story else summary or first["claim"]
    intro_line = [("汇报对象", story["audience"])] if story else []
    intro_line.extend([("对照对象", " × ".join(scope["products"])),
                       ("证据范围", "、".join(dict.fromkeys(rows[k]["status"] for k in selected)))])
    if notes:
        intro_line.append(("限制", notes))
    slides = [slide("决策摘要", prompt, f'<p class="ca-lead">{esc(takeaway)}</p>'
                    + '<div class="ca-list">' + pairs(intro_line) + '</div>', boundary)]
    appendix = [slide("备查依据", "研究范围与判断标准",
                      f'<p class="ca-lead">{esc(scope["decision"])}</p>'
                      + '<div class="ca-list">' + pairs(intro) + '</div>', boundary)]
    if "brief" in scope:
        lines = brief_lines(scope)
        for i in range(0, len(lines), 5):
            appendix.append(slide("备查依据", "为何选择这些对标对象", '<div class="ca-list">' +
                                "".join(f'<p>{esc(x)}</p>' for x in lines[i:i+5]) + '</div>', boundary))
    findings, proposals = [], []
    for key, message in selected.items():
        row = rows[key]
        foot = f'{row["status"]} · {boundary}'
        panels = iter(evidence_pages(doc, row, index, originals))
        claim = f'<p class="ca-claim">{esc(row["claim"])}</p>'
        limits = [message.get("relevance", row["impact"])]
        if row.get("image_gap"):
            limits.append("画面限制：" + row["image_gap"])
        if "crosscheck" in row and row["crosscheck"]["state"] in ("冲突", "不足", "单源"):
            limits.append(row["crosscheck"]["state"] + "：" + row["crosscheck"]["note"])
        findings.append(slide("关键发现", message.get("headline", row["task"]),
                              claim + next(panels), " · ".join([*limits, foot]), key))
        for panel in panels:
            appendix.append(slide("备查依据", "补充证据 · " + row["task"], claim + panel, foot, key))
        for body in metric_pages(doc, row):
            label = "KEI 试评" if "rubric" in scope else "任务指标"
            appendix.append(slide("备查依据", row["task"] + " · " + label, body,
                                  "任务支持度，不代表满意度或真实用时 · " + foot, key))
        if "layers" in row or "crosscheck" in row:
            body = f'<p class="ca-lead">{esc(row["impact"])}</p>'
            appendix.append(slide("备查依据", row["task"] + " · 差异解释", body +
                                  '<div class="ca-list">' + pairs(interpretations(row, scope)) + '</div>', foot, key))
        proposals.extend(plan_pages(key, row, foot))
        info = [("影响", row["impact"]), ("适用条件", row["condition"]), ("备选", row["fallback"])]
        details = list(design_details(row))
        info.extend(details[:3])
        checks = [("验证方式", row["verify"]), *details[3:]]
        body = (f'<p class="ca-lead">{esc(row["advice"])}</p><div class="ca-grid">'
                f'<div class="ca-list">{pairs(info)}</div><div class="ca-list">{pairs(checks)}</div></div>')
        proposals.append(slide("设计方案", row["task"] + " · 建议与验证", body, "待验证建议 · " + foot, key))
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
    bridge = Path(__file__).resolve().parents[1] / "assets/deck-bridge.html"
    extra = bridge.read_text(encoding="utf-8")
    head = head.replace("汇报 PPT 模板", esc(prompt))
    return (head + '<div id="deck">' + "".join(slides + findings + proposals + appendix) +
            '</div><div hidden>' + "".join(originals.values()) + '</div>' + extra + tail)
