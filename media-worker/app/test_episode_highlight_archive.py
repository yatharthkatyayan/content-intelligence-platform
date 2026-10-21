import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from .episode_highlight_archive import archive_episode_highlights


class EpisodeHighlightArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "generated"
        self.videos = self.root / "videos"
        self.videos.mkdir(parents=True)
        self.items = []
        for index, slug in enumerate(("toji-ambush", "infinity-break", "riko-choice", "riko-tragedy"), 1):
            name = f"source88-jjk-s02e03-highlight-{index:02d}-{slug}-amv-corner-r1.mp4"
            data = (f"real-render-byte-fixture-{index}\n" * 128).encode("utf8")
            (self.videos / name).write_bytes(data)
            self.items.append({
                "highlightNumber": index,
                "fileName": name,
                "expectedSha256": hashlib.sha256(data).hexdigest(),
            })

    def run_archive(self):
        return archive_episode_highlights(
            self.videos, self.root,
            anime_title="JJK", season=2, episode=3, source_content_id=88,
            collection_revision="source88-jjk-s02e03-highlights-r1",
            files=self.items,
        )

    def test_only_highlights_folder_manifest_and_exact_bytes(self):
        first = self.run_archive()
        folder = self.root / "highlights" / "JJK - Season 02 - Episode 03"
        self.assertEqual(first["totalHighlights"], 4)
        self.assertTrue(folder.is_dir())
        self.assertFalse((self.root / "final").exists())
        self.assertFalse((self.root / "recaps").exists())
        self.assertFalse(first["youtubeUploaded"])
        self.assertFalse(first["copiesInGeneratedFinal"])
        manifest = json.loads((folder / "highlight-series-manifest.json").read_text())
        self.assertEqual(manifest["sourceContentId"], 88)
        self.assertEqual(manifest["totalHighlights"], 4)
        for item in self.items:
            self.assertEqual(
                (folder / item["fileName"]).read_bytes(),
                (self.videos / item["fileName"]).read_bytes(),
            )
        repeated = self.run_archive()
        self.assertEqual(first["manifestSha256"], repeated["manifestSha256"])
        self.assertTrue(all(f["reusedExisting"] for f in repeated["files"]))

    def test_owner_selected_sparse_highlights_03_and_04_only(self):
        selected = [self.items[2], self.items[3]]
        result = archive_episode_highlights(
            self.videos, self.root,
            anime_title="JJK", season=2, episode=3, source_content_id=88,
            collection_revision="source88-e03-only-h03-h04-owner-selection",
            files=selected,
        )
        folder = self.root / "highlights" / "JJK - Season 02 - Episode 03"
        self.assertEqual(result["totalHighlights"], 2)
        self.assertEqual([f["highlightNumber"] for f in result["files"]], [3, 4])
        self.assertEqual(sorted(p.name for p in folder.iterdir()),
                         sorted([selected[0]["fileName"], selected[1]["fileName"],
                                 "highlight-series-manifest.json"]))
        manifest = json.loads((folder / "highlight-series-manifest.json").read_text())
        self.assertEqual([f["highlightNumber"] for f in manifest["files"]], [3, 4])
        self.assertFalse((self.root / "final").exists())

    def test_sparse_indexes_reject_duplicates_reverse_and_out_of_range(self):
        original = [dict(x) for x in self.items]
        for indexes in ((3, 3), (4, 3), (0, 4), (3, 13)):
            with self.subTest(indexes=indexes):
                self.items = [dict(original[2]), dict(original[3])]
                for item, n in zip(self.items, indexes):
                    item["highlightNumber"] = n
                with self.assertRaises(ValueError):
                    self.run_archive()
                self.assertFalse((self.root / "highlights").exists())
        self.items = original

    def test_bad_hash_fails_before_any_copy(self):
        self.items[2]["expectedSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            self.run_archive()
        self.assertFalse((self.root / "highlights").exists())

    def test_wrong_source_episode_number_and_paths_are_rejected(self):
        original = self.items[0]["fileName"]
        for new_name in (
            original.replace("source88", "source89"),
            original.replace("s02e03", "s02e04"),
            original.replace("highlight-01", "highlight-02"),
            "../bad.mp4",
        ):
            with self.subTest(new_name=new_name):
                self.items[0]["fileName"] = new_name
                with self.assertRaises((ValueError, FileNotFoundError)):
                    self.run_archive()
                self.assertFalse((self.root / "highlights").exists())
        self.items[0]["fileName"] = original

    def test_existing_conflicting_target_fails_closed(self):
        self.run_archive()
        target = self.root / "highlights" / "JJK - Season 02 - Episode 03" / self.items[1]["fileName"]
        target.write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "Conflicting archived Highlight"):
            self.run_archive()
        self.assertEqual(target.read_bytes(), b"modified")

    def test_manifest_conflict_fails_closed(self):
        self.run_archive()
        manifest = self.root / "highlights" / "JJK - Season 02 - Episode 03" / "highlight-series-manifest.json"
        manifest.write_text("different")
        with self.assertRaisesRegex(ValueError, "Conflicting immutable Highlight manifest"):
            self.run_archive()

    def test_no_source_symlinks(self):
        target = self.videos / self.items[0]["fileName"]
        target.unlink()
        try:
            target.symlink_to(self.videos / self.items[1]["fileName"])
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Host disallows symlinks: {error}")
        with self.assertRaisesRegex(FileNotFoundError, "Missing reviewed"):
            self.run_archive()


if __name__ == "__main__":
    unittest.main()
