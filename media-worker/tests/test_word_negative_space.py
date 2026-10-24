"""True negative-space camera movement, exact original alpha holes and safe MP4."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw
from app import word_multiplane as m


class NegativeSpaceWordCameraTests(unittest.TestCase):
    def make_word_assets(self, root):
        base = root / "images"
        base.mkdir(exist_ok=True, parents=True)
        for i, (_, name, _) in enumerate(m.WORDS):
            image = Image.new("RGBA", (941, 1672), (0, 0, 0, 0))
            d = ImageDraw.Draw(image)
            d.rectangle((55, 630, 884, 1040), fill=(230, 225, 230, 255))
            if i < 6:
                x, y = m.NEGATIVE_SPACE_TARGETS[i]
                d.ellipse((x-80, y-80, x+80, y+80), fill=(0, 0, 0, 0))
            image.save(base / name)

    def test_all_six_actual_targets_are_alpha_holes_not_side_exit(self):
        self.assertEqual(len(m.NEGATIVE_SPACE_TARGETS), 6)
        with tempfile.TemporaryDirectory() as temp:
            self.make_word_assets(Path(temp))
            with mock.patch.object(m, "SIZE", (270, 480)):
                layers, _ = m._load_words(Path(temp), verify_hash=False)
                holes = m._verify_negative_space_targets(layers)
                self.assertEqual(len(holes), 6)
                for hole in holes:
                    self.assertLessEqual(hole["maximumAlpha"], 80)
                self.assertEqual(holes[0]["word"], "ONE")
                self.assertEqual(holes[4]["type"], "LETTER_GAP")

    def test_camera_reaches_real_hole_and_next_plane_center(self):
        with mock.patch.object(m, "SIZE", (270, 480)):
            holes = [{"renderPixel": [
                round(x*270/941), round(y*480/1672)
            ]} for x, y in m.NEGATIVE_SPACE_TARGETS]
            for i in range(6):
                z, camera, centers = m._r3_path(float(i+1), holes)
                self.assertAlmostEqual(z, i+1)
                self.assertAlmostEqual(camera[0], centers[i+1][0])
                self.assertAlmostEqual(camera[1], centers[i+1][1])
                # No explicit x/y layer slide: all seven centers are
                # fixed world coordinates for the whole video.
                self.assertEqual(len(centers), 7)

    def test_near_hole_is_transparent_and_deeper_word_visible(self):
        with tempfile.TemporaryDirectory() as temp:
            self.make_word_assets(Path(temp))
            with mock.patch.object(m, "SIZE", (270, 480)):
                layers, _ = m._load_words(Path(temp), verify_hash=False)
                holes = m._verify_negative_space_targets(layers)
                z, cam, centers = m._r3_path(.9999, holes)
                near = m._r3_warp(layers[0], centers[0], cam, .78/(1-z))
                # Camera center samples only genuine transparent pixels.
                self.assertLess(near.getpixel((135, 240))[3], 80)
                far = m._r3_warp(layers[1], centers[1], cam, .78/(2-z))
                self.assertGreater(far.getpixel((135,240))[3], 180)
                bg = m._background()
                middle = m.frame_at_negative_space(.2, layers, bg, holes)
                following = m.frame_at_negative_space(1.2, layers, bg, holes)
                end = m.frame_at_negative_space(7.6, layers, bg, holes)
                self.assertNotEqual(middle.tobytes(), following.tobytes())
                self.assertNotEqual(following.tobytes(), end.tobytes())

    def test_fake_opaque_hole_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            self.make_word_assets(Path(temp))
            path = Path(temp)/"images"/m.WORDS[1][1]
            im = Image.open(path).convert("RGBA")
            x, y = m.NEGATIVE_SPACE_TARGETS[1]
            ImageDraw.Draw(im).ellipse((x-90,y-90,x+90,y+90),
                                       fill=(255,255,255,255))
            im.save(path)
            with mock.patch.object(m,"SIZE",(270,480)):
                layers,_ = m._load_words(Path(temp),verify_hash=False)
                with self.assertRaisesRegex(ValueError,"not transparent"):
                    m._verify_negative_space_targets(layers)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "No FFmpeg available")
    def test_r3_output_and_manifest_immutable(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_word_assets(root)
            with mock.patch.object(m, "SIZE", (120, 216)), \
                 mock.patch.object(m, "FPS", 12), \
                 mock.patch.object(m, "SECONDS", 1.0), \
                 mock.patch.object(m, "NEGATIVE_SPACE_TRAVEL", .9), \
                 mock.patch.object(m, "OUTPUT_NAME_R3", "multiplane-words-test-r3.mp4"):
                data = m.render_words(root, verify_hash=False, revision="r3")
                self.assertEqual(data["revision"],"r3")
                self.assertEqual(data["frameCount"],12)
                self.assertEqual(data["camera"]["exitMotion"],"NONE_FIXED_PLANES")
                self.assertEqual(len(data["realAlphaHoles"]),6)
                video = root/data["relativePath"]
                self.assertTrue(video.is_file())
                self.assertEqual(json.loads(video.with_suffix(".json").read_text())["sha256"],data["sha256"])
                with self.assertRaises(FileExistsError):
                    m.render_words(root, verify_hash=False, revision="r3")
