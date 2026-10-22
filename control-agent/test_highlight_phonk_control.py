"""One owner-scoped JJK Highlight 05 audio-review control; no arbitrary host shell."""
import unittest
from unittest.mock import patch
import app


class HighlightPhonkControlTests(unittest.TestCase):
    def test_inventory_is_read_only_and_scoped(self):
        call = app.command_to_call("media.highlight-phonk-video-list", {})
        self.assertEqual(call.method, "GET")
        self.assertTrue(call.url.endswith("/api/v1/media/highlight/phonk-videos"))
        self.assertNotIn("media.highlight-phonk-video-list", app.MUTATING_ACTIONS)
        with self.assertRaisesRegex(ValueError, "no arbitrary path"):
            app.command_to_call("media.highlight-phonk-video-list", {"path": "C:\\"})

    @patch.object(app, "repo_file_json")
    def test_render_requires_exact_manifest_and_is_mutating(self, load):
        manifest = {
            "formatType": "H05_PHONK_VIDEO_AUDIO_REVIEW_V1",
            "audioVideoFileName": "roomlost.mp4",
            "audioVideoSha256": "a" * 64,
            "startSeconds": 0.0,
        }
        load.return_value = manifest
        self.assertIn("media.highlight-phonk-preview", app.MUTATING_ACTIONS)
        self.assertNotIn("media.highlight-phonk-preview", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call("media.highlight-phonk-preview", {
            "repoFile": "docs/short-production-runs/h05-phonk-r1.json",
            "ref": "feature/engagement-bait-cross-episode-render",
        })
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/highlight/phonk-preview"))
        self.assertEqual(call.body, manifest)
        load.assert_called_once()

        with self.assertRaisesRegex(ValueError, "only accepts"):
            app.command_to_call("media.highlight-phonk-preview", {"repoFile": "docs/short-production-runs/h05-phonk-r1.json", "command": "echo hello"})
        load.return_value = dict(manifest, path="/windows/untrusted")
        with self.assertRaisesRegex(ValueError, "Invalid H05"):
            app.command_to_call("media.highlight-phonk-preview", {"repoFile": "docs/short-production-runs/h05-phonk-r1.json"})


if __name__ == "__main__":
    unittest.main()
