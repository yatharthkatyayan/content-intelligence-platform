"""EP003 batch-folder scope, checksum and no-overwrite tests."""
import hashlib
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from app.derpy_episode03_references import RELATIVE_DIR
from app.derpy_episode03_batches import summary, page, detail, rename


class Episode03BatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.generated = Path(self.temp.name)
        self.root = self.generated / RELATIVE_DIR
        self.b1 = self.root / "Batch 1"
        self.b2 = self.root / "batch_02"
        self.b3 = self.root / "batch 3"
        self.b1.mkdir(parents=True)
        self.b2.mkdir(parents=True)
        self.b3.mkdir(parents=True)
        self.first = self.b1 / "download (1).png"
        self.second = self.b2 / "download.png"
        self.third = self.b3 / "random.png"
        Image.new("RGB", (320, 180), (120, 80, 70)).save(self.first)
        Image.new("RGB", (1920, 1080), (90, 100, 110)).save(self.second)
        Image.new("RGB", (1672, 941), (12, 60, 92)).save(self.third)

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def test_summary_scoped_batches(self):
        batches = summary(self.generated)["batches"]
        self.assertEqual([(b["batch"], b["imageCount"]) for b in batches], [(1, 1), (2, 1), (3, 1)])

    def test_page_detail_real_visual_and_dimensions(self):
        a = page(self.generated, 1, 0)["files"][0]
        self.assertEqual(a["fileName"], self.first.name)
        self.assertEqual((a["width"], a["height"]), (320, 180))
        self.assertTrue(a["thumbnailJpegBase64"])
        b = detail(self.generated, 2, 0)
        self.assertEqual((b["width"], b["height"]), (1920, 1080))
        self.assertTrue(b["previewJpegBase64"])
        c = detail(self.generated, 3, 0)
        self.assertEqual((c["width"], c["height"]), (1672, 941))
        self.assertEqual(page(self.generated, 3, 0)["files"][0]["fileName"], self.third.name)

    def test_hash_guarded_rename_preserves_bytes(self):
        old_hash = self.digest(self.first)
        dest_name = "EP003-WW2-I001-STILL-v02.png"
        r = rename(self.generated, 1, [{"from": self.first.name, "to": dest_name, "expectedSha256": old_hash}])
        self.assertEqual(r["renamedCount"], 1)
        self.assertEqual(r["status"], "RENAMED_AND_SHA_VERIFIED")
        self.assertEqual(self.digest(self.b1 / dest_name), old_hash)
        self.assertFalse(self.first.exists())

    def test_rejects_stale_sha_without_mutation(self):
        with self.assertRaises(ValueError):
            rename(self.generated, 1, [{"from": self.first.name, "to": "EP003-WW2-I001-STILL-v02.png", "expectedSha256": "0" * 64}])
        self.assertTrue(self.first.exists())

    def test_rejects_occupied_destination(self):
        dest = self.b1 / "EP003-WW2-I001-STILL-v02.png"
        Image.new("RGB", (20, 20)).save(dest)
        with self.assertRaises(ValueError):
            rename(self.generated, 1, [{"from": self.first.name, "to": dest.name, "expectedSha256": self.digest(self.first)}])
        self.assertTrue(self.first.exists())
        self.assertTrue(dest.exists())

    def test_rejects_traversal(self):
        with self.assertRaises(ValueError):
            rename(self.generated, 1, [{"from": "../download.png", "to": "EP003-WW2-I001-STILL-v02.png", "expectedSha256": "0" * 64}])

    def test_batch_resolution_fail_closed(self):
        (self.root / "batch-one").mkdir()
        with self.assertRaises(ValueError):
            summary(self.generated)


if __name__ == "__main__":
    unittest.main()
