"""Exercise the export boundary using synthetic, non-product examples."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis"
sys.path[:0] = [str(SKILL / "scripts"), str(Path(__file__).resolve().parent)]
import review
import test_rubric
from preflight import check_draft
from report_html import build
from deck_html import score_line


class PreflightTest(unittest.TestCase):
    def setUp(self):
        case = test_rubric.RubricTest()
        case.setUp()
        self.doc = case.doc
        self.row = case.row
        self.row["scoreUse"] = "discover"
        self.images = {"Aimg", "Bimg"}
        for e in self.doc["evidence"].values():
            e.update(unit="查余票", caption="午间场次余票")
        review.validate(self.doc)

    def test_reject_note_embedded_in_source_url(self):
        item = self.doc["evidence"]["Aimg"]
        for src in ("https://example.org/repo，Git 提交 abc", "https://example.org/#段落（图） 版本",
                    "https://example.org/页，见首段", "https://[invalid"):
            item["source"] = src
            with self.assertRaisesRegex(ValueError, "Aimg 的 source"):
                check_draft(self.doc, self.images)
        for src in ("https://example.org/入门%20指南?ids=a,b#第1节", "获授权的演示 第 3 页"):
            item["source"] = src
            check_draft(self.doc, self.images)

    def test_mismatched_unit_stops_observation_and_metric(self):
        check_draft(self.doc, self.images)
        self.doc["evidence"]["Bimg"]["unit"] = "下单成功"
        with self.assertRaisesRegex(ValueError, "Bimg"):
            check_draft(self.doc, self.images)
        self.row["status"] = "假设"
        with self.assertRaisesRegex(ValueError, "指标 discover"):
            check_draft(self.doc, self.images)

    def test_tied_and_unknown_scores_never_rank(self):
        self.row["scoreUse"] = "effort"
        cells = self.row["assessment"]["metrics"]["effort"]
        for value in [dict(cells["B"], events=["查看"]), dict(refs=["Brun"], unknown="无法操作")]:
            cells["B"] = value
            with self.assertRaisesRegex(ValueError, "不能用它排序"):
                check_draft(self.doc, self.images)
        self.row["scoreUse"] = "不排序"
        check_draft(self.doc, self.images)

    def test_equal_totals_remain_visible(self):
        result = {"cross": [], "totals": {"A": 100.0, "B": 100.0}}
        summary = score_line(self.doc, ["F1"], result)
        self.assertIn("A 100.0", summary)
        self.assertIn("同分", summary)

    def test_deck_reselecting_wrong_state_is_rejected(self):
        self.doc["evidence"]["Bmore"] = dict(self.doc["evidence"]["Bimg"], unit="下单成功")
        self.row["refs"].append("Bmore")
        story = {"main": [{"id": "F1", "visual": {"type": "compare",
                 "panels": [{"ref": "Aimg"}, {"ref": "Bmore"}]}}]}
        with self.assertRaisesRegex(ValueError, "汇报对照图"):
            check_draft(self.doc, self.images | {"Bmore"}, story)

    def test_missing_image_requires_reason_and_bound_image_requires_caption(self):
        with self.assertRaisesRegex(ValueError, "Aimg"):
            check_draft(self.doc, {"Bimg"})
        self.doc["evidence"]["Aimg"]["image_gap"] = "无授权"
        check_draft(self.doc, {"Bimg"})
        del self.doc["evidence"]["Bimg"]["caption"]
        with self.assertRaisesRegex(ValueError, "caption"):
            check_draft(self.doc, {"Bimg"})

    def test_order_is_by_state_not_upload_position(self):
        for p in ("A", "B"):
            self.doc["evidence"][p + "run"]["unit"] = "选择后"
            self.doc["evidence"][p + "doc"] = dict(self.doc["evidence"][p + "img"], kind="文档")
        self.row["refs"] = ["Aimg", "Bimg", "Adoc", "Brun", "Arun", "Bdoc"]
        review.validate(self.doc)
        page = build(self.doc, [], "", "")
        self.assertLess(page.index('data-ref="Bdoc"'), page.index('data-ref="Brun"'))

    def test_old_export_works_but_new_export_stops_before_file_write(self):
        doc = review.read(SKILL / "assets/example.json")
        with tempfile.TemporaryDirectory() as d:
            src, dst = (Path(d) / s for s in ("record.json", "out.html"))
            cmd = [sys.executable, "-B", str(SKILL/"scripts/review.py"), str(src), "--html", str(dst)]
            src.write_text(json.dumps(doc))
            result = subprocess.run(cmd + ["--preflight"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(dst.exists())
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertTrue(dst.exists())
