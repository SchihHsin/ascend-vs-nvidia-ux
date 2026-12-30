"""Only written proposals can appear as interaction flows, never as observations."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

TESTS = Path(__file__).resolve().parent
SKILL = TESTS.parents[3] / ".agents/skills/competitive-analysis"
sys.path[:0] = [str(SKILL / "scripts"), str(TESTS)]
import review
from design_plan import plan_lines, render_demo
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
        self.assertIn(render_demo(self.plan), html[start:])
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

    def test_proposal_markup_never_replaces_the_footer(self):
        for notes in ("", "公开资料 < 未实测"):
            html = build(self.doc, [], "", "", notes)
            self.assertIn('class="notes">' + notes.replace("<", "&lt;") + '</p>', html)
            self.assertNotIn('&lt;div class=&quot;decision', html)

    def test_no_flow_when_legacy_design_has_no_plan(self):
        del self.design["plan"]
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        self.assertNotIn('id="plan-F1"', html)
        self.assertIn(self.row["verify"], html)
        self.assertEqual([], list(plan_lines(self.row)))

    def test_demo_cases_visible_without_interaction_and_plain_text_only(self):
        self.plan["demo"] = {"title": '<iframe src="test">', "fields": {"示例": "A & B"}}
        self.plan["steps"][0].update(button="<b>试试</b>", result="提交成功",
                                     fields={"<em>结果</em>": '<img src="outside">'})
        review.validate(self.doc)
        html = render_demo(self.plan)
        page = Page(html)
        self.assertFalse(page.external)
        self.assertFalse(page.images)
        self.assertNotIn("<details", html)
        self.assertNotIn(" hidden", html)
        output = "".join(page.texts)
        for value in ('<iframe src="test">', "A & B", "<em>结果</em>", '<img src="outside">'):
            self.assertIn(value, output)
            self.assertNotIn(value, html)
        for step in self.plan["steps"]:
            for key in ("button", "state", "result", "feedback"):
                self.assertIn(step[key], output)
        self.assertEqual(len(self.plan["steps"]), html.count('class="demo-action"'))
        self.assertIn('class="demo-reset"', html)

    def test_demo_supports_existing_steps_and_checks_optional_fields(self):
        del self.plan["demo"]
        self.plan["steps"] = [{k: step[k] for k in ("state", "action", "feedback")}
                              for step in self.plan["steps"]]
        review.validate(self.doc)
        html = render_demo(self.plan)
        self.assertIn("步骤预演", html)
        self.assertIn(self.plan["steps"][0]["state"], html.split('<ol class="demo-cases">')[0])
        for step in self.plan["steps"]:
            self.assertIn(f'{step["action"]}</button>', html)
            self.assertIn(step["feedback"], html)
        for obj, field, bad in [(self.plan, "demo", []), (self.plan, "demo", {"title": " "}),
                                (self.plan, "demo", {"title": "报表", "fields": {"": "值"}}),
                                (self.plan["steps"][0], "fields", {"进度": 1}),
                                (self.plan["steps"][0], "button", False),
                                (self.plan["steps"][0], "result", "")]:
            obj[field] = bad
            with self.subTest(field=field, bad=bad), self.assertRaisesRegex(ValueError, field):
                review.validate(self.doc)
            del obj[field]

    def test_demo_image_is_not_a_filename_or_raw_html(self):
        demo = self.plan["demo"]
        for value in (False, " ", [], None):
            demo["image"] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "image"):
                review.validate(self.doc)
        demo["image"] = '<img src="outside">'
        self.assertNotIn(demo["image"], render_demo(self.plan))
        demo["image"] = "E1"
        ref = '<img alt="示例" data-copy="image-1">'
        self.assertNotIn(ref, render_demo(self.plan))
        html = render_demo(self.plan, image_html=ref)
        self.assertIn(ref, html.split('<ol class="demo-cases">')[0])
        self.assertEqual(html.count(ref), 1)

    def test_demo_media_limited_to_permitted_same_finding_screens(self):
        for ref in ("E2", "other", "../secret.png"):
            self.plan["demo"]["image"] = ref
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                review.validate(self.doc)
        self.plan["demo"]["image"] = "E1"
        review.validate(self.doc)
        html = build(self.doc, [], "", "")
        self.assertIn("未附示例图", html)
        self.assertNotIn("data:image/", html)
        self.assertLess(html.index('id="finding-F1"'), html.index('id="ideas"'))

    def test_changing_only_the_proposal_needs_revision_approval(self):
        revised = deepcopy(self.doc)
        revised["findings"]["F1"]["design"]["plan"]["priority"] = "暂缓"
        with self.assertRaisesRegex(ValueError, "F1"):
            review.compare(self.doc, revised, set(), False)
        self.assertEqual(["F1"], review.compare(self.doc, revised, {"F1"}, False))


if __name__ == "__main__":
    unittest.main()
