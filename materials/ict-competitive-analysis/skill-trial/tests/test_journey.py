"""旅程的连续性、证据边界和分层复算。所有记录合成于内存，不是产品实测。"""
from copy import deepcopy
from contextlib import redirect_stderr
from html import unescape
from io import StringIO
import json
from pathlib import Path
import re
import sys
import unittest


ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agents/skills/competitive-analysis/scripts"))
import journey
import review
from report_html import build


class JourneyTest(unittest.TestCase):
    def setUp(self):
        self.stages = [
            {"name": "逐跳核对", "flow": ["看首跳", "看次跳"], "pain": "要重新选择",
             "opportunity": "提供接续入口", "touchpoints": ["F1", "F2"]},
            {"name": "复核", "flow": ["看末跳"], "pain": "不易定位",
             "opportunity": "高亮目标", "touchpoints": ["F3"]},
        ]
        self.route = {"domain": "ops", "stages": self.stages, "cross": ["F4"]}
        self.findings, self.evidence = {}, {}
        tasks = ["首跳", "次跳", "末跳", "全局搜索"]
        self.doc = {
            "scope": {"decision": "核对端口", "role": "值班人员", "conditions": "同一拓扑",
                      "acceptance": "按顺序核对", "products": ["A", "B"], "tasks": tasks,
                      "exclude": [], "journey": self.route},
            "findings": self.findings, "evidence": self.evidence,
        }
        # 故意打乱存放顺序，检查按阶段定义而非 JSON 键顺序串起前后状态。
        for i in (2, 4, 1, 3):
            task = tasks[i - 1]
            paths, refs = {}, []
            metrics = {"G04": {}, "G11": {}, "O03": {}}
            if i == 1:
                metrics["G05"] = {}  # 多一项，阶段应按触点而非逐指标平均
            for p in ("A", "B"):
                op, shot = f"{p}{i}", f"{p}{i}S"
                paths[p] = [op]
                refs.extend([op, shot])
                source = dict(product=p, task=task, source="合成记录", location=task,
                              date="测试", context="只读", observed="已打开端口")
                self.evidence[shot] = dict(source, kind="截图")
                self.evidence[op] = dict(source, kind="实操", action="点击端口",
                                         feedback="端口选中", after=f"{p}状态{i}",
                                         before=f"{p}状态{i - 1}" if i != 4 else "独立入口")
                metrics["G04"][p] = dict(refs=[op], note="一次操作", events=["点击端口"])
                metrics["G11"][p] = dict(refs=[op], note="测试直达", values=[i == 1])
                shown = i == 1 or (i == 2 and p == "B")
                metrics["O03"][p] = dict(refs=[shot], note="测试字段", values=[shown] * 4)
                if i == 1:
                    metrics["G05"][p] = dict(refs=[op], note="同一工具", events=[])
            self.findings[f"F{i}"] = {
                "task": task, "status": "操作实测", "refs": refs, "claim": "能选中",
                "impact": "影响查找", "condition": "只读", "advice": "优先展示",
                "fallback": "保留列表", "verify": "重复操作",
                "walk": {"question": f"我能核对{task}吗？", "paths": paths},
                "assessment": {"version": "0.1", "domain": "ops",
                               "condition": "相同起点", "metrics": metrics},
            }

    def result(self):
        review.validate(self.doc)
        return journey.profile(self.doc)

    def test_developer_main_journey_and_learning_subjourney(self):
        stages = journey.plan("developer")["stages"]
        self.assertEqual(len(stages), 7)
        self.assertEqual(stages[1]["name"], "上手引导")
        self.assertEqual(len(stages[1]["touchpoints"]), 5)

    def test_short_paths_are_flagged_not_expanded_or_scored(self):
        baseline = self.result()
        self.stages[0]["flow"] = {"B": ["点开端口", "权限不足，停止"],
                                  "A": ["选告警", "打开端口", "返回拓扑", "沿连线查对端"]}
        self.assertEqual(self.result(), baseline)
        warnings = StringIO()
        with redirect_stderr(warnings):
            journey.check_flow_depth(self.doc)
        self.assertIn("逐跳核对 · B（2 条）", warnings.getvalue())
        self.assertNotIn("逐跳核对 · A", warnings.getvalue())
        self.assertIn("复核（1 条）", warnings.getvalue())
        self.assertEqual(len(self.stages[0]["flow"]["B"]), 2)

    def test_flow_rows_follow_product_order_without_truncation(self):
        shared = build(self.doc, [], "", "合成")
        self.assertEqual(shared.count('class="jrn-rl">用户行为'), 1)
        self.stages[0]["flow"] = {"B": ["选另一个设备", "无权限"],
                                  "A": ["看告警", "点设备", "退回", "改选端口", "看时间", "比对", "另查 <日志>"]}
        self.result()
        page = build(self.doc, [], "", "合成")
        self.assertEqual(page.count('class="jrn-rl">用户行为'), 2)
        self.assertLess(page.index("退回"), page.index("另查 &lt;日志&gt;"))
        self.assertLess(page.index("另查 &lt;日志&gt;"), page.index("选另一个设备"))
        self.assertEqual(page.count('class="jrn-node">看末跳'), 2)
        self.assertEqual(page.count('class="jrn-node">'), 11)

    def test_rejects_missing_unknown_or_empty_product_flows(self):
        for flow in ([], {}, {"A": ["选择"]}, {"A": ["选择"], "B": []},
                     {"A": ["选择"], "B": [" "]}, {"A": ["选择"], "C": ["另查"]}):
            with self.subTest(flow=flow), self.assertRaisesRegex(ValueError, "flow"):
                self.stages[0]["flow"] = flow
                review.validate(self.doc)

    def test_notes_grow_independently_and_no_finding_is_not_fabricated(self):
        baseline = self.result()
        stage = self.stages[0]
        stage["pain"] = [f"第 {i} 个 <问题>" for i in range(5)]
        stage["opportunity"] = ["明确方向", "记录端口"]
        self.stages[1]["opportunity"] = []
        self.assertEqual(baseline, self.result())
        page = build(self.doc, [], "", "")
        self.assertEqual(page.count("个 &lt;问题&gt;</li>"), 5)
        self.assertIn("<li>明确方向</li><li>记录端口</li>", page)
        self.assertIn("暂无可确认的机会点", page)
        for malformed in (None, " ", ["a", " "], [42], {"a": "b"}):
            stage["pain"] = malformed
            with self.assertRaises(ValueError):
                self.result()

    def test_walk_metadata_uses_only_authorized_images_without_changing_scores(self):
        from journey_html import stage_map
        baseline = self.result()
        self.stages[0]["flow"] = {
            "A": [dict(text="返回 <列表>", kind="回退", focus="返回",
                       frames=[dict(ref="A1S", note='"><input>', box=[1, 2, 5, 7], crop=[0, 0, 12, 10.5]),
                               dict(ref="A2S")])],
            "B": ["打开设备", dict(text="选端口", kind="选择", frames=[dict(ref="B2S")])]}
        result = self.result()
        self.assertEqual(baseline, result)
        self.assertNotIn("data-walk=", stage_map(self.doc, result, {}, {}))
        page = stage_map(self.doc, result, {"A1S": (1, None), "B2S": (2, None)}, {})
        self.assertIn("<strong>返回</strong> &lt;列表&gt;", page)
        self.assertNotIn("<input>", page)
        config, = re.findall('data-walk="([^"]+)"', page)
        paths = json.loads(unescape(config))["paths"]
        self.assertEqual([[(f["ref"], f["target"]) for f in p["frames"]] for p in paths],
                         [[("A1S", "finding-F1")], [("B2S", "finding-F2")]])
        self.assertEqual(page.count('aria-haspopup="dialog"'), 4)

    def test_frame_validation_rejects_wrong_product_stage_or_geometry(self):
        for ref in ("B1S", "A3S", "wrong"):
            self.stages[0]["flow"] = {"A": [dict(text="选择", kind="选择", frames=[dict(ref=ref)])],
                                      "B": ["打开"]}
            with self.assertRaises(ValueError):
                self.result()
        for frame in (dict(box=[0, 0, 3, 4], crop=[0, 0, 2, 4]), dict(box=[0, 0, True, 3]),
                      dict(opens=True), dict(box=[0, 0, 1, 2], previousBox=[0, 2, 1, 1])):
            self.stages[0]["flow"] = [dict(text="打开", kind="选择", frames=[dict(ref="A1S", **frame)])]
            with self.assertRaises(ValueError):
                self.result()

    def test_ordered_cards_match_stages_and_curve_with_drill_down(self):
        self.findings["F2"]["walk"]["paths"] = {"B": ["B2"], "A": ["A2"]}
        self.findings["F2"]["walk"]["question"] = "能核对 <端口> 吗？"
        self.result()
        page = build(self.doc, [], "", "合成")
        self.assertIn('href="#child-1"', page)
        self.assertIn("能核对 &lt;端口&gt; 吗？", page)
        self.assertEqual(page.count('<line x1='), 2)
        self.assertLess(page.index('id="finding-F1"'), page.index('id="finding-F2"'))
        self.assertLess(page.index('data-ref="A2S"'), page.index('data-ref="B2S"'))
        self.assertIn("A · 33.3 分", page)
        self.assertIn("B · 66.7 分", page)

    def test_no_interpolation_over_unscored_stage(self):
        self.stages[0]["touchpoints"] = ["F1"]
        self.stages.insert(1, dict(self.stages[0], name="检查缺口", touchpoints=["F2"]))
        self.findings["F2"]["assessment"]["metrics"]["G11"]["A"] = {
            "refs": ["A2"], "unknown": "未检查全部入口"}
        self.result()
        page = build(self.doc, [], "", "合成")
        self.assertNotIn('<line x1=', page)
        self.assertEqual(page.count('<i class="jrn-dot"'), 4)
        self.assertIn("单项 · 完成任务的操作步数 100", page)

    def test_equal_point_weights_and_independent_cross_cutting_item(self):
        result = self.result()
        self.assertEqual(result["cross"], ["F4"])
        first, second = result["stages"]
        self.assertEqual(first["touchpoints"], ["F1", "F2"])
        self.assertEqual(second["touchpoints"], ["F3"])
        self.assertAlmostEqual(result["points"]["F2"]["totals"]["A"], 100 / 3)
        self.assertAlmostEqual(first["totals"]["A"], 200 / 3)
        self.assertAlmostEqual(first["totals"]["B"], 250 / 3)
        self.assertAlmostEqual(second["totals"]["B"], 100 / 3)
        del self.findings["F4"]["assessment"]
        self.assertEqual(self.result()["stages"], result["stages"])

    def test_unknown_or_missing_assessment_leaves_a_gap_only_in_affected_stage(self):
        f = self.findings["F2"]
        f["assessment"]["metrics"]["G11"]["A"] = {"refs": ["A2"], "unknown": "入口未查全"}
        for mode in ("未知", "未评分"):
            if mode == "未评分":
                del f["assessment"]
            with self.subTest(mode=mode):
                result = self.result()
                self.assertIsNone(result["points"]["F2"]["totals"])
                self.assertIsNone(result["stages"][0]["totals"])
                self.assertIsNotNone(result["stages"][1]["totals"])

    def test_paths_must_belong_to_the_current_product_and_point(self):
        for path in ([], ["B2"], ["A1"], ["NO_MATCH"]):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.findings["F2"]["walk"]["paths"]["A"] = path
                review.validate(self.doc)

    def test_rejects_a_jump_within_and_between_stages(self):
        for ref in ("A2", "B3"):
            doc = deepcopy(self.doc)
            doc["evidence"][ref]["before"] = "跳过前一步"
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                review.validate(doc)

    def test_screenshots_support_reconstruction_not_live_walk(self):
        for f in self.findings.values():
            f["status"] = "观察"
            del f["assessment"]
            f["refs"] = [r for r in f["refs"] if r.endswith("S")]
            f["walk"]["paths"] = {self.evidence[r]["product"]: [r] for r in f["refs"]}
        for point in self.result()["points"].values():
            self.assertEqual(point["modes"], {"A": "资料还原", "B": "资料还原"})
            self.assertIsNone(point["totals"])
        self.evidence["A1doc"] = dict(self.evidence["A1S"], kind="文档", location="章节一")
        self.findings["F1"]["refs"].append("A1doc")
        self.findings["F1"]["walk"]["paths"]["A"].append("A1doc")
        self.result()
        self.assertIn("截图：首跳；文档：章节一", build(self.doc, [], "", "合成"))

    def test_keeps_action_scores_bound_to_this_run(self):
        self.evidence["A2other"] = deepcopy(self.evidence["A2"])
        f = self.findings["F2"]
        f["refs"].append("A2other")
        f["assessment"]["metrics"]["G11"]["A"]["refs"] = ["A2other"]
        with self.assertRaises(ValueError):
            review.validate(self.doc)

    def test_video_timeline_cannot_overlap_or_change_source(self):
        for i in range(1, 4):
            self.findings[f"F{i}"]["status"] = "观察"
            self.evidence[f"A{i}"].update(kind="视频", seconds=[3*i, 3*i+1, 3*i+2])
        self.assertEqual(self.result()["points"]["F1"]["modes"], {"A": "视频", "B": "实操"})
        for change in ({"seconds": [4, 5, 6]}, {"source": "另一段录制"}):
            doc = deepcopy(self.doc)
            doc["evidence"]["A2"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                review.validate(doc)

    def test_points_must_be_assigned_exactly_once(self):
        for ids in (["F1"], ["F1", "F2", "F2"], ["F1", "F2", "F3"],
                    ["F1", "F2", "F4"], ["F1", "F2", "F5"]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                self.stages[0]["touchpoints"] = ids
                review.validate(self.doc)

    def test_walk_edit_requires_point_approval_and_stage_edit_requires_rescope(self):
        previous = deepcopy(self.doc)
        self.findings["F2"]["walk"]["question"] = "我能直接找到下一跳吗？"
        with self.assertRaises(ValueError):
            review.compare(previous, self.doc, {"F1"}, False)
        self.assertEqual(review.compare(previous, self.doc, {"F2"}, False), ["F2"])
        self.stages[0]["name"] = "重新定义的核查阶段"
        all_ids = set(self.findings)
        with self.assertRaises(ValueError):
            review.compare(previous, self.doc, all_ids, False)
        self.assertEqual(review.compare(previous, self.doc, all_ids, True), sorted(all_ids))


if __name__ == "__main__":
    unittest.main()
