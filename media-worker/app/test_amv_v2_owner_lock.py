"""Owner-approved AMV V2 production defaults and backward-compatibility guards."""
import unittest
from pydantic import ValidationError
from app.main import CreativeRenderRequest, CreativeScene, CreativeVisual


def sample_request(**overrides):
    args = {
        "outputName": "amv-owner-lock-check.mp4",
        "sourceUrl": "local-media:///episode.mkv",
        "renderProfile": "NATIVE_SQUARE_1080_CAS018",
        "videoFramingPolicy": "SCENE",
        "pictureGrade": "PREMIUM_SDR_BOLD",
        "amvStyle": "AMV_V2",
        "scenes": [CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=5, sourceEndTimeSeconds=13,
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP")
        )],
    }
    args.update(overrides)
    return CreativeRenderRequest(**args)


class ApprovedAmvV2OwnerLockTests(unittest.TestCase):
    def test_amv_v2_defaults_to_approved_original_logo_and_40px_preset(self):
        from app import aml_neon_brush_production as logo
        self.assertEqual(logo.TARGET_WIDTH, 390)
        self.assertEqual(logo.TARGET_OPACITY, 0.60)
        self.assertEqual((logo.LOGO_START_SECONDS, logo.LOGO_END_SECONDS), (5.0, 9.0))
        req = sample_request()
        self.assertEqual(req.sourceDialogueCaptionPreset, "AMV_V2_KINETIC_CENTER")
        self.assertEqual(req.watermarkStyle, "AML_NEON_BRUSH_GLITCH")
        self.assertFalse(req.channelBrand)

    def test_v2_disallows_old_duplicate_top_right_identity(self):
        with self.assertRaisesRegex(ValidationError, "not persistent channelBrand"):
            sample_request(channelBrand=True)

    def test_new_amv_v2_narration_fails_without_specific_causal_exception(self):
        voice_scene = CreativeScene(
            order=0, type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10, sourceEndTimeSeconds=14,
            voiceoverText="For context, the hidden order changed what happened.",
            captionText="For context, the hidden order changed what happened.",
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
        )
        with self.assertRaisesRegex(ValidationError, "defaults to no narration"):
            sample_request(scenes=[voice_scene])
        with self.assertRaisesRegex(ValidationError, "defaults to no narration"):
            sample_request(scenes=[voice_scene], amvV2NarrationJustification="Because context")

    def test_rare_exception_requires_meaningful_written_causal_explanation(self):
        voice_scene = CreativeScene(
            order=0, type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10, sourceEndTimeSeconds=14,
            voiceoverText="That decision made him the target.",
            captionText="That decision made him the target.",
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
        )
        explanation = (
            "The original dub clips show the attack but never identify the off-screen "
            "bounty decision, which is essential to understand the character's motive; "
            "add one concise setup line before the original attack audio resumes."
        )
        req = sample_request(scenes=[voice_scene], amvV2NarrationJustification=explanation)
        self.assertEqual(req.amvV2NarrationJustification, explanation)
        self.assertEqual(req.watermarkStyle, "AML_NEON_BRUSH_GLITCH")

    def test_legacy_render_is_not_modified(self):
        req = sample_request(amvStyle="DEFAULT", watermarkStyle="NONE",
                             sourceDialogueCaptionPreset="DEFAULT", channelBrand=True)
        self.assertEqual(req.watermarkStyle, "NONE")
        self.assertEqual(req.sourceDialogueCaptionPreset, "DEFAULT")
        self.assertTrue(req.channelBrand)


if __name__ == "__main__":
    unittest.main()
