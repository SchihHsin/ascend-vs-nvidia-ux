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
    """记录正文、资源引用及每项任务中证据与图片的归属。"""

    def __init__(self, html):
        super().__init__()
        self.texts = []
        self.external = []
        self.cards = {}
        self.images = []
        self.finding = self.card = None
        self.zoom = False
        self.details = 0
        self.feed(html)
        self.close()

    def handle_data(self, data):
        if self.lasttag not in ("style", "script"):
            self.texts.append(data)
            if self.card is not None:
                self.cards[self.card]["text"].append(data)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if (name in ("src", "srcset", "poster") or
                    (tag, name) in (("link", "href"), ("object", "data"))):
                if value and not value.startswith(("data:", "#")):
                    self.external.append(value)
        attrs = dict(attrs)
        if tag == "section" and attrs.get("id", "").startswith("finding-"):
            self.finding = attrs["id"]
        elif tag == "details":
            self.details += 1
        elif tag == "article" and self.finding and "data-ref" in attrs:
            self.card = (self.finding, attrs["data-ref"])
            self.cards[self.card] = {"text": [], "in_details": self.details > 0, "regions": []}
        elif tag == "button":
            self.zoom = "zoom" in attrs.get("class", "").split()
        elif tag == "img" and self.finding:
            self.images.append((self.card, self.zoom, attrs))
        if self.card is not None and "data-region" in attrs:
            self.cards[self.card]["regions"].append([int(x) for x in attrs["data-region"].split(",")])

    def handle_endtag(self, tag):
        if tag == "section":
            self.finding = None
        elif tag == "details":
            self.details -= 1
        elif tag == "article":
            self.card = None
        elif tag == "button":
            self.zoom = False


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
        self.page = Page(html)
        self.assertEqual(self.page.external, [])
        self.assertNotRegex(html, r"""(?i)@import\s|url\(\s*['"]?(?:https?:|file:|//)""")
        body = "".join(self.page.texts)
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
        # 两项任务共用原图。每张原图只编码一次，四处点击放大都应指向正确原图。
        images = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
        self.assertEqual(len(images), len(expected))
        self.assertEqual({base64.b64decode(data, validate=True) for data in images}, expected)
        cards = [(f"finding-{key}", ref) for key, row in self.doc["findings"].items()
                 for ref in row["refs"]]
        self.assertCountEqual([card for card, _, _ in self.page.images], cards)
        originals = {}
        for card, zoom, attrs in self.page.images:
            with self.subTest(card=card):
                self.assertTrue(zoom)
                row = self.doc["evidence"][card[1]]
                text = "".join(self.page.cards[card]["text"])
                self.assertIn(row["location"], text)
                self.assertIn(row["observed"], text)
                if attrs.get("src"):
                    self.assertNotIn(attrs["id"], originals)
                    self.assertTrue(attrs["src"].startswith("data:image/png;base64,"))
                    data = base64.b64decode(attrs["src"].split(",", 1)[1], validate=True)
                    originals[attrs["id"]] = data
                else:
                    self.assertIn(attrs.get("data-copy"), originals)
                    data = originals[attrs["data-copy"]]
                self.assertTrue(data == (SHOTS / row["source"]).read_bytes(), "图片与证据不符")

    def test_annotations_follow_the_task_not_the_shared_image(self):
        evidence = self.doc["evidence"]
        source = SHOTS / evidence["A1"]["source"]
        evidence["A1"].update(regions=[[300, 20, 120, 70], [440, 20, 100, 70]],
                              annotation=dict(mode="模拟指引", x=510, y=60, label="点「学习」", color="#7c5cf0"))
        evidence["A2"]["annotation"] = dict(mode="模拟指引", x=574, y=60, label="点「论坛」")
        html = self.export(self.modified_record(), "--image", f"A1={source}", "--image", f"A2={source}")
        self.assertEqual(html.count("data:image/png;base64,"), 1)
        for fid, ref, other in [("F1", "A1", "A2"), ("F2", "A2", "A1")]:
            text = "".join(self.page.cards["finding-" + fid, ref]["text"])
            self.assertIn("模拟指引", text)
            self.assertIn(evidence[ref]["annotation"]["label"], text)
            self.assertNotIn(evidence[other]["annotation"]["label"], text)

    def test_annotation_note_and_literal_label(self):
        row = self.doc["evidence"]["A1"]
        label = '未见 <img src=x onerror="alert(1)">'
        row["annotation"] = dict(mode="仅说明", label=label)
        html = self.export(self.modified_record(), "--image", f"A1={SHOTS / row['source']}")
        self.assertIn(label, "".join(self.page.cards["finding-F1", "A1"]["text"]))
        self.assertNotIn(label, html)

    def test_annotation_does_not_grant_image_permission(self):
        row = self.doc["evidence"]["A1"]
        row["source"] = str(SHOTS / row["source"])
        row["annotation"] = dict(mode="模拟指引", x=510, y=60, label="点「学习」")
        self.export(self.modified_record(), watch_images=True)
        self.assertEqual(self.page.images, [])
        self.assertNotIn("点「学习」", "".join(self.page.texts))

    def test_invalid_screenshot_annotation(self):
        row = self.doc["evidence"]["A1"]
        point = dict(x=510, y=60, label="点「学习」", mode="模拟指引")
        for invalid in [None, {}, dict(x=510, y=60, label="点「学习」"),
                        dict(mode="模拟指引", label="点「学习」", x=510),
                        *(dict(point, mode=m) for m in ("实操", "视频回放", "仅说明", "未知")),
                        dict(point, x=True), dict(point, y=-1), dict(point, x=3.5),
                        dict(point, label=" "), dict(point, color="#abcdef;background:red")]:
            with self.subTest(annotation=invalid):
                row["annotation"] = invalid
                self.export(self.modified_record(), "--image", f"A1={SHOTS / row['source']}", reject=True)
        row["annotation"] = point
        # 右边界不属于选区；两处局部都包含同一点时，不能猜测标在哪一处。
        for regions in [[[440, 20, 70, 70]], [[440, 20, 100, 70], [500, 30, 40, 60]]]:
            with self.subTest(regions=regions):
                row["regions"] = regions
                self.export(self.modified_record(), "--image", f"A1={SHOTS / row['source']}", reject=True)

    def test_partial_images_and_document(self):
        evidence = self.doc["evidence"]
        evidence["A1"]["regions"] = [[0, 0, 1, 1], [2, 3, 4, 5]]
        evidence["N1"]["image_gap"] = "截图未获分享许可"
        evidence["A2"].update(kind="抽帧", seconds=[0, 1, 2], before="首页", action="移动指针",
                              feedback="导航可见", after="未展开", image_gap="录屏尚未脱敏")
        evidence["N2"].update(kind="文档", source="导航说明.md", location="第 3 节，社区入口")
        self.export(self.modified_record(), "--image", f"A1={SHOTS / evidence['A1']['source']}")
        # 两处局部只共用 A1 原图。A2 和 A1 来源相同，但未显式授权 A2。
        first = ("finding-F1", "A1")
        self.assertEqual(self.page.cards[first]["regions"], evidence["A1"]["regions"])
        self.assertEqual([card for card, _, _ in self.page.images], [first] * 3)
        original, *copies = [attrs for _, _, attrs in self.page.images]
        self.assertTrue(original["src"].startswith("data:image/png;base64,"))
        for copy in copies:
            self.assertEqual(copy["data-copy"], original["id"])
        for finding, ref in [("finding-F1", "N1"), ("finding-F2", "A2")]:
            text = "".join(self.page.cards[finding, ref]["text"])
            self.assertIn(evidence[ref]["image_gap"], text)
        doc = self.page.cards["finding-F2", "N2"]
        self.assertFalse(doc["in_details"])
        self.assertIn(evidence["N2"]["location"], "".join(doc["text"]))
        self.assertIn(evidence["N2"]["observed"], "".join(doc["text"]))

    def test_invalid_image_metadata(self):
        for field, values in [
            ("image_gap", ["  ", 1]),
            ("regions", [None, [], [0, 0, 1, 1], [[0, 0, 1]], [[-1, 0, 1, 1]],
                         [[0, -1, 1, 1]], [[0, 0, 0, 1]], [[0, 0, 1, -1]],
                         [[0, 0, 1, 1], [0, 0, 1.5, 1]], [[False, 0, 1, 1]]]),
        ]:
            for value in values:
                with self.subTest(field=field, value=value):
                    self.doc["evidence"]["A1"][field] = value
                    self.export(self.modified_record(), reject=True)
                    self.assertFalse(self.output.exists())
            del self.doc["evidence"]["A1"][field]

    def test_no_implicit_images(self):
        for row in self.doc["evidence"].values():
            row["source"] = str(SHOTS / row["source"])
        html = self.export(self.modified_record(), watch_images=True)
        self.assertNotIn("data:image/", html.lower())
        self.assertEqual(self.page.images, [])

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
