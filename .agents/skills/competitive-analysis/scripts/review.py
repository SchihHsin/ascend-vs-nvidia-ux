"""检查研究记录和修订边界。用 --html 生成正式报告；不指定时仅预览核对表。"""
import argparse
import json
import re
from pathlib import Path
from analysis_record import (DIRECT_EVIDENCE, REHEARSAL, brief_lines, own_entries, validate_analysis,
                             interpretations, design_details)
from design_plan import plan_lines


def require(valid, message):
    if not valid:
        raise ValueError(message)


def unique_keys(pairs):
    item = {}
    for key, value in pairs:
        require(key not in item, f"重复字段：{key}")
        item[key] = value
    return item


def load_receipts(path, *other):
    path = Path(path)
    receipts = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    require(isinstance(receipts, dict) and receipts and all(
        not path.samefile(p) for p in other if p), "演练需要独立业务答复文件")
    return receipts


def read_for_metrics(record, rehearsal):
    if not rehearsal:
        return read(record)
    token = REHEARSAL.set(load_receipts(rehearsal, record))
    try:
        doc = read(record)
        require(own_entries(doc["scope"]), "演练须核对自身现状")
        return doc
    finally:
        REHEARSAL.reset(token)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def fields(item, keys, label):
    require(isinstance(item, dict), f"{label} 需要一个对象")
    for key in keys.split():
        require(text(item.get(key)), f"{label} 缺少 {key}")


def names(item, key, allow_empty=False):
    values = item.get(key)
    require(isinstance(values, list) and (allow_empty or values)
            and all(text(v) and v == v.strip() for v in values)
            and len(set(values)) == len(values), f"{key} 需要无重复、无空项的列表")
    return set(values)


def validate_annotation(key, row, synthetic):
    mark = row["annotation"]
    fields(mark, "mode label", f"{key} 的 annotation")
    require(mark.keys() <= {"mode", "label", "color", "x", "y"},
            f"{key} 的 annotation 含未知字段")
    mode = mark["mode"]
    require(mode in ("模拟指引", "实操", "视频回放", "仅说明"), f"{key} 的标注类型无效")
    color = mark.get("color", "#2f6fed")
    require(text(color) and re.fullmatch(r"#[0-9a-fA-F]{6}", color),
            f"{key} 的标注颜色应为 #RRGGBB")
    if mode == "仅说明":
        require("x" not in mark and "y" not in mark, f"{key} 仅说明不标坐标")
        return
    require(row["kind"] in ("截图", "实操", "抽帧", "视频"), f"{key} 缺少可定位的界面证据")
    if mode != "模拟指引":
        allowed = ("实操",) if mode == "实操" else ("视频", "抽帧")
        require(not synthetic and row["kind"] in allowed, f"{key} 的标注和操作依据不符")
    x, y = mark.get("x"), mark.get("y")
    require(all(type(v) is int and v >= 0 for v in (x, y)), f"{key} 需要原图像素坐标 x、y")
    if "regions" in row:
        require(sum(left <= x < left+w and top <= y < top+h
                    for left, top, w, h in row["regions"]) == 1,
                f"{key} 的标注点必须落在且只落在一个展示区域内")


def validate_scope(scope):
    fields(scope, "decision role conditions acceptance", "范围")
    products = names(scope, "products")
    tasks = names(scope, "tasks")
    excluded = names(scope, "exclude", True)
    require(not (products | tasks) & excluded, "入选项与排除项冲突")
    if "brief" in scope:
        brief_lines(scope)
    return products, tasks


