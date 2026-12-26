"""复核图示字段的计分边界；操作日志和变异输入仅用于测试，非实测。"""
from copy import deepcopy
from html import escape
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[4]
SAMPLE = ROOT / "materials/ict-competitive-analysis/compute-ops/review-v2.json"
sys.path.insert(0, str(ROOT / ".agents/skills/competitive-analysis/scripts"))
import review
import ux_metrics
from report_html import build


class MetricTest(unittest.TestCase):
    def setUp(self):
        self.doc = review.read(SAMPLE)
        self.f = self.doc["findings"]["F2"]
        self.p, self.q = self.doc["scope"]["products"]
        self.metrics = {
            "O03": {
                self.p: {"refs": ["C2"], "note": "两端均列 Switch name、Interface",
                         "values": [True] * 4},
                self.q: {"refs": ["N2"], "note": "两端均列 hostname、interface",
                         "values": [True] * 4},
            },
            "O05": {
                self.p: {"refs": ["C2"], "unknown": "连接状态不代表 PFC 方向"},
                self.q: {"refs": ["N2"], "unknown": "常规收发不代表 PFC 方向"},
            },
            "G09": {"exclude": "本任务只核对端点，不要求判读状态色"},
        }
        self.f["assessment"] = {
            "version": "0.1", "domain": "ops", "condition": "同一跳完整连接详情",
            "metrics": self.metrics,
        }

    def result(self):
        review.validate(self.doc)
        return ux_metrics.assess(self.doc, self.f)

    def add_traffic(self):
        self.metrics["O04"] = {
            self.p: {"refs": ["C2"], "note": "当前浮层两端均未列常规收发",
                     "values": [False, False]},
            self.q: {"refs": ["N2"], "note": "两端均分列 Transmit 和 Receive",
                     "values": [True, True]},
        }

    def add_path(self):
        self.metrics["G04"] = {}
        for product, key, count in ((self.p, "T1", 1), (self.q, "T2", 10)):
            self.doc["evidence"][key] = {
                "product": product, "task": self.f["task"], "kind": "实操",
                "source": "合成测试记录", "location": "完整操作段", "date": "测试",
                "context": "测试用同一起点", "observed": "打开端口详情",
                "before": "拓扑", "action": "查看端口", "feedback": "选中端口",
                "after": "端口详情",
            }
            self.f["refs"].append(key)
            self.metrics["G04"][product] = {
                "refs": [key], "note": "合成测试动作",
                "events": [f"点击第 {i + 1} 个控件" for i in range(count)],
            }

    def test_coverage_excludes_inapplicable_not_unknown(self):
        result = self.result()
        self.assertEqual((result["common"], result["applicable"]), (1, 2))
        self.assertIsNone(result["totals"])
        for product in (self.p, self.q):
            self.assertEqual(result["results"]["O03"][product]["score"], 100)
            self.assertIsNone(result["results"]["O05"][product].get("score"))
        self.metrics["O03"][self.q] = {"refs": ["N2"], "unknown": "未能核清接口"}
        self.assertEqual(self.result()["common"], 0)

    def test_confirmed_absence_is_zero_and_partial_is_proportional(self):
        self.add_traffic()
        self.metrics["O03"][self.p]["values"][0] = False  # 合成缺项
        results = self.result()["results"]
        self.assertEqual(results["O03"][self.p]["score"], 75)
        self.assertEqual(results["O04"][self.p]["score"], 0)
        self.assertEqual(results["O04"][self.q]["score"], 100)

    def test_only_fully_comparable_sets_of_three_or_more_get_totals(self):
        self.add_traffic()
        self.add_path()
        partial = self.result()
        self.assertEqual((partial["common"], partial["applicable"]), (3, 4))
        self.assertIsNone(partial["totals"])
        del self.metrics["O05"]
        totals = self.result()["totals"]
        self.assertAlmostEqual(totals[self.p], 200 / 3)
        self.assertAlmostEqual(totals[self.q], 200 / 3)
        del self.metrics["G04"]
        self.assertIsNone(self.result()["totals"])

    def test_step_anchors_and_floor(self):
        self.add_path()
        self.doc["evidence"]["T2"].update(kind="视频", seconds=[0, 4, 55])
        scores = self.result()["results"]["G04"]
        self.assertEqual(scores[self.p]["score"], 100)
        self.assertEqual(scores[self.q]["score"], 0)
        self.metrics["G04"][self.q]["events"].append("按下回车")
        self.assertEqual(self.result()["results"]["G04"][self.q]["score"], 0)

    def test_zero_tool_switches_requires_a_complete_path(self):
        self.add_path()
        self.metrics["G05"] = self.metrics.pop("G04")
        self.metrics["G05"][self.p]["events"] = []
        self.metrics["G05"][self.q]["events"] = ["控制台→终端", "终端→控制台"]
        result = self.result()["results"]["G05"]
        self.assertEqual(result[self.p]["score"], 100)
        self.assertEqual(result[self.q]["score"], 50)
        self.metrics["G05"][self.p]["refs"] = ["C2"]
        with self.assertRaises(ValueError):
            review.validate(self.doc)

    def test_checks_require_exact_booleans_and_one_value_type(self):
        original = self.metrics["O03"][self.p]
        for change in (
            {"values": [True] * 3}, {"values": [True] * 5},
            {"values": [True, True, False, 0]}, {"values": [1] * 4},
            {"values": [True, True, False, None]}, {"values": "是是是是"},
            {"unknown": "原因"}, {"events": ["点击"]}, {"note": " "},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.metrics["O03"][self.p] = {**original, **change}
                review.validate(self.doc)

    def test_rejects_wrong_task_product_type_and_missing_reference(self):
        for ref in ("C1", "N2", "C4", "NO_SUCH_REF"):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                self.metrics["O03"][self.p]["refs"] = [ref]
                review.validate(self.doc)

    def test_no_score_injection_or_unreferenced_source(self):
        self.doc["evidence"]["C2COPY"] = deepcopy(self.doc["evidence"]["C2"])
        original = self.metrics["O03"][self.p]
        for change in ({"score": 100}, {"refs": []}, {"refs": ["C2COPY"]},
                       {"refs": ["C2", "C2"]}, {"refs": ["C2", "N2"]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.metrics["O03"][self.p] = {**original, **change}
                review.validate(self.doc)

    def test_rejects_unregistered_or_out_of_domain_metrics(self):
        assessment = self.f["assessment"]
        for key, value in (("version", "9.9"), ("domain", "cloud"), ("domain", "bad"),
                           ("condition", " "), ("metrics", {"X99": self.metrics["O03"]})):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.f["assessment"] = {**assessment, key: value}
                review.validate(self.doc)

    def test_requires_every_product_and_explicit_reasons(self):
        for key, bad in (
            ("O03", {self.p: self.metrics["O03"][self.p]}),
            ("O05", {**self.metrics["O05"], self.q: {"refs": ["N2"], "unknown": " "}}),
            ("G09", {"exclude": ""}),
            ("O03", {**self.metrics["O03"], "exclude": "不能边排除边计分"}),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.f["assessment"]["metrics"] = {**self.metrics, key: bad}
                review.validate(self.doc)

    def test_path_needs_one_complete_trace_and_nonempty_actions(self):
        self.add_path()
        original = self.metrics["G04"][self.p]
        for change in ({"refs": ["C2"]}, {"refs": ["T1", "C2"]}, {"events": []},
                       {"events": [" "]}, {"events": [True]}, {"values": [True]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.metrics["G04"][self.p] = {**original, **change}
                review.validate(self.doc)
        self.metrics["G04"][self.p] = original
        self.doc["evidence"]["T1"]["after"] = "未知"
        with self.assertRaises(ValueError):
            review.validate(self.doc)

    def test_revision_requires_approval_for_assessment_change(self):
        previous = deepcopy(self.doc)
        self.metrics["O03"][self.p]["note"] += "（补充说明）"
        with self.assertRaisesRegex(ValueError, "F2"):
            review.compare(previous, self.doc, {"F1"}, False)
        self.assertEqual(review.compare(previous, self.doc, {"F2"}, False), ["F2"])

    def test_html_escapes_observations_and_unknown_reasons(self):
        note = '<img src=x onerror="alert(1)">'
        reason = "<script>alert(2)</script>"
        self.metrics["O03"][self.p]["note"] = note
        self.metrics["O05"][self.q]["unknown"] = reason
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        for payload in (note, reason):
            self.assertNotIn(payload, html)
            self.assertIn(escape(payload), html)


if __name__ == "__main__":
    unittest.main()
