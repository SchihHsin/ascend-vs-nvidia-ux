"""Structural checks on new drafts, not a substitute for seeing the rendered evidence."""
from urllib.parse import urlsplit

from analysis_record import DIRECT_EVIDENCE
from design_plan import check_demos
from ux_metrics import assess, require, words


def check_source(ref, source):
    """A citation may be plain text or a URL, never a URL with a note appended."""
    if not source.lstrip().lower().startswith(("http:", "https:")):
        return
    try:
        url = urlsplit(source)
        valid = (url.hostname and url.username is None and
                 not any(c.isspace() for c in source) and
                 not any(c in source for c in "，。；【】《》<>"))
    except ValueError:
        valid = False
    require(valid, f"{ref} 仅填完整网址；版本和定位说明请分开记录，网址中的特殊字符应编码")


def aligned(key, refs, evidence):
    """The unit describes the user's action and state, not the file type."""
    units = {r: evidence[r].get("unit") for r in refs}
    missing = [r for r, value in units.items() if not words(value)]
    require(not missing, f"{key} 请在证据 {'、'.join(missing)} 填 unit（动作与状态）")
    require(len({v.strip() for v in units.values()}) == 1,
            f"{key} 依据不在同一层级或状态：{units}。换同层证据或缩小判断，不要只改标签。")


def check_scores(key, row, doc):
    data = assess(doc, row)
    for metric, cells in data["results"].items():
        if all(c["score"] is not None for c in cells.values()):
            refs = [r for c in cells.values() for r in c["refs"]]
            aligned(f"{key} 指标 {metric}", refs, doc["evidence"])
    choice = row.get("scoreUse")
    require(words(choice) and (choice == "不排序" or choice in data["results"]),
            f"{key} 的 scoreUse 请填用于区分的指标键，或“不排序”")
    if choice != "不排序":
        cells = data["results"][choice]
        values = {round(c["score"], 1) if c["score"] is not None else None
                  for c in cells.values()}
        require(None not in values and len(values) > 1,
                f"{key} {choice} 缺测或同分，不能用它排序。保留原分，另说明建议依据。")


def check_draft(doc, bound, story=None):
    """Run after validating the record and any supplied story, before publishing."""
    check_demos(doc)
    evidence = doc["evidence"]
    for ref, item in evidence.items():
        check_source(f"{ref} 的 source", item["source"])
        if "unit" in item:
            require(words(item["unit"]), f"{ref} 的 unit 必须为非空文字")
    visual = {m["id"]: m.get("visual", {}) for m in story["main"]} if story else {}
    for key, row in doc["findings"].items():
        primary = {}
        for ref in row["refs"]:
            item = evidence[ref]
            if item["kind"] in DIRECT_EVIDENCE:
                primary.setdefault(item["product"], ref)
            if ref in bound:
                require(words(item.get("caption")) and words(item.get("unit")),
                        f"{key} 图片 {ref} 缺 caption 或 unit，请写出图中可定位的文字或状态")
            elif item["kind"] in ("截图", "抽帧"):
                require(words(item.get("image_gap")),
                        f"{key} 图片 {ref} 未绑定，请补 --image 或说明 image_gap")
        if len(primary) > 1 and row["status"] in ("观察", "操作实测"):
            aligned(key, primary.values(), evidence)
        if "assessment" in row:
            check_scores(key, row, doc)
        mode = visual.get(key, {})
        if mode.get("type") == "compare":
            refs = [panel["ref"] for panel in mode["panels"]]
            if len({evidence[r]["product"] for r in refs}) > 1:
                aligned(key + " 汇报对照图", refs, evidence)
