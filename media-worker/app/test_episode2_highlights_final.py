"""Byte-preserving owner-approved final export: exact identity, collision, idempotence."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import episode2_highlights_final as export


class Episode2HighlightFinalExportTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.videos = self.root / "videos"
        self.videos.mkdir()
        cases = []
        for i in range(1, 6):
            name = f"source87-jjk-s02e02-highlight-0{i}-test-review.mp4"
            body = f"real file content simulated for test {i}".encode()
            (self.videos / name).write_bytes(body)
            cases.append((
                f"{i:02d}", name, hashlib.sha256(body).hexdigest(),
                len(body), 5512 + i, 5517 + i, float(30 + i),
            ))
        self.cases = tuple(cases)
        self.patch = patch.object(export, "_HIGHLIGHTS", self.cases)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_atomic_bytes_preserved_final_and_readable_highlight_collection(self):
        a = export.promote_source87_episode2_highlights(self.videos, self.root)
        self.assertEqual("PROMOTED_VERIFIED_SOURCE87_HIGHLIGHTS", a["status"])
        self.assertEqual(5, a["count"])
        self.assertEqual("generated/final", a["finalDirectory"])
        self.assertEqual(
            "generated/highlights/JJK - Season 02 - Episode 02",
            a["collectionDirectory"],
        )
        for row in a["files"]:
            name = Path(row["sourceFilePath"]).name
            original = (self.videos / name).read_bytes()
            self.assertEqual(original, (self.root / "final" / name).read_bytes())
            self.assertEqual(
                original,
                (self.root / "highlights" / export._FOLDER / name).read_bytes(),
            )
            self.assertFalse(row["alreadyPresentFinal"])
        manifest = json.loads(
            (self.root / "final" / export._FINAL_MANIFEST).read_text()
        )
        self.assertEqual(5, len(manifest["files"]))
        self.assertTrue(manifest["originalsPreserved"])
        self.assertFalse(manifest["youtubeUploaded"])
        self.assertFalse(manifest["rightsApproved"])
        self.assertIsNone(manifest["files"][0]["mediaJobId"])
        b = export.promote_source87_episode2_highlights(self.videos, self.root)
        self.assertTrue(all(x["alreadyPresentFinal"] for x in b["files"]))
        self.assertTrue(all(x["alreadyPresentCollection"] for x in b["files"]))
        self.assertEqual(a["finalManifestSha256"], b["finalManifestSha256"])

    def test_fail_closed_before_any_write_on_corrupted_source(self):
        name = self.cases[4][1]
        (self.videos / name).write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "bytes/hash mismatch"):
            export.promote_source87_episode2_highlights(self.videos, self.root)
        self.assertFalse((self.root / "final").exists())

    def test_existing_conflicting_final_cannot_be_overwritten(self):
        folder = self.root / "final"
        folder.mkdir()
        name = self.cases[2][1]
        (folder / name).write_bytes(b"unrelated final bytes")
        with self.assertRaisesRegex(ValueError, "Existing output changed"):
            export.promote_source87_episode2_highlights(self.videos, self.root)
        self.assertEqual(b"unrelated final bytes", (folder / name).read_bytes())
        self.assertFalse((folder / self.cases[0][1]).exists())

    def test_rejects_symlink_final_folder(self):
        other = self.root / "elsewhere"
        other.mkdir()
        (self.root / "final").symlink_to(other, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            export.promote_source87_episode2_highlights(self.videos, self.root)
        self.assertEqual([], list(other.iterdir()))


if __name__ == "__main__":
    unittest.main()
