"""Test both HTML adapters with fixture data and without network access."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis"
sys.path.insert(0, str(SKILL / "scripts"))
import deck_html
import report_html
import review


class DeliveryModes(unittest.TestCase):
    def setUp(self):
        self.fixture = SKILL / "assets/example.json"
        self.doc = review.read(self.fixture)
        self.row = self.doc["findings"]["F1"]

    def test_confirmed_brief_catches_drift_including_missing_brief(self):
        plan = review.read_scope(self.fixture)
        actual = self.doc["scope"]
        review.check_scope(plan, actual)
        for field, value in [("role", "管理员"), ("exclude", []), ("brief", None)]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                review.check_scope(plan, dict(actual, **{field: value}))

    def test_unverified_template_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "指定公开版"):
            deck_html.public_template(SKILL / "assets/deck-bridge.html")

    def test_mode_options_never_silently_change_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.html"
            def run(*args):
                return subprocess.run([sys.executable, "-B", str(SKILL / "scripts/review.py"),
                                       str(self.fixture), "--html", str(out), *args],
                                      capture_output=True, text=True, timeout=10)
            for args in (("--format", "deck"), ("--format", "read", "--focus", "F1"),
                         ("--deck-template", str(self.fixture)), ("--brief",)):
                with self.subTest(args=args):
                    self.assertNotEqual(run(*args).returncode, 0)
                    self.assertFalse(out.exists())
            result = run("--approved-scope", str(self.fixture))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('id="finding-F1"', out.read_text(encoding="utf-8"))
            self.assertNotEqual(run().returncode, 0)

    def test_approved_content_shared_but_focus_excludes_other_findings(self):
        doc = self.doc
        doc["findings"]["F2"] = deepcopy(self.row)
        doc["findings"]["F2"]["claim"] = "不在本次汇报范围"
        self.row["claim"] += " <em>示例</em>"
        doc["evidence"]["E1"]["source"] = "/not/authorized/private.png"
        review.validate(doc)
        full = report_html.build(doc, [], "", "")
        # Only isolate the external template. Never relax its production hash check.
        with patch.object(deck_html, "public_template", return_value=("<html>", "</html>")):
            def render(*ids):
                return deck_html.build_deck(doc, [], "", "", "", None, ids)
            for ids in [("F9",), ("F1", "F1")]:
                with self.assertRaisesRegex(ValueError, "编号"):
                    render(*ids)
            short = render("F1")
        self.assertIn("不在本次汇报范围", full)
        self.assertNotIn("不在本次汇报范围", short)
        for html in (full, short):
            self.assertIn("&lt;em&gt;示例&lt;/em&gt;", html)
            self.assertNotIn("/not/authorized/", html)
            self.assertNotIn("data:image/", html)
            self.assertNotIn("KEI 试评", html)
            for text in [doc["scope"]["brief"]["signal"], self.row["crosscheck"]["note"],
                         self.row["layers"]["结构层"]["why"],
                         *(v for v in self.row["design"].values() if isinstance(v, str)),
                         self.row["verify"]]:
                self.assertIn(text, html)


if __name__ == "__main__":
    unittest.main()
