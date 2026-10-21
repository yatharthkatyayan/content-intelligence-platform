import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from .meme_collection_archive import archive_approved_meme


class MemeCollectionArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "generated"
        self.video_dir = self.root / "videos"
        self.video_dir.mkdir(parents=True)
        self.filename = "meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4"
        self.data = b"immutable-mahoraga-r7-test-binary\n" * 200
        (self.video_dir / self.filename).write_bytes(self.data)
        self.hash = hashlib.sha256(self.data).hexdigest()
        self.options = dict(
            meme_type="Minor Inconvenience",
            meme_id="M-MAHO-CARD-DECLINED-001",
            family_id="JJK-MEGUMI-WITH-THIS-TREASURE",
            collection_revision="mahoraga-approved-r7-20261021",
            source_file_name=self.filename,
            expected_sha256=self.hash,
            render_plan_repo_file="docs/short-production-runs/2026-10-21-s02e17-mahoraga-cashier-meme-p05-r7.json",
            owner_approved=True,
        )

    def archive(self):
        return archive_approved_meme(self.video_dir, self.root, **self.options)

    def test_archive_exact_bytes_only_meme_category_and_idempotent(self):
        result = self.archive()
        collection = self.root / "memes" / "Minor Inconvenience"
        target = collection / self.filename
        manifest_path = collection / f"{self.filename[:-4]}.manifest.json"
        self.assertEqual(target.read_bytes(), self.data)
        self.assertTrue((self.video_dir / self.filename).exists())
        self.assertFalse((self.root / "final").exists())
        self.assertFalse((self.root / "highlights").exists())
        self.assertFalse((self.root / "recaps").exists())
        self.assertEqual(result["sha256"], self.hash)
        self.assertFalse(result["youtubeUploaded"])
        self.assertFalse(result["reusedExisting"])
        manifest = json.loads(manifest_path.read_text())
        self.assertEqual(manifest["memeType"], "Minor Inconvenience")
        self.assertTrue(manifest["ownerApproved"])
        self.assertEqual(manifest["sourceSha256"], self.hash)
        self.assertTrue(self.archive()["reusedExisting"])

    def test_distinct_memes_in_same_category_can_coexist(self):
        self.archive()
        other_name = "meme-jjk-s02e01-different-card-joke-r1.mp4"
        self.options["source_file_name"] = other_name
        self.options["meme_id"] = "M-JJK-SECOND-001"
        self.options["collection_revision"] = "second-20261021"
        (self.video_dir / other_name).write_bytes(b"another-source-meme")
        self.options["expected_sha256"] = hashlib.sha256(b"another-source-meme").hexdigest()
        self.archive()
        self.assertEqual(len(list((self.root / "memes" / "Minor Inconvenience").glob("*.mp4"))), 2)

    def test_batch_one_keeps_category_and_verified_sha(self):
        self.options["batch_name"] = "Batch One"
        result = self.archive()
        target = self.root / "memes" / "Batch One" / "Minor Inconvenience" / self.filename
        self.assertEqual(target.read_bytes(), self.data)
        self.assertEqual(result["batchName"], "Batch One")
        self.assertEqual(result["sha256"], self.hash)
        manifest = json.loads(target.with_suffix(".manifest.json").read_text())
        self.assertEqual(manifest["releaseRelativePath"],
                         f"generated/memes/Batch One/Minor Inconvenience/{self.filename}")
        self.assertEqual(manifest["batchName"], "Batch One")
        self.assertFalse((self.root / "final").exists())
        self.assertTrue(self.archive()["reusedExisting"])

    def test_batch_rejects_unsafe_names_and_symlink(self):
        for name in ("../Batch", "Batch ../One", "Batch_One", "Season 02", "Batch One/Other", "Batch one"):
            with self.subTest(batch_name=name):
                self.options["batch_name"] = name
                with self.assertRaises(ValueError):
                    self.archive()
        self.options["batch_name"] = "Batch One"
        (self.root / "memes").mkdir(exist_ok=True)
        folder = self.root / "memes" / "Batch One"
        elsewhere = self.root / "outside"
        elsewhere.mkdir()
        try:
            folder.symlink_to(elsewhere, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest(str(error))
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.archive()

    def test_bad_source_sha_refuses_copy_without_creating_category(self):
        self.options["expected_sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            self.archive()
        self.assertFalse((self.root / "memes").exists())

    def test_reject_unsafe_category_filename_and_nonowner(self):
        for value in ("../Episode", "JJK/S02E17", "CON", ".Hidden", "Episode_17"):
            with self.subTest(meme_type=value):
                self.options["meme_type"] = value
                with self.assertRaises(ValueError):
                    self.archive()
        self.options["meme_type"] = "Minor Inconvenience"
        self.options["owner_approved"] = False
        with self.assertRaisesRegex(ValueError, "ownerApproved"):
            self.archive()
        self.options["owner_approved"] = True
        self.options["source_file_name"] = "../evil.mp4"
        with self.assertRaises(ValueError):
            self.archive()

    def test_conflicting_existing_files_and_manifests_fail_closed(self):
        self.archive()
        folder = self.root / "memes" / "Minor Inconvenience"
        target = folder / self.filename
        target.write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "Conflicting archived meme"):
            self.archive()
        target.write_bytes(self.data)
        manifest = folder / f"{self.filename[:-4]}.manifest.json"
        manifest.write_text("different", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Conflicting immutable"):
            self.archive()

    def test_symlink_source_rejected(self):
        original = self.video_dir / self.filename
        original.unlink()
        alternative = self.video_dir / "other-file.mp4"
        alternative.write_bytes(self.data)
        try:
            original.symlink_to(alternative)
        except (OSError, NotImplementedError) as error:
            self.skipTest(str(error))
        with self.assertRaises(FileNotFoundError):
            self.archive()


if __name__ == "__main__":
    unittest.main()
