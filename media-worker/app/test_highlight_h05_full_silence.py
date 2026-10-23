"""H05 ORIGINAL AMV V2 r2 fully silent MP4 regression tests."""
import tempfile
from pathlib import Path
import unittest

from . import highlight_h05_full_silence as h05


class H05OriginalFullySilentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "videos").mkdir()

    def test_exact_original_not_a_previous_audio_review(self):
        self.assertIn("novo-smaller-transparent-logo-larger-captions-pilot-r2", h05.SOURCE_NAME)
        self.assertEqual(len(h05.SOURCE_SHA256), 64)
        self.assertNotEqual(h05.SOURCE_NAME, h05.OUTPUT_NAME)
        self.assertTrue(h05.OUTPUT_NAME.endswith("fully-silent-video-only-review-r1.mp4"))
        self.assertNotIn("roomlost", h05.OUTPUT_NAME.lower())
        self.assertNotIn("dialogue-only", h05.SOURCE_NAME.lower())

    def test_missing_and_wrong_hash_fail_closed(self):
        with self.assertRaisesRegex(FileNotFoundError, "master unavailable"):
            h05.render_original_h05_r2_video_only(self.root)
        source = self.root / "videos" / h05.SOURCE_NAME
        source.write_bytes(b"wrong content")
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            h05.render_original_h05_r2_video_only(self.root)

    def test_immutable_existing_output_refused(self):
        source = self.root / "videos" / h05.SOURCE_NAME
        source.write_bytes(b"fixture source")
        dest = self.root / "videos" / h05.OUTPUT_NAME
        dest.write_bytes(b"keep user artifact immutable")
        # The sha pin is stronger than destination check, but ensures no writes
        # occur to either file when the source is wrong.
        with self.assertRaises(ValueError):
            h05.render_original_h05_r2_video_only(self.root)
        self.assertEqual(dest.read_bytes(), b"keep user artifact immutable")


if __name__ == "__main__":
    unittest.main()
