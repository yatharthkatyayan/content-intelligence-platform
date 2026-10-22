"""Fail-closed owner-source watermark tests; zero episode renders."""
import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from app import aml_neon_brush_production as aml


class AMLNeonBrushProductionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="aml-neon-prod-test-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def test_missing_original_refuses_preview_upscale(self):
        with self.assertRaisesRegex(ValueError, "High-resolution owner-approved"):
            aml.resolve_approved_logo(self.root)

    def test_low_resolution_preview_refused_even_when_named_as_original(self):
        path = self.root / "images" / "branding" / "anime_moment_lab_neon_brush_original.png"
        path.parent.mkdir(parents=True)
        Image.new("RGBA", (280, 93), (255, 200, 0, 0)).save(path)
        with self.assertRaisesRegex(ValueError, "SHA256 differs"):
            aml.resolve_approved_logo(self.root)

    def test_corrupt_full_resolution_lookalike_does_not_bypass_source_sha(self):
        path = self.root / "images" / "branding" / "anime_moment_lab_neon_brush_original.png"
        path.parent.mkdir(parents=True)
        Image.new("RGBA", (2172, 724), (0, 10, 50, 0)).save(path)
        with self.assertRaisesRegex(ValueError, "SHA256 differs"):
            aml.resolve_approved_logo(self.root)

    def test_source_sha_and_geometry_are_exact_owner_selection(self):
        self.assertEqual(aml.APPROVED_SIZE, (2172, 724))
        self.assertEqual(aml.APPROVED_SHA256,
                         "c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658")
        self.assertEqual((aml.LOGO_START_SECONDS, aml.LOGO_END_SECONDS), (5.0, 9.0))
        self.assertEqual(aml.TARGET_WIDTH, 390)
        self.assertEqual(aml.TARGET_OPACITY, 0.60)

    def test_logo_clean_steady_region_not_blurred(self):
        logo = Image.new("RGBA", (112, 38), (0, 0, 0, 0))
        d = ImageDraw.Draw(logo)
        d.rectangle((10, 9, 90, 25), fill=(255, 232, 0, 255))
        frame = aml._glitch_logo_frame(logo, 2.0)
        self.assertEqual(frame.getpixel((18 + 45, 8 + 18)), (255, 232, 0, 153))
        self.assertEqual(frame.size, (logo.width + 36, logo.height + 34))
        self.assertIsNone(aml._glitch_logo_frame(logo, 0.0).getchannel("A").getbbox())
        self.assertIsNotNone(aml._glitch_logo_frame(logo, 2.0).getchannel("A").getbbox())

    def test_unobtrusive_logo_alpha_is_uniform_including_entry_exit(self):
        logo = Image.new("RGBA", (150, 50), (255, 255, 255, 255))
        steady = aml._glitch_logo_frame(logo, 2.0)
        self.assertEqual(steady.getpixel((18 + 70, 8 + 20))[3], 153)
        self.assertLessEqual(steady.getchannel("A").getextrema()[1], 153)
        self.assertIsNone(aml._glitch_logo_frame(logo, 0).getchannel("A").getbbox())
        entrance = aml._glitch_logo_frame(logo, 0.08)
        self.assertLess(entrance.getchannel("A").getextrema()[1], 153)
        exit_frame = aml._glitch_logo_frame(logo, 3.95)
        self.assertLess(exit_frame.getchannel("A").getextrema()[1], 153)

    def test_actual_frame_sequence_is_only_four_seconds(self):
        path = self.root / "reference.png"
        Image.new("RGBA", (2172, 724), (255, 99, 50, 100)).save(path)
        folder, count = aml.build_glitch_shift_frames(
            path, self.root, fps=24000/1001)
        self.assertEqual(count, 96)
        self.assertEqual(len(list(folder.glob("*.png"))), 96)
        with Image.open(folder / "0048.png") as mid:
            self.assertEqual(mid.size[0], 426)
            self.assertGreater(mid.getchannel("A").getbbox()[2], 250)
            self.assertLessEqual(mid.getchannel("A").getextrema()[1], 153)

    def test_rejects_unsafe_framerate(self):
        path = self.root / "logo.png"
        Image.new("RGBA", (2172, 724), (0, 0, 0, 255)).save(path)
        with self.assertRaisesRegex(ValueError, "frame rate"):
            aml.build_glitch_shift_frames(path, self.root, fps=0)


if __name__ == "__main__":
    unittest.main()
