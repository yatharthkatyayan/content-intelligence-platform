"""No arbitrary local audio or video path through GitHub phonk control."""
import unittest
from unittest.mock import patch
import app


class PhonkOverlayControlTests(unittest.TestCase):
    def test_audio_and_video_inventory_is_read_only_and_argumentless(self):
        call = app.command_to_call("media.highlight-phonk-assets", {})
        self.assertEqual(call.method, "GET")
        self.assertTrue(call.url.endswith("/api/v1/media/highlight/phonk-assets"))
        self.assertNotIn("media.highlight-phonk-assets", app.MUTATING_ACTIONS)
        with self.assertRaisesRegex(ValueError, "no arguments"):
            app.command_to_call("media.highlight-phonk-assets", {"path": "C:\\Users"})

    @patch.object(app, "repo_file_json")
    def test_preview_requires_pinned_manifest_from_repo(self, repo_json):
        manifest = {
            "formatType": "AMV_PHONK_OVERLAY_PREVIEW_V1",
            "sourceFileName": "jjk.mp4", "sourceSha256": "a" * 64,
            "phonkFileName": "montagem.mp4", "phonkSha256": "b" * 64,
            "outputFileName": "jjk-phonk-r1-review.mp4", "startSeconds": 0,
            "fightStartSeconds": 33.39, "fightEndSeconds": 40.51,
        }
        repo_json.return_value = manifest
        self.assertIn("media.highlight-phonk-overlay-preview", app.MUTATING_ACTIONS)
        args = {
            "repoFile": "docs/short-production-runs/phonk-preview.json",
            "ref": "feature/engagement-bait-cross-episode-render",
        }
        call = app.command_to_call("media.highlight-phonk-overlay-preview", args)
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/highlight/phonk-overlay-preview"))
        self.assertEqual(call.body, manifest)
        repo_json.return_value = dict(manifest, mixProfile="DIALOGUE_75_PERCENT",
                                      outputFileName="jjk-phonk-r2-review.mp4")
        louder = app.command_to_call("media.highlight-phonk-overlay-preview", args)
        self.assertEqual(louder.body["mixProfile"], "DIALOGUE_75_PERCENT")
        repo_json.return_value = dict(manifest, mixProfile="INVALID")
        with self.assertRaisesRegex(ValueError, "supported mix profile"):
            app.command_to_call("media.highlight-phonk-overlay-preview", args)
        repo_json.return_value = manifest
        with self.assertRaisesRegex(ValueError, "only repoFile/ref"):
            app.command_to_call("media.highlight-phonk-overlay-preview", dict(args, shell="rm -rf"))
        repo_json.return_value = dict(manifest, userPath="C:\\")
        with self.assertRaisesRegex(ValueError, "exact SHA-pinned manifest"):
            app.command_to_call("media.highlight-phonk-overlay-preview", args)


if __name__ == "__main__":
    unittest.main()
