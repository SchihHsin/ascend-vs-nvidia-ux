"""从命令行导出离线 HTML，复用两版首层导航记录和对应原图。"""
import base64
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


TRIAL = Path(__file__).resolve().parents[1]
ROOT = TRIAL.parents[2]
SCRIPT = ROOT / ".agents/skills/competitive-analysis/scripts/review.py"
SHOTS = ROOT / "materials/ascend-vs-nvidia/screenshots"
V1 = TRIAL / "workflow/review-v1.json"
V2 = TRIAL / "workflow/review-v2.json"

# 仅在未指定 --image 的子进程中监测文件打开事件。即使脚本读图后丢弃，
# HTML 中也没有 data URL；只看成品会漏掉这种越权读取。
WATCH_IMAGES = """
import runpy, sys
from pathlib import Path
sys.argv = sys.argv[1:]
sys.path.insert(0, str(Path(sys.argv[0]).parent))
def audit(event, args):
    if event == "open" and str(args[0]).endswith(".png"):
        print("PNG_OPEN:", args[0], file=sys.stderr)
sys.addaudithook(audit)
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class Page(HTMLParser):
    """只检查正文和资源引用，不绑定报告的样式、层级或组件名称。"""

    def __init__(self, html):
        super().__init__()
        self.texts = []
        self.external = []
        self.feed(html)
        self.close()

    def handle_data(self, data):
        if self.lasttag not in ("style", "script"):
            self.texts.append(data)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if (name in ("src", "srcset", "poster") or
                    (tag, name) in (("link", "href"), ("object", "data"))):
                if value and not value.startswith(("data:", "#")):
                    self.external.append(value)


class HtmlExportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.output = self.directory / "导航报告.html"
        self.doc = json.loads(V1.read_text(encoding="utf-8"))

    def modified_record(self):
        record = self.directory / "record.json"
        record.write_text(json.dumps(self.doc, ensure_ascii=False), encoding="utf-8")
        return record

    def export(self, record, *args, reject=False, watch_images=False):
        python = [sys.executable, "-B"]
        if watch_images:
            python.extend(["-c", WATCH_IMAGES])
        run = subprocess.run(
            [*python, str(SCRIPT), str(record), "--html", str(self.output), *args],
            cwd=self.directory, capture_output=True, text=True, timeout=15,
        )
        self.assertNotIn("PNG_OPEN:", run.stderr)
        if reject:
            self.assertNotEqual(run.returncode, 0, run.stdout)
            self.assertNotIn("Traceback", run.stderr)
            self.assertNotIn("unrecognized arguments", run.stderr)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        html = self.output.read_text(encoding="utf-8")
        page = Page(html)
        self.assertEqual(page.external, [])
        self.assertNotRegex(html, r"""(?i)@import\s|url\(\s*['"]?(?:https?:|file:|//)""")
        body = "".join(page.texts)
        for row in self.doc["findings"].values():
            self.assertIn(row["advice"], body)
            self.assertIn(row["verify"], body)
        for row in self.doc["evidence"].values():
            self.assertIn(row["location"], body)
        return html

    def test_explicit_images(self):
        args = []
        expected = set()
        for key, row in self.doc["evidence"].items():
            path = SHOTS / row["source"]
            args.extend(["--image", f"{key}={path}"])
            expected.add(path.read_bytes())
        html = self.export(V1, *args)
        # 两项任务共用原图，允许导出器对相同图像去重。
        images = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
        self.assertEqual({base64.b64decode(data, validate=True) for data in images}, expected)

    def test_no_implicit_images(self):
        for row in self.doc["evidence"].values():
            row["source"] = str(SHOTS / row["source"])
        html = self.export(self.modified_record(), watch_images=True)
        self.assertNotIn("data:image/", html.lower())

    def test_revision_requires_approval(self):
        self.export(V2, "--previous", str(V1), reject=True)
        self.assertFalse(self.output.exists())
        self.doc = json.loads(V2.read_text(encoding="utf-8"))
        self.export(V2, "--previous", str(V1), "--change", "F2")

    def test_no_overwrite(self):
        original = b"keep existing report"
        self.output.write_bytes(original)
        self.export(V1, reject=True)
        self.assertEqual(self.output.read_bytes(), original)

    def test_untrusted_text_is_literal(self):
        payload = '<img src=x onerror="alert(1)">'
        self.doc["findings"]["F1"]["advice"] = payload
        self.doc["evidence"]["A2"]["location"] = "<script>alert(2)</script>"
        html = self.export(self.modified_record())
        self.assertNotIn(payload, html)
        self.assertNotIn("<script>alert(2)</script>", html)

    def test_unknown_evidence_and_fake_png(self):
        fake = self.directory / "fake.png"
        fake.write_bytes(b"<html><body>not an image</body></html>")
        for key, path in [("UNKNOWN", SHOTS / "08-ascend-dev-nav.png"), ("A1", fake)]:
            with self.subTest(key=key):
                self.export(V1, "--image", f"{key}={path}", reject=True)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
