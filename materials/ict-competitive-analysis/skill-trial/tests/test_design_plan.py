"""Only written proposals can appear as interaction flows, never as observations."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

TESTS = Path(__file__).resolve().parent
SKILL = TESTS.parents[3] / ".agents/skills/competitive-analysis"
sys.path[:0] = [str(SKILL / "scripts"), str(TESTS)]
import review
from design_plan import plan_lines
from report_html import build
from test_html import Page


class DesignPlanTest(unittest.TestCase):
    def setUp(self):
        self.doc = review.read(SKILL / "assets/example.json")
        self.row = self.doc["findings"]["F1"]
        self.design = self.row["design"]
        self.plan = self.design["plan"]

    def test_plan_must_be_complete_or_omitted(self):
        for field in ("strategy", "priority", "reason", "guardrail", "steps"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                doc = deepcopy(self.doc)
                del doc["findings"]["F1"]["design"]["plan"][field]
                review.validate(doc)
        for plan in (None, [], "", dict(self.plan, strategy=" "), dict(self.plan, reason=42),
                     dict(self.plan, steps="ab"), dict(self.plan, steps=self.plan["steps"][:1]),
                     dict(self.plan, steps=[True, None])):
            with self.subTest(value=plan), self.assertRaisesRegex(ValueError, r"F1\.design\.plan"):
                self.design["plan"] = plan
                review.validate(self.doc)
        self.design["plan"] = self.plan
        for field in ("state", "action", "feedback"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, r"steps\[1\]\." + field):
                doc = deepcopy(self.doc)
                doc["findings"]["F1"]["design"]["plan"]["steps"][1][field] = " "
                review.validate(doc)

    def test_plan_is_ordered_and_never_evidence(self):
        self.plan["steps"][1]["feedback"] = '<script>fake("state")</script>'
        self.plan["reason"] = "A < B & C"
        review.validate(self.doc)
        before = deepcopy(self.doc)
        html = build(self.doc, [], "", "")
        self.assertEqual(before, self.doc)
        self.assertNotIn(self.plan["steps"][1]["feedback"], html)
        page = Page(html)
        start = html.index('id="plan-F1"')
        output = "".join(Page(html[start:]).texts)
        self.assertIn("设计示意", output)
        for field in ("strategy", "priority", "reason", "guardrail"):
            self.assertIn(self.plan[field], output)
        for value in (self.row["verify"], self.design["signal"], self.design["baseline"]):
            self.assertIn(value, output)
        position = 0
        for step in self.plan["steps"]:
            for field in ("state", "action", "feedback"):
                value = step[field]
                position = output.index(value, position) + len(value)
        for card in page.cards.values():
            self.assertNotIn(self.plan["reason"], "".join(card["text"]))
        self.assertFalse(page.external)
        self.assertFalse(page.images)
        self.assertEqual(len(self.plan["steps"]) + 3, len(list(plan_lines(self.row))))

    def test_no_flow_when_legacy_design_has_no_plan(self):
        del self.design["plan"]
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        self.assertNotIn('id="plan-F1"', html)
        self.assertIn(self.row["verify"], html)
        self.assertEqual([], list(plan_lines(self.row)))

    def test_changing_only_the_proposal_needs_revision_approval(self):
        revised = deepcopy(self.doc)
        revised["findings"]["F1"]["design"]["plan"]["priority"] = "暂缓"
        with self.assertRaisesRegex(ValueError, "F1"):
            review.compare(self.doc, revised, set(), False)
        self.assertEqual(["F1"], review.compare(self.doc, revised, {"F1"}, False))


if __name__ == "__main__":
    unittest.main()
