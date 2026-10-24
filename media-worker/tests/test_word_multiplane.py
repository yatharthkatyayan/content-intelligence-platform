"""Seven-word perspective fly-through: source integrity, visual timeline and MP4 test."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

from app import word_multiplane as m


class WordMultiplanePOCTest(unittest.TestCase):
    def _assets(self, root):
        folder = root / "images"
        folder.mkdir(parents=True, exist_ok=True)
        for idx, (_, filename, _) in enumerate(m.WORDS):
            image = Image.new("RGBA", (941, 1672), (0, 0, 0, 0))
            d = ImageDraw.Draw(image)
            d.rectangle((150+idx*6, 650, 790-idx*6, 990),
                        fill=(245, 220-idx*8, 170, 255))
            d.rectangle((430, 700, 510, 970), fill=(0, 0, 0, 0))
            image.save(folder / filename)

    def test_pinned_sources(self):
        self.assertEqual([w[0] for w in m.WORDS],
                         ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN"])
        self.assertEqual(len({row[1] for row in m.WORDS}), 7)
        self.assertEqual(len({row[2] for row in m.WORDS}), 7)

    def test_chronological_movement_and_last_word_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._assets(root)
            with mock.patch.object(m, "SIZE", (120, 216)):
                images, _ = m._load_words(root, verify_hash=False)
                bg = m._background()
                frames = [m.frame_at(t, images, bg) for t in
                          (0, 1.0, 2.5, 4.0, 6.4, 7.4, 7.95)]
                self.assertEqual(len(images), 7)
                self.assertTrue(all(f.size == (120, 216) for f in frames))
                for a, b in zip(frames[:-2], frames[1:-1]):
                    self.assertNotEqual(a.tobytes(), b.tobytes())
                self.assertEqual(frames[-1].tobytes(), frames[-2].tobytes())
                r2_open = m.frame_at(.15, images, bg, refined=True)
                r1_open = m.frame_at(.15, images, bg, refined=False)
                self.assertNotEqual(r2_open.tobytes(),r1_open.tobytes())
                self.assertEqual(m.frame_at(7.6,images,bg,refined=True).tobytes(),
                                 m.frame_at(7.95,images,bg,refined=True).tobytes())

    def test_missing_tampered_sources_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._assets(root)
            with self.assertRaisesRegex(ValueError, "hash changed"):
                m._load_words(root)
            (root/"images"/m.WORDS[1][1]).unlink()
            with self.assertRaisesRegex(ValueError, "Missing word"):
                m._load_words(root, verify_hash=False)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg and ffprobe required for MP4 smoke")
    def test_render_real_h264_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._assets(root)
            with mock.patch.object(m, "SIZE", (120, 216)), \
                 mock.patch.object(m, "FPS", 12), \
                 mock.patch.object(m, "SECONDS", 1.0), \
                 mock.patch.object(m, "TRAVEL_SECONDS", .9), \
                 mock.patch.object(m, "OUTPUT_NAME", "multiplane-words-unit-r1.mp4"):
                result = m.render_words(root, verify_hash=False)
                self.assertEqual(result["frameCount"], 12)
                self.assertEqual(result["durationSeconds"], 1)
                self.assertEqual(result["width"], 120)
                self.assertEqual(len(result["layers"]), 7)
                path = root / result["relativePath"]
                self.assertTrue(path.is_file())
                self.assertEqual(json.loads(path.with_suffix(".json").read_text())["sha256"],
                                 result["sha256"])
                with self.assertRaises(FileExistsError):
                    m.render_words(root, verify_hash=False)
