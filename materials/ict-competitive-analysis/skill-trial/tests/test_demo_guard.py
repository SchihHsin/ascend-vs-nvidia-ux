"""Check interactions on request without changing historical review validation."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

SKILL = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis"
sys.path.insert(0, str(SKILL / "scripts"))
import review
from design_plan import check_demos


class DemoGuardTest(unittest.TestCase):
    def setUp(self):
        self.doc = review.read(SKILL / "assets/example.json")
        self.rows = self.doc["findings"]
        self.plan = self.rows["F1"]["design"]["plan"]

    def test_same_interaction_under_new_title_is_opt_in(self):
        self.rows["F2"] = deepcopy(self.rows["F1"])
        other = self.rows["F2"]["design"]["plan"]
        other["demo"]["title"] = "查看导出历史"
        other["steps"].reverse()
        other["steps"][0].update(state="已完成", action="下载本次报表")
        review.validate(self.doc)
        before = deepcopy(self.doc)
        with self.assertRaisesRegex(ValueError, "F1.*F2.*主方案"):
            check_demos(self.doc)
        self.assertEqual(before, self.doc)

    def test_same_buttons_can_operate_on_distinct_objects_or_give_different_feedback(self):
        for change in ({"fields": {"文件": "历史记录.csv"}}, {"result": "正在排队"},
                       {"feedback": "请等待审核通过。"}):
            with self.subTest(change=change):
                self.rows["F2"] = deepcopy(self.rows["F1"])
                self.rows["F2"]["design"]["plan"]["steps"][0].update(change)
                self.assertIsNone(check_demos(self.doc))

    def test_no_change_after_applying_defaults(self):
        self.plan["demo"]["fields"] = {"状态": "未运行"}
        first = {"state": "只读", "action": "预览", "feedback": "尚未运行"}
        second = dict(first, action="试运行", fields={"状态": "未运行"})
        self.plan["steps"] = [first, second]
        with self.assertRaisesRegex(ValueError, "F1.*反馈"):
            check_demos(self.doc)
        second["fields"]["状态"] = "等待授权"
        self.assertIsNone(check_demos(self.doc))

    def test_branches_with_same_button_and_two_shared_outcomes_are_allowed(self):
        denied = {"state": "无权限", "action": "打开", "feedback": "只读"}
        self.plan["steps"] = [denied, dict(denied, state="已过期"),
                              dict(denied, state="有权限", feedback="可编辑")]
        self.assertIsNone(check_demos(self.doc))

    def test_absent_demo_and_legacy_step_previews_are_ignored(self):
        del self.plan["demo"]
        self.rows.update(F2=deepcopy(self.rows["F1"]), F3={"design": {}}, F4={})
        self.assertIsNone(check_demos(self.doc))


if __name__ == "__main__":
    unittest.main()
