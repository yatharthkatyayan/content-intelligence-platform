"""Offline safety/geometry tests for fixed stickman Short worker experiment."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import stickman_preview as p


class StickmanPreviewTest(unittest.TestCase):
    def test_fixed_9_by_16_scene_is_mobile_safe_and_uses_preset_story(self):
        self.assertEqual(6, len(p.SCENES))
        self.assertEqual((540, 960, 24), (p.W, p.H, p.FPS))
        image = p.frame(0, 0.5, 5.0)
        self.assertEqual((540, 960), image.size)
        self.assertEqual("RGB", image.mode)
        self.assertNotEqual(image.getpixel((270, 390)), image.getpixel((270, 900)))
        for scene in range(6):
            self.assertEqual((540, 960), p.frame(scene, 1, 5).size)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "requires local FFmpeg")
    def test_existing_valid_video_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / p.DEST_NAME
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                 "-f", "lavfi", "-i", "color=c=white:s=1080x1920:r=24:d=1",
                 "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                 "-t", "20", "-c:v", "libx264", "-preset", "ultrafast",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", str(video)],
                check=True, timeout=100,
            )
            before = video.read_bytes()
            with patch.object(p, "_audio", side_effect=AssertionError("re-rendered")):
                result = p.render_stickman_preview(Path(directory))
            self.assertEqual("ALREADY_PRESENT", result["status"])
            self.assertEqual(before, video.read_bytes())
            self.assertEqual(1080, result["width"])
            self.assertEqual(1920, result["height"])

    def test_rejects_nonexistent_media_no_side_effects(self):
        with tempfile.TemporaryDirectory() as directory:
            bogus = Path(directory) / "bogus.mp4"
            bogus.write_bytes(b"not a video")
            with self.assertRaises(RuntimeError):
                p._inspect(bogus)


if __name__ == "__main__":
    unittest.main()
