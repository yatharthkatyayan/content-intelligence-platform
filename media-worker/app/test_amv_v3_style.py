"""Opt-in AMV V3 quality and V2 regression acceptance tests."""
import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError
from app.caption_renderer import CaptionCue, write_source_dialogue_ass
from app.main import CreativeRenderRequest, CreativeScene, CreativeVisual, SourceDialogueWord


def sample_v3(**override):
    sample = {
        "sourceUrl": "local-media:///JJK-S02E03.mkv",
        "outputName": "v3-style-test.mp4",
        "amvStyle": "AMV_V3",
        "channelBrand": True,
        "pictureGrade": "PREMIUM_SDR_BOLD",
        "renderProfile": "NATIVE_SQUARE_1080_CAS018",
        "videoFramingPolicy": "SCENE",
        "sourceDialogueWords": [
            SourceDialogueWord(
                wordIndex=1, text="Gojo", startTimeSeconds=1.0,
                endTimeSeconds=1.35, verified=True,
            )
        ],
        "scenes": [CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=0.5, sourceEndTimeSeconds=3.0,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="STATIC",
            ),
        )],
    }
    sample.update(override)
    return CreativeRenderRequest(**sample)


class AmvV3LockTests(unittest.TestCase):
    def test_explicit_v3_lock(self):
        v3 = sample_v3()
        self.assertEqual(v3.sourceDialogueCaptionPreset, "AMV_V3_KINETIC_EMPHASIS")
        self.assertEqual(v3.watermarkStyle, "NONE")
        self.assertTrue(v3.channelBrand)
        self.assertEqual(v3.renderProfile, "NATIVE_SQUARE_1080_CAS018")

    def test_original_v2_still_retains_glitch_logo(self):
        v2 = sample_v3(amvStyle="AMV_V2", channelBrand=False)
        self.assertEqual(v2.sourceDialogueCaptionPreset, "AMV_V2_KINETIC_CENTER")
        self.assertEqual(v2.watermarkStyle, "AML_NEON_BRUSH_GLITCH")

    def test_v3_requires_real_native_aligned_words(self):
        with self.assertRaises(ValidationError):
            sample_v3(sourceDialogueWords=[])
        with self.assertRaises(ValidationError):
            sample_v3(sourceDialogueWords=[
                SourceDialogueWord(
                    wordIndex=1, text="fake", startTimeSeconds=1,
                    endTimeSeconds=1.5, verified=False
                )
            ])

    def test_v3_no_double_brand_and_no_narrator(self):
        with self.assertRaises(ValidationError):
            sample_v3(watermarkStyle="AML_NEON_BRUSH_GLITCH")
        with self.assertRaises(ValidationError):
            sample_v3(channelBrand=False)
        with self.assertRaises(ValidationError):
            sample_v3(scenes=[CreativeScene(
                order=0, type="NARRATION_OVER_SOURCE",
                sourceStartTimeSeconds=1, sourceEndTimeSeconds=3,
                voiceoverText="Filler story context.",
                visual=CreativeVisual(type="VIDEO", framing="COVER_CROP")
            )])

    def test_v3_no_scene_grade_override(self):
        with self.assertRaises(ValidationError):
            sample_v3(scenes=[CreativeScene(
                order=0, type="PLAY_SOURCE", sourceStartTimeSeconds=1,
                sourceEndTimeSeconds=3,
                visual=CreativeVisual(type="VIDEO", framing="COVER_CROP",
                                      pictureGrade="PREMIUM_SDR_MAX_RICH")
            )])


class AmvV3AssWriterTests(unittest.TestCase):
    def test_big_kinetic_cues_preserve_dub_timing_and_words(self):
        cues = [
            CaptionCue("Toji caught Gojo.", 0.12, 1.25),
            CaptionCue("We're inside Jujutsu High's barrier.", 1.29, 3.14),
        ]
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "v3.ass"
            written = write_source_dialogue_ass(
                cues, output, preserve_timing=True,
                canvas_width=1080, canvas_height=1080,
                style_preset="AMV_V3_KINETIC_EMPHASIS",
            )
            result = output.read_text(encoding="utf-8")
            self.assertEqual(written, cues)
            self.assertIn("V3Kinetic", result)
            self.assertIn(r"\fscx95\fscy95", result)
            self.assertIn(r"\fscx108\fscy108", result)
            self.assertIn(r"\1c&H0037BDFF&", result)
            self.assertIn("TOJI", result.upper())
            self.assertIn("GOJO", result.upper())
            self.assertIn("JUJUTSU", result.upper())
            self.assertEqual(result.count("Dialogue: "), 4)
            self.assertIn("0:00:00.12", result)
            self.assertIn("0:00:03.14", result)

    def test_v3_rejects_inferred_clock_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "verified native word clocks"):
                write_source_dialogue_ass(
                    [CaptionCue("TOJI", 0, 1)],
                    Path(folder) / "should-not-exist.ass",
                    preserve_timing=False, style_preset="AMV_V3_KINETIC_EMPHASIS",
                    canvas_width=1080, canvas_height=1080,
                )


if __name__ == "__main__":
    unittest.main()
