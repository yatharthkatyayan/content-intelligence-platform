"""H05 ORIGINAL AMV V2 r2 sound-score pause cleanup safety and timing."""
import math
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from . import highlight_h05_native_score_cleanup as scrub


class H05OriginalNativeScoreCleanupTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name)
        (self.root / "videos").mkdir()
        self.master = self.root / "videos" / scrub.SOURCE_NAME
        self.master.write_bytes(b"nonmatching-h05-video")

    def test_muted_mid_gap_but_not_near_dialogue_or_action(self):
        for start, end in scrub.PAUSES:
            self.assertAlmostEqual(scrub.native_gain_at(start - 0.08), 1, places=7)
            self.assertAlmostEqual(scrub.native_gain_at(start + scrub.RAMP_SECONDS), 0, places=7)
            self.assertAlmostEqual(scrub.native_gain_at((start + end) / 2), 0, places=7)
            self.assertAlmostEqual(scrub.native_gain_at(end - scrub.RAMP_SECONDS), 0, places=7)
            self.assertAlmostEqual(scrub.native_gain_at(end + 0.08), 1, places=7)
            for n in range(1, 9):
                v = scrub.native_gain_at(start + (end - start) * n / 9)
                self.assertTrue(0 <= v <= 1)
        for timestamp in (0, 2.0, 20.4, 21.70, 25.65, 30.0,
                          39.0, 43.0, 45.6, 51.0, 56.7, 59.1, 61.3, 62.55, 64):
            self.assertAlmostEqual(scrub.native_gain_at(timestamp), 1)

    def test_scoped_filter_has_no_phonk_or_extra_stem(self):
        f = scrub.filtergraph()
        self.assertIn("volume='", f)
        self.assertIn("eval=frame[clean]", f)
        self.assertEqual(f.count("min(max((t-"), len(scrub.PAUSES))
        self.assertNotIn("[1:a", f)
        self.assertNotIn("amix", f)
        self.assertNotIn("sidechain", f)
        self.assertNotIn("loudnorm", f)

    def test_original_sha_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "SHA changed"):
            scrub.run_original_h05_r2_cleanup(self.root)

    def test_distinct_immutable_output_and_no_roomlost(self):
        self.assertNotEqual(scrub.SOURCE_NAME, scrub.OUTPUT_NAME)
        self.assertTrue(scrub.OUTPUT_NAME.endswith("native-score-quiet-gaps-muted-review-r1.mp4"))
        self.assertNotIn("roomlost", scrub.OUTPUT_NAME.lower())
        self.assertEqual(len(scrub.SOURCE_SHA256), 64)


if __name__ == "__main__":
    unittest.main()
