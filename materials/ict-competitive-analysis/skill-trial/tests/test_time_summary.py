"""使用合成时段验证 CLI，不产生试点计时记录。"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CLI = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis/scripts/time_summary.py"
HEADER = "task,stage,kind,start,end\n"
ROW = "T1,接题,工作,2026-01-01T00:00:00Z,2026-01-01T00:00:12Z\n"


def run_cli(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "记录.csv"
        path.write_text(data, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(CLI), str(path)], capture_output=True, encoding="utf-8"
        )


class TimeSummaryTests(unittest.TestCase):
    def test_overlap_and_exclusion(self):
        result = run_cli("\ufeff" + HEADER + ROW + """\
T1,选例,必要等待,2026-01-01T08:00:08+08:00,2026-01-01T00:00:20Z
T1,接题,返工,2026-01-01T00:00:05Z,2026-01-01T00:00:15Z
T1,收集,排除,2026-01-01T00:00:09Z,2026-01-01T00:00:10Z
T1,接题,排除,2026-01-01T00:00:09Z,2026-01-01T00:00:11Z
T1,收集,工作,2026-01-01T00:00:20Z,2026-01-01T00:00:21Z
T1,对照,工作,2026-01-01T00:00:21Z,2026-01-01T00:00:22Z
T1,建议,工作,2026-01-01T00:00:22Z,2026-01-01T00:00:23Z
T1,交付,工作,2026-01-01T00:00:23Z,2026-01-01T00:00:24Z
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("接题：13 秒", result.stdout)
        self.assertIn("选例：10 秒", result.stdout)
        self.assertIn("应扣重复量：10 秒（阶段内已扣 5 秒，跨阶段 5 秒）", result.stdout)
        self.assertIn("总用时：22 秒", result.stdout)

    def test_missing_stage_and_independent_tasks(self):
        result = run_cli(HEADER + ROW + ROW.replace("T1", "T2") + ROW.replace("工作", "排除"))
        self.assertEqual(result.returncode, 0, result.stderr)
        first, second = result.stdout.split("任务 T2")
        self.assertIn("接题：未记录", first)
        self.assertIn("接题：12 秒", second)
        self.assertIn("选例：未记录", second)
        self.assertNotIn("总用时", result.stdout)

    def test_bad_input_fails_before_printing_any_task(self):
        cases = [
            "", HEADER, HEADER.replace("task", "id") + ROW, HEADER + ROW + "\n",
            HEADER + ROW + 'T2,"接题', HEADER + ROW + "T2,接题,工作\n",
        ]
        for old, bad in [
            ("T1", " "), ("接题", "设计"), ("工作", "等待"), ("12Z", "00Z"),
            ("00Z", "13Z"), ("12Z", "12"), ("12Z", "12+08:60"),
            ("01-01", "02-30"), ("00:00:12Z", "12:00:00Z,多余"),
            ("2026-01-01T", ""), ("T00:00:12Z", "Z"),
        ]:
            cases.append(HEADER + ROW + ROW.replace(old, bad))
        for data in cases:
            with self.subTest(data=data):
                result = run_cli(data)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("无法读取计时记录", result.stderr)
                self.assertFalse(result.stdout)


if __name__ == "__main__":
    unittest.main()
