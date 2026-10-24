"""Deterministic unit and cheap local FFmpeg smoke tests for the opt-in POC.

Run from media-worker: python -m unittest discover -s tests -p 'test_multiplane_depth_travel.py'
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError
from PIL import Image

from app.multiplane_depth_travel import (
    MultiplaneLayer,
    MultiplanePOCRequest,
    RENDER_SIZES,
    _safe_png,
    demo_images,
    frame_at,
    layer_transform,
    render_multiplane_poc,
)


class MultiplaneDepthTravelTest(unittest.TestCase):
    def test_validation_exact_seven_ordered_planes(self):
        with self.assertRaises(ValidationError):
            MultiplanePOCRequest(demo=False, layers=[])
        with self.assertRaises(ValidationError):
            MultiplanePOCRequest(renderSize="ARBITRARY")
        with self.assertRaises(ValidationError):
            MultiplanePOCRequest(outputName="../../escaped.mp4")
        specs = [MultiplaneLayer(image="assets/x.png", depth=i+1) for i in range(7)]
        self.assertEqual(len(MultiplanePOCRequest(demo=False, layers=specs).layers), 7)
        specs[2].depth = specs[1].depth
        with self.assertRaises(ValidationError):
            MultiplanePOCRequest(demo=False, layers=specs)

    def test_demo_is_seven_real_transparent_layers(self):
        size = (180, 320)
        planes, depths, background = demo_images(size)
        self.assertEqual(len(planes), 7)
        self.assertEqual(len(depths), 7)
        for plane in planes:
            self.assertEqual(plane.mode, "RGBA")
            self.assertEqual(plane.size, size)
            self.assertEqual(plane.getpixel((size[0]//2, size[1]//2))[3], 0)
            self.assertGreater(plane.getchannel("A").getbbox()[2], 10)
        self.assertEqual(background.getpixel((0,0))[3], 255)

    def test_camera_visibly_crosses_every_plane(self):
        size = (180, 320)
        planes, depths, back = demo_images(size)
        beginning = frame_at(0.0, planes, depths, back, .012, -.006)
        middle = frame_at(0.5, planes, depths, back, .012, -.006)
        end = frame_at(1.0, planes, depths, back, .012, -.006)
        self.assertNotEqual(beginning.tobytes(), middle.tobytes())
        self.assertNotEqual(middle.tobytes(), end.tobytes())
        # Regression: r1 cleared every portal too early, leaving a long static
        # end hold. At 72% of runtime a late/deep portal must still be present.
        late = frame_at(.72, planes, depths, back, .012, -.006)
        self.assertNotEqual(late.tobytes(), back.convert("RGB").tobytes())
        self.assertEqual(end.tobytes(), back.convert("RGB").tobytes())
        # Once the camera passes a plane it must stop occluding deeper planes.
        self.assertIsNone(layer_transform(planes[0], size, depths[0], depths[0], 0, 0))
        self.assertIsNone(layer_transform(planes[0], size, depths[0], 0.9, 0, 0))
        self.assertIsNotNone(layer_transform(planes[-1], size, depths[-1], 0, 0, 0))

    def test_local_image_security(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            base = root / "images" / "multiplane-poc"
            base.mkdir(parents=True)
            asset = base / "sample.png"
            Image.new("RGBA", (180,320), (20,40,60,0)).save(asset)
            self.assertEqual(_safe_png(root, "sample.png"), asset.resolve())
            for attempt in ("../sample.png", "/etc/hosts", "http://wrong.com/x.png",
                            r"..\bad.png"):
                with self.assertRaises(ValueError):
                    _safe_png(root, attempt)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg tools not on PATH")
    def test_real_mp4_smoke_and_no_overwrite(self):
        # Small temporary encoder dimensions while preserving the real request
        # schema and output/manifest/hash/ffprobe/no-overwrite path.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            req = MultiplanePOCRequest(
                outputName="multiplane-unittest-smoke-r1.mp4",
                renderSize="PREVIEW_540", durationSeconds=3, fps=24,
            )
            with patch.dict(RENDER_SIZES, {"PREVIEW_540": (120, 216)}):
                result = render_multiplane_poc(req, root)
            self.assertEqual(result["width"], 120)
            self.assertEqual(result["height"], 216)
            self.assertEqual(result["frameCount"], 72)
            self.assertEqual(len(result["layers"]), 7)
            self.assertTrue((root / result["relativePath"]).exists())
            manifest = (root / "videos" / req.outputName).with_suffix(".json")
            self.assertEqual(json.loads(manifest.read_text())["sha256"], result["sha256"])
            with self.assertRaises(FileExistsError):
                render_multiplane_poc(req, root)


if __name__ == "__main__":
    unittest.main()
