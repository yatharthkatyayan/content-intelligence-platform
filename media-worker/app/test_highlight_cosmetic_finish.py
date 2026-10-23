"""Owner-scope safe deterministic 25fps aesthetic grain and metadata export tests."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from . import highlight_cosmetic_finish as finish


class FinishTests(unittest.TestCase):
    def setUp(self):
        self.holder = tempfile.TemporaryDirectory()
        self.addCleanup(self.holder.cleanup)
        self.root = Path(self.holder.name)
        (self.root / "videos").mkdir()
        self.source = self.root / "videos" / finish.SOURCE_NAME
        self.source.write_bytes(b"x" * 2048)

    def test_filter_is_explicit_25fps_eight_percent_gray_overlay(self):
        f = finish.finish_graph()
        self.assertIn("fps=25", f)
        self.assertIn("noise=alls=100:allf=t+u", f)
        self.assertIn("A*0.92+B*0.08", f)
        self.assertIn("format=yuv420p", f)
        self.assertEqual(finish.TARGET_FPS, 25)
        self.assertEqual(finish.GRAIN_OPACITY, 0.08)

    def test_new_immutable_output_and_pinned_original_only(self):
        base = dict(
            media_root=self.root,
            source_file_name=finish.SOURCE_NAME,
            source_sha256=finish.sha256(self.source),
            output_file_name=finish.OUTPUT_NAME,
            output_fps=25, grain_opacity=0.08,
            audio_mode="PRESERVE_ORIGINAL",
        )
        for bad in (
            dict(output_fps=24), dict(grain_opacity=0.15),
            dict(audio_mode="CHANGE_PITCH"), dict(output_file_name="../out.mp4"),
            dict(source_file_name="old-approved.mp4"),
        ):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "bounded"):
                finish.make_preview(**dict(base, **bad))
        with self.assertRaisesRegex(ValueError, "SHA"):
            finish.make_preview(**dict(base, source_sha256="0" * 64))
        (self.root / "videos" / finish.OUTPUT_NAME).write_bytes(b"do-not-overwrite")
        with self.assertRaisesRegex(ValueError, "already exists"):
            finish.make_preview(**base)

    @patch.object(finish, "probe")
    def test_audio_preservation_preflight(self, probe):
        probe.return_value = {
            "format": {"duration": "76.868"},
            "streams": [
                {"codec_type": "video", "codec_name": "h264",
                 "width": 1080, "height": 1080},
                {"codec_type": "audio", "codec_name": "mp3"},
            ],
        }
        with self.assertRaisesRegex(ValueError, "H264/AAC"):
            finish.make_preview(
                self.root, source_file_name=finish.SOURCE_NAME,
                source_sha256=finish.sha256(self.source),
                output_file_name=finish.OUTPUT_NAME,
                output_fps=25, grain_opacity=0.08,
                audio_mode="PRESERVE_ORIGINAL",
            )