def read_scope(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    require(isinstance(raw, dict), "需要含 scope 的 JSON 对象")
    scope = raw.get("scope")
    validate_scope(scope)
    require("brief" in scope, "请提供 scope.brief 预研究依据")
    return scope


def check_scope(planned, actual):
    # Rubric and journey details can be added after agreement on the brief.
    changed = [key for key in ("decision", "role", "conditions", "acceptance", "products",
                               "tasks", "exclude", "brief") if planned[key] != actual.get(key)]
    require(not changed, "与预研究范围不一致，需重新确认：" + "、".join(changed))


def validate(doc):
    require(isinstance(doc, dict), "需要 JSON 对象")
    require(type(doc.get("synthetic", False)) is bool, "synthetic 请用布尔值")
    scope = doc.get("scope")
    products, tasks = validate_scope(scope)
    evidence, findings = doc.get("evidence"), doc.get("findings")
    for group in (evidence, findings):
        require(isinstance(group, dict) and group, "evidence 和 findings 均需记录")
        for key in group:
            require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key), f"无效编号：{key}")
    require(not evidence.keys() & findings.keys(), "证据与结论不能重号")
    if "rubric" in scope:
        from rubric import validate_scope as validate_rubric
        validate_rubric(doc)
    for key, row in evidence.items():
        fields(row, "product task kind source location date context observed", key)
        if "synthetic" in row:
            require(row["synthetic"] is doc.get("synthetic", False), "合成演示与真实证据必须分开")
        for field in ("caption", "image_gap", "origin"):
            if field in row:
                fields(row, field, key)
        if "regions" in row:
            boxes = row["regions"]
            require(isinstance(boxes, list) and boxes and all(
                isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box)
                and min(box[:2]) >= 0 and min(box[2:]) > 0 for box in boxes),
                f"{key} 的 regions 需要原图像素坐标列表 [[左, 上, 宽, 高], …]")
        if "annotation" in row:
            validate_annotation(key, row, doc.get("synthetic", False))
        require(row["product"] in products and row["task"] in tasks, f"{key} 超出范围")
        require(row["kind"] in DIRECT_EVIDENCE or row["kind"] in ("字幕", "宣传", "受阻", "未找到"),
                f"{key} 未区分证据类型")
        if row["kind"] in ("实操", "视频", "抽帧"):
            fields(row, "before action feedback after", key)
        if row["kind"] in ("视频", "抽帧"):
            times = row.get("seconds")
            require(isinstance(times, list) and len(times) == 3 and
                    all(type(t) in (int, float) for t in times)
                    and 0 <= times[0] < times[1] < times[2] < float("inf"),
                    f"{key} 需要递增的起点、动作、终点（秒）")
    pending = own_entries(scope)
    covered = set()
    for key, row in findings.items():
        fields(row, "task status claim impact advice condition fallback verify", key)
        if "image_gap" in row:
            fields(row, "image_gap", key)
        refs = names(row, "refs")
        require(refs <= evidence.keys(), f"{key} 引用不存在：{sorted(refs - evidence.keys())}")
        require(all(evidence[r]["task"] == row["task"] for r in refs), f"{key} 混合不同任务")
        for ref in refs:
            item = evidence[ref]
            if item["kind"] in DIRECT_EVIDENCE and pending.get(item["product"]) == item["source"]:
                del pending[item["product"]]
        if "assessment" in row:
            from ux_metrics import assess
            assess(doc, row)
        covered.add(row["task"])
        require(row["status"] in ("观察", "操作实测", "假设", "证据不足"), f"{key} 判断类型无效")
        validate_analysis(key, row, evidence, scope)
        if doc.get("synthetic"):
            require(row["status"] in ("假设", "证据不足"), "合成演示不能作为观察或实测")
        direct = DIRECT_EVIDENCE
        if row["status"] == "操作实测":
            direct = {"实操"}
        if row["status"] in ("观察", "操作实测"):
            supported = {evidence[r]["product"] for r in refs if evidence[r]["kind"] in direct}
            require(products <= supported, f"{key} 缺对应产品的直接依据，需缩小判断或标明证据不足")
    require(tasks == covered, f"遗漏任务：{sorted(tasks - covered)}")
    require(not pending, "未引用来自已确认入口的本产品直接证据，请核对改版对象：" + "、".join(pending))
    if "journey" in scope or any("walk" in row for row in findings.values()):
        from journey import profile
        profile(doc)


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    validate(data)
    return data


def compare(old, new, approved, rescope):
    require(old.get("synthetic", False) == new.get("synthetic", False), "演示与实际走查须分开建档")
    scope_change = old["scope"] != new["scope"]
    require(not scope_change or rescope, "范围改变，需要业务方重新确认")
    def changed(group):
        left, right = old[group], new[group]
        return {k for k in left.keys() | right.keys() if left.get(k) != right.get(k)}
    sources = changed("evidence")
    review = changed("findings")
    for doc in (old, new):
        for key, row in doc["findings"].items():
            if scope_change or sources.intersection(row["refs"]):
                review.add(key)
    require(not review - approved, f"未获准修改或受影响，需复核：{sorted(review - approved)}")
    return sorted(review)


