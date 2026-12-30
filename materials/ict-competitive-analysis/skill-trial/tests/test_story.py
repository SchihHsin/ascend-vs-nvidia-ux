"""A meeting outline selects findings; it cannot rewrite the research record."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
SKILL = TESTS.parents[3] / ".agents/skills/competitive-analysis"
sys.path[:0] = [str(SKILL / "scripts"), str(TESTS)]
import deck_html
import report_html
import review
from test_html import Page


class StoryTest(unittest.TestCase):
    def setUp(self):
        fixture = SKILL / "assets/example.json"
        self.doc = review.read(fixture)
        self.rows = self.doc["findings"]
        self.rows["F1"]["image_gap"] = "未取得文件生成中的截图。"
        for key, ref, claim in (("F2", "E3", "后台导出的内部补充记录"),
                                ("F3", "E4", "需要另行核对下载权限")):
            row = self.rows[key] = deepcopy(self.rows["F1"])
            row["claim"] = claim
            row["refs"] = [ref, "E2"]
            row["layers"]["结构层"]["refs"] = [ref, "E2"]
            del row["design"]["plan"]
            self.doc["evidence"][ref] = dict(self.doc["evidence"]["E1"],
                                              observed=claim + "的依据", source=ref + ".png")
        review.validate(self.doc)
        self.story = dict(audience="报表产品负责人", decision="本轮先解决哪一步？",
                          takeaway="优先明确可下载的条件", main=[
                              dict(id="F3", headline="先核对权限", relevance="减少无效操作"),
                              dict(id="F1", headline="区分提交和就绪", relevance="避免重复请求")])
        self.template = patch.object(deck_html, "public_template", return_value=("<html>", "</html>"))
        self.template.start()
        self.addCleanup(self.template.stop)

    def render(self, images=()):
        return deck_html.build_deck(self.doc, images, "", "", "仅供设计讨论", None, (), self.story)

    def test_read_keeps_all_while_deck_uses_only_chosen_sources_in_story_order(self):
        before = deepcopy(self.doc)
        # The file exists but is not an image: attempting to embed E3 would fail.
        html = self.render([f'E3={SKILL / "assets/example.json"}'])
        self.assertEqual(before, self.doc)
        read = report_html.build(self.doc, [], "", "")
        self.assertLess(read.index('id="finding-F1"'), read.index('id="finding-F2"'))
        self.assertLess(read.index('id="finding-F2"'), read.index('id="finding-F3"'))
        self.assertIn('data-ref="E3"', read)
        for excluded in ('data-finding="F2"', 'data-ref="E3"', 'E3.png',
                         self.rows["F2"]["claim"], self.doc["evidence"]["E3"]["observed"]):
            self.assertNotIn(excluded, html)
        self.assertLess(html.index('data-ref="E4"'), html.index('data-ref="E1"'))
        self.assertLess(html.index(self.story["main"][0]["headline"]),
                        html.index(self.story["main"][1]["headline"]))
        self.assertNotIn(self.story["takeaway"], read)
        for item in self.story["main"]:
            self.assertIn(item["relevance"], html)
            self.assertIn(self.rows[item["id"]]["claim"], html)
        for key in ("audience", "decision", "takeaway"):
            self.assertIn(self.story[key], html)
        self.assertIn(self.story["takeaway"], html.split("</section>", 1)[0])
        parts = re.findall(r'<section [^>]*data-part="([^"]+)"', html)
        self.assertEqual(list(dict.fromkeys(parts)), ["决策摘要", "关键发现", "设计方案", "备查依据"])
        self.assertEqual(parts, sorted(parts, key=parts.index))
        links = [int(n) for n in re.findall(r'class="directory-card" data-page="(\d+)"', html)]
        self.assertEqual(links, [parts.index(p) for p in dict.fromkeys(parts)])

    def test_limitations_and_conditional_advice_survive_reframing(self):
        self.doc["synthetic"] = True
        self.rows["F1"]["status"] = "证据不足"
        review.validate(self.doc)
        text = "".join(Page(self.render()).texts)
        row = self.rows["F1"]
        for value in ("非产品实测", "仅供设计讨论", row["status"], row["image_gap"],
                      row["crosscheck"]["note"], row["design"]["limit"], row["condition"],
                      row["fallback"], row["verify"], row["design"]["signal"],
                      self.doc["scope"]["conditions"], self.doc["scope"]["exclude"][0]):
            self.assertIn(value, text)

    def test_outline_and_proposal_are_plain_text(self):
        for key in ("audience", "decision", "takeaway"):
            self.story[key] += ' <b>"&"</b>'
        row = self.rows["F1"]
        plan = row["design"]["plan"]
        plan["steps"][0]["feedback"] = '<img src="outside">'
        plan["priority"] = 'P0 <script>guess()</script>'
        item = self.story["main"][0]
        item["headline"] += " <i>标题</i>"
        item["relevance"] += ' <em>用途</em>'
        html = self.render()
        page = Page(html)
        self.assertFalse(page.external)
        for value in (self.story["decision"], self.story["audience"], self.story["takeaway"],
                      item["headline"], item["relevance"], plan["steps"][0]["feedback"], plan["priority"]):
            self.assertIn(value, "".join(page.texts))
            self.assertNotIn(value, html)

    def test_steps_split_at_three_keep_order_and_validation_boundary(self):
        plan = self.rows["F1"]["design"]["plan"]
        plan["steps"] = [dict(state=f"状态{i}", action=f"动作{i}", feedback=f"响应{i}")
                         for i in range(7)]
        review.validate(self.doc)
        flows = [page for page in self.render().split("</section>") if '<ol class="plan-flow"' in page]
        self.assertEqual([3, 3, 1], [len(page.split('class="plan-feedback"')) - 1 for page in flows])
        for page in flows:
            self.assertIn("待验证", page)
            self.assertIn(plan["guardrail"], page)
            self.assertIn(plan["reason"], page)
        text = "".join(Page("".join(flows)).texts)
        index = 0
        for step in plan["steps"]:
            for value in step.values():
                index = text.index(value, index) + len(value)

    def test_invalid_outline_cannot_add_claims_or_override_evidence(self):
        item = self.story["main"][0]
        for change in [dict(audience=" "), dict(decision=False), dict(takeaway=[]),
                       dict(unknown=123), dict(main=[]), dict(main="F1"), dict(main=[None]),
                       dict(main=[item, item]), dict(main=[dict(item, id="missing")]),
                       dict(main=[dict(item, headline="")]), dict(main=[dict(item, relevance=3)]),
                       dict(main=[dict(item, refs=["E3"])]), dict(main=[dict(item, claim="已验证")])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                deck_html.storyline(dict(self.story, **change), self.rows, self.rows)

    def test_cli_loads_separate_outline_only_for_deck(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            record, outline, out = root / "record.json", root / "story.json", root / "report.html"
            record.write_text(json.dumps(self.doc), encoding="utf-8")
            outline.write_text(json.dumps(self.story), encoding="utf-8")
            deck = ["--format", "deck", "--deck-template", "public-template.html"]
            output = ["--html", str(out)]

            def run(*args):
                argv = ["review.py", str(record), "--story", str(outline), *args]
                with patch.object(sys, "argv", argv), redirect_stdout(StringIO()) as log, redirect_stderr(StringIO()):
                    review.main()
                return log.getvalue()

            for flags in ([], output, deck, [*output, "--format", "read"],
                          [*deck, *output, "--summary", "其他主张"], [*deck, *output, "--focus", "F1"]):
                with self.subTest(flags=flags):
                    with self.assertRaises(SystemExit) as error:
                        run(*flags)
                    self.assertNotEqual(error.exception.code, 0)
                    self.assertFalse(out.exists())
            duplicate = '{"main": [], ' + json.dumps(self.story)[1:]
            for raw in ("null", "[]", "{}", duplicate, "not JSON"):
                outline.write_text(raw, encoding="utf-8")
                with self.subTest(raw=raw), self.assertRaises(SystemExit):
                    run(*deck, *output)
                self.assertFalse(out.exists())
            outline.write_text(json.dumps(self.story), encoding="utf-8-sig")
            log = run(*deck, *output)
            self.assertIn(self.story["takeaway"], out.read_text(encoding="utf-8"))
            self.assertIn("E1", log)
            self.assertNotIn("E3", log)

    def test_legacy_records_and_focus_need_no_new_metadata(self):
        del self.doc["scope"]["brief"]
        for row in self.rows.values():
            for field in ("crosscheck", "design", "layers"):
                del row[field]
        review.validate(self.doc)
        for html in (self.render(), deck_html.build_deck(self.doc, [], "", "", "", None, ["F1"])):
            for key in ("advice", "fallback", "verify", "claim"):
                self.assertIn(self.rows["F1"][key], html)
            self.assertNotIn('class="plan-flow"', html)
            self.assertNotIn(self.rows["F2"]["claim"], html)

    def test_text_keeps_pictures_for_lookup_without_forcing_plans_or_charts(self):
        for message in self.story["main"]:
            message.update(visual={"type": "text"}, proposal="summary")
        photo = SKILL.parents[2] / "materials/ascend-vs-nvidia/screenshots/08-ascend-dev-nav.png"
        html = self.render([f"E1={photo}"])
        main, appendix = html.split('data-part="备查依据"', 1)
        self.assertNotIn('class="ca-pic"', main)
        self.assertNotIn('class="ca-kei"', main)
        self.assertNotIn('class="proposal-demo"', main)
        self.assertIn('class="ca-pic"', appendix)
        self.assertIn(self.rows["F1"]["design"]["plan"]["strategy"], appendix)

    def test_selected_click_result_beats_order_and_preserves_all_sources(self):
        row = self.rows["F1"]
        self.doc["evidence"]["result"] = dict(self.doc["evidence"]["E1"], observed="文件生成中")
        row["refs"].append("result")
        review.validate(self.doc)
        photo = SKILL.parents[2] / "materials/ascend-vs-nvidia/screenshots/08-ascend-dev-nav.png"
        images = [f"E1={photo}", f"result={photo}"]
        with self.assertRaisesRegex(ValueError, "visual"):
            self.render(images)
        panel = dict(ref="result", caption="等待 <b>文件</b>", crop=[1, 2, 20, 12],
                     steps=[dict(ref="E1", label="提交"), dict(ref="result", label="等待")])
        self.story["main"][1]["visual"] = dict(type="path", panels=[panel])
        before = deepcopy(self.doc)
        html = self.render(images)
        main, appendix = html.split('data-part="备查依据"', 1)
        self.assertIn('data-ref="result"', main)
        self.assertNotIn('data-ref="E1"', main)
        self.assertIn('data-step-ref="E1"', main)
        self.assertIn('data-boxes="1,2,20,12"', main)
        self.assertIn('等待 &lt;b&gt;文件&lt;/b&gt;', main)
        self.assertIn('data-ref="E1"', appendix)
        self.assertEqual(html.count("data:image/png;base64,"), 1)
        self.assertEqual(html.count('data-part="备查依据"'), 1)
        self.assertEqual(before, self.doc)
        panel["steps"][0]["ref"] = "E2"
        with self.assertRaisesRegex(ValueError, "不属于"):
            self.render(images)

    def test_visual_choice_never_extends_the_allowed_evidence(self):
        msg = self.story["main"][1]
        panel = dict(ref="E1", caption="文件状态")
        for visual in [dict(type="focus", panels=[panel]),
                       dict(type="focus", panels=[dict(panel, ref="E3")]),
                       dict(type="compare", panels=[panel, panel]),
                       dict(type="path", panels=[panel]),
                       dict(type="focus", panels=[dict(panel, crop=[0, 0, -2, 1])]),
                       dict(type="text", panels=[panel])]:
            msg["visual"] = visual
            with self.subTest(visual=visual), self.assertRaises(ValueError):
                self.render()
        del msg["visual"]
        self.story["cover"] = dict(panel, ref="E3")
        with self.assertRaises(ValueError):
            self.render()
        del self.story["cover"]
        msg["headline"] = self.story["main"][0]["headline"]
        with self.assertRaisesRegex(ValueError, "标题重复"):
            self.render()


if __name__ == "__main__":
    unittest.main()
