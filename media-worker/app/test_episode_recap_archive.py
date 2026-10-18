import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from .episode_recap_archive import archive_episode_recap


class EpisodeRecapArchiveTests(unittest.TestCase):
    def setUp(self):
        self.root_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.root_tmp.cleanup)
        self.root = Path(self.root_tmp.name) / "generated"
        self.videos = self.root / "videos"
        self.videos.mkdir(parents=True)
        self.names = [
            "source86-jjk-s02e01-recap-part1-haunted-house-native-square-firstreview-v1.mp4",
            "source86-jjk-s02e01-recap-part2-gojo-geto-beliefs-firstreview-v1.mp4",
            "source86-jjk-s02e01-recap-part3-star-plasma-riko-firstreview-v1.mp4",
            "source86-jjk-s02e01-recap-part4-toji-contract-finale-firstreview-v1.mp4",
        ]
        self.files = []
        for n, name in enumerate(self.names, start=1):
            content = (f"immutable-real-video-byte-check-{n}\n" * 12).encode()
            (self.videos / name).write_bytes(content)
            self.files.append({
                "partNumber": n, "fileName": name,
                "expectedSha256": hashlib.sha256(content).hexdigest(),
            })

    def archive(self, **kwargs):
        return archive_episode_recap(
            self.videos, self.root,
            anime_title="JJK", season=2, episode=1,
            source_content_id=86,
            series_revision="jjk-s02e01-hidden-inventory-recap-r1",
            files=self.files,
            **kwargs,
        )

    def test_four_parts_immutable_source_and_manifest_with_idempotent_reuse(self):
        first = self.archive()
        self.assertEqual(first["totalParts"], 4)
        self.assertEqual(first["outputDirectory"], "generated/recaps/JJK - Season 02 - Episode 01")
        self.assertFalse(first["youtubeUploaded"])
        self.assertFalse(first["reencoded"])
        self.assertTrue(first["originalsPreserved"])
        manifest = self.root / "recaps" / "JJK - Season 02 - Episode 01" / "recap-series-manifest.json"
        saved = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(saved["sourceContentId"], 86)
        self.assertEqual(saved["totalParts"], 4)
        self.assertFalse(saved["youtubeUploaded"])
        self.assertEqual(
            [x["partNumber"] for x in saved["files"]], [1, 2, 3, 4]
        )
        for n, name in enumerate(self.names, start=1):
            self.assertEqual(
                (self.root / "recaps" / "JJK - Season 02 - Episode 01" / name).read_bytes(),
                (self.videos / name).read_bytes(),
            )
        second = self.archive()
        self.assertTrue(all(x["reusedExisting"] for x in second["files"]))
        self.assertEqual(first["manifestSha256"], second["manifestSha256"])

    def test_rejects_wrong_hash_without_mutating_collection(self):
        self.files[1]["expectedSha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "Part 2 bytes differ"):
            self.archive()
        self.assertFalse((self.root / "recaps").exists())

    def test_rejects_wrong_episode_part_and_traversal_without_mutating(self):
        inputs = [
            "source86-jjk-s02e01-recap-part2-instead-of-part1.mp4",
            "../evil.mp4",
            "source86-jjk-s02e02-recap-part1-wrong-episode.mp4",
            "source87-jjk-s02e01-recap-part1-wrong-source.mp4",
        ]
        for name in inputs:
            self.files[0]["fileName"] = name
            with self.subTest(name=name), self.assertRaises((ValueError, FileNotFoundError)):
                self.archive()
            self.assertFalse((self.root / "recaps").exists())

    def test_rejects_conflicting_manifest_and_never_overwrites_target(self):
        self.archive()
        p = self.root / "recaps" / "JJK - Season 02 - Episode 01" / self.names[0]
        p.write_bytes(b"changed user bytes")
        with self.assertRaisesRegex(ValueError, "Conflicting archived"):
            self.archive()
        self.assertEqual(p.read_bytes(), b"changed user bytes")

    def test_never_reuses_wrong_series_revision(self):
        self.archive()
        with self.assertRaisesRegex(ValueError, "Conflicting immutable"):
            archive_episode_recap(
                self.videos, self.root,
                anime_title="JJK", season=2, episode=1, source_content_id=86,
                series_revision="another-series-r2", files=self.files,
            )


if __name__ == "__main__":
    unittest.main()
