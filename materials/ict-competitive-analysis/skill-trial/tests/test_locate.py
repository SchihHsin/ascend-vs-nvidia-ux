"""Synthetic UTF-8 subtitle fixtures, no product claims."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis/scripts/locate.py"


class LocateTest(unittest.TestCase):
    def run_cli(self, sample, *args):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "示例.vtt"
            path.write_text(sample, encoding="utf-8-sig")
            return subprocess.run([sys.executable, str(SCRIPT), str(path), *args],
                                  text=True, capture_output=True)

    def test_rolling_webvtt(self):
        sample = """WEBVTT

NOTE 忽略
00:10.000 --> 00:13.500
指派

one
00:00.000 --> 00:02.000
指派

00:01.500 --> 00:03.500 position:50%
<b>Assign</b> 指派

00:15.000 --> 00:17.000
请指派
"""
        result = self.run_cli(sample, "--term", "assign", "--term", "指派")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("--start"), 2)
        self.assertIn("Assign 指派", result.stdout)
        self.assertIn("--start 0.500 --action 2.500 --end 3.500", result.stdout)
        self.assertLess(result.stdout.index("Assign"), result.stdout.index("请指派"))

    def test_srt_and_no_match(self):
        raw = "1\r\n00:00:00,000 --> 00:00:01,200\r\n打开\r\n"
        found = self.run_cli(raw, "--term", "打开")
        self.assertIn("--start 0.000 --action 0.600 --end 1.200", found.stdout)
        missing = self.run_cli(raw, "--term", "收起")
        self.assertIn("未命中", missing.stdout)
        self.assertNotIn("--action", missing.stdout)

    def test_malformed(self):
        for sample in ["no timestamps", "00:10.000 --> 00:09.000\n指派"]:
            result = self.run_cli(sample, "--term", "指派")
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("--start", result.stdout)


if __name__ == "__main__":
    unittest.main()
