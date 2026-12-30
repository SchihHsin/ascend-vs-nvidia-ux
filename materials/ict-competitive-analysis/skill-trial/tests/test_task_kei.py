"""v0.3 任务指标：仅用公开画面和文档的合成样例，不涉及真实硬件。"""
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
from deck_html import score_line, step_line
from deck_scores import score_slides


class TaskKeiTest(unittest.TestCase):
    def setUp(self):
        task = "核对样例版本"
        self.checks = {
            "discover": dict(name="样例入口", evidence="画面", items=["首屏有样例入口"]),
            "compatibility": dict(dimension="版本适配", name="前提", evidence="文档",
                                  items=["列出支持版本", "列出依赖版本"]),
        }
        self.step = dict(task=task, success="找到样例并确定依赖", checks=self.checks)
        self.plan = dict(version="0.3", role="新手", goal="核对样例是否适用", steps={"F1": self.step},
                         model=dict(name="样例适用性", reason="决定是否在入口提示版本"))
        stage = dict(name="核对版本", touchpoints=["F1"], flow=["打开教程", "阅读前提"],
                     pain="未标注依赖版本", opportunity="列出兼容版本")
        scope = dict(role="新手", conditions="只读，无设备", products=["A", "B"], tasks=[task],
                     decision="入口是否要提示版本", acceptance="不运行程序", exclude=[],
                     journey=dict(stages=[stage]), rubric=self.plan)
        evidence, paths = {}, {}
        self.metrics = {k: {} for k in self.checks}
        for p in scope["products"]:
            img, doc = p + "img", p + "doc"
            paths[p] = [img, doc]
            common = dict(product=p, task=task, source="合成", date="样例", context="公开",
                          location="前提", observed="入口和版本")
            evidence[img] = dict(common, kind="截图")
            evidence[doc] = dict(common, kind="文档")
            self.metrics["discover"][p] = dict(refs=[img], values=[True], note="首屏可见")
            self.metrics["compatibility"][p] = dict(refs=[doc], values=[True, p == "A"], note="依赖表")
        self.row = dict(task=task, refs=list(evidence), status="假设", claim="能找到样例",
                        impact="版本可能不匹配", condition="只读", advice="明确版本",
                        fallback="给出查询办法", verify="核对文档", walk=dict(question="能否用？", paths=paths),
                        assessment=dict(version="0.3", step="F1", condition="公开资料", metrics=self.metrics))
        self.doc = dict(synthetic=True, scope=scope, evidence=evidence, findings={"F1": self.row})

    def test_deck_keeps_scores_visible_without_turning_missing_data_into_zero(self):
        review.validate(self.doc)
        profile = journey.profile(self.doc)
        selected = {"F1": {}}
        summary = score_line(self.doc, selected, profile)
        self.assertIn("1/1", summary)
        self.assertIn("B 75.0", summary)
        self.assertIn("A 100.0", step_line(self.doc, self.row))

        def chart():
            return "".join(score_slides(self.doc, selected, journey.profile(self.doc),
                                        lambda part, title, content, foot: content, ""))

        self.assertIn("整程总分", chart())
        self.metrics["compatibility"]["B"] = dict(refs=["Bdoc"], unknown="版本 <未核实>")
        review.validate(self.doc)
        self.assertNotIn('class="ks-total"', chart())
        self.assertIn("不计算整程总分", chart())
        self.assertIn("版本 &lt;未核实&gt;", chart())
        self.assertIn("本步不计分", step_line(self.doc, self.row))
        self.assertIn("0/1", score_line(self.doc, selected, journey.profile(self.doc)))

    def test_dynamic_composite_weights_dimensions_not_checks_or_flow(self):
        review.validate(self.doc)
        result = journey.profile(self.doc)
        self.assertEqual(result["stages"][0]["totals"], {"A": 100, "B": 75})
        self.assertEqual(rubric.checkpoint_summary(self.doc, result)["passed"], {"A": 3, "B": 2})
        self.doc["scope"]["journey"]["stages"][0]["flow"].append("回查版本")
        self.assertEqual(journey.profile(self.doc), result)
        del self.checks["discover"], self.metrics["discover"]
        review.validate(self.doc)
        self.assertEqual(ux_metrics.assess(self.doc, self.row)["totals"], {"A": 100, "B": 50})

    def test_not_limited_to_six_dimensions(self):
        for i in range(7):
            self.checks[f"part{i}"] = dict(name=f"核验项{i}", dimension=f"维度{i}",
                                            evidence="画面", items=[f"项目{i}可见"])
            self.metrics[f"part{i}"] = deepcopy(self.metrics["discover"])
        review.validate(self.doc)
        self.assertEqual(ux_metrics.assess(self.doc, self.row)["common"], 9)

    def test_main_stages_have_equal_weight_and_gaps_break_the_curve(self):
        route = self.doc["scope"]["journey"]
        for key in ("F2", "F3", "F4", "F5"):
            self.plan["steps"][key] = deepcopy(self.step)
            row = self.doc["findings"][key] = deepcopy(self.row)
            row["assessment"]["step"] = key
            if key in ("F2", "F5"):
                for result in row["assessment"]["metrics"]["discover"].values():
                    result["values"] = [False]
        stages = route["stages"]
        stages[0]["touchpoints"].append("F2")
        stages.extend(dict(stages[0], name=key, touchpoints=[key]) for key in ("F3", "F4"))
        route["cross"] = ["F5"]
        review.validate(self.doc)
        partial = score_line(self.doc, ["F1"], journey.profile(self.doc))
        self.assertIn("不计算整程总分", partial)
        self.assertNotIn("A 100.0", partial)
        charts = score_slides(self.doc, ["F1"], journey.profile(self.doc),
                              lambda part, title, content, foot: content, "")
        self.assertNotIn('class="ks-total"', "".join(charts))
        totals = journey.profile(self.doc)["totals"]
        self.assertAlmostEqual(totals["A"], (75+100+100)/3)
        self.assertAlmostEqual(totals["B"], (50+75+75)/3)
        html = build(self.doc, [], "", "")
        self.assertEqual(html.count('<line x1='), 4)
        self.assertIn('href="#kei-proof"', html)
        self.assertIn('id="kei-stage-1"', html)
        self.assertIn('href="#kei-stage-1"', html)
        self.assertIn(self.plan["model"]["reason"], html)
        self.doc["findings"]["F3"]["assessment"]["metrics"]["discover"]["B"] = dict(
            refs=["Bimg"], unknown="无法核对")
        review.validate(self.doc)
        self.assertIsNone(journey.profile(self.doc)["totals"])
        html = build(self.doc, [], "", "")
        self.assertNotIn('<line x1=', html)
        self.assertNotIn('href="#kei-proof"', html)
        self.assertIn('href="#kei-stage-2"', html)

    def test_named_dimension_is_consistent_in_explanation_and_report(self):
        self.row["layers"] = {"范围层": dict(refs=["Adoc", "Bdoc"], metrics=["compatibility"], why="适用版本")}
        review.validate(self.doc)
        for text in ("\n".join(review.render(self.doc)), build(self.doc, [], "", "")):
            self.assertIn("范围层 · 版本适配", text)
            self.assertNotIn("范围层 · compatibility", text)

    def test_unknown_withholds_composite_for_both_sides(self):
        self.metrics["compatibility"]["B"] = dict(refs=["Bdoc"], unknown="文档没有对应版本")
        review.validate(self.doc)
        result = ux_metrics.assess(self.doc, self.row)
        self.assertIsNone(result["totals"])
        self.assertIsNone(result["results"]["compatibility"]["B"]["score"])
        self.assertEqual(result["results"]["discover"]["B"]["score"], 100)
        self.assertNotIn("至少 3 个维度", build(self.doc, [], "", ""))

    def test_qualitative_step_requires_reason_and_no_assessment(self):
        self.checks.clear()
        with self.assertRaises(ValueError):
            rubric.validate_plan(self.plan)
        self.step["qualitativeReason"] = "只研究定位"
        self.assertEqual(rubric.preview(self.plan)["steps"][0]["qualitativeReason"], "只研究定位")
        with self.assertRaises(ValueError):
            review.validate(self.doc)
        del self.row["assessment"]
        review.validate(self.doc)
        self.assertIsNone(journey.profile(self.doc)["stages"][0]["totals"])

    def test_rejects_missing_model_version_drift_unplanned_inputs_and_wrong_evidence(self):
        for mode in ("缺模型", "缺理由", "版本不符", "无维度名", "伪造路径", "跨维度重复项",
                     "不匹配的证据", "预填分数", "维度键注入"):
            doc = deepcopy(self.doc)
            plan = doc["scope"]["rubric"]
            checks = plan["steps"]["F1"]["checks"]
            check = checks["compatibility"]
            assessment = doc["findings"]["F1"]["assessment"]
            if mode == "缺模型":
                del plan["model"]
            elif mode == "缺理由":
                plan["model"]["reason"] = " "
            elif mode == "版本不符":
                assessment["version"] = "0.2"
            elif mode == "无维度名":
                del check["dimension"]
            elif mode == "伪造路径":
                check["dimension"] = "任务连续性"
            elif mode == "跨维度重复项":
                check["items"][0] = checks["discover"]["items"][0]
            elif mode == "不匹配的证据":
                check["evidence"] = "路径"
            elif mode == "预填分数":
                check["score"] = 70
            else:
                checks["<script>"] = checks.pop("compatibility")
                assessment["metrics"]["<script>"] = assessment["metrics"].pop("compatibility")
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                review.validate(doc)

    def test_user_dimension_text_is_plain_text_in_html(self):
        label = "<版本>&兼容性"
        self.checks["compatibility"]["dimension"] = label
        review.validate(self.doc)
        page = build(self.doc, [], "", "")
        self.assertIn(escape(label), page)
        self.assertNotIn(label, page)


if __name__ == "__main__":
    unittest.main()
