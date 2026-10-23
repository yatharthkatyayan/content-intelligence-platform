import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .fishing_action_pickups import export_action_episode, COUNTS, FOLDER, PINNED


class FishingActionPickupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.generated = self.root / "generated"
        self.generated.mkdir()
        self.local = self.root / "local-media"
        self.local.mkdir()
        self.sources = []
        self.candidates = []
        for ep, (source_id, code) in PINNED.items():
            name = (f"[Yameii] Jujutsu Kaisen - S02E0{ep} "
                    f"[English Dub] [CR WEB-DL 1080p] [{code}].mkv")
            (self.local / name).write_bytes(b"original-episode-no-change")
            self.sources.append({"episode": ep, "sourceContentId": source_id,
                                 "sourceFileName": name, "sourceFingerprint": "a" * 64})
            for j in range(COUNTS[ep]):
                self.candidates.append({
                    "id": f"e0{ep}-new-action-{j}",
                    "episode": ep, "sourceContentId": source_id,
                    "startSeconds": 10.0 + j * 20, "endSeconds": 15.0 + j * 20,
                    "role": "PICKUP_ACTION_MATERIAL_NOT_FULL_PAYOFF",
                    "status": "PROVISIONAL_NEEDS_FRAME_AND_CUT_REVIEW",
                    "style": "RAW_1X_ORIGINAL_AUDIO_VIDEO_NO_EXTRA_EFFECTS",
                    "eventKinds": ["ATTACK"],
                    "pickupFunction": "Action with actual impact",
                })
        self.manifest = {
            "schema": "FISHING_ACTION_PICKUP_SUPPLEMENT_V2",
            "collectionName": "after transition hook",
            "outputRoot": "generated/after transition hook",
            "collectionRevision": "jjk-s02e01-e05-impact-pickup-v2-20261023",
            "preservePreviouslyDeliveredClips": 41,
            "clipCount": 24,
            "sourceEpisodes": self.sources,
            "clips": self.candidates,
        }

    @staticmethod
    def fake_probe(path):
        return {"durationSeconds": 1430 if str(path).endswith(".mkv") else 5.0,
                "videoPresent": True, "audioPresent": True}

    @staticmethod
    def fake_encode(args, **kwargs):
        Path(args[-1]).write_bytes(b"encoded-video-audio-test")
        return None

    def test_episode_export_is_additive_replay_and_original_safe(self):
        prior = (self.generated / FOLDER / "JJK - Season 02 - Episode 03")
        prior.mkdir(parents=True)
        old = prior / "e03-riko-tragic-reversal.mp4"
        old.write_bytes(b"immutable-previous-bank")
        with patch("app.fishing_action_pickups._probe", side_effect=self.fake_probe), \
             patch("app.fishing_action_pickups.subprocess.run", side_effect=self.fake_encode):
            first = export_action_episode(self.generated, self.local, self.manifest, 3)
            second = export_action_episode(self.generated, self.local, self.manifest, 3)
        self.assertEqual(first["entries"], second["entries"])
        self.assertEqual(first["clipCount"], 7)
        self.assertEqual(old.read_bytes(), b"immutable-previous-bank")
        self.assertTrue((prior / "fishing-action-impact-index-v2.json").is_file())
        self.assertEqual((self.local / self.sources[2]["sourceFileName"]).read_bytes(),
                         b"original-episode-no-change")

    def test_bad_window_does_not_touch_existing_bank(self):
        self.candidates[7]["endSeconds"] = 100000
        with patch("app.fishing_action_pickups._probe", side_effect=self.fake_probe):
            with self.assertRaises(ValueError):
                export_action_episode(self.generated, self.local, self.manifest, 3)
        self.assertFalse((self.generated / FOLDER).exists())

    def test_episode_five_is_not_fabricated(self):
        with self.assertRaises(ValueError):
            export_action_episode(self.generated, self.local, self.manifest, 5)

    def test_original_source_is_pinned(self):
        self.sources[2]["sourceFileName"] = "some-other-anime.mkv"
        with self.assertRaises(ValueError):
            export_action_episode(self.generated, self.local, self.manifest, 3)


if __name__ == "__main__":
    unittest.main()
