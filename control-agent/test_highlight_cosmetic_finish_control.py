"""Guarded GitHub control cannot take arbitrary host paths or codec options."""
import unittest
from unittest.mock import patch
import app


class CosmeticFinishControlTests(unittest.TestCase):
    @patch.object(app, "repo_file_json")
    def test_repo_pinned_h01_only_control(self, load):
        load.return_value = {
            "formatType": "SOURCE89_H01_CORNER_GRAIN_FINISH_V1",
            "sourceFileName": "h01.mp4", "sourceSha256": "a" * 64,
            "outputFileName": "h01-r1.mp4", "outputFps": 25,
            "grainOpacity": 0.08, "audioMode": "PRESERVE_ORIGINAL",
        }
        self.assertIn("media.highlight-cosmetic-finish-preview", app.MUTATING_ACTIONS)
        request = {"repoFile": "docs/short-production-runs/h01-finish.json",
                   "ref": "feature/engagement-bait-cross-episode-render"}
        call = app.command_to_call("media.highlight-cosmetic-finish-preview", request)
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/highlight/cosmetic-finish-preview"))
        self.assertEqual(call.body["grainOpacity"], 0.08)
        with self.assertRaisesRegex(ValueError, "only repoFile/ref"):
            app.command_to_call("media.highlight-cosmetic-finish-preview",
                                dict(request, localPath="C:/Users"))
        load.return_value = dict(load.return_value, arbitraryShell="x")
        with self.assertRaisesRegex(ValueError, "exact safe GitHub manifest"):
            app.command_to_call("media.highlight-cosmetic-finish-preview", request)
