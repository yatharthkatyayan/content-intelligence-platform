"""Opt-in meme-control dispatch, no YouTube or arbitrary path operations."""
import unittest
from unittest.mock import patch

import app


class MemeControlTests(unittest.TestCase):
    @patch.object(app, "repo_file_json")
    def test_repo_file_dispatch_only_local_meme_endpoint(self, repo_file):
        request = {
            "formatType": "ANIME_MEME",
            "outputName": "meme-jjk-gojo-utahime-r1.mp4",
            "sourceUrl": "local-media:///episode.mkv",
            "clips": [],  # worker Pydantic validates actual clips
        }
        repo_file.return_value = request
        self.assertIn("media.render-meme-repo-file", app.MUTATING_ACTIONS)
        self.assertNotIn("media.render-meme-repo-file", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(
            "media.render-meme-repo-file",
            {
                "repoFile": "docs/short-production-runs/meme-jjk-pilot.json",
                "ref": "feature/engagement-bait-cross-episode-render",
            },
        )
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/render-meme-short"))
        self.assertEqual(call.body, request)
        repo_file.assert_called_once_with(
            "docs/short-production-runs/meme-jjk-pilot.json",
            "feature/engagement-bait-cross-episode-render",
        )

    @patch.object(app, "repo_file_json")
    def test_refuse_non_meme_or_cross_lane_output(self, repo_file):
        repo_file.return_value = {
            "formatType": "ANIME_MEME", "outputName": "source87-recap-part3.mp4",
        }
        with self.assertRaises(ValueError):
            app.command_to_call("media.render-meme-repo-file", {"repoFile": "docs/short-production-runs/a.json"})
        repo_file.return_value = {
            "formatType": "CREATIVE_RENDER", "outputName": "meme-test.mp4",
        }
        with self.assertRaises(ValueError):
            app.command_to_call("media.render-meme-repo-file", {"repoFile": "docs/short-production-runs/a.json"})


if __name__ == "__main__":
    unittest.main()
