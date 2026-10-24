"""Deterministic and real-FFmpeg smoke tests for owner-authorized cinematic depth pass."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

from app import cinematic_multiplane as c


class CinematicMultiplaneTest(unittest.TestCase):
    def _stage_owned_art(self, directory: Path):
        base = directory / "images"
        base.mkdir(parents=True)
        for idx, (filename, *_other) in enumerate(c.ASSETS):
            if idx < 6:
                image = Image.new("RGBA", (941,1672), (0,0,0,0))
                draw = ImageDraw.Draw(image)
                color = (100+idx*20, 70, 160, 255)
                draw.rectangle((0, 0, 130, 1671), fill=color)
                draw.rectangle((810, 0, 940, 1671), fill=color)
            else:
                image = Image.new("RGB", (941,1672), (17,30,90))
                draw = ImageDraw.Draw(image)
                draw.ellipse((330,420,610,700), fill=(180,190,230))
            image.save(base / filename)

    def test_pinned_exactly_seven_unique_downloaded_sources(self):
        self.assertEqual(len(c.ASSETS), 7)
        self.assertEqual(len({row[0] for row in c.ASSETS}), 7)
        self.assertEqual(len({row[1] for row in c.ASSETS}), 7)
        self.assertTrue(all(row[3] is not None for row in c.ASSETS[:6]))
        self.assertIsNone(c.ASSETS[6][3])

    def test_custom_background_retained_and_all_planes_move(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._stage_owned_art(root)
            with mock.patch.object(c, "SIZE", (120, 216)):
                planes, background, records = c._load_scene(root, strict_hashes=False)
                self.assertEqual(len(records), 7)
                self.assertEqual(len(planes), 6)
                frames = [c.cinematic_frame_at(t, planes, background)
                          for t in (0, .38, .78, 1)]
                self.assertNotEqual(frames[0].tobytes(), frames[1].tobytes())
                self.assertNotEqual(frames[1].tobytes(), frames[2].tobytes())
                self.assertNotEqual(frames[2].tobytes(), frames[3].tobytes())
                self.assertEqual(frames[-1].size, (120,216))
                self.assertEqual(frames[-1].getpixel((8,8))[2], 90)

    def test_missing_and_changed_sources_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            self._stage_owned_art(root)
            with self.assertRaisesRegex(ValueError, "hash differs"):
                c._load_scene(root, strict_hashes=True)
            (root / "images" / c.ASSETS[2][0]).unlink()
            with self.assertRaisesRegex(ValueError, "Missing pinned"):
                c._load_scene(root, strict_hashes=False)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg and ffprobe required for MP4 smoke")
    def test_immutable_video_and_verified_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._stage_owned_art(root)
            with mock.patch.object(c, "SIZE", (120,216)), \
                 mock.patch.object(c, "FPS", 12), \
                 mock.patch.object(c, "DURATION_SECONDS", 1), \
                 mock.patch.object(c, "OUTPUT_NAME", "multiplane-cinematic-unittest-r1.mp4"):
                receipt = c.render_cinematic_multiplane(root, strict_hashes=False)
                self.assertEqual(receipt["frameCount"], 12)
                self.assertEqual(receipt["width"],120)
                self.assertEqual(receipt["height"],216)
                self.assertEqual(receipt["durationSeconds"],1)
                actual = root / receipt["relativePath"]
                sidecar = actual.with_suffix(".json")
                self.assertTrue(actual.exists())
                self.assertEqual(json.loads(sidecar.read_text())["sha256"],receipt["sha256"])
                with self.assertRaises(FileExistsError):
                    c.render_cinematic_multiplane(root,strict_hashes=False)
