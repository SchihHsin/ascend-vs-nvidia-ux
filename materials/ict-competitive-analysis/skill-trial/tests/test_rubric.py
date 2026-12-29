"""无领域模板的合成旅程：检查预约展览的只读流程，不涉及真实用户。"""
from copy import deepcopy
from html import escape
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agents/skills/competitive-analysis/scripts"))
import journey
import review
import rubric
import ux_metrics
from report_html import build


class RubricTest(unittest.TestCase):
    def setUp(self):
        role, task = "美术馆访客", "查找午间场次"
        self.checks = {
            "discover": dict(name="场次入口", evidence="画面", items=["日期可见", "时间可见"]),
            "effort": dict(name="查看场次操作数", evidence="路径", count="actions"),
            "continuity": dict(name="沿用展览", evidence="路径", items=["无须重选展览"]),
        }
        self.step = dict(task=task, success="看到指定展览的午间余票", checks=self.checks)
        self.plan = dict(version="0.2", role=role, goal="确认是否有票", steps={"F1": self.step})
        stage = dict(name="选场", touchpoints=["F1"], flow=["打开场次", "查看余票"],
                     pain="需要重选展览", opportunity="保留选择")
        scope = dict(decision="是否保留展览", role=role, conditions="同一展览，未登录",
                     acceptance="不提交预约", products=["A", "B"], tasks=[task], exclude=[],
                     journey=dict(stages=[stage], cross=[]), rubric=self.plan)
        evidence, paths = {}, {}
        self.metrics = {k: {} for k in self.checks}
        for p in scope["products"]:
            shot, op = p + "img", p + "run"
            paths[p] = [op]
            common = dict(product=p, task=task, source="合成记录", date="测试",
                          location="日期栏", context="只读", observed="场次可见")
            evidence[shot] = dict(common, kind="截图")
            actions = ["点场次"] if p == "A" else ["点场次", "重选展览"]
            evidence[op] = dict(common, kind="实操", before="展览详情", action="、".join(actions),
                                feedback="显示午间余票", after="场次列表")
            self.metrics["discover"][p] = dict(refs=[shot], values=[True, p == "B"], note="日期栏")
            self.metrics["effort"][p] = dict(refs=[op], events=actions, note="完整操作")
            self.metrics["continuity"][p] = dict(refs=[op], values=[p == "A"], note="展览选择")
        self.row = dict(task=task, refs=list(evidence), status="操作实测", claim="可以选场",
                        impact="可能重复选择", condition="从展览进入", advice="记住展览",
                        fallback="标明展览名", verify="重复走查",
                        walk=dict(question="我能看到午间余票吗？", paths=paths),
                        assessment=dict(version="0.2", step="F1", condition="同一起点",
                                        metrics=self.metrics))
        self.doc = dict(scope=scope, evidence=evidence, findings={"F1": self.row})

    def test_no_domain_required_and_dimensions_not_items_are_equal(self):
        rubric.validate_plan(self.plan)
        review.validate(self.doc)
        scores = ux_metrics.assess(self.doc, self.row)["totals"]
        self.assertAlmostEqual(scores["A"], (50 + 100 + 100) / 3)
        self.assertAlmostEqual(scores["B"], (100 + 800 / 9 + 0) / 3)
        self.assertEqual(journey.profile(self.doc)["stages"][0]["totals"], scores)

    def checkpoint_counts(self):
        review.validate(self.doc)
        return rubric.checkpoint_summary(self.doc, journey.profile(self.doc))

    def test_checkpoint_counts_only_main_route_booleans(self):
        self.doc["scope"]["journey"]["cross"].append("F2")
        self.plan["steps"]["F2"] = deepcopy(self.step)
        extra = self.doc["findings"]["F2"] = deepcopy(self.row)
        extra["assessment"]["step"] = "F2"
        self.metrics["continuity"]["B"]["values"] = [True]
        self.assertEqual(self.checkpoint_counts(), dict(passed={"A": 2, "B": 3}, known=3, planned=3))
        page = build(self.doc, [], "", "")
        self.assertNotIn('class="coverage-item"', page)
        self.assertIn('href="#score-F1"', page)

    def test_journey_shows_rollup_and_step_scores_before_raw_records(self):
        second = deepcopy(self.row)
        second["assessment"]["step"] = "F2"
        self.doc["findings"]["F2"] = second
        self.plan["steps"]["F2"] = deepcopy(self.step)
        self.doc["scope"]["journey"]["stages"][0]["touchpoints"].append("F2")
        for p in ("A", "B"):
            ref = p + "next"
            self.doc["evidence"][ref] = dict(self.doc["evidence"][p + "run"], before="场次列表")
            second["refs"].append(ref)
            second["walk"]["paths"][p] = [ref]
            for mid in ("effort", "continuity"):
                second["assessment"]["metrics"][mid][p]["refs"] = [ref]
        self.metrics["discover"]["B"] = dict(refs=["Bimg"], unknown="日期被遮挡")
        review.validate(self.doc)
        page = build(self.doc, [], "", "")
        main, proof = page.split('<details class="appendix">')
        self.assertEqual(main.count('class="coverage-item"'), 2)
        self.assertIn("4 / 6 项", main)
        self.assertIn("75.0%", main)
        self.assertIn("50.0%", main)
        self.assertIn('class="score-strip"', main)
        self.assertIn("未知", main)
        self.assertLess(main.index('id="journey"'), main.index('id="finding-F1"'))
        self.assertIn('id="score-F1"', proof)
        self.assertNotIn("<details", main)

        # 分产品写行为只能改变路径说明，不能使 KEI、汇总和可回查依据消失。
        self.doc["scope"]["journey"]["stages"][0]["flow"] = {
            "A": ["打开场次", "查看余票"], "B": ["打开场次", "重选展览", "查看余票"]}
        review.validate(self.doc)
        split = build(self.doc, [], "", "")
        self.assertEqual(split.count('class="jrn-rl">用户行为'), 2)
        self.assertEqual(page.split('class="jrn-rl">用户行为', 1)[0],
                         split.split('class="jrn-rl">用户行为', 1)[0])
        self.assertEqual(page.split('class="jrn-rl">KEI', 1)[1],
                         split.split('class="jrn-rl">KEI', 1)[1])

    def test_checkpoint_counts_share_denominator_and_keep_unknowns_in_plan(self):
        self.metrics["discover"]["B"] = dict(refs=["Bimg"], unknown="日期被遮挡")
        self.assertEqual(self.checkpoint_counts(), dict(passed={"A": 1, "B": 0}, known=1, planned=3))
        self.metrics["continuity"]["A"] = dict(refs=["Arun"], unknown="无法确认是否自动重选")
        self.assertEqual(self.checkpoint_counts(), dict(passed={"A": 0, "B": 0}, known=0, planned=3))

    def test_no_checkpoint_summary_for_counts_only_qualitative_or_legacy(self):
        for dimension in ("discover", "continuity"):
            del self.metrics[dimension], self.checks[dimension]
        self.assertIsNone(self.checkpoint_counts())
        self.checks.clear()
        del self.row["assessment"]
        self.assertIsNone(self.checkpoint_counts())
        del self.doc["scope"]["rubric"]
        self.doc["scope"]["journey"]["domain"] = "developer"
        self.assertIsNone(self.checkpoint_counts())

    def test_annotation_does_not_change_the_path_or_scores(self):
        before = journey.profile(self.doc)
        self.doc["evidence"]["Aimg"]["annotation"] = dict(mode="模拟指引", label="看场次", x=20, y=30)
        self.doc["evidence"]["Brun"]["annotation"] = dict(mode="实操", label="点场次", x=42, y=80)
        review.validate(self.doc)
        self.assertEqual(before, journey.profile(self.doc))
        self.doc["synthetic"] = True
        self.row["status"] = "假设"
        with self.assertRaisesRegex(ValueError, "标注"):
            review.validate(self.doc)

    def test_switches_use_the_same_fixed_scale(self):
        self.checks["effort"].update(count="switches", name="工具切换数")
        self.metrics["effort"]["A"]["events"] = []
        self.metrics["effort"]["B"]["events"] = ["主站转票务系统", "票务系统回主站"]
        scores = ux_metrics.assess(self.doc, self.row)["results"]["effort"]
        self.assertEqual([scores[p]["score"] for p in ("A", "B")], [100, 50])

    def test_six_dimensions_no_longer_hit_the_legacy_five_item_cap(self):
        for key, item in (("understand", "有余票单位"), ("feedback", "有选中标记"),
                          ("recovery", "无票时有换场入口")):
            self.checks[key] = dict(name=item, evidence="画面", items=[item])
            self.metrics[key] = {p: dict(refs=[p + "img"], values=[True], note=item)
                                 for p in ("A", "B")}
        review.validate(self.doc)
        result = ux_metrics.assess(self.doc, self.row)
        self.assertEqual(result["common"], 6)
        self.assertAlmostEqual(result["totals"]["A"], 550 / 6)
        self.metrics["recovery"]["A"] = dict(refs=["Aimg"], unknown="未见无票状态")
        self.assertIsNone(ux_metrics.assess(self.doc, self.row)["totals"])
        self.metrics["recovery"] = {"exclude": "取证后想移除缺失项"}
        with self.assertRaises(ValueError):
            ux_metrics.assess(self.doc, self.row)

    def test_partial_or_qualitative_steps_have_no_composite(self):
        self.metrics["continuity"]["B"] = dict(refs=["Brun"], unknown="无法确认是否自动重选")
        for mode in ("未知", "少于三维", "定性"):
            if mode == "少于三维":
                del self.metrics["continuity"], self.checks["continuity"]
            elif mode == "定性":
                self.checks.clear()
                del self.row["assessment"]
            with self.subTest(mode=mode):
                review.validate(self.doc)
                self.assertIsNone(journey.profile(self.doc)["stages"][0]["totals"])
                build(self.doc, [], "", "合成")

    def test_html_escapes_per_task_labels_and_checks(self):
        name, item = "<场次>&入口", "日期<起始>"
        self.checks["discover"].update(name=name, items=[item, "时间可见"])
        review.validate(self.doc)
        page = build(self.doc, [], "", "合成")
        for value in (name, item):
            self.assertIn(escape(value), page)
            self.assertNotIn(value, page)

    def test_rejects_invented_dimensions_anchors_and_wrong_proof(self):
        for key, patch in (("effort", dict(worst=2)), ("effort", dict(count="minutes")),
                           ("continuity", dict(evidence="画面")), ("discover", dict(items=[])),
                           ("discover", dict(items=["日期", "日期"])),
                           ("discover", dict(items=["无须重选展览"])), ("other", {})):
            plan = deepcopy(self.plan)
            plan["steps"]["F1"]["checks"][key] = dict(self.checks.get(key, self.checks["discover"]), **patch)
            with self.subTest(key=key, patch=patch), self.assertRaises(ValueError):
                rubric.validate_plan(plan)

    def test_rejects_misbound_or_missing_records(self):
        for label, change in (
            ("角色不同", lambda d: d["scope"].update(role="策展人")),
            ("对象不同", lambda d: d["scope"]["rubric"].update(products=["A", "C"])),
            ("遗漏触点", lambda d: d["scope"]["rubric"].update(order=["F2"])),
            ("任务不同", lambda d: d["scope"]["rubric"]["steps"]["F1"].update(task="查展览")),
            ("错用计划", lambda d: d["findings"]["F1"]["assessment"].update(step="F2")),
            ("漏评", lambda d: d["findings"]["F1"].pop("assessment")),
            ("漏维度", lambda d: d["findings"]["F1"]["assessment"]["metrics"].pop("effort")),
        ):
            doc = deepcopy(self.doc)
            change(doc)
            with self.subTest(label=label), self.assertRaises(ValueError):
                review.validate(doc)

    def test_path_and_product_boundaries_cannot_be_bypassed(self):
        self.doc["evidence"]["other"] = deepcopy(self.doc["evidence"]["Arun"])
        self.row["refs"].append("other")
        for ref in ("Aimg", "Brun", "other"):
            self.metrics["continuity"]["A"]["refs"] = [ref]
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                review.validate(self.doc)

    def test_changed_criteria_require_new_scope_approval(self):
        previous = deepcopy(self.doc)
        self.checks["discover"]["items"][0] = "日期和星期可见"
        with self.assertRaises(ValueError):
            review.compare(previous, self.doc, {"F1"}, False)

    def test_synthetic_walk_cannot_be_reported_as_product_observation(self):
        self.doc["synthetic"] = True
        with self.assertRaises(ValueError):
            review.validate(self.doc)
        self.row["status"] = "假设"
        review.validate(self.doc)
        page = build(self.doc, [], "", "")
        self.assertIn("合成演示 · 非产品实测", page)
        self.assertNotIn("实操", page)
        self.assertNotIn("点击触点查看原图", page)

    def test_plan_preview_has_calculation_rules_but_no_results(self):
        before = deepcopy(self.plan)
        summary = rubric.preview(self.plan)
        self.assertEqual(self.plan, before)
        self.assertEqual(len(summary["steps"][0]["checks"]), 3)
        for spec in summary["steps"][0]["checks"]:
            self.assertNotIn("score", spec)
            self.assertIn("rule", spec)


if __name__ == "__main__":
    unittest.main()
