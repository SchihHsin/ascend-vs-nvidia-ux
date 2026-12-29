"""Executable regression tests; the example is fictional, not research evidence."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

SKILL = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis"
SCRIPT = SKILL / "scripts/review.py"
sys.path.insert(0, str(SCRIPT.parent))
SAMPLE = SKILL / "assets/example.json"
spec = importlib.util.spec_from_file_location("review", SCRIPT)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.doc = review.read(SAMPLE)
        self.row = self.doc["findings"]["F1"]

    def test_example_handoff(self):
        raw = SAMPLE.read_bytes()
        run = subprocess.run([sys.executable, str(SCRIPT), str(SAMPLE)],
                             check=True, text=True, capture_output=True)
        self.assertIn("E1、E2", run.stdout)
        self.assertIn("导出 > 文件生成后", run.stdout)
        self.assertEqual(raw, SAMPLE.read_bytes())

    def test_reject_bad_claims(self):
        for key, value in [("refs", ["MISSING"]), ("status", "操作实测"), ("condition", ""),
                           ("refs", []), ("fallback", ""), ("task", "导入")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                doc = deepcopy(self.doc)
                doc["findings"]["F1"][key] = value
                review.validate(doc)

    def test_unavailable_is_not_observation(self):
        self.doc["evidence"]["E1"]["kind"] = "受阻"
        self.row["status"] = "观察"
        with self.assertRaises(ValueError):
            review.validate(self.doc)
        self.row["status"] = "证据不足"
        review.validate(self.doc)

    def test_task_coverage(self):
        self.doc["scope"]["tasks"].append("分享")
        with self.assertRaisesRegex(ValueError, "遗漏"):
            review.validate(self.doc)

    def test_out_of_scope(self):
        self.doc["evidence"]["E1"]["product"] = "丙"
        with self.assertRaisesRegex(ValueError, "超出范围"):
            review.validate(self.doc)

    def test_frame_times_and_states(self):
        source = self.doc["evidence"]["E1"]
        source.update(kind="抽帧", seconds=[0, 1.5, 3], before="空", action="点击导出",
                      feedback="已提交", after="未知")
        review.validate(self.doc)
        self.assertIn("0/1.5/3", "\n".join(review.render(self.doc)))
        for times in ([1, 2, 2], [-1, 0, 1], [0, 2], ["1", 2, 3], [0, 1, float("inf")]):
            source["seconds"] = times
            with self.assertRaises(ValueError):
                review.validate(self.doc)

    def test_lock_shared_evidence(self):
        self.doc["findings"]["F2"] = deepcopy(self.row)
        new = deepcopy(self.doc)
        new["findings"]["F1"]["advice"] = "调整提示"
        self.assertEqual(review.compare(self.doc, new, {"F1"}, False), ["F1"])
        new["evidence"]["E2"]["observed"] = "文档更新"
        with self.assertRaisesRegex(ValueError, "F2"):
            review.compare(self.doc, new, {"F1"}, False)
        self.assertEqual(review.compare(self.doc, new, {"F1", "F2"}, False), ["F1", "F2"])

    def test_scope_confirmation(self):
        new = deepcopy(self.doc)
        new["scope"]["role"] = "管理员"
        with self.assertRaisesRegex(ValueError, "范围改变"):
            review.compare(self.doc, new, {"F1"}, False)
        self.assertEqual(review.compare(self.doc, new, {"F1"}, True), ["F1"])

    def test_duplicate_ids(self):
        with self.assertRaisesRegex(ValueError, "重复字段"):
            json.loads('{"F1": {}, "F1": {}}', object_pairs_hook=review.unique_keys)


if __name__ == "__main__":
    unittest.main()
