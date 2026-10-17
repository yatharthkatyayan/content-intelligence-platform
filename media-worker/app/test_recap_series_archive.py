import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import recap_series_archive as archive


def sha(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


class RecapSeriesArchiveTests(unittest.TestCase):
    def test_exact_expected_six_parts_source119(self):
        self.assertEqual(len(archive.FILES), 6)
        self.assertEqual([x[0] for x in archive.FILES], list(range(1, 7)))
        self.assertEqual(len({x[1] for x in archive.FILES}), 6)
        self.assertTrue(all(len(x[2]) == 64 for x in archive.FILES))
        self.assertEqual(archive.SERIES_FOLDER, "JJK - Season 03 - Episode 12")

    def test_binary_copy_to_user_visible_recaps_is_idempotent_and_no_reencode(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            videos = root / "videos"
            videos.mkdir()
            fixture = tuple(
                (i, f"source119-recap-test-part-{i}.mp4",
                 sha(f"fake-source-video-part-{i}".encode()))
                for i in range(1, 7)
            )
            originals = {}
            for i, filename, _ in fixture:
                original = f"fake-source-video-part-{i}".encode()
                (videos / filename).write_bytes(original)
                originals[filename] = original
            with patch.object(archive, "FILES", fixture):
                first = archive.archive_six_sendai_recaps(videos, root)
                second = archive.archive_six_sendai_recaps(videos, root)
            self.assertEqual(first["status"], "ARCHIVED_SIX_VERIFIED_MP4S")
            self.assertEqual(first["totalParts"], 6)
            self.assertEqual(len(first["files"]), 6)
            self.assertEqual(first["outputDirectory"],
                             "generated/recaps/JJK - Season 03 - Episode 12")
            self.assertFalse(first["reencoded"])
            self.assertFalse(first["youtubeUploaded"])
            self.assertTrue(first["existingVideosPreserved"])
            self.assertTrue(all(x["reusedExisting"] for x in second["files"]))
            for item in first["files"]:
                name = item["fileName"]
                self.assertEqual((videos / name).read_bytes(), originals[name])
                self.assertEqual(
                    (root / "recaps" / archive.SERIES_FOLDER / name).read_bytes(),
                    originals[name],
                )
            manifest_path = root / "recaps" / archive.SERIES_FOLDER / archive.MANIFEST
            manifest = json.loads(manifest_path.read_text())
            self.assertEqual(manifest["totalParts"], 6)
            self.assertIn("USER_ACCEPTED_REVIEW_RENDITIONS", manifest["status"])

    def test_verified_legacy_source_id_archive_is_renamed_not_reencoded(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            videos = root / "videos"
            videos.mkdir()
            fixture = tuple(
                (i, f"part-{i}.mp4", sha(f"immutable-part-{i}".encode()))
                for i in range(1, 7)
            )
            for i, filename, _ in fixture:
                (videos / filename).write_bytes(f"immutable-part-{i}".encode())
            old = root / "recaps" / archive.LEGACY_SERIES_FOLDER
            old.mkdir(parents=True)
            for i, filename, _ in fixture:
                (old / filename).write_bytes(f"immutable-part-{i}".encode())
            legacy_data = b"historic-manifest"
            (old / archive.MANIFEST).write_bytes(legacy_data)
            with patch.object(archive, "FILES", fixture), patch.object(
                archive, "LEGACY_MANIFEST_SHA256", sha(legacy_data)
            ):
                first = archive.archive_six_sendai_recaps(videos, root)
                second = archive.archive_six_sendai_recaps(videos, root)
            new = root / "recaps" / archive.SERIES_FOLDER
            self.assertFalse(old.exists())
            self.assertTrue(new.is_dir())
            self.assertTrue(all(x["reusedExisting"] for x in first["files"]))
            self.assertTrue(all(x["reusedExisting"] for x in second["files"]))
            self.assertEqual(
                (new / archive.LEGACY_MANIFEST_BACKUP).read_bytes(),
                legacy_data,
            )
            self.assertEqual(json.loads(
                (new / archive.MANIFEST).read_text()
            )["outputDirectory"], f"generated/recaps/{archive.SERIES_FOLDER}")
            for i, filename, _ in fixture:
                self.assertEqual(
                    (new / filename).read_bytes(), f"immutable-part-{i}".encode()
                )

    def test_all_sources_checked_before_any_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            videos = root / "videos"
            videos.mkdir()
            fixture = tuple(
                (i, f"v{i}.mp4", sha(f"part{i}".encode()))
                for i in range(1, 7)
            )
            for i, filename, _ in fixture[:-1]:
                (videos / filename).write_bytes(f"part{i}".encode())
            with patch.object(archive, "FILES", fixture):
                with self.assertRaises(FileNotFoundError):
                    archive.archive_six_sendai_recaps(videos, root)
            self.assertFalse((root / "recaps").exists())

    def test_wrong_sha_rejected_without_creating_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "videos").mkdir()
            for i, filename, _ in archive.FILES:
                (root / "videos" / filename).write_bytes(b"incorrect-input")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                archive.archive_six_sendai_recaps(root / "videos", root)
            self.assertFalse((root / "recaps").exists())

    def test_reject_destination_conflict_without_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            videos = root / "videos"
            videos.mkdir()
            fixture = tuple(
                (i, f"source{i}.mp4", sha(f"part{i}".encode()))
                for i in range(1, 7)
            )
            for i, filename, _ in fixture:
                (videos / filename).write_bytes(f"part{i}".encode())
            existing = root / "recaps" / archive.SERIES_FOLDER
            existing.mkdir(parents=True)
            (existing / "source1.mp4").write_bytes(b"conflict")
            with patch.object(archive, "FILES", fixture):
                with self.assertRaisesRegex(ValueError, "Conflicting"):
                    archive.archive_six_sendai_recaps(videos, root)
            self.assertEqual((existing / "source1.mp4").read_bytes(), b"conflict")


if __name__ == "__main__":
    unittest.main()
