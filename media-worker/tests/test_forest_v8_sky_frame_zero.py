"""Regression gates for the single-layer, source-preserving V8 sky milestone."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
from PIL import Image

from app import forest_v8_sky_frame_zero as v8


class ForestV8SkyTests(unittest.TestCase):
    @staticmethod
    def fixture():
        pix = np.zeros((941, 1672, 3), np.uint8)
        pix[:, :] = [150, 188, 210]
        # The pale cloud and sun stay absolutely pixel-identical.
        pix[68:108, 680:870] = [249, 234, 207]
        pix[92:150, 1220:1300] = [251, 225, 181]
        # These dark figure/mountain pixels must never appear on sky card.
        pix[40:200, 130:400] = [35, 42, 29]
        pix[145:180, 440:480] = [225, 202, 164]  # stray leaf-colored fragment
        pix[320:850, :] = [92, 129, 119]
        exclusion = np.zeros((941, 1672), np.uint8)
        exclusion[0:290, 0:450] = 255
        return Image.fromarray(pix, "RGB"), exclusion

    def test_v8_is_one_opaque_xy_sky_at_original_depth(self):
        self.assertEqual(v8.Z, 1000.0)
        self.assertIn("sky-only-reference-v8", str(v8.REL))
        image, exclusion = self.fixture()
        sky = v8.sky_from_source(image, exclusion)
        self.assertEqual(sky.size, (1672, 941))
        self.assertEqual(sky.getextrema()[3], (255, 255))
        self.assertEqual(sky.getpixel((600, 700)), (150, 188, 210, 255))

    def test_original_exposed_sun_cloud_and_blue_sky_are_unchanged(self):
        image, exclusion = self.fixture()
        sky = v8.sky_from_source(image, exclusion)
        for xy in ((760, 90), (1260, 120), (1100, 80)):
            self.assertEqual(sky.getpixel(xy)[:3], image.getpixel(xy))

    def test_no_old_ghost_branch_or_mountain_backplate(self):
        image, exclusion = self.fixture()
        sky = v8.sky_from_source(image, exclusion)
        # Old black tree ink hidden by source exclusion must not survive.
        self.assertEqual(sky.getpixel((250, 120)), (150, 188, 210, 255))
        self.assertEqual(sky.getpixel((460, 155)), (150, 188, 210, 255))
        # Old teal mountain in lower rows must never contaminate sky.
        self.assertEqual(sky.getpixel((650, 650)), (150, 188, 210, 255))

    def test_sky_cannot_use_unverified_or_missing_reference(self):
        with TemporaryDirectory() as temp:
            with self.assertRaises((ValueError, OSError)):
                v8.render(Path(temp))
            with self.assertRaises((ValueError, OSError)):
                v8.verify(Path(temp))

    def test_inspection_blocks_non_sky_or_path_traversal(self):
        with TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                v8.inspect(Path(temp), "../some-image")
            with self.assertRaises(ValueError):
                v8.inspect(Path(temp), "mountains")


if __name__ == "__main__":
    unittest.main()
