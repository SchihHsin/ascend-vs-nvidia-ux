"""从取证前的对标依据到验证设计，均使用虚构样例。"""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TESTS = Path(__file__).resolve().parent
SKILL = TESTS.parents[3] / ".agents/skills/competitive-analysis"
sys.path[:0] = [str(SKILL / "scripts"), str(TESTS)]
import review
from report_html import build
from test_html import Page
import test_rubric


class AnalysisRecordTest(unittest.TestCase):
    def setUp(self):
        self.doc = review.read(SKILL / "assets/example.json")
        self.scope = self.doc["scope"]
        self.row = self.doc["findings"]["F1"]

    def own_product(self):
        identity = dict(entry=self.doc["evidence"]["E1"]["source"], positioning="报表工作台",
                        capabilities="提交导出、查看进度", change="导出后的提示区",
                        start="在当月用量页选择报表", outcome="看到完成提示，未下载文件",
                        outOfScope="下载服务不改",
                        audience="有导出权限的报表查看者", decision=self.scope["decision"],
                        journey=["打开周报", "申请导出", "查看生成状态"],
                        sources=["报表原型第 3 页", "导出需求第 2 条"],
                        limits="未核实文件生成后的下载权限",
                        basis="内部确认单甲-01", status="用户确认",
                        confirmation="用户复核预研究的回执甲-02")
        self.scope["brief"]["targets"]["甲"].update(type="自身现状", identity=identity)
        return identity

    def test_rehearsal_requires_independent_matching_receipt_and_marks_output(self):
        identity = self.own_product()
        identity.update(status="演练确认", confirmation="模拟业务方第二轮确认仅改用量页")
        with self.assertRaises(ValueError):
            review.validate(self.doc)
        with tempfile.TemporaryDirectory() as folder:
            plan, receipt, out = (Path(folder) / x for x in ("scope.json", "reply.json", "out.html"))
            plan.write_text(json.dumps({"scope": self.scope}))
            args = ("--approved-scope", str(plan), "--rehearsal", str(receipt))
            receipt.write_text(json.dumps({"甲": dict(identity, change="另一处")}))
            self.assertNotEqual(self.export_preview(self.doc, out, *args).returncode, 0)
            receipt.write_text(json.dumps({"甲": identity}))
            result = self.export_preview(self.doc, out, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("模拟业务评审 · 非真人确认", out.read_text())

    def test_entry_only_and_unbounded_product_drafts_stop_before_selection(self):
        product = dict(self.own_product(), status="待确认")
        for override in ({"start": product["entry"]}, {"outcome": "待定"},
                         {"outOfScope": product["change"]}):
            with self.assertRaises(ValueError):
                from report_html import product_preview
                product_preview(dict(name="甲", identity=dict(product, **override), question="请核对"))

    def test_own_entry_alone_does_not_confirm_the_product_research(self):
        identity = self.own_product()
        target = self.scope["brief"]["targets"]["甲"]
        legacy = ("entry", "positioning", "capabilities", "change", "status", "basis")
        target["identity"] = {key: identity[key] for key in legacy}
        with self.assertRaises(ValueError):
            review.validate_scope(self.scope)
        target["identity"] = identity
        self.scope["decision"] = "是否允许批量导出？"
        with self.assertRaises(ValueError):
            review.validate(self.doc)

    def test_product_research_needs_specific_text_and_distinct_list_items(self):
        identity = self.own_product()
        for key in ("audience", "decision", "limits", "confirmation", "journey", "sources"):
            invalid = ["待确认", "未知", 42]
            if key == "confirmation":
                invalid.append("模拟确认")
            if key in ("journey", "sources"):
                item = identity[key][0]
                invalid = [item, [], [item, "  "], [item, "待确认"], [item, 42], [item, item]]
            for value in invalid:
                scope = deepcopy(self.scope)
                scope["brief"]["targets"]["甲"]["identity"][key] = value
                if key == "decision":
                    scope["decision"] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    review.validate_scope(scope)

    def test_every_own_product_requires_confirmed_identity(self):
        identity = self.own_product()
        review.validate_scope(self.scope)
        target = self.scope["brief"]["targets"]["乙"]
        target.update(type="自身现状", limit="仅以公开版本为参照")
        with self.assertRaises(ValueError):
            review.validate_scope(self.scope)
        valid = dict(identity, entry="乙使用手册", status="用户指定")
        target["identity"] = valid
        review.validate(self.doc)
        for key in valid:
            for value in (None, "  "):
                target["identity"] = dict(valid)
                if value is None:
                    del target["identity"][key]
                else:
                    target["identity"][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    review.validate_scope(self.scope)
        for status in ("模拟确认", "待确认"):
            target["identity"] = dict(valid, status=status)
            with self.subTest(status=status), self.assertRaises(ValueError):
                review.validate_scope(self.scope)

    def test_own_entry_requires_cited_direct_evidence_from_same_product(self):
        identity = self.own_product()
        evidence = self.doc["evidence"]
        identity["entry"] = "https://example.invalid/reports"
        evidence["E1"]["source"] = identity["entry"] + "/public"
        evidence["E2"]["source"] = identity["entry"]  # 乙的引用不能证明甲。
        evidence["E3"] = dict(evidence["E1"], source=identity["entry"])
        with self.assertRaises(ValueError):
            review.validate(self.doc)  # 甲的 E3 尚未引用。
        self.row["refs"].append("E3")
        for kind in ("宣传", "字幕", "受阻", "未找到"):
            evidence["E3"]["kind"] = kind
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                review.validate(self.doc)
        evidence["E3"].update(before="查看报表", action="导出", feedback="已提交",
                              after="等待生成", seconds=[0, 1, 2])
        for kind in ("截图", "文档", "实操", "视频", "抽帧"):
            evidence["E3"]["kind"] = kind
            with self.subTest(kind=kind):
                review.validate(self.doc)

    def test_own_entry_is_fixed_and_confirmation_stays_internal(self):
        identity = self.own_product()
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        for field in ("basis", "status", "confirmation"):
            self.assertNotIn(identity[field], html)
        planned = deepcopy(self.scope)
        review.check_scope(planned, self.scope)
        identity["entry"] = self.doc["evidence"]["E1"]["source"] = "甲新版.png"
        review.validate(self.doc)
        with self.assertRaises(ValueError):
            review.check_scope(planned, self.scope)

    def export_preview(self, data, html, *options):
        record = html.with_suffix(".json")
        record.write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts/review.py"), str(record),
             *options, "--html", str(html)], capture_output=True, text=True, timeout=10)

    def test_product_preview_precedes_competitor_selection_and_keeps_confirmations_private(self):
        confirmed = self.own_product()
        confirmed["positioning"] += ' <script>alert("预览")</script>'
        confirmed["sources"].extend(['<img src="https://example.invalid/x.png">', "javascript:alert(1)"])
        assigned = dict(confirmed, status="用户指定")
        del assigned["confirmation"]
        pending = dict(assigned, status="待确认")
        del pending["basis"]
        for identity in (pending, assigned, confirmed):
            with self.subTest(status=identity["status"]), tempfile.TemporaryDirectory() as folder:
                draft = dict(name="甲", identity=identity, question="你要改哪里？")
                html = Path(folder) / "preview.html"
                run = self.export_preview(draft, html, "--product")
                self.assertEqual(run.returncode, 0, run.stderr)
                source = html.read_text(encoding="utf-8")
                page = Page(source)
                body = "".join(page.texts)
                for value in (draft["name"], draft["question"], identity["entry"], identity["change"],
                              identity["start"], identity["outcome"], identity["outOfScope"],
                              identity["positioning"], identity["audience"], identity["capabilities"],
                              identity["decision"], identity["limits"],
                              *identity["journey"], *identity["sources"]):
                    self.assertIn(value, body)
                self.assertFalse(page.external)
                for value in (confirmed["basis"], confirmed["confirmation"], "<script>alert(",
                              '<img src="https:', 'href="javascript:'):
                    self.assertNotIn(value, source)
                draft["question"] = "要换另一个入口吗？"
                self.assertNotEqual(self.export_preview(draft, html, "--product").returncode, 0)
                self.assertEqual(html.read_text(encoding="utf-8"), source)

    def test_product_draft_and_analysis_record_are_not_interchangeable(self):
        draft = dict(name="甲", identity=self.own_product(), question="你要改哪里？")
        with tempfile.TemporaryDirectory() as folder:
            html = Path(folder) / "preview.html"
            cases = {
                "草稿冒充正式记录": (draft, []),
                "范围冒充草稿": ({"scope": self.scope}, ["--product"]),
                "夹带对标对象": (dict(draft, scope=self.scope), ["--product"]),
                "缺名称": (dict(draft, name=""), ["--product"]),
                "缺问题": (dict(draft, question=""), ["--product"]),
                "入口夹带说明": (dict(draft, identity=dict(draft["identity"],
                     entry="https://example.org/start，Git 提交 abc 的首页")), ["--product"]),
                "缺旅程": (dict(draft, identity=dict(draft["identity"], journey=[])), ["--product"]),
            }
            for case, (data, options) in cases.items():
                with self.subTest(case=case):
                    run = self.export_preview(data, html, *options)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertNotIn("Traceback", run.stderr)
                    self.assertFalse(html.exists())

    def test_own_product_html_needs_an_independent_matching_scope(self):
        identity = self.own_product()
        with tempfile.TemporaryDirectory() as folder:
            record, plan, html = (Path(folder) / name for name in ("review.json", "scope.json", "out.html"))
            record.write_text(json.dumps(self.doc), encoding="utf-8")

            def export(*args):
                return subprocess.run(
                    [sys.executable, "-B", str(SKILL / "scripts/review.py"), str(record),
                     "--html", str(html), *args], capture_output=True, text=True, timeout=10)

            original = json.dumps({"scope": self.scope})
            identity["change"] = "改下载中心"
            plan.write_text(json.dumps({"scope": self.scope}), encoding="utf-8")
            for args in ([], ["--approved-scope", str(record)], ["--approved-scope", str(plan)]):
                with self.subTest(args=args):
                    self.assertNotEqual(export(*args).returncode, 0)
                    self.assertFalse(html.exists())
            plan.write_text(original, encoding="utf-8")
            run = export("--approved-scope", str(plan))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertNotIn(identity["basis"], html.read_text(encoding="utf-8"))

    def test_brief_checks_only_scope_and_never_grants_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            record = Path(folder) / "plan.json"

            def preview():
                record.write_text(json.dumps({"scope": self.scope}), encoding="utf-8")
                return subprocess.run(
                    [sys.executable, "-B", str(SKILL / "scripts/review.py"), str(record), "--brief"],
                    capture_output=True, text=True, timeout=10)

            run = preview()
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("不代表已获确认", run.stdout)
            for target in self.scope["brief"]["targets"].values():
                for value in target.values():
                    self.assertIn(value, run.stdout)
            del self.scope["brief"]["targets"]["乙"]
            run = preview()
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("对标", run.stderr)
            del self.scope["brief"]
            run = preview()
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("brief", run.stderr)

    def test_corroboration_needs_independent_direct_sources_per_product(self):
        evidence = self.doc["evidence"]
        self.row["crosscheck"]["state"] = "交叉印证"
        for ref, new in (("E1", "E3"), ("E2", "E4")):
            evidence[ref]["origin"] = ref
            evidence[new] = dict(evidence[ref], origin=new, source=new + ".pdf", kind="文档")
            self.row["refs"].append(new)
        review.validate(self.doc)
        for patch in (dict(origin=" E2 "), dict(kind="宣传")):
            with self.subTest(patch=patch), self.assertRaisesRegex(ValueError, "独立来源"):
                doc = deepcopy(self.doc)
                doc["evidence"]["E4"].update(patch)
                review.validate(doc)
        # 假设不要求直接依据，但不能用甲的两份材料替乙做交叉印证。
        self.row["refs"] = ["E1", "E3"]
        self.row["layers"]["结构层"]["refs"] = ["E1"]
        with self.assertRaisesRegex(ValueError, "独立来源"):
            review.validate(self.doc)

    def test_unresolved_conflict_cannot_be_an_observation(self):
        for state in ("冲突", "不足"):
            with self.subTest(state=state):
                self.row["crosscheck"]["state"] = state
                self.row["status"] = "证据不足"
                review.validate(self.doc)
                self.row["status"] = "观察"
                with self.assertRaisesRegex(ValueError, "冲突|缺口"):
                    review.validate(self.doc)

    def test_layer_must_cite_measured_dimension_and_both_sides(self):
        case = test_rubric.RubricTest()
        case.setUp()
        layer = dict(why="重选展览增加一次操作", refs=["Arun", "Brun"], metrics=["effort"])
        case.row["layers"] = {"结构层": layer}
        review.validate(case.doc)
        body = "".join(Page(build(case.doc, [], "", "")).texts)
        self.assertIn("结构层 · 操作效率", body)
        self.assertIn(layer["why"] + "（Arun、Brun）", body)
        for patch in (dict(metrics=["feedback"]), dict(refs=["Arun", "Bimg"])):
            with self.subTest(patch=patch), self.assertRaisesRegex(ValueError, "结构层"):
                case.row["layers"]["结构层"] = dict(layer, **patch)
                review.validate(case.doc)
        case.row["layers"]["结构层"] = layer
        case.metrics["effort"]["B"] = dict(refs=["Brun"], unknown="未记录中间操作")
        with self.assertRaisesRegex(ValueError, "未知"):
            review.validate(case.doc)
        del layer["metrics"]
        review.validate(case.doc)

    def test_unscored_walk_keeps_the_path_without_empty_score_sections(self):
        case = test_rubric.RubricTest()
        case.setUp()
        case.checks.clear()
        del case.row["assessment"]
        review.validate(case.doc)
        html = build(case.doc, [], "", "")
        self.assertIn('id="journey"', html)
        self.assertIn(case.row["walk"]["question"], html)
        self.assertNotIn('href="#heatmap"', html)
        self.assertNotIn('id="heatmap"', html)
        self.assertNotIn("有综合分", html)

    def test_full_record_requires_design_but_legacy_still_renders(self):
        for field in ("baseline", "signal"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "design"):
                doc = deepcopy(self.doc)
                del doc["findings"]["F1"]["design"][field]
                review.validate(doc)
        for field in ("crosscheck", "layers", "design"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                doc = deepcopy(self.doc)
                del doc["findings"]["F1"][field]
                review.validate(doc)
        for field in ("crosscheck", "layers", "design"):
            del self.row[field]
        del self.scope["brief"]
        review.validate(self.doc)
        body = "".join(Page(build(self.doc, [], "", "")).texts)
        self.assertIn(self.row["verify"], body)
        self.assertNotIn("对标依据与边界", body)

    def test_analysis_and_validation_are_literal_report_text(self):
        brief = self.scope["brief"]
        layer = self.row["layers"]["结构层"]
        check, design = self.row["crosscheck"], self.row["design"]
        for obj, key in ((brief, "basis"), (check, "note"), (layer, "why"), (design, "signal")):
            obj[key] += ' <b>&"' + key + '"</b>'
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        body = "".join(Page(html).texts)
        for value in (brief["basis"], brief["targets"]["乙"]["limit"], check["state"],
                      check["note"], "结构层", layer["why"], "E1、E2",
                      *(v for v in design.values() if isinstance(v, str))):
            self.assertIn(value, body)
            if "<b>" in value:
                self.assertNotIn(value, html)


if __name__ == "__main__":
    unittest.main()
