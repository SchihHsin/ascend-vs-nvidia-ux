"""任务支持度对照。只展示汇报选中的步骤，不另算筛选后的平均分。"""
from html import escape as esc

from rubric import TASK_VERSION
from ux_metrics import MIN_ITEMS, assess, criteria


def number(score):
    return f"{score:.1f}".removesuffix(".0")


def difference(values):
    if len(values) < 2:
        return ""
    gap = max(values) - min(values)
    if not gap:
        return "同分"
    qualifier = "约" if abs(gap - round(gap, 1)) > 1e-8 else ""
    return f"相差{qualifier} {number(gap)} 分"


def comparison(specs, data, products):
    """完整步骤指出分差来自哪一项；单项不能代替本步得分。"""
    results = data["results"]
    if data["totals"] is not None:
        def spread(key):
            scores = [results[key][p]["score"] for p in products]
            return max(scores) - min(scores)

        key = max(results, key=spread)
        if len(results) == 1:
            note = f'{specs[key]["name"]}（{specs[key]["dimension"]}）'
        elif spread(key):
            values = " / ".join(number(results[key][p]["score"]) for p in products)
            note = f'分差最大：{specs[key]["name"]}\n{specs[key]["dimension"]} · {values} 分'
        else:
            names = [specs[k]["name"] for k in results]
            note = "、".join(names[:3]) + (f"等 {len(names)} 项" if len(names) > 3 else "")
        scores = [data["totals"][p] for p in products]
        yield "本步得分", difference(scores), scores, note, True
        return

    if not results:
        yield "不适用", "", [], next(iter(data["excluded"].values())), False
    for key, readings in results.items():
        scores = [readings[p]["score"] for p in products]
        known = all(v["score"] is not None for v in readings.values())
        missing = {p: readings[p]["unknown"] for p in products if readings[p]["score"] is None}
        if known:
            note = "单项" + difference(scores) if len(scores) > 1 else "仅有单项得分"
        elif not missing:
            note = "其他组有未知项，无法比较全部对象"
        elif len(set(missing.values())) == 1:
            note = next(iter(missing.values()))
        else:
            note = "；".join(p + "：" + s for p, s in missing.items())
        yield specs[key]["name"], specs[key]["dimension"], scores, note, known


def bars(values, comparable):
    cells = []
    for i, score in enumerate(values):
        if score is None:
            cells.append('<td class="ks-missing">未知</td>')
        elif not comparable:
            cells.append(f'<td class="ks-single">{number(score)}</td>')
        else:
            cells.append(f'<td><div class="ks-bar ks-p{i}"><span aria-hidden="true">'
                         f'<i style="width:{score:.3f}%"></i></span><b>{number(score)}</b></div></td>')
    return "".join(cells)


def chart(task, count, rows, size, total=False):
    label = f'<th scope="rowgroup" rowspan="{len(rows)}">{esc(task)}<small>{esc(count)}</small></th>'
    body = []
    for name, detail, values, note, comparable in rows:
        cells = bars(values, comparable) if values else f'<td class="ks-missing" colspan="{size}">不计分</td>'
        body.append(f'<tr>{label}<td>{esc(name)}<small>{esc(detail)}</small></td>'
                    f'{cells}<td>{esc(note)}</td></tr>')
        label = ""
    kind = "ks-total" if total else "ks-step"
    return f'<tbody class="{kind}">{"".join(body)}</tbody>'


def pages(groups, size):
    """Keep a step together when possible. Repeat its scope if its dimensions span pages."""
    page, used = [], 0
    for task, count, rows, total in groups:
        weights = [1 + max(len(task) // 18, len(name) // 12, len(detail) // 13, len(note) // 42)
                   for name, detail, _, note, _ in rows]
        if page and used + sum(weights) > 6:
            yield page, used
            page, used = [], 0
        while rows:
            n = 0
            while n < len(rows) and (used + weights[n] <= 6 or not n):
                used += weights[n]
                n += 1
            page.append(chart(task, count, rows[:n], size, total))
            rows, weights = rows[n:], weights[n:]
            if rows:
                yield page, used
                page, used = [], 0
    if page:
        yield page, used


def score_slides(doc, selected, profile, slide, boundary) -> list[str]:
    """Reuse the checked per-step scores and only an intact main journey's own total."""
    scope, findings = doc["scope"], doc["findings"]
    cross = set(profile["cross"]) if profile else set()
    main = set(findings) - cross
    products = scope["products"]
    version = scope.get("rubric", {}).get("version")
    label = "关键体验指标（KEI）" if version else "任务指标"
    slides = []
    for shared in (False, True):
        keys = [k for k in selected if (k in cross) == shared]
        measured = {k: assess(doc, findings[k]) for k in keys if "assessment" in findings[k]}
        if not measured:
            continue
        scored = sum(d["totals"] is not None for d in measured.values())
        total = (profile.get("totals") if profile and not shared and set(keys) == main
                 and scored == len(keys) else None)
        unit = "项" if shared else "步"
        if scored == len(keys):
            headline = f"{scored} {unit}均可计分" if scored > 1 else f"本{unit}可计分"
        elif scored:
            headline = f"{len(keys)} {unit}中有 {scored} {unit}可计分"
        else:
            headline = f"{len(keys)} {unit}均未达到计分条件" if len(keys) > 1 else "未达到计分条件"
        title = ("贯穿项 · " if shared else "") + label + "：" + headline
        rules = ([f"v{version} 试评"] if version else []) + ["满分 100，分数越高表示任务支持越充分"]
        if len(keys) != len(measured):
            rules.append(f"{len(keys) - len(measured)} {unit}仅作定性分析")
        if scored < len(measured):
            if any(d["common"] < d["applicable"] for d in measured.values()):
                rules.append("未知不计零分，只要有一项未知就不计算本步得分")
            if version != TASK_VERSION and any(d["applicable"] < MIN_ITEMS for d in measured.values()):
                rules.append(f"每步至少需 {MIN_ITEMS} 项可比指标")
        if shared:
            rules.append("贯穿项单列，不参加整程计分")
        elif not total:
            rules.append("仅展示入选步骤，不计算整程总分" if set(keys) != main else "不计算整程总分")

        contents = []
        for start in range(0, len(products), 3):
            group = products[start:start+3]
            blocks = []
            if total:
                values = [total[p] for p in group]
                note = "按主线阶段等权平均，阶段内各步骤等权。"
                if len(total) > 1 and len({f"{v:.1f}" for v in total.values()}) == 1:
                    note = "总分相同，不据此排序。主线阶段等权。"
                blocks.append(("整程总分", "主线阶段等权", [("任务支持度", difference(values), values,
                               note, True)], True))
            for key, data in measured.items():
                finding = findings[key]
                rows = list(comparison(criteria(doc, finding), data, group))
                count = f'{data["common"]}/{data["applicable"]} 项可比' if data["applicable"] else "无适用项"
                blocks.append((finding["task"], count, rows, False))
            headers = "".join(f"<th>{esc(p)}</th>" for p in group)
            for body, weight in pages(blocks, len(group)):
                content = (f'<div class="ca-kei"><p>{" · ".join(rules)}</p>'
                           f'<div class="card"><table class="ks-{"dense" if weight > 4 else "open"}">'
                           f'<thead><tr><th>用户任务</th><th>计分范围</th>{headers}<th>比较依据与限制</th></tr></thead>'
                           f'{"".join(body)}</table></div></div>')
                contents.append(content)
        for n, content in enumerate(contents, 1):
            part = f"（{n}/{len(contents)}）" if len(contents) > 1 else ""
            slides.append(slide("关键发现", title + part, content, boundary))
    return slides
