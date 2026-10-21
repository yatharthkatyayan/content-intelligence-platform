"""Owner Batch One flat migration regression tests (no Docker, no FFmpeg)."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from .meme_batch_flat_archive import replace_batch_one_flat_audio


class BatchOneFlatAudioTests(unittest.TestCase):
    TYPES = (
        "Minor Inconvenience", "Workplace Reactions", "Clone Army",
        "Skill Issue", "Broke Sorcerer", "Security Failure",
        "Do Not Disturb", "Anime Comebacks", "Main Character Energy",
        "Overkill",
    )

    @staticmethod
    def sha(data):
        return hashlib.sha256(data).hexdigest()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "generated"
        self.video = self.root / "videos"
        self.memes = self.root / "memes"
        self.audio = self.root / "audio" / "meme"
        self.batch = self.memes / "Batch One"
        self.video.mkdir(parents=True)
        self.audio.mkdir(parents=True)
        self.batch.mkdir(parents=True)
        self.files = []
        for n, meme_type in enumerate(self.TYPES, start=1):
            name = f"meme-jjk-s02e02-test-{n:02d}-square-sdr-bold-r1.mp4"
            preview_name = name[:-4] + "-soundtest-r2.mp4"
            release_name = f"{n:02d}-" + name[:-4] + "-audio.mp4"
            original_data = (f"old-video-{n}".encode()) * 200
            video_data = (f"preview-H264-AAC-{n}".encode()) * 350
            audio_name = f"audio-{n}.m4a"
            audio_data = (f"verified-audio-{n}".encode()) * 90
            provenance = {
                "previewSha256": self.sha(video_data),
                "sourceSha256": self.sha(original_data),
                "audioSha256": self.sha(audio_data),
                "alignmentMode": "END_ALIGNED",
                "videoCodecCopied": True,
                "audioEndedWithVideo": True,
                "youtubeUploaded": False,
                "sourceRelativePath": f"generated/videos/{name}",
                "audioRelativePath": f"generated/audio/meme/{audio_name}",
                "previewRelativePath": f"generated/videos/{preview_name}",
            }
            (self.video / name).write_bytes(original_data)
            (self.video / preview_name).write_bytes(video_data)
            (self.video / (preview_name[:-4] + ".soundtest.json")).write_text(
                json.dumps(provenance), encoding="utf-8",
            )
            (self.audio / audio_name).write_bytes(audio_data)
            sub = self.batch / meme_type
            sub.mkdir()
            (sub / name).write_bytes(original_data)
            manifest_data = f'{{"legacy": {n}}}\n'.encode()
            (sub / (name[:-4] + ".manifest.json")).write_bytes(manifest_data)
            self.files.append({
                "sequence": n, "memeType": meme_type,
                "memeId": f"M-POT-20261021-{n:02d}",
                "legacyFileName": name,
                "legacySha256": self.sha(original_data),
                "legacyManifestSha256": self.sha(manifest_data),
                "audioPreviewFileName": preview_name,
                "audioPreviewSha256": self.sha(video_data),
                "audioFileName": audio_name,
                "audioSha256": self.sha(audio_data),
                "releaseFileName": release_name,
            })

    def run_migration(self):
        return replace_batch_one_flat_audio(
            self.root, batch_name="Batch One",
            owner_approved=True, files=self.files,
        )

    def test_atomic_flat_swap_preserves_all_previews_and_removes_categories(self):
        result = self.run_migration()
        self.assertFalse(result["reusedExisting"])
        self.assertTrue(result["oldTypeFoldersRemoved"])
        self.assertEqual(result["releasedCount"], 10)
        self.assertTrue(result["sourcePreserved"])
        self.assertEqual(
            {x.name for x in self.batch.iterdir()},
            {x["releaseFileName"] for x in self.files} | {"batch-one-manifest.json"},
        )
        self.assertEqual(len(list(self.batch.glob("*.mp4"))), 10)
        for f in self.files:
            self.assertEqual((self.batch / f["releaseFileName"]).read_bytes(),
                             (self.video / f["audioPreviewFileName"]).read_bytes())
            self.assertTrue((self.video / f["legacyFileName"]).exists())
        self.assertEqual(self.run_migration()["reusedExisting"], True)
        self.assertFalse(any(p.name.startswith(".Batch-One-") for p in self.memes.iterdir()))
        self.assertFalse((self.root / "final").exists())

    def test_unfamiliar_old_content_blocks_any_modification(self):
        (self.batch / self.TYPES[2] / "readme.txt").write_text("user file")
        with self.assertRaisesRegex(ValueError, "unexpected files"):
            self.run_migration()
        self.assertTrue((self.batch / self.TYPES[2] / "readme.txt").exists())
        self.assertEqual(len(list(self.batch.iterdir())), 10)

    def test_missing_or_substituted_preview_and_old_sha_refuse_swap(self):
        (self.video / self.files[6]["audioPreviewFileName"]).write_bytes(b"broken")
        with self.assertRaisesRegex(ValueError, "mismatched audio MP4"):
            self.run_migration()
        self.assertEqual(len(list(self.batch.iterdir())), 10)
        self.files[6]["audioPreviewSha256"] = self.sha(b"broken")
        with self.assertRaisesRegex(ValueError, "preview provenance mismatch"):
            self.run_migration()
        self.assertEqual(len(list(self.batch.iterdir())), 10)

    def test_scope_owner_sequence_and_filename_injection(self):
        with self.assertRaisesRegex(ValueError, "owner-approved"):
            replace_batch_one_flat_audio(self.root, batch_name="Batch Two",
                                          owner_approved=True, files=self.files)
        with self.assertRaisesRegex(ValueError, "owner-approved"):
            replace_batch_one_flat_audio(self.root, batch_name="Batch One",
                                          owner_approved=False, files=self.files)
        self.files[0]["releaseFileName"] = "../escape.mp4"
        with self.assertRaisesRegex(ValueError, "release filename"):
            self.run_migration()

    def test_old_category_symlink_refused(self):
        target = self.batch / self.TYPES[0]
        import shutil
        shutil.rmtree(target)
        elsewhere = self.root / "outside"
        elsewhere.mkdir()
        try:
            target.symlink_to(elsewhere, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest(str(error))
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.run_migration()


if __name__ == "__main__":
    unittest.main()
