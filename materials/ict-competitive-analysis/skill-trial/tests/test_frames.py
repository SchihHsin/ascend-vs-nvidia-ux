"""抽帧 CLI 回归测试。所有视频都是临时合成的测试夹具，不是产品证据。"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[4] / ".agents/skills/competitive-analysis/scripts/frames.py"
FFMPEG = shutil.which(os.environ.get("FFMPEG_BINARY", "ffmpeg"))


class FramesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.video = self.root / "测试 100% $(touch unexpected).mp4"
        self.out = self.root / "帧 %03d"

    def clip(self):
        if not FFMPEG:
            self.skipTest("真实视频测试需要 ffmpeg 或 FFMPEG_BINARY")
        # 2 fps，每色 4 帧，每段 2 秒，共 6 秒。
        rgb = b"".join(bytes(color) * (16 * 16 * 4)
                       for color in [(255, 0, 0), (0, 255, 0), (0, 0, 255)])
        subprocess.run([
            FFMPEG, "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", "16x16", "-framerate", "2", "-i", "pipe:0",
            "-c:v", "mpeg4", "-pix_fmt", "yuv420p", str(self.video),
        ], input=rgb, check=True)

    def cli(self, start="0", action="00:00:02.5", end="5", source=None, video=None, binary=FFMPEG):
        args = [sys.executable, str(SCRIPT), str(video or self.video), "--start", start,
                "--action", action, "--end", end, "--out", str(self.out)]
        if source is not None:
            args.extend(["--source", source])
        return subprocess.run(args, cwd=self.root, env=dict(os.environ, FFMPEG_BINARY=binary or ""),
                              capture_output=True, text=True, timeout=30)

    def test_real_frames_and_manifest(self):
        self.clip()
        url = "https://example.invalid/video?id=test"
        result = self.cli(start="0.1", source=url)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "unexpected").exists())
        raw = (self.out / "manifest.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.root), raw)
        data = json.loads(raw)
        self.assertEqual(data["source"], url)
        self.assertEqual(data["video"], self.video.name)
        self.assertIn("抽帧不等于连续实测", data["limitations"])
        roles = ("start", "action", "end")
        self.assertEqual(data["frames"], [
            {"role": role, "requested_seconds": time, "path": role + ".png"}
            for role, time in zip(roles, (0.1, 2.5, 5))
        ])
        for index, role in enumerate(roles):
            path = self.out / (role + ".png")
            self.assertTrue(path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            pixels = subprocess.check_output([
                FFMPEG, "-v", "error", "-pattern_type", "none", "-i", str(path), "-f", "rawvideo",
                "-pix_fmt", "rgb24", "pipe:1",
            ])
            self.assertEqual(len(pixels), 16 * 16 * 3)
            self.assertGreater(pixels[index], 240)

    def test_cleanup_if_last_frame_unavailable(self):
        self.clip()
        result = self.cli(end="7")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("7 秒", result.stderr)
        self.assertFalse(self.out.exists())

    def test_default_and_title_source(self):
        self.clip()
        for title in (None, "演示：临时测试视频"):
            with self.subTest(title=title):
                self.out = self.root / (title or "默认")
                result = self.cli(source=title)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads((self.out / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(data["source"], title or self.video.name)

    def test_playlist_disguised_as_video_is_rejected(self):
        self.clip()
        # 引用的是本测试的本地合成片，不能将播放列表当作普通视频解复用。
        playlist = self.root / "list.mp4"
        playlist.write_text(f"ffconcat version 1.0\nfile '{self.video.name}'\n", encoding="utf-8")
        result = self.cli(video=playlist)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("无法在 0 秒抽帧", result.stderr)
        self.assertFalse(self.out.exists())

    def test_existing_directory_is_untouched(self):
        self.video.touch()
        self.out.mkdir()
        sentinel = self.out / "start.png"
        sentinel.touch()
        result = self.cli(binary=sys.executable)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("不能覆盖", result.stderr)
        self.assertEqual(list(self.out.iterdir()), [sentinel])

    def test_invalid_arguments(self):
        self.video.touch()
        for options, message in [
            ({"action": "0"}, "严格递增"), ({"action": "6"}, "严格递增"),
            ({"start": "-1"}, "非负秒数"), ({"action": "00:60:00"}, "非负秒数"),
            ({"end": "nan"}, "非负秒数"), ({"source": str(self.video)}, "本地路径"),
            ({"source": self.video.as_uri()}, "本地路径"),
            ({"source": "来源：" + str(self.video)}, "本地路径"),
            ({"source": "https://user:private@example.invalid/a"}, "无凭据"),
            ({"video": "https://example.invalid/media.mp4"}, "本地视频"),
            ({"binary": str(self.root / "missing")}, "FFMPEG_BINARY"),
        ]:
            with self.subTest(options=options):
                result = self.cli(**options)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
