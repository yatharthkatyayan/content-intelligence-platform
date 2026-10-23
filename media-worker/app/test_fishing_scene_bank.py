import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .fishing_scene_bank import export_episode, FOLDER, PINNED


class FishingSceneBankTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.generated = Path(self.tmp.name) / "generated"
        self.generated.mkdir()
        self.media = Path(self.tmp.name) / "media"
        self.media.mkdir()
        self.sources = []
        for episode, (source_id, code) in PINNED.items():
            name = (f"[Yameii] Jujutsu Kaisen - S02E0{episode} "
                    f"[English Dub] [CR WEB-DL 1080p] [{code}].mkv")
            self.sources.append({"episode": episode, "sourceContentId": source_id,
                                 "sourceFileName": name, "sourceFingerprint": "a"*64})
            (self.media / name).write_bytes(b"untouched-original")
        clips = []
        for episode, (source_id, _) in PINNED.items():
            count = {1: 6, 2: 7, 3: 8, 4: 11, 5: 9}[episode]
            for i in range(count):
                clips.append({
                    "id": f"e0{episode}-test-{i+1}", "episode": episode,
                    "sourceContentId": source_id,
                    "startSeconds": float(10+i*25), "endSeconds": float(28+i*25),
                    "payoff": "An expressive, coherent source moment",
                    "discoveryTier": "A", "clipStatus": "PLANNED_NOT_EXTRACTED",
                    "clipStyle": "RAW_NATIVE_VIDEO_AUDIO_NO_EDITS",
                })
        self.manifest = {
            "schema": "FISHING_POST_HOOK_SCENE_BANK_V1",
            "collectionName": "after transition hook",
            "collectionRevision": "jjk-s02-e01-e05-fishing-discovery-v1",
            "outputRoot": "generated/after transition hook",
            "episodeSources": self.sources, "clips": clips,
        }

    def test_pinned_batch_creates_immutable_episode_clips_and_reuses(self):
        def probe(path):
            return {"durationSeconds": 1435.0 if str(path).endswith(".mkv") else 18.0,
                    "videoPresent": True, "audioPresent": True}

        def pretend_encode(args, **kwargs):
            out = Path(args[-1])
            out.write_bytes(b"reusable-preview-" + out.name.encode())
            return None

        with patch("app.fishing_scene_bank._probe", side_effect=probe), \
             patch("app.fishing_scene_bank.subprocess.run", side_effect=pretend_encode):
            output = export_episode(self.generated, self.media, self.manifest, 1)
            self.assertEqual(6, output["clipCount"])
            self.assertEqual(6, len(output["entries"]))
            output2 = export_episode(self.generated, self.media, self.manifest, 1)
            self.assertEqual(output["entries"], output2["entries"])
        folder = self.generated / FOLDER / "JJK - Season 02 - Episode 01"
        self.assertTrue((folder / "scene-bank-index.json").exists())
        self.assertEqual(b"untouched-original", (self.media / self.sources[0]["sourceFileName"]).read_bytes())

    def test_refuses_unpinned_source_and_bad_episode(self):
        self.manifest["episodeSources"][0]["sourceFileName"] = "other.mkv"
        with self.assertRaises(ValueError):
            export_episode(self.generated, self.media, self.manifest, 1)
        with self.assertRaises(ValueError):
            export_episode(self.generated, self.media, self.manifest, 6)

    def test_invalid_time_ranges_block_export_before_write(self):
        self.manifest["clips"][0]["endSeconds"] = 100000
        with patch("app.fishing_scene_bank._probe", return_value={"durationSeconds": 1435.0}):
            with self.assertRaises(ValueError):
                export_episode(self.generated, self.media, self.manifest, 1)
        self.assertFalse((self.generated / FOLDER).exists())


if __name__ == "__main__":
    unittest.main()
