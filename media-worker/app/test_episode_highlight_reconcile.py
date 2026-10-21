"""Owner-selected Episode 4 exact-four archive and duplicate-only cleanup regression."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from .episode_highlight_archive import archive_episode_highlights
from . import episode_highlight_reconcile as reconcile


class EpisodeFourExactSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "generated"
        self.videos = self.root / "videos"
        self.videos.mkdir(parents=True)
        self.dest = self.root / "highlights" / "JJK - Season 02 - Episode 04"
        self.files = []
        self.fake_allowed = {}
        for n, original in reconcile._ALLOWED.items():
            name = original[0]
            payload = (f"e04-fixture-{n}-canonical-r{n}\n" * 80).encode()
            (self.videos / name).write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            self.fake_allowed[n] = (name, digest)
            self.files.append({
                "highlightNumber": n,
                "fileName": name,
                "expectedSha256": digest,
            })

    def archive(self, files=None):
        with patch.object(reconcile, "_ALLOWED", self.fake_allowed):
            return archive_episode_highlights(
                self.videos, self.root,
                anime_title="JJK", season=2, episode=4,
                source_content_id=89,
                collection_revision="e04-four-approved-master-20261022",
                files=self.files if files is None else files,
                reconcile_exact_selection=True,
            )

    def test_empty_collection_creates_exactly_four_no_dupes(self):
        result = self.archive()
        self.assertTrue(result["onlyFourReleaseMp4s"])
        self.assertEqual(result["totalHighlights"], 4)
        selected = {p["fileName"] for p in self.files}
        self.assertEqual({p.name for p in self.dest.iterdir()},
                         selected | {"highlight-series-manifest.json"})
        self.assertTrue(all((self.videos / n).is_file() for n in selected))
        self.assertFalse((self.root / "final").exists())
        self.assertEqual(self.archive()["totalHighlights"], 4)

    def test_removes_only_episode4_superseded_release_video(self):
        self.dest.mkdir(parents=True)
        old = ("source89-jjk-s02e04-highlight-03-"
               "honored-one-hollow-purple-toji-final-amv-corner-r4-no-narration.mp4")
        (self.videos / old).write_bytes(b"old-owner-unselected-but-real-original")
        shutil.copyfile(self.videos / old, self.dest / old)
        shutil.copyfile(self.videos / self.files[0]["fileName"],
                        self.dest / self.files[0]["fileName"])
        other = self.root / "highlights" / "JJK - Season 02 - Episode 03"
        other.mkdir()
        (other / "do-not-touch.mp4").write_bytes(b"preserved")
        result = self.archive()
        self.assertEqual(result["supersededReleaseCopiesRemoved"], [old])
        self.assertFalse((self.dest / old).exists())
        self.assertTrue((self.videos / old).is_file())
        self.assertEqual((other / "do-not-touch.mp4").read_bytes(), b"preserved")
        self.assertEqual(len(list(self.dest.glob("*.mp4"))), 4)

    def test_unknown_file_in_release_fails_closed(self):
        self.dest.mkdir(parents=True)
        (self.dest / "owners-extra.txt").write_text("keep me")
        with self.assertRaisesRegex(ValueError, "Refusing to delete"):
            self.archive()
        self.assertEqual((self.dest / "owners-extra.txt").read_text(), "keep me")
        self.assertFalse((self.dest / "highlight-series-manifest.json").exists())

    def test_edited_duplicate_fails_without_deleting(self):
        self.dest.mkdir(parents=True)
        old = ("source89-jjk-s02e04-highlight-03-"
               "honored-one-hollow-purple-toji-final-amv-corner-r4-no-narration.mp4")
        (self.videos / old).write_bytes(b"correct original")
        (self.dest / old).write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "not identical"):
            self.archive()
        self.assertEqual((self.dest / old).read_bytes(), b"tampered")

    def test_fails_if_owner_selection_missing_h01_or_h02(self):
        with self.assertRaises(ValueError):
            self.archive(files=self.files[2:])
        self.assertFalse(self.dest.exists())

    def test_fails_on_bad_selected_hash_before_write(self):
        self.files[1]["expectedSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            self.archive()
        self.assertFalse(self.dest.exists())

    def test_cannot_reconcile_wrong_episode_by_reusing_other_folder(self):
        with patch.object(reconcile, "_ALLOWED", self.fake_allowed):
            with self.assertRaises(ValueError):
                archive_episode_highlights(
                    self.videos, self.root,
                    anime_title="JJK", season=2, episode=5,
                    source_content_id=89,
                    collection_revision="wrong-episode",
                    files=self.files,
                    reconcile_exact_selection=True,
                )

    def test_conflicting_previous_manifest_fails_closed(self):
        self.dest.mkdir(parents=True)
        m = {"sourceContentId": 88, "animeTitle": "JJK", "season": 2,
             "episode": 4, "files": []}
        (self.dest / "highlight-series-manifest.json").write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError, "unknown provenance"):
            self.archive()
        self.assertTrue((self.dest / "highlight-series-manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
