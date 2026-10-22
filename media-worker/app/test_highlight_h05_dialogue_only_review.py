"""Verify H05 ORIGINAL r2 dialogue-only gating and immutable input safety."""
import tempfile
from pathlib import Path
import unittest

from . import highlight_h05_dialogue_only_review as voice


class H05OriginalR2DialogueOnlyReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "videos").mkdir()
        self.original = self.root / "videos" / voice.SOURCE_NAME
        self.original.write_bytes(b"not the hash-approved video")

    def test_speech_is_protected_and_no_dialogue_is_actually_muted(self):
        self.assertEqual(voice.SOURCE_WORD_COUNT, 83)
        self.assertEqual(len(voice.SPEECH_WINDOWS), 13)
        self.assertEqual(voice.gain_at(0), 1)
        for t in (0.07, 1.2, 6.7, 11.7, 20.0, 21.8, 25.1,
                  43.9, 48.5, 52.72, 55.55, 59.4, 63.55):
            self.assertAlmostEqual(voice.gain_at(t), 1, places=5, msg=str(t))
        for t in (21.15, 25.0 + 4.0, 30.0, 36.0, 39.5,
                  46.5, 57.9, 62.03, 64.34):
            self.assertEqual(voice.gain_at(t), 0.0, msg=str(t))
        for t in (3.40, 8.0, 9.9, 56.8, 64.13):
            self.assertGreaterEqual(voice.gain_at(t), 0)
            self.assertLessEqual(voice.gain_at(t), 1)

    def test_ffmpeg_uses_original_native_bus_only(self):
        f = voice.dialogue_only_filtergraph()
        self.assertIn("[0:a:0]aresample=48000", f)
        self.assertIn("volume='min(1,", f)
        self.assertIn("eval=frame[voice]", f)
        self.assertEqual(f.count("min(max(("), len(voice.SPEECH_WINDOWS) * 2 - 1)
        self.assertNotIn("[1:a", f)
        self.assertNotIn("amix", f)
        self.assertNotIn("loudnorm", f)
        self.assertNotIn("sidechain", f)

    def test_original_sha_must_match_and_derivative_never_overwrites(self):
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            voice.render_original_r2_dialogue_only(self.root)
        self.assertNotEqual(voice.SOURCE_NAME, voice.OUTPUT_NAME)
        self.assertTrue(voice.OUTPUT_NAME.endswith("-dialogue-only-audio-review-r1.mp4"))
        self.assertNotIn("roomlost", voice.OUTPUT_NAME.lower())
        self.assertEqual(len(voice.SOURCE_SHA256), 64)

    def test_windows_order_and_muted_coverage(self):
        prev = 0
        for start, end in voice.SPEECH_WINDOWS:
            self.assertLess(start, end)
            self.assertGreaterEqual(start, prev)
            prev = end
        muted = (voice.EXPECTED_MP4_DURATION_SECONDS -
                 sum(b - a for a, b in voice.SPEECH_WINDOWS))
        self.assertAlmostEqual(muted, 24.678, places=2)
        self.assertAlmostEqual(voice.gain_at(63.70), 1)


if __name__ == "__main__":
    unittest.main()
