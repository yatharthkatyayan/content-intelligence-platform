"""Regression checks for V3 original-audio camera-only animation."""
import unittest

from pydantic import ValidationError
from app.amv_v3_camera import V3CameraKeyframe, v3_camera_video_filter, validate_camera_beats
from app.main import CreativeRenderRequest, CreativeScene, CreativeVisual, SourceDialogueWord


def demo_scene():
    return CreativeScene(
        order=0, type="PLAY_SOURCE",
        sourceStartTimeSeconds=100.0, sourceEndTimeSeconds=104.0,
        visual=CreativeVisual(type="VIDEO", framing="COVER_CROP",
                              motion="STATIC", focusX=0.50),
        v3CameraKeyframes=[
            V3CameraKeyframe(atSeconds=0, focusX=.5, zoomScale=1.0),
            V3CameraKeyframe(atSeconds=1.0, focusX=.5, zoomScale=1.0),
            V3CameraKeyframe(atSeconds=2.5, focusX=.55, zoomScale=1.045),
            V3CameraKeyframe(atSeconds=4.0, focusX=.55, zoomScale=1.045),
        ]
    )


class CameraCurves(unittest.TestCase):
    def test_source_local_curve_has_smooth_step_and_preroll(self):
        scene = demo_scene()
        a = v3_camera_video_filter(
            beats=scene.v3CameraKeyframes,
            duration_seconds=4.0, preroll_seconds=2.7,
            grade_prefix="", source_label="[0:v]",
        )
        self.assertIn("eval=frame", a)
        self.assertIn("(t-2.700000)", a)
        self.assertIn("3-2*", a)
        self.assertIn("crop=1080:1080", a)
        self.assertIn("setsar=1", a)
        self.assertIn("[video]", a)
        self.assertEqual(a.count("[0:v]"), 1)

    def test_no_micro_keyframes_or_teleport_pan(self):
        with self.assertRaisesRegex(ValueError, "450ms"):
            validate_camera_beats([
                V3CameraKeyframe(atSeconds=0),
                V3CameraKeyframe(atSeconds=.2),
                V3CameraKeyframe(atSeconds=4),
            ],4)
        with self.assertRaisesRegex(ValueError, "pan exceeds"):
            validate_camera_beats([
                V3CameraKeyframe(atSeconds=0, focusX=.4),
                V3CameraKeyframe(atSeconds=3, focusX=.7),
            ],3)
        with self.assertRaisesRegex(ValueError, "end at exact"):
            validate_camera_beats([
                V3CameraKeyframe(atSeconds=0),
                V3CameraKeyframe(atSeconds=1.5),
            ],3)

    def test_explicit_camera_only_v3_keeps_original_audio_words(self):
        scene=demo_scene()
        request=CreativeRenderRequest(
            sourceUrl="local-media:///episode3.mkv",
            outputName="v3-camera-test.mp4",
            amvStyle="AMV_V3",
            sourceDialogueCaptionPreset="AMV_V3_CAMERA_ONLY",
            channelBrand=True,
            pictureGrade="PREMIUM_SDR_BOLD",
            renderProfile="NATIVE_SQUARE_1080_CAS018",
            videoFramingPolicy="SCENE",
            sourceDialogueWords=[
                SourceDialogueWord(
                    wordIndex=7, text="Gojo", startTimeSeconds=100.5,
                    endTimeSeconds=101.0, verified=True,
                ),
            ],
            scenes=[scene]
        )
        self.assertEqual(request.sourceDialogueCaptionPreset,"AMV_V3_CAMERA_ONLY")
        self.assertEqual(len(request.scenes[0].v3CameraKeyframes),4)

    def test_v2_never_accepts_camera_only_caption_preset(self):
        with self.assertRaises(ValidationError):
            CreativeRenderRequest(
                sourceUrl="local-media:///episode3.mkv",
                outputName="v2-must-reject.mp4",
                amvStyle="AMV_V2",
                sourceDialogueCaptionPreset="AMV_V3_CAMERA_ONLY",
                channelBrand=True,
                renderProfile="NATIVE_SQUARE_1080_CAS018",
                pictureGrade="PREMIUM_SDR_BOLD",
                videoFramingPolicy="SCENE",
                scenes=[demo_scene()],
            )


if __name__ == "__main__":
    unittest.main()
