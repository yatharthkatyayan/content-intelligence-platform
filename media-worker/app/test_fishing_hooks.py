import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .fishing_hooks import inventory, preview, _candidate_files


class FishingHookInspectorTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.gen = Path(t.name) / "generated"
        self.media = Path(t.name) / "media"
        self.gen.mkdir()
        self.media.mkdir()
        (self.gen / "hooks").mkdir()
        (self.gen / "hooks" / "viral 01.mp4").write_bytes(b"hook-media")
        (self.gen / "videos").mkdir()
        (self.gen / "videos" / "not-a-hook.mp4").write_bytes(b"other")

    @patch("app.fishing_hooks._probe")
    def test_only_hook_named_folder_returned(self, probe):
        probe.return_value = {"durationSeconds": 22.5, "audioPresent": True}
        data = inventory(self.gen, self.media)
        self.assertEqual(data["hookCount"], 1)
        self.assertEqual(data["hooks"][0]["relativePath"], "hooks/viral 01.mp4")
        self.assertTrue(data["hooks"][0]["audioPresent"])

    @patch("app.fishing_hooks._probe")
    @patch("app.fishing_hooks.subprocess.run")
    def test_frames_from_inventory_id(self, run, probe):
        probe.return_value = {"durationSeconds": 20.0}
        run.return_value.stdout = b"fake-jpeg"
        token = _candidate_files(self.gen, self.media)[0][0]
        x = preview(self.gen, self.media, {"hookId": token, "timestampsSeconds": [2.0]})
        self.assertEqual(1, len(x["samples"]))
        self.assertEqual("hooks/viral 01.mp4", x["relativePath"])

    def test_reject_arbitrary_filenames(self):
        with self.assertRaises(FileNotFoundError):
            preview(self.gen, self.media, {"hookId": "f"*20, "timestampsSeconds": [1]})
        self.assertEqual(1, len(_candidate_files(self.gen, self.media)))


if __name__ == "__main__":
    unittest.main()
