import unittest

from fastapi import HTTPException

from app import main
from app.main import CreativeScene, CreativeVisual


class VisualCameraMotionTest(unittest.TestCase):

    def test_cover_crop_push_in_uses_smoothstep_and_focus(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            motion="PUSH_IN",
            duration_seconds=5.0,
            picture_grade="PREMIUM_SDR_RICH",
            focus_x=0.47,
            focus_y=0.44,
            zoom_scale=1.08,
        )

        self.assertIn("curves=all=", graph)
        self.assertIn("eval=frame", graph)
        self.assertIn("t/5.000000", graph)
        self.assertIn("3-2*", graph)
        self.assertIn("iw*0.470000-540", graph)
        self.assertIn("ih*0.440000-960", graph)
        self.assertIn("0.080000", graph)
        self.assertIn("crop=1080:1920", graph)

    def test_cover_crop_pull_out_is_supported(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            motion="PULL_OUT",
            duration_seconds=3.0,
            zoom_scale=1.06,
        )

        self.assertIn("1.060000-0.060000", graph)
        self.assertIn("t/3.000000", graph)

    def test_push_in_requires_cover_crop(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1.0,
            sourceEndTimeSeconds=2.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="PORTRAIT_CENTER",
                motion="PUSH_IN",
                zoomScale=1.05,
            ),
        )

        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_push_in_requires_zoom_above_one(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1.0,
            sourceEndTimeSeconds=2.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="COVER_CROP",
                motion="PUSH_IN",
                zoomScale=1.0,
            ),
        )

        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_wide_safe_portrait_static_remains_legacy_filter(self):
        graph = main._vertical_video_filter(
            "PORTRAIT_CENTER",
            motion="STATIC",
            picture_grade="PREMIUM_SDR_RICH",
        )

        self.assertIn("scale=1080:1440", graph)
        self.assertIn("boxblur=25:10", graph)
        self.assertNotIn("eval=frame", graph)


if __name__ == "__main__":
    unittest.main()