def render(doc):
    def row(*values):
        return "| " + " | ".join(str(v).replace("|", "\\|").replace("\n", " ") for v in values) + " |"
    s = doc["scope"]
    yield "## " + s["decision"]
    yield f'{s["role"]} · {s["conditions"]}。验收：{s["acceptance"]}'
    if s["exclude"]:
        yield "\n不含：" + "、".join(s["exclude"])
    yield "\n| 任务 / 判断 | 证据 | 影响 | 建议与前提 | 备选 | 验证 |"
    yield "|---|---|---|---|---|---|"
    for key, v in doc["findings"].items():
        yield row(f'{key} {v["task"]}（{v["status"]}）{v["claim"]}', "、".join(v["refs"]),
                  v["impact"], f'{v["condition"]}：{v["advice"]}', v["fallback"], v["verify"])
        for name, detail in (*interpretations(v, s), *design_details(v), *plan_lines(v)):
            yield row(name, detail, "", "", "", "")
        if "assessment" in v:
            from ux_metrics import assess
            result = assess(doc, v)
            yield row(f'{key} 共同可测 {result["common"]}/{result["applicable"]}',
                      v["assessment"]["condition"], "按证据复算", "详见 HTML", "—", "—")
    yield "\n| 证据 / 对象 | 类型与上下文 | 可复核位置 | 实际所见及局限 |"
    yield "|---|---|---|---|"
    for key, v in doc["evidence"].items():
        loc = v["source"] + " · " + v["location"]
        if v["kind"] in ("抽帧", "视频"):
            loc += " · 起/动作/止（秒）：" + "/".join(map(str, v["seconds"]))
        seen = v["observed"]
        if v["kind"] in ("实操", "视频", "抽帧"):
            seen += "；" + " → ".join(v[f] for f in ("before", "action", "feedback", "after"))
        yield row(key + " " + v["product"], " · ".join(v[f] for f in ("kind", "date", "context")), loc, seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record")
    parser.add_argument("--product", action="store_true", help="选例前只生成我方产品预研究页，需指定 --html")
    parser.add_argument("--brief", action="store_true", help="取证前仅检查 scope 和预研究对标依据")
    parser.add_argument("--preflight", action="store_true", help="交付前核对对照层级、配图、评分用途和重复示意")
    parser.add_argument("--approved-scope", type=Path, help="核对已确认的预研究范围文件")
    parser.add_argument("--rehearsal", type=Path, help="仅演练：独立模拟业务方核对产品后的答复 JSON")
    parser.add_argument("--format", choices=("read", "deck"), help="滚动查阅（默认）或正式汇报")
    parser.add_argument("--deck-template", type=Path, help="指定公开版 report-ppt-skill 的原始模板")
    parser.add_argument("--focus", action="append", default=[], metavar="ID", help="汇报重点判断，可重复")
    parser.add_argument("--story", type=Path, help="AI 根据受众、目的和研究记录整理的汇报提纲 JSON")
    parser.add_argument("--previous")
    parser.add_argument("--change", action="append", default=[], metavar="ID")
    parser.add_argument("--rescope", action="store_true")
    parser.add_argument("--html", type=Path, help="新报告路径（.html），不覆盖已有文件")
    parser.add_argument("--image", action="append", default=[], metavar="ID=PATH",
                        help="显式附上允许分享的证据图，可重复传入")
    parser.add_argument("--summary", default="", help="已核对的摘要")
    parser.add_argument("--notes", default="", help="页尾的证据局限与共同验证条件")
    parser.add_argument("--edition", default="", help="日期、版本与复核状态")
    args = parser.parse_args()
    token = None
    try:
        if args.rehearsal:
            token = REHEARSAL.set(load_receipts(args.rehearsal, args.record, args.approved_scope))
            print("模拟业务评审 · 非真人确认")
        if args.product:
            require(args.html and args.html.suffix.lower() == ".html"
                    and not any(v for k, v in vars(args).items() if k not in ("product", "record", "html")),
                    "产品预研究只需 product.json --product --html 确认稿.html，不与正式分析混用")
            from report_html import product_preview
            raw = json.loads(Path(args.record).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
            page = product_preview(raw)
            with args.html.open("x", encoding="utf-8") as output:
                output.write(page)
            print(f"产品预研究：{args.html}。请先交用户核对，再选择对标对象。")
            return
        if args.brief:
            require(not any(v for k, v in vars(args).items() if k not in ("brief", "record", "rehearsal")),
                    "预研究核对不可同时生成报告或修订")
            scope = read_scope(args.record)
            print("预研究 · 仅核对结构，不代表已获确认")
            print(scope["decision"], scope["role"], scope["conditions"], sep=" · ")
            print(*brief_lines(scope), sep="\n")
            print("必看：" + "、".join(scope["tasks"]), "排除：" + ("、".join(scope["exclude"]) or "无"),
                  "验收：" + scope["acceptance"], sep="\n")
            return
        require(args.html or not (args.format or args.deck_template or args.focus or args.story),
                "交付选项需要 --html")
        require(args.format == "deck" or not (args.deck_template or args.focus or args.story),
                "模板、重点判断或汇报提纲仅用于 --format deck")
        require(not args.story or not (args.summary or args.focus),
                "--story 已指定主张和选例，不能同时使用 --focus 或 --summary")
        doc = read(args.record)
        if args.rehearsal:
            require(own_entries(doc["scope"]), "演练须核对自身现状")
            if args.html:
                args.edition = "模拟业务评审 · 非真人确认　" + args.edition
        if args.html and own_entries(doc["scope"]):
            require(args.approved_scope and not args.approved_scope.samefile(args.record),
                    "包含自身现状，需用 --approved-scope 指定独立保存的已确认范围文件")
        if args.approved_scope:
            check_scope(read_scope(args.approved_scope), doc["scope"])
        if args.previous:
            affected = compare(read(args.previous), doc, set(args.change), args.rescope)
            print("本次需复核：" + ("、".join(affected) or "无关联变更") + "\n")
        else:
            require(not args.rescope and not args.change, "修订检查必须提供 --previous")
        if "journey" in doc["scope"]:
            from journey import check_flow_depth
            check_flow_depth(doc)
        if args.preflight and not args.html:
            require(not (args.summary or args.edition or args.notes), "摘要和版本信息需要 --html")
            from report_html import image_index
            from preflight import check_draft
            check_draft(doc, image_index(doc["evidence"], args.image))
            print("结构自检通过。仍需目视核对原件、正文与按钮反馈。")
        elif args.html:
            require(args.html.suffix.lower() == ".html", "正式交付需要 .html 文件")
            story = None
            if args.format == "deck":
                from deck_html import build_deck
                require(args.deck_template, "请用 --deck-template 指定已核验的公开版汇报模板")
                story = (json.loads(args.story.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
                         if args.story else None)
                require(not args.story or isinstance(story, dict), "汇报提纲需要一个对象")
            if args.preflight or any("unit" in e for e in doc["evidence"].values()):
                from preflight import check_draft
                if story is not None:
                    from deck_html import storyline
                    storyline(story, doc["findings"], [])
                check_draft(doc, {pair.partition("=")[0] for pair in args.image}, story)
            if args.format == "deck":
                page = build_deck(doc, args.image, args.summary, args.edition, args.notes,
                                  args.deck_template, args.focus, story)
                if story:
                    args.focus = [item["id"] for item in story["main"]]
            else:
                from report_html import build
                page = build(doc, args.image, args.summary, args.edition, args.notes)
            with args.html.open("x", encoding="utf-8") as output:
                output.write(page)
            print(f"HTML 报告：{args.html}")
            bound = {pair.partition("=")[0] for pair in args.image}
            for key, row in doc["findings"].items():
                if args.focus and key not in args.focus:
                    continue
                missing = [ref for ref in row["refs"] if ref not in bound
                           and doc["evidence"][ref]["kind"] in ("截图", "抽帧")
                           and not doc["evidence"][ref].get("image_gap")]
                if missing:
                    print(f"交付前检查：{key} 的 {'、'.join(missing)} 未附图，请绑定 --image 或用 image_gap 说明原因。")
        else:
            require(not (args.image or args.summary or args.edition or args.notes), "请同时提供 --html 报告路径")
            print("\n".join(render(doc)))
    except (ValueError, OSError) as e:
        parser.error(str(e))
    finally:
        if token is not None:
            REHEARSAL.reset(token)


if __name__ == "__main__":
    main()
