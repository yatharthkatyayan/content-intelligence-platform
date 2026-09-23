import sys
import unittest
from pathlib import Path

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from fastapi import HTTPException  # noqa: E402

from app.main import (  # noqa: E402
    CreativeRenderRequest,
    CreativeScene,
    CreativeVisual,
    _vertical_video_filter,
    resolve_video_framing,
    validate_creative_scene,
)


class CreativeRendererTest(unittest.TestCase):
    def test_video_framing_defaults_to_non_destructive_fit_blur(self):
        request = CreativeRenderRequest(
            sourceUrl="https://www.youtube.com/watch?v=episode",
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=12.25,
                    sourceEndTimeSeconds=18.75,
                )
            ],
            outputName="anime-short.mp4",
        )

        self.assertEqual("FIT_BLUR", request.videoFramingPolicy)
        self.assertIn("boxblur", _vertical_video_filter("FIT_BLUR"))

    def test_scene_policy_allows_explicit_cover_crop_for_video(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="COVER_CROP",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(
            "COVER_CROP",
            resolve_video_framing(scene, "SCENE"),
        )
        self.assertNotIn("boxblur", _vertical_video_filter("COVER_CROP"))

    def test_video_visual_rejects_image_motion(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="FIT_BLUR",
                motion="PAN_LEFT",
            ),
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)


if __name__ == "__main__":
    unittest.main()
