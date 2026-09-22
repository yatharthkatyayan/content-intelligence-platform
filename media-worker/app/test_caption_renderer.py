import sys
import tempfile
import unittest
from pathlib import Path


MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app.caption_renderer import (  # noqa: E402
    build_caption_cues,
    split_caption_phrases,
    write_caption_ass,
)


class CaptionRendererTest(unittest.TestCase):

    def test_phrase_chunks_stay_small(self):
        phrases = split_caption_phrases(
            "Did an AI just break out of a secure testing environment?"
        )

        self.assertGreater(len(phrases), 1)
        self.assertTrue(
            all(len(phrase.split()) <= 4 for phrase in phrases)
        )

    def test_timed_cues_cover_full_duration(self):
        cues = build_caption_cues(
            "Diablo knew Shion was struggling against Razul.",
            duration_seconds=4.2,
            phrase_timing=True,
        )

        self.assertEqual(0.0, cues[0].start_seconds)
        self.assertAlmostEqual(
            4.2,
            cues[-1].end_seconds,
            places=6,
        )

        for previous, current in zip(cues, cues[1:]):
            self.assertAlmostEqual(
                previous.end_seconds,
                current.start_seconds,
                places=6,
            )

    def test_static_caption_uses_one_full_duration_cue(self):
        cues = build_caption_cues(
            "A deliberate visual hold",
            duration_seconds=2.5,
            phrase_timing=False,
        )

        self.assertEqual(1, len(cues))
        self.assertEqual(0.0, cues[0].start_seconds)
        self.assertEqual(2.5, cues[0].end_seconds)

    def test_ass_file_contains_centered_phrase_events(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "captions.ass"

            cues = write_caption_ass(
                caption_text=(
                    "The next mission will carry four astronauts "
                    "around the Moon."
                ),
                duration_seconds=4.0,
                caption_style="EMPHASIS",
                phrase_timing=True,
                output_path=output_path,
            )

            rendered = output_path.read_text(encoding="utf-8")

            self.assertGreater(len(cues), 1)
            self.assertIn("[Events]", rendered)
            self.assertIn("\\pos(540,800)", rendered)
            self.assertIn("Dialogue: 0,", rendered)


if __name__ == "__main__":
    unittest.main()
