"""A slide chooses evidence by ID, independently of the order in the reading report."""
from html import escape as esc

from analysis_record import has_fields
from report_html import image_url, source_label
from ux_metrics import require


def validate_panel(panel, refs, label, *, path=False):
    has_fields(panel, "ref caption", label)
    allowed = {"ref", "caption", "crop"} | ({"steps"} if path else set())
    require(panel.keys() <= allowed and panel["ref"] in refs,
            label + " 的主图须引用本项证据，不得改写事实或来源")
    if "crop" in panel:
        box = panel["crop"]
        require(isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box)
                and min(box[:2]) >= 0 and min(box[2:]) > 0, label + " 选区应为原图像素 [左,上,宽,高]")
    if path:
        steps = panel.get("steps")
        require(isinstance(steps, list) and len(steps) >= 2, label + " 每条路径至少需要两处有依据的动作")
        for step in steps:
            has_fields(step, "ref label", label + " 路径")
            require(step.keys() == {"ref", "label"} and step["ref"] in refs,
                    label + " 的路径只能引用本判断证据")


def validate_visual(visual, row, key):
    if visual == {"type": "text"}:
        return
    require(isinstance(visual, dict) and visual.keys() == {"type", "panels"}
            and visual["type"] in ("focus", "compare", "path"), key + " 请选择 text、focus、compare 或 path")
    mode, panels = visual["type"], visual["panels"]
    counts = {"focus": (1,), "compare": (2, 3), "path": (1, 2)}
    require(isinstance(panels, list) and len(panels) in counts[mode], key + " 主图数量与版式不符")
    for panel in panels:
        validate_panel(panel, row["refs"], key, path=mode == "path")
    require(len({panel["ref"] for panel in panels}) == len(panels), key + " 同一主图不能重复比较")


def picture(ref, item, image, originals, crop=None, *, annotated=False):
    number, path = image
    if number not in originals:
        originals[number] = f'<img id="ca-img-{number}" alt="" src="{image_url(path)}">'
    attrs = f'data-original="{number}"'
    if crop:
        attrs += ' data-boxes="' + ','.join(map(str, crop)) + '"'
    mark = item.get("annotation", {}) if annotated else {}
    if "x" in mark:
        attrs += f' data-point="{mark["x"]},{mark["y"]}" data-color="{mark.get("color", "#2f6fed")}"'
    label = esc(f'{item["product"]} · {ref} · {item["location"]}')
    return (f'<button class="ca-pic" type="button" {attrs} aria-label="查看原图：{label}" '
            'aria-haspopup="dialog"><span class="ca-region"></span></button>')


def panel_image(panel, evidence, index, originals):
    ref = panel["ref"]
    item = evidence[ref]
    require(ref in index, f"主图 {ref} 未绑定 --image，请补充授权图或换用有依据的表达")
    pic = picture(ref, item, index[ref], originals, panel.get("crop"))
    mode = "局部" if "crop" in panel else "原图"
    source = source_label(item["source"])
    return (f'<figure class="ca-photo" data-ref="{ref}">{pic}'
            f'<figcaption><span>{esc(panel["caption"])}</span>'
            f'<small>{source} · {ref} {mode}</small></figcaption></figure>')


def route(steps, product, evidence):
    nodes = []
    for step in steps:
        ref = step["ref"]
        item = evidence[ref]
        require(item["product"] == product, f"{ref} 不属于 {product}，不能拼成同一条操作路径")
        nodes.append(f'<li data-step-ref="{ref}" title="{esc(ref + " · " + item["observed"])}">'
                     f'{esc(step["label"])}</li>')
    return '<ol class="ca-route">' + ''.join(nodes) + '</ol>'


def finding_visual(doc, row, message, index, originals):
    evidence = doc["evidence"]
    visual = message.get("visual")
    if visual:
        panels = visual.get("panels", [])
        mode = visual["type"]
    else:
        # Only use unambiguous one-shot records as a legacy fallback.
        refs = [r for r in row["refs"] if r in index]
        owners = {evidence[r]["product"] for r in refs}
        require(len(owners) == len(refs) <= 3,
                row["task"] + " 有多张候选图，请用 --story 的 visual 选主图或选 text 仅陈述判断")
        panels = [{"ref": r, "caption": evidence[r].get("caption", evidence[r]["observed"])}
                  for p in doc["scope"]["products"] for r in refs if evidence[r]["product"] == p]
        mode = "focus" if len(panels) == 1 else "compare"
    if not panels:
        return f'<p class="ca-lead">{esc(row["claim"])}</p>'
    cards = []
    for panel in panels:
        product = evidence[panel["ref"]]["product"]
        path = route(panel["steps"], product, evidence) if "steps" in panel else ""
        image = panel_image(panel, evidence, index, originals)
        cards.append(f'<div class="ca-side"><div class="ca-side-head"><h3>{esc(product)}</h3>'
                     f'{path}</div>{image}</div>')
    count = len(cards)
    claim = "" if message.get("headline") else f'<p class="ca-claim">{esc(row["claim"])}</p>'
    return (f'{claim}<div class="ca-visual ca-{mode}" data-count="{count}" '
            f'style="--sides:{count}">{"".join(cards)}</div>')
